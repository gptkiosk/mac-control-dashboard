<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { getJson } from '@/lib/api'
import type { RecoveryInfo } from '@/lib/routeRecovery'
import AppIcon from '@/components/AppIcon.vue'
import ModalShell from '@/components/ModalShell.vue'
import RouteAdvice from '@/components/RouteAdvice.vue'
import NoteFold from '@/components/NoteFold.vue'
import WizardSteps from '@/components/WizardSteps.vue'
import { agentLabel } from '@/lib/cards'
import { planningBiasLabel, type ProjectNode } from '@/lib/projects'
import { costLabel, routeLabel, type FeatureRoutes } from '@/lib/routes'

// The confirmation step before planning or submitting a project: what will happen, what the standards check says, and the approvals it needs.
interface Check { source?: string | null; property?: string | null; problems: string[]; areas: string[]; fixable?: number }
const props = defineProps<{
  mode: 'plan' | 'submit'
  projectId: number; revision: number; title: string; workingDir: string; planningBias: number
  plannerAgent: string; plannerModel: string; dispatchMode: 'sequential' | 'parallel'
  delegator: string; stories: ProjectNode[]; titles: Record<string, string>
  needsPaidWork: boolean; standardsCheck?: Check | null; error: string; busy: boolean
  fixed?: string[]
  repository?: { name: string; repo: string; folder: string; branch: string } | null
}>()
const coordination = defineModel<boolean>('coordination', { required: true })
const paidPlanner = defineModel<boolean>('paidPlanner', { required: true })
const paidWork = defineModel<boolean>('paidWork', { required: true })
const fresh = defineModel<boolean>('fresh', { required: true })
const emit = defineEmits<{ close: []; confirm: []; fix: [] }>()

const recovery = ref<RecoveryInfo|null>(null)
// Planning: the routes the saved project and policies give the Coordinator and the planner, so a refused route shows here, not after Start.
const coordinatorRoutes = ref<FeatureRoutes | null>(null), plannerRoutes = ref<FeatureRoutes | null>(null)
onMounted(async () => {
  if (props.mode !== 'plan') return
  try { recovery.value = await getJson('/api/profile/route-reliability') } catch { recovery.value = null }
  try {
    ;[coordinatorRoutes.value, plannerRoutes.value] = await Promise.all(['coordinator', 'planner'].map(f => getJson<FeatureRoutes>(`/api/routes?feature=${f}&project_id=${props.projectId}`)))
  } catch { coordinatorRoutes.value = plannerRoutes.value = null }
})
const coordinatorText = computed(() => {
  const r = coordinatorRoutes.value
  if (!r) return '…'
  const row = r.default ? r.allowed.find(x => x.runtime === r.default!.runtime && x.model === r.default!.model) : null
  return r.default ? `${routeLabel(r.default)}${row ? ` · ${costLabel(row.cost_class)}` : ''}` : 'none allowed'
})
const plannerProblem = computed(() => {
  const r = plannerRoutes.value
  if (!r || props.plannerAgent === 'auto') return ''
  if (r.allowed.some(x => x.runtime === props.plannerAgent && x.model === props.plannerModel)) return ''
  const hidden = r.hidden.find(x => x.runtime === props.plannerAgent && x.model === props.plannerModel)
  return `This planner is not allowed: ${hidden?.hidden_because ?? 'it is not available on this host'}. Choose another with Change… on the project's Routes strip and save the revision.`
})
const routeBlocked = computed(() => props.mode === 'plan' && (!!coordinatorRoutes.value?.empty_reason || !!plannerProblem.value))
const heading = computed(() => (props.mode === 'plan' ? 'Review planning request' : 'Review project submission'))
const delegatorName = computed(() => props.delegator || 'Hermes (Coordinator)')
const planner = computed(() => (props.plannerAgent === 'auto' ? (plannerRoutes.value?.default && ['app', 'managed', 'project'].includes(plannerRoutes.value.default_source ?? '') ? `${routeLabel(plannerRoutes.value.default)} (app default)` : 'Installed subscription planner, or a reviewed free Hermes route') : `${agentLabel(props.plannerAgent)} · ${props.plannerModel || 'Agent default'}`))
const problems = computed(() => (props.mode === 'submit' ? props.standardsCheck?.problems ?? [] : []))
const blocked = computed(() => problems.value.length > 0)
// The review is a few short steps. A step is highlighted only when it needs the person: a failed check, a story with a gap, or the approval.
type Step = 'summary' | 'checks' | 'stories' | 'approve'
const storyGap = (s: ProjectNode) => !s.scope.trim() || !s.acceptance.trim()
const gapStories = computed(() => props.stories.filter(storyGap))
const orderedStories = computed(() => [...gapStories.value, ...props.stories.filter(s => !storyGap(s))])
const steps = computed(() => [
  { id: 'summary', title: props.mode === 'plan' ? 'What will happen' : 'Summary', note: 'Ready', needs: routeBlocked.value },
  ...(props.mode === 'submit' ? [
    { id: 'checks', title: 'Checks', note: props.standardsCheck ? 'Passes' : 'Nothing to fix', needs: blocked.value },
    { id: 'stories', title: `Stories (${props.stories.length})`, note: 'Ready', needs: gapStories.value.length > 0 },
  ] : []),
  { id: 'approve', title: 'Approve', note: 'Approved', needs: !coordination.value },
])
const step = ref<Step>(props.mode === 'submit' && (props.standardsCheck?.problems.length ?? 0) > 0 ? 'checks' : 'summary')
const stepIndex = computed(() => Math.max(0, steps.value.findIndex(x => x.id === step.value)))
const nextStep = computed(() => steps.value[stepIndex.value + 1])
function move(by: number) { const to = steps.value[stepIndex.value + by]; if (to) step.value = to.id as Step }
watch(() => props.mode, () => { step.value = 'summary' })
// What still stops the confirm button, by step, so the last step can say it and link back.
const remaining = computed(() => [
  routeBlocked.value && { step: 'summary' as Step, text: 'A planning route is not allowed' },
  blocked.value && { step: 'checks' as Step, text: `${problems.value.length} standards ${problems.value.length === 1 ? 'problem' : 'problems'} to fix` },
  !coordination.value && { step: 'approve' as Step, text: 'Your approval' },
].filter(Boolean) as { step: Step; text: string }[])
const unknownArea = computed(() => problems.value.some(p => p.includes("this repository's areas")))
</script>

<template>
  <ModalShell labelledby="project-review-title" @close="emit('close')">
    <div class="review">
      <header class="head">
        <div class="intro">
          <span class="mark"><AppIcon :name="mode === 'plan' ? 'refresh' : 'send'" size="lg" /></span>
          <div>
            <h2 id="project-review-title" class="section-title">{{ heading }}</h2>
            <p class="hint">{{ title }} · revision {{ revision }} · <RouterLink to="/help?topic=projects">How-to</RouterLink></p>
          </div>
        </div>
        <button type="button" class="btn close" aria-label="Close" @click="emit('close')"><AppIcon name="close" /></button>
      </header>

      <WizardSteps label="Review steps" :steps="steps" :current="step" testid="review-step" @select="step = $event as Step" />

      <div v-show="step === 'summary'" class="pane">
      <div><h3 class="step-heading">Summary</h3><p class="step-note">{{ mode === 'plan' ? 'What is sent for planning. This request starts no stories.' : 'What is submitted. Routes and scope are fixed once you submit.' }}</p></div>
      <dl class="facts">
        <div><dt>Working directory</dt><dd class="mono">{{ workingDir }}</dd></div>
        <div><dt>Story preference</dt><dd>{{ planningBiasLabel(planningBias) }}</dd></div>
        <div v-if="mode === 'plan'" data-testid="review-coordinator"><dt>Coordinator</dt><dd>{{ coordinatorText }}
          <span v-if="coordinatorRoutes?.empty_reason" class="notice-warn small route-problem" role="alert">{{ coordinatorRoutes.empty_reason }} <RouterLink to="/profile#models-providers">AI &amp; models</RouterLink></span>
          <span v-else-if="coordinatorRoutes?.default_note" class="muted small route-problem">{{ coordinatorRoutes.default_note }}. <RouterLink to="/profile#models-providers">AI &amp; models</RouterLink></span></dd></div>
        <div v-if="mode === 'plan'" data-testid="review-planner"><dt>Planner</dt><dd>{{ planner }}
          <span v-if="plannerProblem" class="notice-warn small route-problem" role="alert">{{ plannerProblem }}</span></dd></div>
        <div v-else><dt>Build</dt><dd>{{ dispatchMode === 'parallel' ? 'In parallel, in separate branches' : 'One story at a time, in dependency order' }}</dd></div>
        <div v-if="repository && !repository.repo" data-testid="repo-step"><dt>Step 1</dt><dd>The dashboard creates the private repository <strong>{{ repository.name }}</strong> with this host's gh sign-in, clones it into the working directory and gives agents its setup branch{{ mode === 'submit' ? ', before any story runs' : ' when you submit' }}.</dd></div>
        <div v-else-if="repository?.repo"><dt>Repository</dt><dd class="mono">{{ repository.repo }} · {{ repository.folder }}/ · {{ repository.branch }}</dd></div>
      </dl>

      <template v-if="mode === 'plan'">
        <p v-if="recovery?.policy.enabled && recovery.policy.routes.length" class="small muted">Recovery routes: {{ recovery.policy.routes.map(r => agentLabel(r.agent) + ' · ' + r.model).join(' → ') }}. Paid alternatives require the separate API approval below. <RouterLink to="/profile#route-recovery">Edit recovery settings</RouterLink></p>
        <p class="lead">{{ delegatorName }} reviews the plan and returns an editable map.</p>
        <label class="check option"><input v-model="fresh" type="checkbox" data-testid="plan-fresh" /><span><strong>Plan from scratch.</strong> Do not show the planner the stories on the map now. Use this when the brief or working directory changed, so it does not just repeat the old plan.</span></label>
      </template>
      <p v-else class="lead">{{ delegatorName }} will submit this exact revision. Handoffs need your acceptance; routes and scope are fixed, and the source branch is never merged automatically.</p>
      </div>

      <template v-if="mode === 'submit'">
        <div v-show="step === 'checks'" class="pane">
        <div><h3 class="step-heading">Checks</h3><p class="step-note">Repository standards and route advice for this plan.</p></div>
        <p v-if="!standardsCheck && !fixed?.length" class="lead" data-testid="no-standards">No repository standards apply to this plan, so there is nothing to fix here.</p>

        <section v-if="standardsCheck" class="result" :class="blocked ? 'bad' : 'good'" role="status" data-testid="standards-result">
          <h3 class="result-title">{{ blocked ? `Standards check: ${problems.length} ${problems.length === 1 ? 'thing needs' : 'things need'} fixing` : 'Standards check: passes' }}</h3>
          <ul v-if="blocked"><li v-for="p in problems" :key="p">{{ p }}</li></ul>
          <p v-if="unknownArea && standardsCheck.areas.length" class="small">Areas these standards list: {{ standardsCheck.areas.join(', ') }}.</p>
          <template v-if="blocked">
            <p v-if="standardsCheck.fixable" class="small">Fix automatically raises each risk to its area’s minimum and moves high-risk stories off free routes: onto a fallback this plan already approved, or else onto the cheapest subscription route on this host. It saves a new revision for you to review.</p>
            <div v-if="standardsCheck.fixable" class="fix-row"><button type="button" class="btn primary" data-action="standards-fix" :disabled="busy" @click="emit('fix')">Fix automatically ({{ standardsCheck.fixable }})</button></div>
            <p class="small">{{ standardsCheck.fixable ? 'Anything left after that needs an edit on the map: choose a subscription route or make it a human review.' : 'Go back to the map and fix these, or plan again from scratch. This cannot be submitted until they are fixed.' }}</p>
          </template>
        </section>
        <section v-if="fixed?.length" class="result good" role="status" data-testid="standards-fixed">
          <h3 class="result-title">Fixed automatically</h3>
          <ul><li v-for="f in fixed" :key="f">{{ f }}</li></ul>
        </section>

        <RouteAdvice :project-id="projectId" :revision="revision" />
        </div>
        <div v-show="step === 'stories'" class="pane">
          <div><h3 class="step-heading">Stories ({{ orderedStories.length }})</h3><p class="step-note">Each story needs a scope and a definition of done. They are frozen when you submit.</p></div>
          <p v-if="gapStories.length" class="notice-warn small" role="status" data-testid="review-gaps">{{ gapStories.length ? `${gapStories.length} ${gapStories.length === 1 ? 'story is' : 'stories are'} missing a scope or a definition of done. Go back to the map to add them; the rest are ready.` : '' }}</p>
          <div class="stories">
            <article v-for="s in orderedStories" :key="s.key" class="step-block" :class="{ needs: storyGap(s) }">
              <header class="story-head"><h4 class="step-block-title">{{ s.title }}</h4><span class="small muted">{{ agentLabel(s.assignee) }} · {{ s.model || 'Agent default' }} · {{ s.mode }}</span></header>
              <dl class="step-facts small">
                <div><dt>Scope</dt><dd :class="{ absent: !s.scope }">{{ s.scope || 'Missing: add before submission' }}</dd></div>
                <div><dt>Done when</dt><dd :class="{ absent: !s.acceptance }">{{ s.acceptance || 'Missing: add before submission' }}</dd></div>
                <div v-if="s.depends_on.length"><dt>Depends on</dt><dd>{{ s.depends_on.map(k => titles[k] ?? k).join(', ') }}</dd></div>
                <div v-if="s.routes.length"><dt>Approved handoffs</dt><dd>{{ s.routes.map(r => agentLabel(r.agent) + ' · ' + r.model).join(' → ') }}</dd></div>
              </dl>
            </article>
          </div>
        </div>
      </template>

      <div v-show="step === 'approve'" class="pane">
      <div><h3 class="step-heading">Approve</h3><p class="step-note">{{ mode === 'plan' ? 'One approval starts planning. Nothing is built until you review the plan.' : 'One approval starts the work on this exact revision.' }}</p></div>


      <div class="step-block approvals" :class="{ needs: !coordination }">
        <h4 class="step-block-title">Your approval</h4>
        <div class="step-checks">
        <label class="check"><input v-model="coordination" type="checkbox" /><span><strong>{{ mode === 'plan' ? 'Start planning.' : 'Submit this revision.' }}</strong><span class="check-detail">I approve this Coordinator coordination request and its configured routing.</span></span></label>
        <label v-if="mode === 'plan'" class="check"><input v-model="paidPlanner" type="checkbox" /><span><strong>Allow paid API planning</strong> (optional)<span class="check-detail">I separately approve provider API planning charges for the Coordinator model, the selected planner and enabled recovery routes.</span></span></label>
        <label v-if="mode === 'submit' && needsPaidWork" class="check"><input v-model="paidWork" type="checkbox" /><span><strong>Paid story routes.</strong><span class="check-detail">I approve the API / BYOK routes assigned to these stories.</span></span></label>
        </div>
      </div>

      <NoteFold label="Spending and billing"><p class="small">The Coordinator uses its reviewed route; the Planner above is a separate choice. Failed planning steps try the next approved model/provider route. Retries stay within AI &amp; models, with paid API last; they never approve paid work. If all routes fail, the project stays available to revise and retry. Membership access and provider API billing are separate. Free models can hit limits, and a Google BYOK fallback can incur Google charges. Hermes and OpenClaw routing shares a $20 per month OpenRouter key cap that includes tracked BYOK usage; this does not cover your whole Google invoice or calls outside this key.</p><RouterLink to="/help?topic=project-models">Model routes and billing</RouterLink></NoteFold>

      <div v-if="remaining.length" class="remaining small" role="status" data-testid="review-remaining"><strong>Still needed:</strong><ul><li v-for="r in remaining" :key="r.text"><button v-if="r.step !== step" type="button" class="link" @click="step = r.step">{{ r.text }}</button><template v-else>{{ r.text }}</template></li></ul></div>
      </div>

      <p v-if="error" class="notice-warn" role="alert">{{ error }}</p>

      <div class="actions">
        <button type="button" class="btn" @click="emit('close')">Back to map</button>
        <span class="spacer" />
        <button v-if="stepIndex > 0" type="button" class="btn" data-testid="review-back" @click="move(-1)">Back</button>
        <button v-if="nextStep" type="button" class="btn primary" data-testid="review-next" @click="move(1)">Next: {{ nextStep.title }}</button>
        <button v-show="!nextStep" type="button" class="btn primary" :disabled="busy || !coordination || blocked || routeBlocked" @click="emit('confirm')">{{ mode === 'plan' ? (busy ? 'Starting planning…' : 'Start planning') : (busy ? 'Submitting…' : 'Submit approved revision') }}</button>
      </div>
    </div>
  </ModalShell>
</template>

<style scoped>
.pane { display: flex; flex-direction: column; gap: var(--gap-lg); }
.spacer { flex: 1; }
.pane .step-block { margin-top: 0; }
.story-head { display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: var(--gap-xs) var(--gap); }
.story-head + .step-facts { margin-top: var(--gap-sm); }
.absent { color: var(--warn); }
.remaining { padding: var(--gap-sm) var(--gap); border-left: 3px solid var(--warn); border-radius: var(--radius); background: var(--warn-soft); }
.remaining ul { margin: var(--gap-xs) 0 0; padding-left: var(--gap-lg); }
.link { padding: 0; border: 0; background: none; color: var(--accent); font: inherit; text-decoration: underline; cursor: pointer; }
.review { display: flex; flex-direction: column; gap: var(--gap-lg); padding: var(--gap-lg); }
.head { display: flex; align-items: center; justify-content: space-between; gap: var(--gap); }
.intro { display: flex; gap: var(--gap); align-items: center; min-width: 0; }
.intro .hint { margin: var(--gap-xs) 0 0; color: var(--text-muted); font-size: var(--font-size-sm); overflow-wrap: anywhere; }
.mark { display: flex; align-items: center; justify-content: center; flex-shrink: 0; width: var(--dialog-icon-size); height: var(--dialog-icon-size); color: var(--accent); background: var(--accent-soft); border: 1px solid var(--select-border); border-radius: var(--radius); }
.close { width: var(--dialog-icon-size); min-width: var(--dialog-icon-size); padding: 0; }
p { margin: 0; line-height: var(--line-height); }
.lead { max-width: 70ch; }
.facts { display: grid; gap: 0; margin: 0; border: 1px solid var(--surface-border); border-radius: var(--surface-radius); background: var(--agent-glass); }
.facts > div { display: grid; grid-template-columns: 10rem minmax(0, 1fr); gap: var(--gap); padding: var(--gap-sm) var(--gap); }
.facts > div + div { border-top: 1px solid var(--glass-border); }
.facts dt { color: var(--text-muted); font-size: var(--font-size-sm); }
.facts dd { margin: 0; overflow-wrap: anywhere; }
.mono { font-family: var(--font-mono); font-size: var(--font-size-sm); }
.option { display: flex; align-items: flex-start; gap: var(--gap-sm); line-height: var(--line-height); padding: var(--gap); border: 1px solid var(--surface-border); border-radius: var(--surface-radius); background: var(--agent-glass); }
.option input { flex: none; margin-top: 0.3rem; accent-color: var(--accent); }
.result { display: flex; flex-direction: column; gap: var(--gap-sm); padding: var(--gap); border: 1px solid var(--surface-border); border-left-width: 3px; border-radius: var(--radius); background: var(--accent-soft); }
.result.bad { border-left-color: var(--danger, #ef4f4f); }
.result.good { border-left-color: var(--accent); }
.result-title { margin: 0; font-size: var(--font-size); font-weight: var(--font-weight-strong); }
.result ul { margin: 0; padding-left: 1.25rem; list-style: disc; display: grid; gap: var(--gap-xs); line-height: var(--line-height); overflow-wrap: anywhere; }
.fold { border: 1px solid var(--surface-border); border-radius: var(--radius); background: var(--glass-bg); }
.fold > summary { cursor: pointer; padding: var(--gap) var(--gap); font-weight: var(--font-weight-strong); }
.fold[open] > summary { border-bottom: 1px solid var(--glass-border); }
.fold > :not(summary) { margin: var(--gap); }
.stories { display: grid; gap: var(--gap); max-height: 24rem; overflow: auto; }
.small { font-size: var(--font-size-sm); }
.actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: var(--gap-sm); padding-top: var(--gap-lg); border-top: 1px solid var(--glass-border); }
.actions .btn { min-height: var(--select-height); }
@media (max-width: 600px) {
  .review { padding: var(--gap); gap: var(--gap); }
  .facts > div { grid-template-columns: 1fr; gap: var(--gap-xs); }
  .actions .btn { flex: 1 1 100%; }
}
.fix-row { display:flex; gap:var(--gap-sm); margin:var(--gap-xs) 0; }
.route-problem{display:block;margin-top:var(--gap-xs)}
</style>
