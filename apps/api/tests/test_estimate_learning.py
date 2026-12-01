"""Learned time estimates from synthetic finished tasks; no agent runs."""
import time

import pytest

import estimate_learning as el
from models import Card, Run


@pytest.fixture
def db(make_client):
    client = make_client()
    el.reset()
    with client:
        yield client, client.app.state.sessions
    el.reset()


def task(s, *, agent='claude', model='claude-opus-5-5', size='s', column='done', minutes=None, kind='agent'):
    now = int(time.time())
    card = Card(title='t', body='b', assignee_type=kind, agent=agent if kind == 'agent' else None, model=model, mode='read', size=size,
                column=column, timeout_s=600, created_at=now, updated_at=now)
    s.add(card); s.flush()
    for part in minutes or ():
        s.add(Run(card_id=card.id, agent=agent, model_requested=model, stage='succeeded', started_at=now, ended_at=now, duration_s=part * 60,
                  working_dir='', command='[]', log_path=''))
    s.flush()
    return card


def test_nothing_is_learned_until_enough_tasks_have_finished(db):
    _, sessions = db
    with sessions() as s:
        task(s, minutes=[4]); task(s, minutes=[6])
        waiting = task(s, column='queued'); s.commit()
        assert el.for_card(waiting) is None


def test_the_estimate_is_the_median_working_time_on_the_same_model_and_size(db):
    _, sessions = db
    with sessions() as s:
        for m in ([4], [6], [5, 3], [40]):                       # one task needed two runs: its time is their sum (8)
            task(s, minutes=m)
        task(s, model='claude-haiku-5-5', minutes=[1]); task(s, size='m', minutes=[90])     # another model, another size: not counted
        waiting = task(s, column='queued'); s.commit()
        assert el.for_card(waiting) == {'minutes': 7, 'tasks': 4, 'basis': 'size'}            # median of 4, 6, 8, 40
        assert el.for_card(task(s, column='done', minutes=[1])) is None                      # a finished task has what it took, not an estimate
        assert el.for_card(task(s, kind='human', column='queued')) is None


def test_another_size_on_the_same_model_is_scaled_when_the_size_itself_has_too_few(db):
    _, sessions = db
    with sessions() as s:
        for m in (9, 9, 18):                                      # size s has a 45-minute hint: shares 0.2, 0.2, 0.4
            task(s, size='s', minutes=[m])
        waiting = task(s, size='m', column='queued'); s.commit()  # size m has a 120-minute hint
        assert el.for_card(waiting) == {'minutes': 24, 'tasks': 3, 'basis': 'model'}


def test_newer_tasks_move_the_estimate_and_the_task_list_carries_it(db):
    client, sessions = db
    with sessions() as s:
        for _ in range(3):
            task(s, minutes=[30])
        waiting = task(s, column='queued'); s.commit()
        assert el.for_card(waiting)['minutes'] == 30
        for _ in range(el.RECENT):                                # the model got faster: only the newest tasks decide
            task(s, minutes=[5])
        s.commit(); el.reset()
        assert el.for_card(waiting) == {'minutes': 5, 'tasks': el.RECENT, 'basis': 'size'}
        card_id = waiting.id
    listed = next(c for c in client.get('/api/cards').json()['cards'] if c['id'] == card_id)
    assert listed['learned_estimate']['minutes'] == 5 and listed['estimate_minutes'] is None     # the plan's own estimate is left as written


def test_the_planner_is_told_what_finished_work_took_on_the_routes_it_may_choose(db):
    _, sessions = db
    with sessions() as s:
        assert el.planner_text(s, []) == ''                       # nothing learned: the prompt gains nothing
        for m in (4, 6, 8):
            task(s, minutes=[m])
        for m in (1, 1, 1):
            task(s, agent='codex', model='gpt-x', minutes=[m])
        task(s, model='claude-haiku-5-5', minutes=[2]); s.commit()   # one task says too little
        el.reset()
        text = el.planner_text(s, [{'agent': 'claude', 'models': ['claude-opus-5-5', 'claude-haiku-5-5']}])
        assert '- claude · claude-opus-5-5: xs 2 min (scaled from other sizes), s 6 min, m 16 min (scaled from other sizes)' in text
        assert '3 finished tasks' in text and 'estimate_minutes' in text
        assert 'haiku' not in text and 'codex' not in text       # too little history; not a route this plan may choose
        assert 'codex · gpt-x' in el.planner_text(s, None)        # no catalog: every route with history
