"""Recovery conformance using temporary state and synthetic runs; no providers are invoked."""
import json
import time
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from models import Card, Project, ProjectTask, Run
from settings import get_settings
from agents import AgentSpec
import profiles
import projects
import route_reliability as recovery


@pytest.fixture
def app(make_client, monkeypatch, tmp_path):
    monkeypatch.setattr(AgentSpec, 'available', lambda self, settings: True)
    client = make_client()
    cfg = tmp_path / 'hermes.yaml'
    cfg.write_text('model:\n  default: openrouter/free\nfallback_model:\n  - model: vendor/small:free\n')
    settings = get_settings()
    settings.hermes_config_path = cfg
    monkeypatch.setattr(projects, 'delegator_route', lambda settings, action=None: {'agent':'hermes', 'model':'openrouter/free'})
    with client:
        assert client.patch('/api/billing',json={'accounts':{'claude':{'mode':'subscription','monthly_usd':20},'codex':{'mode':'subscription','monthly_usd':20}}}).status_code==200
        assert client.patch('/api/routes/policy/cost',json={'membership':True,'paid':True}).status_code==200   # every cost class allowed (paid still needs approval)
        yield client, client.app.state.sessions, settings, tmp_path / 'ws/proj'


def run(s, card, *, stage='succeeded', result='not JSON', error=None, model=None):
    row = Run(card_id=card.id, agent=card.agent, model_requested=model or card.model, stage=stage,
        started_at=int(time.time()), ended_at=int(time.time()), working_dir=card.working_dir,
        command='[]', log_path='', result_text=result, error=error)
    s.add(row); s.flush()
    card.column = 'done' if stage == 'succeeded' else 'failed'
    return row


def project(client, workspace):
    result = client.post('/api/projects', json={'title':'Synthetic recovery', 'brief':'Inspect one local file.',
        'constraints':'No writes.', 'working_dir':str(workspace), 'planner_agent':'hermes', 'planner_model':'openrouter/free'})
    assert result.status_code == 201, result.text
    return result.json()


def test_opt_in_route_policy_does_not_make_paid_routes_or_host_limits_implicit(app):
    c, sessions, settings, _ = app
    assert c.patch('/api/routes/policy/cost',json={'membership':False,'paid':False}).status_code == 200
    options = c.get('/api/profile/route-reliability').json()
    sub = next(r for r in options['options'] if r['agent'] == 'claude')
    assert not sub['allowed']
    assert c.patch('/api/routes/policy/cost',json={'membership':True}).status_code == 200
    assert c.get('/api/profile/route-reliability').json()['subscription_allowed']
    assert c.put('/api/profile/route-reliability',json={'enabled':True,'routes':[{'agent':'claude','model':sub['model']}]}).status_code == 200
    with sessions() as s:
        assert recovery.eligible(s,settings,'operator') == [{'agent':'claude','model':sub['model']}]
        assert not recovery.allowed_class(s,settings,'paid')
    assert c.put('/api/profile/route-reliability',json={'enabled':True,'routes':[{'agent':'claude','model':'made-up-model'}]}).status_code == 422


def test_contract_repair_is_bounded_and_reuses_the_same_task(app):
    c, sessions, settings, workspace = app
    assert c.put('/api/profile/route-reliability',json={'enabled':True,'routes':[{'agent':'claude','model':'claude-haiku-5-5'}]}).status_code == 200
    p = project(c,workspace)
    assert c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True}).status_code == 200
    with sessions() as s:
        p = s.get(Project,p['id']); pipe = json.loads(p.pipeline); card = s.get(Card,pipe['card_id'])
        original = card.id
        first = run(s,card)
        projects.advance(s,settings);s.commit()
        assert first.stage=='failed' and first.error.startswith('OUTPUT_INVALID:')
        assert card.id == original and card.column == 'queued'
        assert 'OUTPUT REPAIR (one attempt)' in card.body
        assert json.loads(p.pipeline)['contract_repairs'] == {'coordinate':1}
        run(s,card)
        projects.advance(s,settings);s.commit()
        assert card.id == original and card.agent == 'claude'
        assert len(list(s.scalars(select(ProjectTask).where(ProjectTask.project_id==p.id)))) == 1
        assert s.scalar(select(Run.id).where(Run.id==first.id))
        # Neither a format repair nor a model fallback can create execution stories.
        assert not list(s.scalars(select(ProjectTask).where(ProjectTask.project_id==p.id,ProjectTask.role=='story')))


def test_telemetry_counts_invalid_outputs_without_returning_private_error_text(app):
    c, sessions, settings, workspace = app
    p = project(c,workspace)
    with sessions() as s:
        p = s.get(Project,p['id'])
        card = projects._queue(s,p,'plan','hermes','openrouter/free','Return JSON',settings)
        s.flush()
        for _ in range(3):
            item = run(s,card,result='PRIVATE PROJECT TEXT',error='PRIVATE ERROR')
            recovery.contract_failure(s,item)
        s.commit()
    data = c.get('/api/profile/route-reliability').json()
    assert data['health'][0]['persistent']
    assert data['health'][0]['categories']['invalid_output'] == 3
    assert data['recommendations'][0]['link'] == '/profile#route-recovery'
    assert 'PRIVATE' not in json.dumps(data)


def test_route_health_deprioritizes_a_persistently_failing_free_model(app):
    c, sessions, settings, workspace = app
    routes = [{'agent':'hermes','model':'openrouter/free'},{'agent':'claude','model':'claude-haiku-5-5'}]
    assert c.put('/api/profile/route-reliability',json={'enabled':True,'routes':routes}).status_code == 200
    p = project(c,workspace)
    with sessions() as s:
        p=s.get(Project,p['id']);card=projects._queue(s,p,'plan','hermes','openrouter/free','Return JSON',settings)
        s.flush()
        for _ in range(3): run(s,card,stage='failed',error='429 rate limit')
        s.commit()
        assert recovery.eligible(s,settings,'operator')[0] == routes[1]


def test_new_membership_retry_keeps_project_and_completed_steps(app):
    c,sessions,settings,workspace=app
    p=project(c,workspace)
    assert c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True}).status_code == 200
    with sessions() as s:
        row=s.get(Project,p['id']);pipe=json.loads(row.pipeline);card=s.get(Card,pipe['card_id'])
        item=run(s,card,stage='failed',error='provider unavailable')
        row.state='planning_failed';s.commit();card_id=card.id;run_id=item.id
    result=c.post(f"/api/projects/{p['id']}/planning-tasks/{card_id}/retry",json={'revision':1,'route':{'agent':'claude','model':'claude-haiku-5-5'}})
    assert result.status_code == 200,result.text
    data=result.json();assert data['pipeline']['card_id']==card_id
    assert data['tasks'][0]['run_id']==run_id and len(data['tasks'])==1
    assert data['document']['brief']=='Inspect one local file.'


def test_free_alias_cannot_create_an_endless_automatic_retry(app):
    c,sessions,settings,workspace=app
    settings.hermes_config_path.write_text('model:\n  default: vendor/small:free\n')
    # The fixture's Coordinator stays on openrouter/free, which this config no longer lists, so its price is unreviewed and planning needs
    # paid-planning approval. The test is about the planner's free alias, not the Coordinator.
    p=project(c,workspace)
    c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True,'approve_api_planning':True})
    with sessions() as s:
        row=s.get(Project,p['id']);card=s.get(Card,json.loads(row.pipeline)['card_id'])
        run(s,card,stage='failed',error='provider unavailable')
        projects.advance(s,settings);s.commit()
        assert row.state=='planning_failed'
        cid=card.id
    result=c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True,'approve_api_planning':True})
    assert result.status_code==200,result.text
    assert result.json()['pipeline']['card_id']==cid and len(result.json()['tasks'])==1


def test_paid_planning_retry_needs_explicit_approval(app):
    c,sessions,settings,workspace=app
    settings.hermes_config_path.write_text(settings.hermes_config_path.read_text()+'  - model: vendor/paid\n')
    settings.dispatch_route_classes={'hermes||vendor/paid':'paid'}
    assert c.patch('/api/routes/policy/cost',json={'paid':False}).status_code==200
    p=project(c,workspace)
    c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True})
    with sessions() as s:
        row=s.get(Project,p['id']);card=s.get(Card,json.loads(row.pipeline)['card_id'])
        run(s,card,stage='failed',error='provider unavailable');row.state='planning_failed';s.commit();cid=card.id
    route={'agent':'hermes','model':'vendor/paid'}
    body={'revision':1,'route':route}
    assert c.post(f"/api/projects/{p['id']}/planning-tasks/{cid}/retry",json=body).status_code==422
    assert c.patch('/api/routes/policy/cost',json={'paid':True}).status_code==200
    # Enabling paid routes lifts the price-class restriction; it does not approve a run.
    assert c.post(f"/api/projects/{p['id']}/planning-tasks/{cid}/retry",json=body).status_code==422
    result=c.post(f"/api/projects/{p['id']}/planning-tasks/{cid}/retry",json={**body,'approve_api_planning':True})
    assert result.status_code==200,result.text
    assert result.json()['pipeline']['api_planning_approved']


@pytest.mark.parametrize('price,flag',[('paid','paid'),('subscription','membership')])
def test_dispatch_rechecks_each_cost_class_in_the_route_policy(app,price,flag):
    """Admission asks the current route policy (route_policy.run_reason), so a cost class switched off after a claim refuses the run."""
    c,sessions,settings,_=app
    import route_policy
    from dispatch_gate import admit,DispatchDenied,snapshot
    import billing
    settings.dispatch_route_classes={'hermes||synthetic/model':price}
    assert c.patch('/api/routes/policy/cost',json={'membership':False,'paid':False}).status_code==200
    item=SimpleNamespace(agent='hermes',model_requested='synthetic/model',checkpoint=json.dumps({'dispatch_policy':snapshot(SimpleNamespace(agent_target=''),0,price)}))
    argv=['hermes','-m','synthetic/model']
    with sessions() as s:
        why=route_policy.allowed(s,settings,'hermes','synthetic/model','tasks')
        assert why=='App policy: '+('paid API is off' if price=='paid' else 'membership routes are off')
        with pytest.raises(DispatchDenied,match='ROUTE_POLICY'):
            admit(settings,item,argv,current_price_class=price,limits=billing.limits(s,settings),route_policy_reason=why)
    assert c.patch('/api/routes/policy/cost',json={flag:True}).status_code==200
    with sessions() as s:
        assert route_policy.allowed(s,settings,'hermes','synthetic/model','tasks') is None
        settings.dispatch_route_classes={'hermes||synthetic/model':'paid' if price=='subscription' else 'subscription'}
        assert route_policy.allowed(s,settings,'hermes','synthetic/model','tasks')      # the other class is still off


def test_failed_dispatch_uses_only_the_approved_dependency_order(app):
    c,sessions,settings,workspace=app
    with sessions() as s:
        nodes=[dict(key='a',title='Bounded inspection',description='Read one file.',scope='One file only.',acceptance='Report file count.',
            assignee='hermes',model='openrouter/free',work_kind='research',size='xs',risk='low',estimate_minutes=15,route_reason='Read-only bounded inspection.')]
        p=projects.create(s,dict(title='Dispatch fixture',brief='Inspect one file.',working_dir=str(workspace),nodes=nodes),settings,'operator')
        from project_schemas import Action
        projects.submit(s,p,Action(revision=1,approve_coordination=True,approve_api_work=True),settings,'operator')
        pipe=json.loads(p.pipeline);card=s.get(Card,pipe['card_id']);run(s,card,stage='failed',error='provider unavailable')
        projects.advance(s,settings);s.commit()
        assert p.state=='active'
        assert len(list(s.scalars(select(ProjectTask).where(ProjectTask.project_id==p.id,ProjectTask.role=='story'))))==1


@pytest.mark.parametrize('error,kind',[('429 quota','rate_limit'),('provider unavailable','provider'),('FREE_ONLY: refused','policy'),('ROUTE_POLICY: App policy: paid API is off','policy'),('401 sign in','sign_in')])
def test_failure_categories(error,kind):
    assert recovery.failure_kind(SimpleNamespace(stage='failed',error=error))==kind


@pytest.mark.parametrize('result,kind',[('429 free endpoint limit','rate_limit'),('Provider unavailable','provider'),('Sign in required','sign_in'),('No diagnostic supplied','runtime')])
def test_generic_hermes_exit_keeps_provider_diagnostics_useful_without_exposing_them(result,kind):
    assert recovery.failure_kind(SimpleNamespace(stage='failed',error='hermes exit code 1',result_text=result))==kind
    assert recovery.failure_kind(SimpleNamespace(stage='succeeded',error=None,result_text=result)) is None


def test_invalid_work_label_repairs_only_that_field_then_returns_to_normal_review(app):
    c,sessions,settings,workspace=app
    assert c.put('/api/profile/route-reliability',json={'enabled':True,'routes':[{'agent':'claude','model':'claude-haiku-5-5'}]}).status_code==200
    p=project(c,workspace)
    assert c.post(f"/api/projects/{p['id']}/plan",json={'revision':1,'approve_coordination':True}).status_code==200
    with sessions() as s:
        p=s.get(Project,p['id']);pipe=json.loads(p.pipeline);card=s.get(Card,pipe['card_id'])
        choice=pipe['choices'][0]
        run(s,card,result=json.dumps(choice));projects.advance(s,settings);s.commit()
        pipe=json.loads(p.pipeline);card=s.get(Card,pipe['card_id']);original_body=card.body
        source={'nodes':[{'key':'a','title':'Implement a bounded file','description':'Create one file.','scope':'one.txt','acceptance':'one.txt exists.', 'work_kind':'design','mode':'edit','assignee':'codex','model':'gpt-6-luna','depends_on':[]}]}
        run(s,card,result=json.dumps(source));projects.advance(s,settings);s.commit()
        assert p.state=='planning' and 'field_repair' in json.loads(p.pipeline)
        assert 'Return ONLY {"repairs"' in card.body
        run(s,card,result=json.dumps({'repairs':[{'key':'a','field':'work_kind','value':'implement'}]}))
        projects.advance(s,settings);s.commit()
        assert json.loads(p.pipeline)['step']=='return' and 'field_repair' not in json.loads(p.pipeline)
        assert card.body==original_body
        assert not list(s.scalars(select(ProjectTask).where(ProjectTask.project_id==p.id,ProjectTask.role=='story')))


WITHDRAWN = 'HTTP 404: This model is unavailable for free. The paid version is available now - use this slug instead: vendor/gone'


def test_a_free_model_the_provider_withdrew_is_not_tried_again_and_the_reason_is_shown(app):
    import route_catalog
    c, sessions, settings, workspace = app
    p = project(c, workspace)
    assert c.post(f"/api/projects/{p['id']}/plan", json={'revision': 1, 'approve_coordination': True}).status_code == 200
    with sessions() as s:
        card = s.get(Card, json.loads(s.get(Project, p['id']).pipeline)['card_id'])
        assert recovery.withdrawn_free(s, 'hermes', 'vendor/gone:free') is None                        # no evidence yet
        run(s, card, stage='failed', error=WITHDRAWN, model='vendor/gone:free'); s.commit()
        assert recovery.withdrawn_free(s, 'hermes', 'vendor/gone:free') == 'The provider no longer offers this model for free'
        assert recovery.withdrawn_free(s, 'hermes', 'vendor/gone') is None                             # the paid model is a different route
        assert recovery.withdrawn_free(s, 'hermes', 'vendor/gone:free', now=int(time.time()) + recovery.WITHDRAWN_WINDOW_S + 60) is None   # old evidence expires
        row = s.get(Project, p['id'])
        assert not projects._planning_route_allowed(s, settings, {'agent': 'hermes', 'model': 'vendor/gone:free'}, row)
        # The Coordinator's own configured model was withdrawn: planning moves to another allowed route instead of failing on it again.
        moved = projects.policy_coordinator(s, settings, row, {'agent': 'hermes', 'model': 'vendor/gone:free'})
        assert (moved['agent'], moved['model']) == ('claude', 'claude-haiku-5-5')                       # the low-cost membership comes first
        run(s, card, stage='failed', error='HTTP 429: Provider returned error', model='vendor/gone:free'); s.commit()
        assert recovery.withdrawn_free(s, 'hermes', 'vendor/gone:free') is None                        # a later run that does not say so clears it
        assert all(r['hidden_because'] != 'The provider no longer offers this model for free' for r in route_catalog.for_feature(s, settings, 'coordinator', row)['hidden'])


def test_a_failed_plan_says_what_each_route_answered(app):
    c, sessions, settings, workspace = app
    p = project(c, workspace)
    assert c.post(f"/api/projects/{p['id']}/plan", json={'revision': 1, 'approve_coordination': True}).status_code == 200
    with sessions() as s:
        row = s.get(Project, p['id']); pipe = json.loads(row.pipeline); card = s.get(Card, pipe['card_id'])
        run(s, card, stage='failed', error=WITHDRAWN, model='vendor/gone:free')
        run(s, card, stage='failed', error='dispatch denied: ROUTE_POLICY: not this one', model='other')   # refused before it started
        run(s, card, stage='failed', error='HTTP 429: Provider returned error\nsecond line', model='vendor/busy:free')
        detail = projects._planning_failure_detail(s, row, pipe)
        assert detail == ('\nWhat the routes said:\n- Hermes · vendor/gone:free: ' + WITHDRAWN
                          + '\n- Hermes · vendor/busy:free: HTTP 429: Provider returned error')
        assert projects._planning_failure_detail(s, row, {**pipe, 'step': 'dispatch'}) == ''
        # The gate's own refusal, without the dispatcher's prefix, never ran either.
        run(s, card, stage='failed', error='ROUTE_POLICY: The Coordinator is hermes. Change the route or the policy in AI & models.', model='gpt-6-luna')
        assert projects._planning_failure_detail(s, row, pipe) == detail
        # After the operator retries, only what ran since is reported: the earlier answers describe a state they have since changed.
        assert pipe['attempt_after'] == 0
        last = run(s, card, stage='failed', error='HTTP 429: again', model='vendor/busy:free')
        s.commit()
        retried = {**pipe, 'attempt_after': projects._last_run_id(s)}
        assert projects._planning_failure_detail(s, row, retried) == ''
        run(s, card, stage='failed', error='Failed to authenticate: session expired', model='vendor/busy:free')
        assert projects._planning_failure_detail(s, row, retried) == '\nWhat the routes said:\n- Hermes · vendor/busy:free: Failed to authenticate: session expired'


def test_a_project_can_name_a_membership_model_as_its_coordinator(app):
    import route_catalog
    c, sessions, settings, workspace = app
    made = c.post('/api/projects', json={'title': 'Own coordinator', 'brief': 'Inspect one local file.', 'constraints': 'No writes.',
        'working_dir': str(workspace), 'planner_agent': 'auto', 'coordinator_agent': 'claude', 'coordinator_model': 'claude-haiku-5-5'})
    assert made.status_code == 201, made.text
    p = made.json()
    assert (p['document']['coordinator_agent'], p['document']['coordinator_model']) == ('claude', 'claude-haiku-5-5')
    with sessions() as s:
        row = s.get(Project, p['id'])
        view = route_catalog.for_feature(s, settings, 'coordinator', row)
        assert view['default'] == {'runtime': 'claude', 'model': 'claude-haiku-5-5'} and view['default_source'] == 'configured'
        assert projects.policy_coordinator(s, settings, row, {'agent': 'hermes', 'model': 'openrouter/free'}) == {'agent': 'claude', 'model': 'claude-haiku-5-5'}
    assert c.post(f"/api/projects/{p['id']}/plan", json={'revision': 1, 'approve_coordination': True}).status_code == 200
    with sessions() as s:
        row = s.get(Project, p['id']); pipe = json.loads(row.pipeline); card = s.get(Card, pipe['card_id'])
        assert pipe['delegator'] == {'agent': 'claude', 'model': 'claude-haiku-5-5'}
        assert (card.agent, card.model) == ('claude', 'claude-haiku-5-5')
    # A project without one keeps the assigned Coordinator's own model.
    other = project(c, workspace)
    with sessions() as s:
        assert projects.policy_coordinator(s, settings, s.get(Project, other['id']), {'agent': 'hermes', 'model': 'openrouter/free'})['agent'] == 'hermes'
