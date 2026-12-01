<script setup lang="ts">
import RouteRecoveryNotice from '@/components/RouteRecoveryNotice.vue'
import KeyGateDialog, { type MissingKey } from '@/components/KeyGateDialog.vue'
import ProjectTypePicker from '@/components/ProjectTypePicker.vue'
import ProjectIntake from '@/components/ProjectIntake.vue'
import WizardSteps from '@/components/WizardSteps.vue'
import ProjectPlanningProgress from '@/components/ProjectPlanningProgress.vue'
import ProjectWorkspace from '@/components/ProjectWorkspace.vue'
import RepositoryIntake from '@/components/RepositoryIntake.vue'
import PacketImport from '@/components/PacketImport.vue'
import PlanChecks from '@/components/PlanChecks.vue'
import ReferenceArtPanel from '@/components/ReferenceArtPanel.vue'
import MediaGeneratePanel from '@/components/MediaGeneratePanel.vue'
import { costWords, type ProjectMedia } from '@/composables/useProjectMedia'
import { computed, nextTick, ref, watch, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProjectConsultant from '@/components/ProjectConsultant.vue'
import AppIcon from '@/components/AppIcon.vue'
import PageHead from '@/components/PageHead.vue'
import AppSelect from '@/components/AppSelect.vue'
import ModalShell from '@/components/ModalShell.vue'
import PlanningBiasSlider from '@/components/PlanningBiasSlider.vue'
import StandardsLine from '@/components/StandardsLine.vue'
import ProjectGitAccess from '@/components/ProjectGitAccess.vue'
import ProjectSchedule from '@/components/ProjectSchedule.vue'
import ProjectTotals from '@/components/ProjectTotals.vue'
import RouteForAllStories from '@/components/RouteForAllStories.vue'
import BriefAmendments from '@/components/BriefAmendments.vue'
import LoadingCard from '@/components/LoadingCard.vue'
import { useRoutes } from '@/lib/routes'
import ProjectRouteStrip from '@/components/ProjectRouteStrip.vue'
import RoutePicker from '@/components/RoutePicker.vue'
import ProjectReviewDialog from '@/components/ProjectReviewDialog.vue'
import RouteAdvice from '@/components/RouteAdvice.vue'
import { usePolledJson } from '@/composables/usePolledJson'
import { useGuideAction } from '@/composables/useGuideAction'
import { getJson, postJson, patchJson, postFile, downloadFile } from '@/lib/api'
import { formatBytes } from '@/lib/format'
import type { ReportContent, Reports } from '@/lib/operations'
import { actionableFindings } from '@/lib/findings'
import { firstInstalled } from '@/lib/agentMix'
import { type Project, type ProjectDocument, type ProjectSummary, type ProjectNode, type ProjectTask, emptyProject, newNode, arrange, label, planningBiasLabel } from '@/lib/projects'
import { directoryLabel, directoryDetailFor } from '@/lib/selectLabels'
import type { Profile } from '@/lib/profile'
import { agentLabel } from '@/lib/cards'
const route = useRoute(), router = useRouter()
const { data: listing, error: listError, refresh: refreshList } = usePolledJson<{ projects: ProjectSummary[] }>('/api/projects', 5000, { match: e => e.type !== 'run_event' })
const { data: workdirs } = usePolledJson<{ workdirs: { path: string; branch: string | null }[]; scratch_root?: string | null }>('/api/workdirs', 60000)
// A project is a button push: the working directory defaults to the scratch area (a new private folder), and a repository is a choice.
const defaultDir = () => workdirs.value?.scratch_root || profile.value?.preferences.working_dir || workdirs.value?.workdirs[0]?.path || ''
const { data: agents } = usePolledJson<{ agents: { id: string; name: string; available?: boolean; default_model: string | null; subagents?: { agents?: { id: string; name: string }[] } }[] }>('/api/agents', 60000)
const { data: profile } = usePolledJson<Profile>('/api/profile', 10000)
const { data: roleStatus } = usePolledJson<{delegator:string|null; revision:string}>('/api/roles', 10000)
const newApiPlanning = ref(false)
const newIntakeReady = ref(false), completeBrief = ref(false), newReferences = ref<File[]>([]), referenceProgress = ref('')
// Reference images are added the way the Reference art panel adds them: a button or a drop, each pick adding to the list.
// A second pick never replaces the first; a repeat of the same file, a non-image, an oversized image or one past the limit is named and left out.
const MAX_REFERENCES = 24, MAX_REFERENCE_BYTES = 10 * 1024 * 1024
const referenceNote = ref(''), referenceDragging = ref(false)
function addReferences(files: FileList | File[] | null | undefined) {
  const refused: string[] = [], next = [...newReferences.value]
  for (const file of Array.from(files ?? [])) {
    if (!['image/png', 'image/jpeg', 'image/webp', 'image/gif'].includes(file.type)) refused.push(`${file.name} (not a PNG, JPEG, WebP or GIF)`)
    else if (file.size > MAX_REFERENCE_BYTES) refused.push(`${file.name} (over 10 MB)`)
    else if (next.some(f => f.name === file.name && f.size === file.size)) refused.push(`${file.name} (already added)`)
    else if (next.length >= MAX_REFERENCES) refused.push(`${file.name} (the limit is ${MAX_REFERENCES} images)`)
    else next.push(file)
  }
  newReferences.value = next
  referenceNote.value = refused.length ? `Not added: ${refused.join('; ')}` : ''
  if (referenceInput.value) referenceInput.value.value = ''   // so the same file can be picked again after it is removed
}
function dropReferences(event: DragEvent) { referenceDragging.value = false; addReferences(event.dataTransfer?.files) }
const newCoordination = ref(false), submitting = ref(false)
const readyDelivery = computed(() => project.value?.deliveries?.find(d => d.kind === 'ready' && d.revision === project.value?.revision))
const selectedId = computed(() => Number(route.query.project) || null)
const detailPath = computed(() => selectedId.value ? `/api/projects/${selectedId.value}` : '/api/projects')
const { data: remote, error: detailError, refresh: refreshDetail } = usePolledJson<Project | { projects: ProjectSummary[] }>(detailPath, 3000, { match: () => true })
const project = ref<Project | null>(null), draft = ref<ProjectDocument>(emptyProject()), baseline = ref(''), selectedNode = ref('')
const error = ref(''), busy = ref(false), tab = ref<'map' | 'memory' | 'work' | 'media' | 'workspace'>(route.query.view === 'workspace' ? 'workspace' : route.query.view === 'work' ? 'work' : route.query.view === 'media' ? 'media' : 'map'), zoom = ref(1)
// Parallel build is a switch chosen when the project is built. Off (the default) builds one story at a time in dependency order.
const parallelDraft = computed({ get: () => draft.value.dispatch_mode === 'parallel', set: (on: boolean) => { draft.value.dispatch_mode = on ? 'parallel' : 'sequential' } })
// Step 1 of the plan, run by the dashboard at submission: a private GitHub repository, its clone in the project folder and the setup branch grant.
const repoSlug = (title: string) => title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 63) || 'project'
const repoDraft = computed({ get: () => !!draft.value.repository, set: (on: boolean) => { draft.value.repository = on ? { name: repoSlug(draft.value.title), repo: '', folder: '', branch: '' } : null } })
const parallelNew = computed({ get: () => newDraft.value.dispatch_mode === 'parallel', set: (on: boolean) => { newDraft.value.dispatch_mode = on ? 'parallel' : 'sequential' } })
const touchesText = (n: { touches?: string[] }) => (n.touches ?? []).join('\n')
const setTouches = (n: { touches?: string[] }, text: string) => { n.touches = text.split('\n').map(x => x.trim()).filter(Boolean).slice(0, 20) }
const nodeTitles = computed(() => Object.fromEntries(draft.value.nodes.map(n => [n.key, n.title])))
const newDialog = ref(false), newDraft = ref(emptyProject()), confirmation = ref<'plan' | 'submit' | null>(null)
// What the New project form still needs before it can be submitted, shown beside the button instead of after a failed click.
const newTypeCount = ref(0), newIntakeMissing = ref<string[]>([])
const newMissing = computed(() => {
  const d = newDraft.value, out: { step: NewStep; text: string }[] = []
  if (!d.title.trim()) out.push({ step: 'basics', text: 'Project name' })
  if (newTypeCount.value && !d.project_type) out.push({ step: 'basics', text: 'Project type' })
  if (!d.brief.trim()) out.push({ step: 'basics', text: completeBrief.value ? 'Project brief' : 'What you want to make' })
  if (d.project_type && !completeBrief.value && !newIntakeReady.value) out.push({ step: 'template', text: newIntakeMissing.value.length ? `Template answers: ${newIntakeMissing.value.join(', ')}` : 'Template answers' })
  if (!newCoordination.value) out.push({ step: 'submit', text: 'Your approval to start planning' })
  return out
})
// The form is a short wizard. A step that the template (or a default) already filled is marked ready and can be passed with Next;
// only a step that still needs the person is highlighted.
type NewStep = 'basics' | 'template' | 'options' | 'submit'
const newStep = ref<NewStep>('basics')
const newSteps = computed(() => {
  const d = newDraft.value
  const basics = [!d.title.trim(), !!newTypeCount.value && !d.project_type, !d.brief.trim()].filter(Boolean).length
  const template = completeBrief.value || newIntakeReady.value ? 0 : Math.max(1, newIntakeMissing.value.length)
  return [
    { id: 'basics' as NewStep, title: 'Basics', needs: basics, ready: 'Done' },
    ...(d.project_type ? [{ id: 'template' as NewStep, title: 'Template details', needs: template, ready: completeBrief.value ? 'Optional' : 'Filled in' }] : []),
    { id: 'options' as NewStep, title: 'Extras and options', needs: 0, ready: 'Defaults set' },
    { id: 'submit' as NewStep, title: 'Approve and submit', needs: newCoordination.value ? 0 : 1, ready: 'Approved' },
  ]
})
const newStepIndex = computed(() => Math.max(0, newSteps.value.findIndex(x => x.id === newStep.value)))
const nextNewStep = computed(() => newSteps.value[newStepIndex.value + 1])
watch(newSteps, steps => { if (!steps.some(x => x.id === newStep.value)) newStep.value = 'basics' })
function moveNewStep(by: number) { const to = newSteps.value[newStepIndex.value + by]; if (to) newStep.value = to.id }
const newDirty = computed(() => !!(newDraft.value.title.trim() || newDraft.value.brief.trim() || newReferences.value.length || Object.values(newDraft.value.intake_answers || {}).some(v => v.trim())))
// Escape or a click outside must not throw away a form someone has started. Cancel is a deliberate choice and closes at once.
function dismissNew() { if (!newDirty.value || window.confirm('Discard this new project? What you typed here will be lost. Choose Save draft to keep it.')) newDialog.value = false }
// Who coordinates the new project: the route the draft names, else the app's assigned Coordinator.
const newCoordinator = computed(() => {
  const d = newDraft.value
  if (d.coordinator_agent && d.coordinator_agent !== 'auto' && d.coordinator_model) return { name: agentLabel(d.coordinator_agent), text: `${agentLabel(d.coordinator_agent)} · ${d.coordinator_model}`, ready: true }
  const assigned = delegator.value?.delegator
  return assigned ? { name: agentLabel(assigned), text: `${agentLabel(assigned)} (the app Coordinator)`, ready: true } : { name: 'Hermes', text: 'Hermes is not installed', ready: false }
})
const newOptionsSummary = computed(() => {
  const d = newDraft.value
  const planner = d.planner_agent !== 'auto' && d.planner_model ? `${agentLabel(d.planner_agent)} · ${d.planner_model}` : 'Automatic planner'
  const coordinator = d.coordinator_agent && d.coordinator_agent !== 'auto' && d.coordinator_model ? [`Coordinator ${agentLabel(d.coordinator_agent)} · ${d.coordinator_model}`] : []
  return [...coordinator, planner, planningBiasLabel(d.planning_bias), d.dispatch_mode === 'parallel' ? 'Parallel build' : 'One story at a time', d.working_dir ? directoryLabel(d.working_dir, workdirs.value?.scratch_root) : 'No folder chosen'].join(' · ')
})
const referenceInput = ref<HTMLInputElement | null>(null)
function removeReference(index: number) { newReferences.value = newReferences.value.filter((_, i) => i !== index); referenceNote.value = ''; if (referenceInput.value) referenceInput.value.value = '' }
const coordination = ref(false), paidPlanner = ref(false), paidWork = ref(false), planFresh = ref(false), note = ref('')
const accepting = ref<ProjectTask | null>(null), handoff = ref('')
const artifact = ref<{ files: string[]; diff: string; head: string | null; output?: { path: string; markdown: string; sha256: string } | null } | null>(null), selectedFiles = ref<string[]>([])
const outputReviewed = ref(false), continuing = ref<ProjectTask | null>(null), outputApproved = ref(false)
const integrationReview = ref(false)
const approvalDialog = ref(false), automaticHandoffs = ref(true), handoffsAcknowledged = ref(false)
const retierDialog = ref(false), retierAcknowledged = ref(false)
const replanDialog = ref(false), replanReason = ref(''), replanAcknowledged = ref(false)
const repairing = ref<ProjectTask | null>(null), repairAcknowledged = ref(false)
const conflict = ref(false), mapScroll = ref<HTMLElement | null>(null)
function fitMap() { if (mapScroll.value) zoom.value = Math.max(.25, Math.min(1,(mapScroll.value.clientWidth-20)/width.value)) }
const dirty = computed(() => !!project.value && JSON.stringify(draft.value) !== baseline.value)
const locked = computed(() => ['planning', 'dispatching', 'active', 'paused', 'complete', 'closed'].includes(project.value?.state || ''))
const node = computed(() => draft.value.nodes.find(n => n.key === selectedNode.value))
const stories = computed(() => draft.value.nodes.filter(n => n.kind === 'story'))
const nodeTasks = computed(() => project.value?.tasks.filter(t => t.role === 'story') ?? [])
const width = computed(() => Math.max(960, ...draft.value.nodes.map(n => n.x + 310)))
const height = computed(() => Math.max(520, ...draft.value.nodes.map(n => n.y + 170)))
const needsPaidWork = computed(() => stories.value.some(n => ['hermes', 'openclaw'].includes(n.assignee) || n.routes.some(r => ['hermes','openclaw'].includes(r.agent))))
const phases = computed(() => draft.value.nodes.filter(n => n.kind === 'phase'))
const targets = computed(() => agents.value?.agents.find(a => a.id === 'openclaw')?.subagents?.agents ?? [])
const retierableTasks = computed(() => nodeTasks.value.filter(t => ['queued','backlog'].includes(t.column) && (
  (t.agent === 'claude' && t.model !== 'claude-haiku-5-5') || (t.agent === 'codex' && t.model !== 'gpt-6-luna')
)))
const repairableTasks = computed(() => nodeTasks.value.filter(t => ['review', 'failed'].includes(t.column) && t.mode === 'read' && !!t.incomplete_reason))
// Consume a review deep link once. Polling must never reopen a dismissed dialog.
let openedReview = ''
watch(() => [route.fullPath, project.value] as const, () => {
  if (route.query.action !== 'review') { openedReview = ''; return }
  if (!project.value || project.value.id !== selectedId.value) return
  const task = project.value.tasks.find(t => t.card_id === Number(route.query.story) && t.role === 'story')
  if (!task || openedReview === route.fullPath) return
  openedReview = route.fullPath
  tab.value = 'work'
  if (task.output_approval) showContinue(task)
  else if (task.column === 'review' && task.run_stage === 'succeeded') void showAccept(task)
}, { flush: 'post' })
watch(remote, value => {
  if (!value || !('document' in value)) return
  if (project.value?.id === value.id && dirty.value) {
    conflict.value = project.value.revision !== value.revision
    project.value = { ...value, revision: project.value.revision }; return
  }
  apply(value)
})
// Media: a project whose folder has media slots gets a Media tab, and a banner while slots still need a decision.
const projectMedia = ref<ProjectMedia | null>(null)
async function loadProjectMedia() {
  const id = project.value?.id
  if (!id) { projectMedia.value = null; return }
  try { projectMedia.value = await getJson(`/api/media/project/${id}`) } catch { projectMedia.value = null }
}
watch(() => [project.value?.id, project.value?.revision, project.value?.state] as const, () => { void loadProjectMedia() }, { immediate: true })
watch(() => route.query.view, v => { if (v === 'media' || v === 'workspace') tab.value = v })
watch(tab, v => { if (v === 'media') void loadProjectMedia() })
watch(projectMedia, () => { if (route.query.view === 'media') tab.value = 'media' })
watch(selectedId, () => { routedNote.value = ''; project.value = null; draft.value = emptyProject(); baseline.value = ''; conflict.value = false; error.value = '' })
// One route (and its backups) for every agent story, saved by the server as a new revision.
const routedNote = ref('')
async function routeAll(main: { agent: string; model: string }, backups: { agent: string; model: string }[]) { await perform(async () => {
  if (!project.value) return
  const r = await postJson<Project & { routed: string[]; skipped: string[] }>(`/api/projects/${project.value.id}/route-all`, { revision: project.value.revision, ...main, backups })
  apply(r); refreshDetail()
  routedNote.value = `${r.routed.length} ${r.routed.length === 1 ? 'story now runs' : 'stories now run'} on ${main.model}${backups.length ? ` with ${backups.length} backup${backups.length === 1 ? '' : 's'}` : ''}.`
    + (r.skipped.length ? ` ${r.skipped.length} high-risk ${r.skipped.length === 1 ? 'story keeps its' : 'stories keep their'} route, because a free route is not allowed there.` : '') + ' Review the map, then submit.'
}) }
// Fix automatically from the submission review: the server saves a new revision with the safe standards fixes, which this view then shows.
const standardsFixed = ref<string[]>([])
async function fixStandards() {
  if (!project.value || busy.value) return
  busy.value = true; error.value = ''
  try {
    const r = await postJson<Project & { fixed: string[] }>(`/api/projects/${project.value.id}/standards-fix`, { revision: project.value.revision })
    apply(r); standardsFixed.value = r.fixed
  } catch (e) { error.value = e instanceof Error ? e.message : String(e) } finally { busy.value = false }
}
function apply(value: Project) {
  project.value = value; draft.value = { ...emptyProject(), ...structuredClone(value.document) }
  // Newly generated maps have default positions; arrange before the operator saves/reviews.
  if (draft.value.nodes.length > 1 && draft.value.nodes.every(n => n.x === 0 && n.y === 0)) draft.value.nodes = arrange(draft.value.nodes)
  baseline.value = JSON.stringify(draft.value); conflict.value = false
  if (!draft.value.nodes.some(n => n.key === selectedNode.value)) selectedNode.value = draft.value.nodes[0]?.key ?? ''
}
function discardEdits() { if (window.confirm("Discard your local edits and reload the newer revision?") && remote.value && "document" in remote.value) apply(remote.value) }
function select(id: number) {
  if (id === selectedId.value && project.value) { refreshDetail(); return }
  if (dirty.value && !window.confirm('Discard unsaved project edits?')) return
  void router.push({ path: '/projects', query: { project: String(id) } })
}
function importRepository(value: {working_dir: string; brief: string}) {
  newDraft.value.working_dir = value.working_dir
  newDraft.value.repository = null
  newDraft.value.brief = [newDraft.value.brief, value.brief].filter(Boolean).join('\n\n').slice(0, 20000)
  if (!newDraft.value.title) newDraft.value.title = value.working_dir.split('/').filter(Boolean).pop() || 'Existing project'
}
function startNew() {
  newReferences.value = []; referenceProgress.value = ''
  delegator.value = roleStatus.value ? {...roleStatus.value} : null
  newDraft.value = { ...emptyProject(defaultDir()), planning_bias: profile.value?.preferences.planning_bias ?? 50, planner_agent: 'auto', planner_model: '' }
  newReferences.value = []; referenceNote.value = ''; referenceProgress.value = ''; newCoordination.value = false; newApiPlanning.value = false; completeBrief.value = false; newIntakeReady.value = false; newIntakeMissing.value = []; newStep.value = 'basics'; newDraft.value.intake_answers = {}; newDialog.value = true
}
function reviewConsultant(value: {title:string;brief:string;working_dir:string;project_type?:string|null;intake_answers?:Record<string,string>}) {
  if (roleStatus.value?.delegator !== 'hermes') { error.value='Install Hermes, then preview and apply its Coordinator guidance in Settings → AI & models → Coordinator before submitting the consultant brief.'; return }
  startNew()
  newDraft.value = {...newDraft.value,...value}
  completeBrief.value = true
}
function consultantStarted(id:number) { const {consultant:_old,...rest}=route.query; void router.replace({query:id?{...rest,consultant:String(id)}:rest}) }
useGuideAction('new', startNew)
// A report's "Plan project" link opens the New-project dialog prefilled from its actionable findings. Nothing is submitted here.
watch(() => route.query.from_report, async id => {
  if (typeof id !== 'string' || !/^[a-f0-9]{64}$/.test(id)) return
  try {
    const report = await getJson<ReportContent | Reports>(`/api/reports/${id}`)
    if (!('content' in report)) return
    const title = report.title || report.name
    const ids = actionableFindings(report.content).map(f => f.id)
    newDraft.value = { ...emptyProject(defaultDir()), title: `Plan Ops findings: ${title}`.slice(0, 200), brief: `Source report ${id} (${title}). Plan the work to resolve these actionable findings: ${ids.join(', ') || 'none'}. Review the report evidence before approving coordination.`, planning_bias: profile.value?.preferences.planning_bias ?? 50, planner_agent: 'auto', planner_model: '' }
    newReferences.value = []; referenceNote.value = ''; referenceProgress.value = ''; newCoordination.value = false; newApiPlanning.value = false; completeBrief.value = false; newIntakeReady.value = false; newIntakeMissing.value = []; newStep.value = 'basics'; newDraft.value.intake_answers = {}; newDialog.value = true
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  } finally {
    const { from_report: _consumed, ...rest } = route.query
    void router.replace({ path: '/projects', query: rest })
  }
}, { immediate: true })
async function perform(fn: () => Promise<void>) {
  if (busy.value) return
  busy.value = true; error.value = ''
  try { await fn(); refreshList() } catch (e) { error.value = e instanceof Error ? e.message : String(e) } finally { busy.value = false }
}
// Before a project is created, ask whether its text suggests keys that are not saved yet, so it does not fail later for want of one.
const keyGate = ref<MissingKey[] | null>(null), gateSeen = ref('')
async function keysNeeded(send: boolean): Promise<boolean> {
  let missing: MissingKey[] = []
  try { missing = (await postJson<{ missing: MissingKey[] }>('/api/keys/check', { text: `${newDraft.value.title}\n${newDraft.value.brief}\n${Object.values(newDraft.value.intake_answers || {}).join('\n')}` })).missing } catch { return false }   // the check never blocks creation by failing
  const ids = missing.map(m => m.id).join(',')
  if (!missing.length || ids === gateSeen.value) return false
  keyGate.value = missing; pendingSend.value = send; return true
}
const pendingSend = ref(true)
async function gateSaved() { try { const r = await postJson<{ missing: MissingKey[] }>('/api/keys/check', { text: `${newDraft.value.title}\n${newDraft.value.brief}\n${Object.values(newDraft.value.intake_answers || {}).join('\n')}` }); keyGate.value = r.missing.length ? r.missing : null } catch { /* keep the dialog */ } }
function gateProceed() { gateSeen.value = (keyGate.value || []).map(m => m.id).join(','); keyGate.value = null; void create(pendingSend.value) }
async function create(send = true) { await perform(async () => {
  if (!newDraft.value.title.trim() || !newDraft.value.brief.trim()) throw new Error('Add a project name and brief.')
  if (send && newDraft.value.project_type && !completeBrief.value && !newIntakeReady.value) throw new Error('Answer the template questions, or write Help me decide.')
  if (send && !newCoordination.value) throw new Error('Review and approve Coordinator coordination before submitting.')
  if (await keysNeeded(send)) return
  submitting.value = send
  try {
    const p = await postJson<Project>('/api/projects', newDraft.value); newDialog.value = false
    await router.push({ path: '/projects', query: { project: String(p.id) } }); apply(p)
    for (const [index, file] of newReferences.value.entries()) {
      referenceProgress.value = `Uploading reference ${index + 1} of ${newReferences.value.length}…`
      try { await postFile(`/api/media/references?${new URLSearchParams({working_dir:p.document.working_dir,name:file.name})}`, file) }
      catch (e) { throw new Error(`Project #${p.id} is saved as a draft. A reference upload failed; finish Reference art before requesting planning. ${e instanceof Error ? e.message : String(e)}`) }
    }
    newReferences.value = []; referenceProgress.value = ''
    if (send) apply(await postJson<Project>(`/api/projects/${p.id}/plan`, { revision: p.revision, approve_coordination: true, delegator_revision: delegator.value?.revision, ...(newApiPlanning.value ? {approve_api_planning:true} : {}) }))
    refreshDetail()
  } finally { submitting.value = false; referenceProgress.value = '' }
}) }
async function save() { await perform(async () => { if (!project.value) return
  apply(await patchJson<Project>(`/api/projects/${project.value.id}`, { revision: project.value.revision, document: draft.value })); refreshDetail()
}) }
async function resumePlan() { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/resume-plan`, { revision: project.value.revision })); refreshDetail()
}) }
function openReplan() { replanReason.value = ''; replanAcknowledged.value = false; replanDialog.value = true }
async function replanRemaining() { await perform(async () => {
  if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/replan`, { revision: project.value.revision, reason: replanReason.value, acknowledge: replanAcknowledged.value, approve_coordination: true, delegator_revision: roleStatus.value?.revision, approve_api_planning: paidPlanner.value }))
  replanDialog.value = false; refreshDetail()
}) }
async function cancelReplan() { await perform(async () => {
  if (!project.value || !window.confirm('Keep the current approved plan and discard the unapproved replacement proposal?')) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/cancel-replan`, { revision: project.value.revision })); refreshDetail()
}) }
function add(kind: 'phase' | 'story') {
  const n = newNode(kind, draft.value.nodes.length, node.value?.kind === 'phase' ? node.value.key : null, draft.value.planning_bias, (targets.value.find(t => t.id === 'mm-developer') ?? targets.value.find(t => t.id.endsWith('-oc-developer')))?.id || '')
  if (kind === 'story') {
    // A new story starts on an agent that is installed, whichever mix this machine has.
    const order = ['codex', 'claude', 'agy', 'openclaw', 'grok', 'hermes']
    const chosen = firstInstalled(id => agents.value?.agents.find(a => a.id === id)?.available, order)
    if (chosen && chosen !== n.assignee) { n.assignee = chosen as ProjectNode['assignee']; n.model = ''; n.agent_target = chosen === 'openclaw' ? n.agent_target || ((targets.value.find(t => t.id === 'mm-developer') ?? targets.value.find(t => t.id.endsWith('-oc-developer')))?.id || '') : '' }
  }
  draft.value.nodes.push(n); selectedNode.value = n.key
}
function removeNode() {
  if (!node.value) return
  const key = node.value.key
  draft.value.nodes = draft.value.nodes.filter(n => n.key !== key).map(n => ({ ...n, parent: n.parent === key ? null : n.parent, depends_on: n.depends_on.filter(d => d !== key) }))
  selectedNode.value = draft.value.nodes[0]?.key || ''
}
function depends(key: string, checked: boolean) {
  if (!node.value) return
  node.value.depends_on = checked ? [...node.value.depends_on, key] : node.value.depends_on.filter(d => d !== key)
}
function addRoute() { if (node.value) node.value.routes.push({ agent: node.value.assignee === 'claude' ? 'codex' : 'claude', model: node.value.assignee === 'claude' ? 'gpt-6.1-sol' : 'claude-sonnet-5-5' }) }
// Story agents and models come from the route catalog for this project's stories: only what the route policy allows, memberships first.
const storyRoutes = useRoutes('stories', computed(() => project.value?.id ?? null))
function modelChoices(agent: string) { return [...new Set((storyRoutes.data.value?.allowed ?? []).filter(r => r.runtime === agent).map(r => r.model))] }
function storyAgentAllowed(agent: string, current?: string) { return agent === current || !storyRoutes.data.value || storyRoutes.data.value.allowed.some(r => r.runtime === agent) }
const closable = computed(() => ['active', 'paused', 'review', 'draft', 'planning_failed', 'dispatch_failed'].includes(project.value?.state || ''))
async function closeProject() {
  if (!project.value) return
  const reason = window.prompt('Close this project without finishing it? No new story will start. Why are you closing it?', '')
  if (!reason || reason.trim().length < 3) return
  const id = project.value.id, title = project.value.document.title
  // Closing usually means the work moves to a new project, so offer the cleanup straight away: delete the project and everything kept for it.
  const del = window.confirm(`Also delete "${title}" now? This removes the project, its tasks and their run history, its ledger and handoffs. Usage accounting and native agent history are retained. The working folder and its files are kept. This cannot be undone. Choose Cancel to keep the closed project and its ledger.`)
  const removeTasks = del || window.confirm('Remove this project\'s tasks from the board? Their run history is deleted; usage accounting and native agent history are retained. The project, its plan and the whole ledger are kept. Choose Cancel to leave the tasks for now; you can remove them later.')
  await perform(async () => {
    const closed = await postJson<Project>(`/api/projects/${id}/close`, { revision: project.value!.revision, reason: reason.trim(), ...(removeTasks ? { remove_tasks: true } : {}) })
    if (!del) { apply(closed); refreshDetail(); return }
    await postJson(`/api/projects/${id}/delete`, { revision: closed.revision, confirm: true })
    project.value = null
    await router.push({ path: '/projects' })
  })
}
const deletable = computed(() => !!project.value && ['closed', 'complete'].includes(project.value.state))
async function deleteProject() {
  if (!project.value || !window.confirm(`Delete "${project.value.document.title}"? This removes the project, its tasks and their run history, its ledger and handoffs. Usage accounting and native agent history are retained. The working folder and its files are kept. This cannot be undone.`)) return
  const id = project.value.id
  await perform(async () => {
    await postJson(`/api/projects/${id}/delete`, { revision: project.value!.revision, confirm: true })
    project.value = null
    await router.push({ path: '/projects' })
  })
}
async function acceptDespiteReport(task: ProjectTask) {
  if (!project.value || !task.run_id) return
  const reason = window.prompt(`The agent reported "${task.title}" unfinished:\n\n${(task.incomplete_reason || '').slice(0, 300)}\n\nAccept it anyway? Its report and your reason are recorded as the handoff, the run stays failed in the history, and dependent stories are released. Why is this acceptable?`, '')
  if (!reason || reason.trim().length < 10) return
  await perform(async () => { apply(await postJson<Project>(`/api/projects/${project.value!.id}/stories/${task.card_id}/accept-despite-report`, { revision: project.value!.revision, run_id: task.run_id, reason: reason.trim() })); refreshDetail() })
}
async function removeProjectTasks() {
  if (!project.value || !window.confirm('Remove every task of this closed project from the board? Their run history is deleted; usage accounting and native agent history are retained. The project, its plan and the whole ledger are kept.')) return
  await perform(async () => { apply(await postJson<Project>(`/api/projects/${project.value!.id}/remove-tasks`, { revision: project.value!.revision })); refreshDetail() })
}
async function toggleModelLock() { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/model-lock`, { revision: project.value.revision, enabled: !project.value.model_lock })); refreshDetail()
}) }
async function dispatchControl(action: 'pause' | 'resume') { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/${action}`, { revision: project.value.revision })); refreshDetail()
}) }
function openRetier() { retierAcknowledged.value = false; retierDialog.value = true }
async function retierProject() { await perform(async () => { if (!project.value || !retierAcknowledged.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/retier`, {
    revision: project.value.revision, claude_model: 'claude-haiku-5-5', codex_model: 'gpt-6-luna', acknowledge: true,
  })); retierDialog.value = false; refreshDetail()
}) }
function showRepair(task: ProjectTask) { repairAcknowledged.value = false; repairing.value = task }
async function repairExecution() { await perform(async () => { if (!project.value || !repairing.value || !repairAcknowledged.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/stories/${repairing.value.card_id}/repair-execution`, {
    revision: project.value.revision, acknowledge: true,
  })); repairing.value = null; refreshDetail()
}) }
const delegator = ref<{delegator:string|null; revision:string}|null>(null)
async function openConfirm(action: 'plan' | 'submit') { await perform(async()=>{ delegator.value = await getJson('/api/roles'); confirmation.value = action; coordination.value = paidPlanner.value = paidWork.value = false; planFresh.value = action === 'plan' && !!project.value?.standards_check?.problems.length }) }
async function confirmAction() { await perform(async () => {
  if (!project.value || !confirmation.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/${confirmation.value}`, {
    revision: project.value.revision, approve_coordination: coordination.value, delegator_revision: delegator.value?.revision, approve_api_planning: paidPlanner.value, approve_api_work: paidWork.value, fresh: confirmation.value === 'plan' ? planFresh.value : false,
  })); const started = confirmation.value === 'plan'; confirmation.value = null; refreshDetail()
  // Show at once that planning started: bring the progress pane (right under the project header) into view and focus it.
  if (started) { await nextTick(); const pane = document.querySelector<HTMLElement>('[data-testid="planning-progress"]'); pane?.scrollIntoView?.({ block: 'start', behavior: 'smooth' }); pane?.focus?.({ preventScroll: true }) }
}) }
async function addNote() { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/memory`, { text: note.value })); note.value = ''; refreshDetail()
}) }
async function showAccept(task: ProjectTask, integration = false) {
  integrationReview.value = integration
  accepting.value = task; artifact.value = null; selectedFiles.value = []; outputReviewed.value = false
  handoff.value = project.value?.memory.find(m => m.kind === 'proposal' && m.run_id === task.run_id)?.text || ''
  await perform(async () => { artifact.value = await getJson(`/api/projects/${project.value!.id}/stories/${task.card_id}/artifact`) })
}
async function accept() { await perform(async () => { if (!project.value || !accepting.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/stories/${accepting.value.card_id}/${integrationReview.value ? 'integration' : 'accept'}`, { revision: project.value.revision, run_id: accepting.value.run_id, summary: handoff.value, snapshot: selectedFiles.value.length > 0, files: selectedFiles.value, ...(artifact.value?.output && outputReviewed.value ? {output_sha256:artifact.value.output.sha256} : {}) }))
  accepting.value = null; refreshDetail()
}) }
function showContinue(task: ProjectTask) { continuing.value = task; outputApproved.value = false; error.value = '' }
async function continueOutput() { await perform(async () => {
  if (!project.value || !continuing.value?.output_approval || !outputApproved.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/stories/${continuing.value.card_id}/continue-output`, {
    revision:project.value.revision, run_id:continuing.value.output_approval.run_id, approve_output:true,
  })); continuing.value = null; refreshDetail()
}) }
async function retry(task: ProjectTask, selectedRoute?: ProjectNode['routes'][number]) { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/stories/${task.card_id}/retry`, { revision: project.value.revision, ...(selectedRoute ? {route:selectedRoute} : {}) })); refreshDetail()
}) }
async function retryPlanning(task: ProjectTask, selectedRoute?: {agent:ProjectNode['assignee'];model:string}) { await perform(async () => { if (!project.value) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/planning-tasks/${task.card_id}/retry`, { revision: project.value.revision, ...(selectedRoute ? {route:selectedRoute} : {}) })); refreshDetail()
}) }
const packetDialog = ref(false)
async function packetCreated(p: Project) { packetDialog.value = false; await router.push({ path: '/projects', query: { project: String(p.id) } }); apply(p) }
async function exportContext() { await perform(async () => {
  if (!project.value) return
  await downloadFile(`/api/projects/${project.value.id}/context`, `project-${project.value.id}-context.md`)
}) }
function point(key: string) { return draft.value.nodes.find(n => n.key === key) }
function edge(from: ProjectNode, to: ProjectNode) {
  const x1 = from.x + 250, x2 = to.x, y1 = from.y + 55, y2 = to.y + 55
  return `M${x1},${y1} C${x1 + 70},${y1} ${x2 - 70},${y2} ${x2},${y2}`
}
let drag: { key: string; x: number; y: number; px: number; py: number } | null = null
function dragStart(event: PointerEvent, n: ProjectNode) {
  selectedNode.value = n.key
  if (locked.value || event.button !== 0) return
  drag = { key: n.key, x: n.x, y: n.y, px: event.clientX, py: event.clientY }
  ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
}
function dragMove(event: PointerEvent) {
  if (!drag) return
  const n = point(drag.key); if (!n) return
  n.x = Math.max(0, Math.min(10000, drag.x + (event.clientX - drag.px) / zoom.value))
  n.y = Math.max(0, Math.min(10000, drag.y + (event.clientY - drag.py) / zoom.value))
}
onBeforeUnmount(() => { drag = null })
// A Done story can be reopened while nothing that depends on it has started (no handoff to invalidate).
function dependentsNotStarted(t: ProjectTask): boolean {
  return draft.value.nodes.filter(n => n.depends_on.includes(t.node_key)).every(n => {
    const d = nodeTasks.value.find(x => x.node_key === n.key)
    return !d || (['backlog', 'queued'].includes(d.column) && !d.run_stage)
  })
}
const doneCount = computed(() => nodeTasks.value.filter(t => t.column === 'done').length)
function taskStatus(task: ProjectTask): string {
  if (task.output_approval || task.run_stage === 'awaiting_approval') return 'approval'
  if (task.column === 'backlog' && human(task)) return 'human'
  if (task.column === 'queued' && task.blocked_by?.length) return 'blocked'
  return task.column
}
function aggregateStatus(states: string[]): string {
  if (!states.length) return 'draft'
  if (states.every(s => s === 'done')) return 'done'
  return ['failed','running','approval','review','human','queued','blocked','backlog'].find(s => states.includes(s)) || 'draft'
}
function status(key: string): string {
  const n = point(key)
  if (n?.kind !== 'phase') return nodeTasks.value.find(t => t.node_key === key) ? taskStatus(nodeTasks.value.find(t => t.node_key === key)!) : 'draft'
  const keys = new Set([key])
  for (let i = 0; i < draft.value.nodes.length; i++) for (const child of draft.value.nodes) if (child.parent && keys.has(child.parent)) keys.add(child.key)
  return aggregateStatus(nodeTasks.value.filter(t => keys.has(t.node_key)).map(taskStatus))
}
function statusLabel(value: string): string { return ({running:'Running',review:'Review',approval:'Needs approval',human:'Your decision',blocked:'Blocked',done:'Done',queued:'Queued',draft:'Not started'} as Record<string,string>)[value] || label(value) }
const projectStatus = computed(() => ['planning', 'dispatching', 'paused'].includes(project.value?.state || '') ? project.value!.state : aggregateStatus(nodeTasks.value.map(taskStatus)))
function openHandoffApproval() { approvalDialog.value = true; automaticHandoffs.value = true; handoffsAcknowledged.value = false }
async function updateHandoffPolicy(mode: 'manual' | 'batch' | 'automatic') { await perform(async () => {
  if (!project.value?.handoff_approval?.manifest_hash || (mode !== 'manual' && !handoffsAcknowledged.value)) return
  apply(await postJson<Project>(`/api/projects/${project.value.id}/handoff-policy`, {
    revision:project.value.revision,manifest_hash:project.value.handoff_approval.manifest_hash,mode,approve:mode !== 'manual',
  })); approvalDialog.value = false; refreshDetail()
}) }
// Where the project stands, as one line of steps, and the single thing to do next. Every other action is under More.
const pathCurrent = computed(() => {
  const state = project.value?.state || ''
  if (['complete', 'closed'].includes(state)) return 'done'
  if (['active', 'paused'].includes(state)) return 'run'
  if (['review', 'dispatching', 'dispatch_failed'].includes(state) || (state === 'draft' && stories.value.length)) return 'review'
  return 'plan'
})
const PATH = [['brief', 'Brief'], ['plan', 'Plan'], ['review', 'Review and approve'], ['run', 'Work runs'], ['done', 'Done']] as const
const pathDone = computed(() => { const at = PATH.findIndex(([id]) => id === pathCurrent.value); return PATH.filter((_, i) => i < at || project.value?.state === 'complete').map(([id]) => id) })
const pathSteps = computed(() => PATH.map(([id, title]) => {
  const here = id === pathCurrent.value, state = project.value?.state || ''
  const waiting = here && !!pathAction.value && !['open-work'].includes(pathAction.value.id)
  const note = pathDone.value.includes(id) ? 'Done' : !here ? 'Not yet' : state === 'planning' ? 'In progress' : state === 'dispatching' ? 'Starting' : state === 'closed' ? 'Closed' : id === 'run' ? (state === 'paused' ? 'Paused' : 'Running') : 'Now'
  return { id, title, note, needs: waiting }
}))
const pathAction = computed<{ id: string; label: string; disabled: boolean; run: () => void } | null>(() => {
  const p = project.value; if (!p) return null
  const hold = busy.value || dirty.value || conflict.value
  if (!locked.value && dirty.value) return { id: 'save', label: 'Save revision', disabled: busy.value || conflict.value, run: () => { void save() } }
  if (p.state === 'planning_failed' && p.can_resume_plan) return { id: 'resume-plan', label: 'Resume saved plan', disabled: hold, run: () => { void resumePlan() } }
  if (!locked.value && stories.value.length) return { id: 'submit', label: 'Review & submit', disabled: hold, run: () => { void openConfirm('submit') } }
  if (!locked.value && !p.bootstrap) return { id: 'plan', label: p.state === 'planning_failed' ? 'Restart planning' : planLabel(), disabled: hold, run: () => { void openConfirm('plan') } }
  if (p.state === 'paused') return { id: 'resume-dispatch', label: 'Resume dispatch', disabled: busy.value, run: () => { void dispatchControl('resume') } }
  if (p.state === 'active' && tab.value !== 'work') return { id: 'open-work', label: 'Open Stories & runs', disabled: false, run: () => { tab.value = 'work' } }
  return null
})
const pathNow = computed(() => {
  const p = project.value, id = pathAction.value?.id
  if (!p) return { title: '', text: '' }
  if (id === 'save') return { title: 'Unsaved edits.', text: 'Save them as a new revision before you plan or submit.' }
  if (p.state === 'planning') return { title: 'Planning in progress.', text: 'Nothing to do until the plan comes back as an editable map.' }
  if (p.state === 'planning_failed') return { title: 'Planning did not finish.', text: id === 'resume-plan' ? 'A plan was returned but not accepted. Resume it, or restart planning from More.' : 'Your brief is kept. Restart planning when you are ready.' }
  if (p.state === 'dispatching') return { title: 'Starting the work.', text: 'The stories are being created on the board.' }
  if (p.state === 'dispatch_failed') return { title: 'Starting the work did not finish.', text: 'Review the message below, then submit again.' }
  if (id === 'submit') return { title: 'The plan is ready for you.', text: 'Check the map, then review and submit to start the work. Nothing runs until you do.' }
  if (id === 'plan') return { title: 'Your brief is saved.', text: 'Start planning to get an editable map of phases and stories.' }
  if (p.state === 'paused') return { title: 'Dispatch is paused.', text: 'Stories already running can finish; no new ones start until you resume.' }
  if (p.state === 'active') return { title: 'Work is running.', text: 'Stories that need your review are in Stories & runs.' }
  if (p.state === 'complete') return { title: 'All stories are done.', text: 'You can close the project from More.' }
  if (p.state === 'closed') return { title: 'This project is closed.', text: '' }
  return { title: label(p.state) + '.', text: '' }
})
// What a story still lacks before the plan can be submitted. The server refuses the same gaps; this says so while editing.
function storyGaps(n: ProjectNode): string[] {
  if (n.kind !== 'story') return []
  const out = [!n.title.trim() && 'title', !n.description.trim() && 'instructions', !n.acceptance.trim() && 'definition of done', !n.scope.trim() && 'scope'].filter(Boolean) as string[]
  if (draft.value.dispatch_mode === 'parallel' && n.integration && n.depends_on.filter(d => draft.value.nodes.find(x => x.key === d)?.kind === 'story').length < 2) out.push('two stories to join (integration story)')
  return out
}
const incompleteStories = computed(() => stories.value.map(n => ({ key: n.key, title: n.title.trim(), missing: storyGaps(n) })).filter(g => g.missing.length))
const selectedTask = computed(() => node.value ? nodeTasks.value.find(t => t.node_key === node.value!.key) : undefined)
function human(task: ProjectTask) { return draft.value.nodes.find(n => n.key === task.node_key)?.assignee === 'human' }
// Stories & runs: which actions a row offers. One place, so the list and its "Other actions" menu cannot disagree.
const live = () => ['active', 'paused'].includes(project.value?.state || '')
const autoHandoff = (t: ProjectTask) => project.value?.handoff_approval?.mode === 'automatic' && !!project.value.handoff_approval.eligible.some(e => e.card_id === t.card_id)
const canReviewHandoff = (t: ProjectTask) => t.role === 'story' && live() && ((t.column === 'review' && t.run_stage !== 'awaiting_approval' && !autoHandoff(t)) || (human(t) && t.column !== 'done'))
const canReviewIntegration = (t: ProjectTask) => t.role === 'story' && t.column === 'failed' && !!project.value?.workspaces[t.node_key]?.integration_error
const canAcceptAnyway = (t: ProjectTask) => t.role === 'story' && ((t.column === 'failed' && t.run_stage === 'failed') || (t.column === 'review' && t.run_stage === 'succeeded')) && !!t.incomplete_reason && !!t.run_id
const canRerun = (t: ProjectTask) => t.role === 'story' && t.run_stage === 'succeeded' && !human(t) && ((t.column === 'review' && live()) || (t.column === 'done' && ['active', 'complete'].includes(project.value?.state || '') && dependentsNotStarted(t)))
const storyRetryRoutes = (t: ProjectTask) => t.role === 'story' && t.column === 'failed' && project.value?.state === 'active' ? t.retry_routes || [] : []
// The list is grouped by what the person should look at first: stories waiting on them, then running, waiting and done.
const rowStatus = (t: ProjectTask) => t.role === 'story' ? taskStatus(t) : t.column
const needsPerson = (t: ProjectTask) => !!t.output_approval || canReviewHandoff(t) || t.column === 'failed' || rowStatus(t) === 'approval' || rowStatus(t) === 'human'
function rowReason(t: ProjectTask): string {
  if (t.superseded) return ''
  if (t.incomplete_reason) return `Reported unfinished: ${t.incomplete_reason}`
  if (t.role === 'story' && project.value?.workspaces[t.node_key]?.integration_error) return `Integration problem: ${project.value.workspaces[t.node_key]!.integration_error}`
  if (t.queued_route_blocker) return t.queued_route_blocker
  if (t.column === 'queued' && t.blocked_by?.length) return `Waiting for ${t.blocked_by.map(id => `#${id}`).join(', ')} to be accepted.`
  if (t.column === 'review' && autoHandoff(t)) return 'Passes automatically under your handoff policy.'
  return ''
}
const workGroups = computed(() => {
  const all = project.value?.tasks ?? [], current = all.filter(t => !t.superseded), stories = current.filter(t => t.role === 'story')
  const needs = stories.filter(needsPerson), rest = stories.filter(t => !needsPerson(t))
  const planning = current.filter(t => t.role !== 'story'), planningFailed = project.value?.state === 'planning_failed'
  const groups = [
    { id: 'planning-failed', title: 'Planning needs you', tasks: planningFailed ? planning : [], collapsed: false, note: '' },
    { id: 'needs', title: 'Needs you', tasks: needs, collapsed: false, note: '' },
    { id: 'running', title: 'Running', tasks: rest.filter(t => t.column === 'running'), collapsed: false, note: '' },
    { id: 'review', title: 'In review', tasks: rest.filter(t => t.column === 'review'), collapsed: false, note: '' },
    { id: 'waiting', title: 'Waiting', tasks: rest.filter(t => ['queued', 'backlog'].includes(t.column)), collapsed: false, note: '' },
    { id: 'done', title: 'Done', tasks: rest.filter(t => t.column === 'done'), collapsed: false, note: '' },
    { id: 'planning', title: 'Planning tasks', tasks: planningFailed ? [] : planning, collapsed: true, note: 'how the plan was prepared' },
    { id: 'superseded', title: 'Earlier attempts', tasks: all.filter(t => t.superseded), collapsed: true, note: 'replaced by a replan' },
  ]
  const shown = new Set(groups.flatMap(g => g.tasks.map(t => t.card_id)))
  const other = current.filter(t => !shown.has(t.card_id))
  return [...groups, { id: 'other', title: 'Other', tasks: other, collapsed: false, note: '' }].filter(g => g.tasks.length)
})
const workSummary = computed(() => {
  const count = (id: string) => workGroups.value.find(g => g.id === id)?.tasks.length ?? 0
  const parts = [[count('needs'), n => `${n} need${n === 1 ? 's' : ''} you`], [count('running'), n => `${n} running`], [count('review'), n => `${n} in review`], [count('waiting'), n => `${n} waiting`], [count('done'), n => `${n} done`]] as [number, (n: number) => string][]
  return parts.filter(([n]) => n).map(([n, words]) => words(n)).join(' · ') || 'No stories yet'
})
// The Plan button names the planner, not the Coordinator: Hermes coordinates every plan, the planner (project route strip) builds the map.
function planLabel() { return draft.value.planner_agent && draft.value.planner_agent !== 'auto' ? `Plan (${agentLabel(draft.value.planner_agent)} planner)` : 'Plan (app default planner)' }
</script>

<template>
  <section aria-labelledby="projects-title">
    <PageHead id="projects-title" title="Projects" icon="tasks" sub="Plan, review and follow each handoff." help="projects"><button class="btn" @click="packetDialog = true">Import packet…</button><button class="btn primary" @click="startNew">+ New project</button></PageHead>
    <p v-if="error || listError || detailError" class="notice-warn" role="alert">{{ error || listError || detailError }}</p>
    <p v-if="referenceProgress" role="status">{{ referenceProgress }}</p><div class="project-layout">
      <aside class="project-index card"><h2>Project library</h2><p v-if="!listing?.projects.length" class="muted small">No projects yet. Start with a brief.</p><button v-for="p in listing?.projects" :key="p.id" class="project-link" :class="[{ selected: p.id === selectedId, opening: p.id === selectedId && !project },`status-${p.id === project?.id ? projectStatus : p.state}`]" :aria-busy="p.id === selectedId && !project" @click="select(p.id)"><strong>{{ p.title }}</strong><small>{{ p.id === selectedId && !project ? 'Opening…' : `${label(p.state)} · revision ${p.revision}` }}</small></button></aside>
      <LoadingCard v-if="selectedId && !project && !detailError" :title="`Opening ${listing?.projects.find(p => p.id === selectedId)?.title ?? 'project'}…`" detail="Loading its plan, stories, checks and media." :rows="4" />
      <div v-else-if="!project" class="card welcome"><span class="eyebrow">SHARED PROJECT WORKSPACE</span><h2>Start new or continue an existing project.</h2><p>Review the plan once. Routine work follows its approved policy; important decisions return here. <RouterLink to="/help?topic=projects">Project how-to</RouterLink></p><button class="btn primary" @click="startNew">Start with a template</button><ProjectConsultant :preferences="profile?.preferences" :workdirs="workdirs?.workdirs || []" :scratch-root="workdirs?.scratch_root" :resume-id="Number(route.query.consultant) || undefined" @review="reviewConsultant" @started="consultantStarted" /></div>
      <div v-else class="project-main">
        <header class="card project-heading"><div><span class="eyebrow">PROJECT {{ project.id }} · REVISION {{ project.revision }}</span><h2>{{ draft.title }}</h2><span class="status-label" :class="{ 'planning-label': project.state === 'planning' }">{{ project.state === 'planning' ? 'Planning in progress' : label(project.state) }}</span><span v-if="dirty" class="dirty">Unsaved edits</span></div><div class="actions">
          <button v-if="!locked && pathAction?.id !== 'save'" class="btn" :disabled="busy || !dirty || conflict" @click="save">Save revision</button>
          <details class="header-more" data-testid="project-more"><summary class="btn">More</summary><div class="more-list">
            <button v-if="project.can_resume_plan && pathAction?.id !== 'resume-plan'" class="btn" :disabled="busy || dirty || conflict" @click="resumePlan">Resume saved plan</button>
            <button v-if="!locked && !project.bootstrap && pathAction?.id !== 'plan'" class="btn" :disabled="busy || dirty || conflict" @click="openConfirm('plan')">{{ project.state === 'planning_failed' ? 'Restart planning' : planLabel() }}</button>
            <button v-if="!locked && stories.length && pathAction?.id !== 'submit'" class="btn" :disabled="busy || dirty || conflict" @click="openConfirm('submit')">Review & submit</button>
            <button v-if="project.state === 'paused' || project.state === 'review'" class="btn" :disabled="busy || dirty || conflict" @click="openReplan">{{ project.state === 'review' ? 'Revise plan…' : 'Replan remaining work…' }}</button>
            <button v-if="project.can_cancel_replan" class="btn" :disabled="busy" @click="cancelReplan">Keep current plan</button>
            <button v-if="(project.state === 'active' || project.state === 'paused') && pathAction?.id !== 'resume-dispatch'" class="btn" :disabled="busy" @click="dispatchControl(project.state === 'paused' ? 'resume' : 'pause')">{{ project.state === 'paused' ? 'Resume dispatch' : 'Pause dispatch' }}</button>
            <button v-if="project.state === 'paused' && retierableTasks.length" class="btn" :disabled="busy" @click="openRetier">Use lower-cost models…</button>
            <button class="btn" :disabled="busy || dirty" @click="exportContext">Export context</button>
            <button v-if="closable" class="btn" :disabled="busy" @click="closeProject">Close project…</button>
            <button v-if="project.state === 'closed' && project.tasks.length" class="btn" :disabled="busy" @click="removeProjectTasks">Remove tasks from the board</button>
            <button v-if="deletable" class="btn" :disabled="busy" @click="deleteProject">Delete project…</button>
          </div></details>
        </div></header>
        <section class="card project-path" aria-label="Where this project stands" data-testid="project-path">
          <WizardSteps label="Project progress" :steps="pathSteps" :current="pathCurrent" :done="pathDone" :interactive="false" testid="path-step" />
          <div class="path-next"><p><strong>{{ pathNow.title }}</strong> {{ pathNow.text }}</p><button v-if="pathAction" type="button" class="btn primary" :disabled="pathAction.disabled" data-testid="path-action" @click="pathAction.run()">{{ pathAction.label }}</button></div>
        </section>
        <ProjectPlanningProgress v-if="['planning', 'planning_failed', 'dispatching'].includes(project.state) || (project.state === 'review' && !project.bootstrap)" :project="project" :coordinator="project.pipeline?.delegator?.agent || roleStatus?.delegator || 'hermes'">
          <p v-if="profile?.discord_linked && profile.preferences.notify_plans">{{ readyDelivery?.status === 'sent' ? 'Discord notification delivered. Edit this map here or discuss revisions with Hermes.' : readyDelivery?.status === 'uncertain' ? 'Discord delivery could not be confirmed. Check your channel; MCD will not send a duplicate automatically.' : project.state === 'review' ? 'Your Discord notification is being prepared. You can edit the map now.' : 'You will receive a Discord message when the plan is ready. Then edit it in Projects or through Hermes.' }}</p>
          <p v-else class="muted small">Review the plan here when ready. <RouterLink to="/profile#discord-profile">Link Discord in your profile</RouterLink> for plan notifications.</p>
          <p v-if="readyDelivery?.error" class="muted">{{ readyDelivery.error }}</p>
        </ProjectPlanningProgress>
        <ProjectRouteStrip :key="`${project.id}:${project.revision}`" :project-id="project.id" :planner-agent="draft.planner_agent" :planner-model="draft.planner_model" :coordinator-agent="draft.coordinator_agent" :coordinator-model="draft.coordinator_model" :route-policy="draft.route_policy ?? null" :locked="locked" :dirty="dirty" @planner="v => { draft.planner_agent = v.agent as ProjectDocument['planner_agent']; draft.planner_model = v.model }" @coordinator="v => { draft.coordinator_agent = v.agent as ProjectDocument['coordinator_agent']; draft.coordinator_model = v.model }" @policy="v => { draft.route_policy = v }"><PlanningBiasSlider class="full" v-model="draft.planning_bias" :disabled="locked" mapped /><label class="check parallel-toggle"><input v-model="parallelDraft" type="checkbox" :disabled="locked" data-testid="parallel-draft" /><span><strong>Build in parallel</strong>: separate branches run at the same time and integration stories bring them together. Off builds one story at a time in dependency order.</span></label><template v-if="['active','paused'].includes(project.state)"><label class="check"><input type="checkbox" :checked="!!project.model_lock" :disabled="busy" @change="toggleModelLock" />Model lock</label><p class="muted small">{{ project.model_lock ? 'Failures stop on the assigned model. Retry explicitly when ready.' : 'Approved equivalent models can take over when a model reaches its limit.' }}</p></template></ProjectRouteStrip>
        <PlanChecks v-if="['review','draft','planning_failed'].includes(project.state)" :project-id="project.id" :revision="project.revision" :disabled="busy || dirty || conflict" @changed="refreshDetail" />
        <RouteForAllStories v-if="!locked && stories.length" :busy="busy" :disabled="dirty || conflict" @apply="routeAll" />
        <p v-if="routedNote" class="notice muted" role="status" data-testid="route-all-result">{{ routedNote }}</p>
        <section v-if="locked && !['planning', 'dispatching'].includes(project.state)" class="card live-project" aria-label="Live project status">
          <div class="live-summary"><div class="project-bubble" :class="`status-${projectStatus}`"><span class="status-dot" aria-hidden="true" /><strong>{{ statusLabel(projectStatus) }}</strong><span>{{ doneCount }} / {{ nodeTasks.length }} stories done</span></div><span class="small muted">View only · refreshes every 3 seconds</span></div>
          <progress v-if="nodeTasks.length" :value="doneCount" :max="nodeTasks.length" aria-label="Completed project stories" />
          
          <div v-if="project.state === 'active' || project.state === 'paused'" class="actions">
            <button v-if="project.handoff_approval?.mode !== 'automatic'" class="btn primary" :disabled="busy || !project.handoff_approval?.manifest_hash" @click="openHandoffApproval">Approve all except human-required tasks…</button>
            <template v-else><span class="small">Automatic agent handoffs enabled · human-required tasks excluded</span><button class="btn" :disabled="busy" @click="updateHandoffPolicy('manual')">Require individual reviews</button></template>
          </div>
          <p v-if="project.state === 'active' || project.state === 'paused'" class="small muted">Tasks needing human interaction, decisions or required answers still stop for your input and approval.</p>
        </section>
        <p v-if="conflict" class="notice-warn" role="alert">A newer revision arrived. Your local edits are preserved. <button class="btn" @click="discardEdits">Discard edits & reload</button></p>
        <aside v-if="project.bootstrap && project.state === 'review'" class="card" role="status"><strong>Setup plan ready</strong><p class="muted small">Review the built-in stories, then choose Review &amp; submit. Hermes will check each selected platform; human prerequisites have direct app links.</p></aside>
        <RouteRecoveryNotice :info="project.route_reliability" :failed="project.state === 'planning_failed' || project.state === 'dispatch_failed'" />
        <p v-if="project.error && project.state !== 'planning_failed'" class="notice-warn" role="status">{{ project.error }}</p>
        <section v-if="project.state === 'paused' && repairableTasks.length" class="notice-warn" role="status"><strong>{{ repairableTasks.length }} read-only {{ repairableTasks.length === 1 ? 'story reports' : 'stories report' }} unfinished execution.</strong> Its result is retained as evidence and has not been accepted. <button class="btn" :disabled="busy" @click="showRepair(repairableTasks[0]!)">Repair first assignment…</button></section>

        <ProjectTotals v-if="project.totals && ['active','paused','complete'].includes(project.state)" :totals="project.totals" :complete="project.state === 'complete'" />
        <nav class="tabs" aria-label="Project sections"><button v-for="t in ['map','work','workspace','media','memory'] as ('map' | 'memory' | 'work' | 'media' | 'workspace')[]" :key="t" class="btn" :class="{ active: tab === t }" :aria-pressed="tab === t" @click="tab = t">{{ t === 'map' ? (locked ? 'Live map' : 'Planning map') : t === 'workspace' ? 'Workspace' : t === 'memory' ? 'Shared memory' : t === 'media' ? 'Media studio' : 'Stories & runs' }}</button></nav>
        <p v-if="projectMedia?.available && projectMedia.summary && !projectMedia.summary.complete && tab !== 'media'" class="notice-warn media-banner" role="status" data-testid="media-banner">Media for this project: {{ projectMedia.summary.published }} of {{ projectMedia.summary.total }} published, {{ projectMedia.summary.pending }} waiting for your decision. <template v-if="projectMedia.cost"> · {{ costWords(projectMedia.cost).left }}.</template> <button type="button" class="btn" @click="tab = 'media'">Open media studio</button></p>
        <div v-if="tab === 'media'" class="card media-tab"><ReferenceArtPanel :working-dir="project.document.working_dir" /><MediaGeneratePanel v-if="projectMedia?.available" :working-dir="project.document.working_dir" /><p v-else-if="projectMedia?.error" class="error small" role="alert" data-testid="media-slots-invalid">This project's <code>media/slots.json</code> was found but cannot be used: {{ projectMedia.error }} Fix the file (or rerun the story that wrote it), then open this tab again.</p><p v-else class="muted small" data-testid="no-media-slots">No media slots yet. Media to generate is listed in this project's <code>media/slots.json</code>, which its media story or setup creates; reference art works without it.</p></div>
        <template v-if="tab === 'map'">
          <ProjectGitAccess v-if="project" :project-id="project.id" />
          <ProjectSchedule v-if="project?.schedule" :schedule="project.schedule" :titles="nodeTitles" :timing="project.timing" />
          <details class="card brief-panel" :open="!draft.nodes.length"><summary>Project brief & planner</summary><div class="form-grid"><label>Project name<input v-model="draft.title" class="input" :disabled="locked" maxlength="200" /></label><ProjectTypePicker v-model="draft.project_type" :text="draft.title + ' ' + draft.brief" :disabled="locked" /><label>Working directory<AppSelect v-model="draft.working_dir" :disabled="locked" aria-label="Project working directory"><option v-for="w in workdirs?.workdirs" :key="w.path" :value="w.path" :data-description="directoryDetailFor(w.path,w.branch,workdirs?.scratch_root)">{{ directoryLabel(w.path,workdirs?.scratch_root) }}</option></AppSelect></label><StandardsLine v-if="project" class="full" :project-id="project.id" :revision="project.revision" /><label class="full">Goal and requirements<textarea v-model="draft.brief" class="input" rows="4" :disabled="locked" maxlength="20000" /></label><label class="full">Constraints and non-goals<textarea v-model="draft.constraints" class="input" rows="2" :disabled="locked" maxlength="10000" /></label><label class="check parallel-toggle"><input v-model="repoDraft" type="checkbox" :disabled="locked || !!draft.repository?.repo" data-testid="repo-draft" /><span><strong>Create a private GitHub repository</strong>: when you submit the plan, the dashboard creates it with this host's gh sign-in, clones it into the project folder and gives agents its setup branch. It is step 1, done by the dashboard; Hermes does not plan it.</span></label><label v-if="draft.repository && !draft.repository.repo">Repository name<input v-model="draft.repository.name" class="input" :disabled="locked" maxlength="63" pattern="[a-z0-9][a-z0-9-]*" data-testid="repo-name" /></label><p v-if="draft.repository?.repo" class="muted small" data-testid="repo-made">Repository {{ draft.repository.repo }}, cloned in {{ draft.repository.folder }}/ on {{ draft.repository.branch }}.</p><ProjectIntake v-if="Object.keys(draft.intake_answers || {}).length" class="full" :project-type="draft.project_type" :model-value="draft.intake_answers || {}" :disabled="locked" optional @update:model-value="draft.intake_answers = $event" /><BriefAmendments v-if="['dispatching','active','paused'].includes(project?.state || '')" :project-id="project!.id" :amendments="project!.amendments ?? []" @updated="p => { apply(p); refreshDetail() }" /></div></details>
          <div class="status-legend small" aria-label="Map status colors"><span v-for="state in ['running','review','approval','queued','blocked','done','failed']" :key="state" :class="`status-${state}`"><i class="status-dot" aria-hidden="true" />{{ statusLabel(state) }}</span></div><section v-if="!locked && incompleteStories.length" class="notice-warn story-gaps" role="status" data-testid="story-gaps"><strong>{{ incompleteStories.length }} {{ incompleteStories.length === 1 ? 'story is' : 'stories are' }} not ready to submit.</strong> Each story needs instructions, a definition of done and a scope.<ul><li v-for="g in incompleteStories.slice(0, 8)" :key="g.key"><button type="button" class="link" @click="selectedNode = g.key">{{ g.title || 'Untitled story' }}</button>: {{ g.missing.join(', ') }}</li></ul><span v-if="incompleteStories.length > 8" class="small">and {{ incompleteStories.length - 8 }} more.</span></section><div class="map-layout"><div class="card map-panel"><div class="map-toolbar"><div class="actions"><button class="btn" :disabled="locked" @click="add('phase')">+ Phase</button><button class="btn" :disabled="locked" @click="add('story')">+ Story</button><button class="btn" :disabled="locked" @click="draft.nodes = arrange(draft.nodes)">Arrange</button></div><div class="actions"><button class="btn" @click="fitMap">Fit map</button><button class="btn" aria-label="Zoom out" @click="zoom = Math.max(.5, zoom - .1)">−</button><span>{{ Math.round(zoom * 100) }}%</span><button class="btn" aria-label="Zoom in" @click="zoom = Math.min(1.5, zoom + .1)">+</button></div></div><p class="map-legend muted small">Solid lines connect phases. Dashed arrows show prerequisites. {{ locked ? 'Select a node to inspect its live status.' : 'Select a node to edit; drag to arrange.' }}</p><div class="map-scroll" ref="mapScroll" :aria-label="locked ? 'Live project mind map' : 'Editable project mind map'"><div :style="{ width: `${width * zoom}px`, height: `${height * zoom}px` }"><div class="map-canvas" :style="{ width: `${width}px`, height: `${height}px`, transform: `scale(${zoom})` }"><svg class="connections" :width="width" :height="height" aria-hidden="true"><defs><marker id="project-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" /></marker></defs><template v-for="n in draft.nodes" :key="n.key"><path v-if="n.parent && point(n.parent)" :d="edge(point(n.parent)!,n)" class="parent-edge" /><path v-for="dep in n.depends_on.filter(d => point(d))" :key="dep" :d="edge(point(dep)!,n)" class="dependency-edge" marker-end="url(#project-arrow)" /></template></svg><button v-for="n in draft.nodes" :key="n.key" type="button" class="map-node" :class="[n.kind,`status-${status(n.key)}`,{ selected: selectedNode === n.key }]" :style="{ left: `${n.x}px`, top: `${n.y}px` }" :aria-label="`${n.kind}: ${n.title}`" :aria-pressed="selectedNode === n.key" @click="selectedNode = n.key" @pointerdown="dragStart($event,n)" @pointermove="dragMove" @pointerup="drag = null" @pointercancel="drag = null"><span class="node-top"><span>{{ n.kind === 'phase' ? 'PHASE' : 'STORY' }}</span><span v-if="!locked && storyGaps(n).length" class="node-gap" data-testid="node-gap">Needs details</span><span v-else-if="status(n.key)">{{ statusLabel(status(n.key)) }}</span></span><strong>{{ n.title }}</strong><small v-if="n.kind === 'story'">{{ n.assignee === 'human' ? 'You' : agentLabel(n.assignee) }} · {{ n.model || 'Agent default' }}</small><small v-else>{{ draft.nodes.filter(c => c.parent === n.key).length }} connected nodes · {{ statusLabel(status(n.key)) }}</small></button><div v-if="!draft.nodes.length" class="map-empty"><AppIcon name="tasks" size="lg" /><h3>{{ project.state === 'planning' ? 'Your map is being prepared' : 'Your project map starts here' }}</h3><p>{{ project.state === 'planning' ? 'Follow planning activity above. The map appears here when it is ready for review.' : 'Ask Hermes for a plan, or add phases and stories yourself.' }}</p></div></div></div></div></div>
          <aside v-if="node" class="card node-editor"><p v-if="locked" class="node-live-status" :class="`status-${status(node.key)}`"><span class="status-dot" aria-hidden="true" />{{ statusLabel(status(node.key)) }} <RouterLink v-if="selectedTask" :to="`/tasks?card=${selectedTask.card_id}`">Open task</RouterLink></p><div class="editor-title"><h3>{{ node.kind === 'phase' ? 'Phase details' : 'Story details' }}</h3><button class="btn" :disabled="locked" @click="removeNode">Remove</button></div><div v-if="node.kind === 'story' && node.assignee === 'human'" class="human-action"><p class="muted small">This task needs your action. Open its task details or the project media studio to continue.</p><div class="actions"><RouterLink v-if="selectedTask" class="btn" :to="`/tasks?card=${selectedTask.card_id}`">Open task #{{ selectedTask.card_id }}</RouterLink><button v-if="projectMedia?.available" type="button" class="btn primary" @click="tab = 'media'">Open media studio</button><RouterLink class="small" to="/help?topic=project-approvals">Task and approval how-to</RouterLink></div></div><fieldset :disabled="locked"><label v-if="node.kind === 'story' && ['local-website','gcp-hosted-website','website-property'].includes(draft.project_type || '')">Media stage<AppSelect v-model="node.media_stage" :disabled="locked" aria-label="Media workflow stage"><option :value="null">Not a media stage</option><option value="inventory">Inventory</option><option value="generate">Generate with fal.ai in Media Studio</option><option value="publish">Select and publish candidates</option><option value="integrate">Integrate published files</option></AppSelect></label><h4 class="editor-group">What to do</h4><label :class="{ 'needs-you': !locked && !node.title.trim() }"><span>Title <span v-if="!locked && !node.title.trim()" class="req-note">(needed to submit)</span></span><input v-model="node.title" class="input" maxlength="200" /></label><label>Parent phase<AppSelect v-model="node.parent" aria-label="Parent phase"><option :value="''">Project root</option><option v-for="p in phases.filter(p => p.key !== node?.key)" :key="p.key" :value="p.key">{{ p.title }}</option></AppSelect></label><label :class="{ 'needs-you': !locked && node.kind === 'story' && !node.description.trim() }"><span>Instructions <span v-if="!locked && node.kind === 'story' && !node.description.trim()" class="req-note">(needed to submit)</span></span><textarea v-model="node.description" class="input" rows="4" maxlength="12000" /><span v-if="node.kind === 'story'" class="muted small field-hint">What the agent or person should do, in enough detail to start without asking.</span></label><template v-if="node.kind === 'story'"><h4 class="editor-group">How it is checked</h4><label :class="{ 'needs-you': !locked && !node.acceptance.trim() }"><span>Definition of done <span v-if="!locked && !node.acceptance.trim()" class="req-note">(needed to submit)</span></span><textarea v-model="node.acceptance" class="input" rows="3" maxlength="6000" placeholder="What proves this story is complete?" /><span class="muted small field-hint">Something you can check when you review the handoff: a file that exists, a test that passes, a page that shows the right thing.</span></label><label :class="{ 'needs-you': !locked && !node.scope.trim() }"><span>Scope and boundaries <span v-if="!locked && !node.scope.trim()" class="req-note">(needed to submit)</span></span><textarea v-model="node.scope" class="input" rows="2" maxlength="3000" placeholder="Files, interfaces, ownership and exclusions" /><span class="muted small field-hint">What this story may touch and what it must leave alone. It keeps the work inside its own lane.</span></label><template v-if="parallelDraft && node.kind === 'story'"><label>Files or folders it changes (one per line)<textarea class="input" rows="2" :disabled="locked" :value="touchesText(node)" placeholder="site/about/&#10;docs/**" data-testid="node-touches" @input="setTouches(node, ($event.target as HTMLTextAreaElement).value)" /></label><label class="check"><input v-model="node.integration" type="checkbox" :disabled="locked" data-testid="node-integration" />Integration story: brings together the branches of the stories it depends on</label></template><h4 class="editor-group">Who runs it</h4><div class="form-grid"><label>Agent<AppSelect v-model="node.assignee" :disabled="locked" aria-label="Story agent"><option value="human">You · human task</option><option v-for="a in agents?.agents.filter(a => storyAgentAllowed(a.id, node?.assignee))" :key="a.id" :value="a.id">{{ a.name }}{{ a.available ? '' : ' (not installed)' }}{{ storyRoutes.data.value && !storyRoutes.data.value.allowed.some(r => r.runtime === a.id) ? ' (not allowed)' : '' }}</option></AppSelect></label><label>Mode<AppSelect v-model="node.mode" :disabled="locked || node.assignee === 'human'" aria-label="Story mode"><option value="read">Read / plan</option><option value="edit">Edit workspace</option></AppSelect></label></div><label v-if="node.assignee !== 'human'">Model<AppSelect v-model="node.model" editable :disabled="locked" placeholder="Agent default" aria-label="Story model"><option value="">Agent default</option><option v-for="m in modelChoices(node.assignee)" :key="m" :value="m">{{ m }}</option></AppSelect></label><label v-if="node.assignee === 'openclaw'">OpenClaw target<AppSelect v-model="node.agent_target" :disabled="locked" aria-label="OpenClaw story target"><option value="">Default agent</option><option v-for="t in targets" :key="t.id" :value="t.id">{{ t.name || t.id }}</option></AppSelect></label><div v-if="node.assignee !== 'human'" class="choices"><span>Approved model routes on a reported limit</span><p class="small muted">Tried in order, once per story. Availability and quota windows differ by provider.</p><div v-for="(r,i) in node.routes" :key="i" class="route-choice"><AppSelect v-model="r.agent" :disabled="locked" :aria-label="`Handoff agent ${i+1}`"><option v-for="a in agents?.agents.filter(a => storyAgentAllowed(a.id, r.agent))" :key="a.id" :value="a.id">{{ a.name }}</option></AppSelect><AppSelect v-model="r.model" editable :disabled="locked" :aria-label="`Handoff model ${i+1}`"><option v-for="m in modelChoices(r.agent)" :key="m" :value="m">{{ m }}</option></AppSelect><button type="button" class="btn" :disabled="locked" @click="node.routes.splice(i,1)">Remove route</button></div><button type="button" class="btn" :disabled="locked || node.routes.length >= 6" @click="addRoute">+ Model route</button></div><label>Assignment rationale<textarea v-model="node.rationale" class="input" rows="2" maxlength="2000" /></label><h4 class="editor-group">Order</h4><div class="choices"><span>Prerequisites</span><p class="muted small">This story starts only after the ticked stories are accepted.</p><p v-if="stories.length < 2" class="muted small">Add another story to connect a prerequisite.</p><label v-for="s in stories.filter(s => s.key !== node?.key)" :key="s.key" class="check"><input type="checkbox" :checked="node.depends_on.includes(s.key)" @change="depends(s.key,($event.target as HTMLInputElement).checked)" />{{ s.title }}</label></div></template></fieldset><p v-if="locked" class="muted small">Approved scope is frozen. Story outcomes and handoffs are in Stories & runs.</p></aside><aside v-else class="card node-editor"><h3>Make every slice clear</h3><p class="muted small">Select a phase or story to edit it. Approval applies to a saved revision.</p></aside></div>
        </template>
        <ProjectWorkspace v-if="tab === 'workspace'" :project="project" @changed="refreshDetail" @pause="dispatchControl('pause')" />
        <div v-if="tab === 'memory'" class="card memory-panel"><h2>Shared project memory</h2><p class="muted small">The approved brief, scope and accepted handoffs go into every MCD project run. Agent results stay proposals until you accept them. <RouterLink to="/help?topic=project-approvals">How-to</RouterLink></p><form @submit.prevent="addNote"><label>Record a decision or project note<textarea v-model="note" class="input" rows="3" maxlength="12000" placeholder="Decision, evidence, artifact location or constraint" /></label><button class="btn" :disabled="busy || !note.trim() || dirty">Append to shared memory</button></form><article v-for="m in project.memory" :key="m.id" class="memory-entry"><header><strong>{{ label(m.kind) }}</strong><small class="muted">{{ m.actor }} · {{ new Date(m.created_at * 1000).toLocaleString() }}<RouterLink v-if="m.card_id" :to="`/tasks?card=${m.card_id}`"> · task #{{ m.card_id }}</RouterLink></small></header><details v-if="m.kind === 'context'"><summary>Captured context for run #{{ m.run_id }}</summary><pre>{{ m.text }}</pre></details><pre v-else>{{ m.text }}</pre></article></div>
        <div v-if="tab === 'work'" class="card work-panel"><h2>Stories & runs</h2>
          <p v-if="nodeTasks.length" class="work-summary" role="status" data-testid="work-summary">{{ workSummary }}</p>
          <p v-if="!nodeTasks.length" class="muted">Submit the reviewed map to have Hermes create the board stories.</p>
          <details class="work-help small"><summary>How stories run</summary><p class="muted">Stories run in dependency order. Parallel mode gives independent stories separate Git worktrees; sequential mode uses one workspace. {{ project.handoff_approval?.mode === 'automatic' ? 'Successful eligible agent handoffs advance automatically under your project policy. Listed exceptions still need individual review.' : 'A successful agent run waits for your definition-of-done review before releasing dependent stories.' }} Pausing or canceling a run does not complete it. <RouterLink to="/help?topic=project-approvals">Approvals how-to</RouterLink></p></details>
          <component :is="group.collapsed ? 'details' : 'section'" v-for="group in workGroups" :key="group.id" class="work-group" :class="`work-${group.id}`" :data-testid="`work-group-${group.id}`">
            <component :is="group.collapsed ? 'summary' : 'h3'" class="work-group-title">{{ group.title }} <span class="muted">({{ group.tasks.length }})</span><span v-if="group.note" class="muted small"> · {{ group.note }}</span></component>
            <article v-for="t in group.tasks" :key="t.card_id" class="work-row">
              <div class="work-main">
                <span class="status-chip" :class="`status-${rowStatus(t)}`"><i class="status-dot" aria-hidden="true" />{{ t.superseded ? 'Superseded by replan' : statusLabel(rowStatus(t)) }}</span>
                <small class="muted">{{ t.role === 'story' ? 'Story' : 'Planning task' }}<template v-if="t.run_stage"> · Run #{{ t.run_id }} · {{ label(t.run_stage) }}</template></small>
                <h4><RouterLink :to="`/tasks?card=${t.card_id}`">#{{ t.card_id }} {{ t.title }}</RouterLink></h4>
                <p v-if="rowReason(t)" class="work-reason small" data-testid="work-reason">{{ rowReason(t) }}</p>
                <small v-if="t.working_dir" class="muted workspace-path">{{ t.agent ? agentLabel(t.agent)+' · '+(t.model || 'Agent default') : 'Human' }}<br />{{ t.working_dir }}</small>
              </div>
              <div v-if="!t.superseded" class="actions work-actions">
                <template v-if="t.role !== 'story' && project.state === 'planning_failed' && t.planning_retry_routes?.length"><button v-for="r in t.planning_retry_routes" :key="r.agent + '/' + r.model" class="btn primary" :disabled="busy" @click="retryPlanning(t,r)">{{ r.agent === t.agent && r.model === t.model ? 'Retry planning task' : `Retry with ${agentLabel(r.agent)} · ${r.model}` }}</button></template>
                <button v-if="t.output_approval" class="btn primary" :disabled="busy" @click="showContinue(t)">Approve output &amp; continue</button>
                <button v-if="canReviewHandoff(t)" class="btn primary" :disabled="busy" @click="showAccept(t,false)">Review handoff</button>
                <button v-if="canReviewIntegration(t)" class="btn primary" :disabled="busy" @click="showAccept(t,true)">Review integration</button>
                <button v-if="t.role === 'story' && t.column === 'failed'" class="btn" :class="{ primary: !canReviewIntegration(t) }" :disabled="busy" @click="retry(t)">Retry same story</button>
                <details v-if="canAcceptAnyway(t) || canRerun(t) || storyRetryRoutes(t).length" class="more-actions"><summary class="btn">Other actions</summary><div class="more-list">
                  <button v-for="r in storyRetryRoutes(t)" :key="r.agent + '/' + r.model" class="btn" :disabled="busy" @click="retry(t,r)">Retry with {{ agentLabel(r.agent) }} · {{ r.model }}</button>
                  <button v-if="canRerun(t)" class="btn" :disabled="busy" @click="retry(t)">Rerun same story</button>
                  <button v-if="canAcceptAnyway(t)" class="btn" :disabled="busy" data-testid="accept-anyway" @click="acceptDespiteReport(t)">Accept anyway…</button>
                </div></details>
              </div>
            </article>
          </component>
        </div>
      </div>
    </div>
    <ModalShell class="project-dialog" v-if="packetDialog" labelledby="packet-import-title" @close="packetDialog = false"><PacketImport :workdirs="workdirs?.workdirs || []" :scratch-root="workdirs?.scratch_root" @cancel="packetDialog = false" @created="packetCreated" /></ModalShell>
    <ModalShell class="project-dialog" v-if="approvalDialog" labelledby="handoff-policy-title" @close="approvalDialog = false">
      <form @submit.prevent="updateHandoffPolicy(automaticHandoffs ? 'automatic' : 'batch')">
        <h2 id="handoff-policy-title">Approve all except human-required tasks</h2>
        <p>Approve successful routine agent handoffs, except tasks that require human interaction, decisions or answers to complete the project. Keep the approved assignments and dependency order; accepted handoffs enter shared memory so the next story can start.</p>
        <label class="check"><input v-model="automaticHandoffs" type="checkbox" />Also pass future successful handoffs in this project revision automatically</label>
        <p class="small muted">Failed runs, unfinished plans, human-assigned decisions, required execution approvals and isolated Git snapshots still need individual review. Agent completion is not independent verification.</p>
        <p v-if="!project?.handoff_approval?.eligible.length" class="notice-warn">No routine agent handoffs remain. The tasks below need individual review.</p>
        <div class="review-stories"><h3 v-if="project?.handoff_approval?.eligible.length">Included</h3><article v-for="t in project?.handoff_approval?.eligible" :key="t.card_id"><strong>#{{ t.card_id }} {{ t.title }}</strong><p>{{ statusLabel(t.column) }}</p></article><h3 v-if="project?.handoff_approval?.excluded.length">Requires human input or approval</h3><article v-for="t in project?.handoff_approval?.excluded" :key="t.card_id"><strong>#{{ t.card_id }} {{ t.title }}</strong><p>{{ t.reason }}</p></article></div>
        <label class="check"><input v-model="handoffsAcknowledged" type="checkbox" />I approve the listed routine agent handoffs in this revision. Human-required tasks remain excluded.</label>
        <p v-if="error" class="notice-warn" role="alert">{{ error }}</p>
        <div class="dialog-actions actions"><button type="button" class="btn" @click="approvalDialog = false">Cancel</button><button class="btn primary" :disabled="busy || !handoffsAcknowledged || !project?.handoff_approval?.eligible.length">{{ automaticHandoffs ? 'Enable automatic handoffs' : 'Approve waiting handoffs' }}</button></div>
      </form>
    </ModalShell>
    <ModalShell class="project-dialog" v-if="continuing?.output_approval" labelledby="continue-output-title" @close="continuing = null"><form @submit.prevent="continueOutput"><h2 id="continue-output-title">Approve output &amp; continue</h2><p>{{ continuing.title }}</p><p class="muted">This run returned an unfinished plan. Continue with {{ agentLabel(continuing.agent || 'claude') }} · {{ continuing.model || 'Agent default' }} using the same story and workspace. The agent remains read-only and resumes its prior Claude session when available.</p><p>MCD will save one proposed Markdown document here:</p><p class="workspace-path">{{ continuing.output_approval.path }}</p><p class="muted">No repository edits, shell commands, delegation, publishing or handoff acceptance. Review the saved document afterward before dependent stories can start.</p><details><summary>Read the previous result and proposed plan</summary><pre class="output-preview">{{ continuing.output_approval.plan }}</pre></details><label class="check"><input v-model="outputApproved" type="checkbox" />I approve this read-only continuation and MCD saving this one Markdown file.</label><p v-if="error" class="notice-warn" role="alert">{{ error }}</p><div class="dialog-actions"><button type="button" class="btn" @click="continuing = null">Keep waiting</button><button class="btn primary" :disabled="busy || !outputApproved">{{ busy ? 'Starting continuation…' : 'Approve & continue' }}</button></div></form></ModalShell>
    <ModalShell class="project-dialog" v-if="replanDialog" labelledby="replan-title" @close="replanDialog = false"><form @submit.prevent="replanRemaining"><h2 id="replan-title">{{ project?.state === 'review' ? 'Revise plan before dispatch' : 'Replan remaining work' }}</h2><p>Hermes will prepare a new revision for work that has not started. Completed and attempted stories, run logs, accepted handoffs, and shared memory remain on record. The replacement does not dispatch until you review and submit it.</p><p v-if="project?.state === 'review'" class="muted">This map is awaiting dispatch, so no pause is required. The current reviewed map remains available until you submit the replacement.</p><p v-else class="muted">Dispatch is paused. Resolve any running or review story first so its scope cannot change underneath it.</p><label>What changed?<textarea v-model="replanReason" class="input" rows="4" required maxlength="4000" placeholder="New requirement, changed priority, dependency, or delivery constraint" /></label><label class="check"><input v-model="replanAcknowledged" type="checkbox" />I understand this creates a proposed continuation revision. The current approved plan remains available until I submit the replacement.</label><p v-if="error" class="notice-warn" role="alert">{{ error }}</p><div class="dialog-actions"><button type="button" class="btn" @click="replanDialog = false">Cancel</button><button class="btn primary" :disabled="busy || !replanAcknowledged || replanReason.trim().length < 3">Ask Hermes to replan</button></div></form></ModalShell>
    <KeyGateDialog v-if="keyGate" :missing="keyGate" @close="keyGate = null" @saved="gateSaved" @proceed="gateProceed" />
    <ModalShell class="project-dialog new-project" v-if="newDialog" labelledby="new-project-title" @close="dismissNew"><form @submit.prevent="create(true)"><h2 id="new-project-title">New project</h2><p class="muted">Describe the outcome. You review the plan before any work starts.</p><WizardSteps class="new-steps" label="New project steps" :steps="newSteps.map(x => ({ id: x.id, title: x.title, note: x.ready, needs: x.needs > 0 }))" :current="newStep" testid="new-step" @select="newStep = $event as NewStep" /><section v-show="newStep === 'basics'" class="dialog-section"><h3 class="step-heading">Basics</h3><p class="step-note">Name the project, pick a template and say what you want.</p><div class="step-block"><h4 class="step-block-title">About the project</h4><label :class="{ 'needs-you': !newDraft.title.trim() }"><span>Project name <span class="req">(required)</span></span><input v-model="newDraft.title" class="input" required maxlength="200" data-autofocus /></label><div :class="{ 'needs-you': !!newTypeCount && !newDraft.project_type }"><ProjectTypePicker v-model="newDraft.project_type" :text="newDraft.title + ' ' + newDraft.brief" required concise @loaded="newTypeCount = $event" /></div><label :class="{ 'needs-you': !newDraft.brief.trim() }"><span>{{ completeBrief ? 'Project brief' : 'What do you want to make?' }} <span class="req">(required)</span></span><textarea v-model="newDraft.brief" class="input" required rows="3" maxlength="20000" placeholder="Describe the result you want. The template questions in the next step fill in the details." /></label><label class="check"><input v-model="completeBrief" type="checkbox" data-testid="complete-brief" /><span>I already have a complete brief <span class="muted small">(template questions become optional)</span></span></label></div><div class="step-block import-row"><h4 class="step-block-title">Start from existing code <span class="req">(optional)</span></h4><p class="muted small">Map the repository first. Nothing in it is changed.</p><RepositoryIntake :workdirs="workdirs?.workdirs || []" @imported="importRepository" /></div></section><section v-if="newDraft.project_type" v-show="newStep === 'template'" class="dialog-section"><h3 class="step-heading">Template details</h3><p class="step-note">{{ completeBrief ? 'Your brief is complete, so everything here is optional.' : 'Fill in what is highlighted. The rest is already set.' }}</p><details v-if="completeBrief"><summary>Template details (optional)</summary><ProjectIntake :project-type="newDraft.project_type" :model-value="newDraft.intake_answers || {}" optional @update:model-value="newDraft.intake_answers = $event" /></details><ProjectIntake v-else :project-type="newDraft.project_type" :model-value="newDraft.intake_answers || {}" @update:model-value="newDraft.intake_answers = $event" @ready="newIntakeReady = $event" @missing="newIntakeMissing = $event" /></section><section v-show="newStep === 'options'" class="dialog-section"><h3 class="step-heading">Extras and options</h3><p class="step-note">Nothing here is required. The defaults work.</p><div class="step-block"><h4 class="step-block-title">Reference images <span class="req">(optional)</span></h4><p class="muted small">Images that show the look you want. Reference art guides the look; final artwork is a separate media step.</p><div class="reference-drop" :class="{ over: referenceDragging }" data-testid="new-reference-drop" @dragover.prevent="referenceDragging = true" @dragleave="referenceDragging = false" @drop.prevent="dropReferences"><p>Drop images here, or</p><button type="button" class="btn" :disabled="newReferences.length >= MAX_REFERENCES" data-testid="new-reference-choose" @click="referenceInput?.click()">{{ newReferences.length ? 'Add more images' : 'Choose images' }}</button><input ref="referenceInput" type="file" accept="image/png,image/jpeg,image/webp,image/gif" multiple hidden data-testid="new-reference-file" @change="addReferences(($event.target as HTMLInputElement).files)" /><p class="muted small">PNG, JPEG, WebP or GIF, up to 10 MB each. {{ newReferences.length }} of {{ MAX_REFERENCES }} added. They upload when you save or submit.</p></div><p v-if="referenceNote" class="notice-warn small" role="alert" data-testid="new-reference-note">{{ referenceNote }}</p><ul v-if="newReferences.length" class="reference-list small" aria-label="Reference images to upload" data-testid="new-references"><li v-for="(file, index) in newReferences" :key="file.name + file.size"><span>{{ file.name }} <span class="muted">· {{ formatBytes(file.size) }}</span></span><button type="button" class="btn" :aria-label="`Remove ${file.name}`" @click="removeReference(index)">Remove</button></li></ul></div><details class="new-choices step-block" open><summary><span class="step-block-title">Planning options</span> <span class="muted small" data-testid="new-options-summary">{{ newOptionsSummary }}</span></summary><section class="planning-route-group" aria-label="Planning model">
<RoutePicker feature="coordinator" label="Coordinator" automatic="The app Coordinator and its own model" :model-value="newDraft.coordinator_agent && newDraft.coordinator_agent !== 'auto' && newDraft.coordinator_model ? { runtime: newDraft.coordinator_agent, model: newDraft.coordinator_model } : null" @update:model-value="c => { newDraft.coordinator_agent = c ? c.runtime : 'auto'; newDraft.coordinator_model = c ? c.model : '' }" />
<p class="planning-help">The Coordinator reviews the brief and checks the plan. Pick a membership model such as Claude Haiku if free models keep failing.</p>
<RoutePicker feature="planner" label="Planner" automatic="A task-matched membership planner; an invalid plan may retry on another allowed route" :model-value="newDraft.planner_agent !== 'auto' && newDraft.planner_model ? { runtime: newDraft.planner_agent, model: newDraft.planner_model } : null" @update:model-value="c => { newDraft.planner_agent = c ? c.runtime : 'auto'; newDraft.planner_model = c ? c.model : '' }" />
<p class="planning-help">Choose how the project plan is prepared. Story models are matched separately below.</p>
<p v-if="newDraft.planner_agent === 'auto'" class="planning-help">An invalid plan may retry on an approved stronger model. Paid API routes require separate approval.</p>
<nav class="planning-help-links" aria-label="Planning help">
<RouterLink to="/profile#models-providers">AI &amp; models</RouterLink>
<RouterLink to="/help?topic=project-consultant">Choosing a planner</RouterLink>
</nav>
</section>
<PlanningBiasSlider v-model="newDraft.planning_bias" /><label class="check parallel-toggle"><input v-model="parallelNew" type="checkbox" data-testid="parallel-new" /><span><strong>Build in parallel</strong> (faster). The planner splits the work into branches that can run at the same time and adds integration stories to bring them together. Off, the default, builds one story at a time in dependency order. Parallel needs a clean git repository as the working directory.</span></label><label>Working directory<AppSelect v-model="newDraft.working_dir" required aria-label="New project working directory"><option v-for="w in workdirs?.workdirs" :key="w.path" :value="w.path" :data-description="directoryDetailFor(w.path,w.branch,workdirs?.scratch_root)">{{ directoryLabel(w.path,workdirs?.scratch_root) }}</option></AppSelect></label><p v-if="newDraft.working_dir === workdirs?.scratch_root" class="muted small">A new private folder is created for this project. Every story shares it in order. Choose a repository folder instead if the work must be committed on a branch; that needs a branch grant.</p></details></section><section v-show="newStep === 'submit'" class="dialog-section"><h3 class="step-heading">Approve and submit</h3><p class="step-note">One approval starts planning. Nothing is built until you review the plan.</p><div class="step-block" data-testid="new-submit-summary"><h4 class="step-block-title">What happens next</h4><dl class="step-facts"><div><dt>Coordinator</dt><dd>{{ newCoordinator.text }}<span v-if="!newCoordinator.ready" class="muted small"> · install it in Agent tools</span></dd></div><div><dt>Planner</dt><dd>{{ newDraft.planner_agent !== 'auto' && newDraft.planner_model ? `${agentLabel(newDraft.planner_agent)} · ${newDraft.planner_model}` : 'Automatic' }}</dd></div><div><dt>You get</dt><dd>An editable map of stories to review. You can also save a draft first.</dd></div><div><dt>Notification</dt><dd>{{ profile?.discord_linked && profile.preferences.notify_plans ? 'A Discord message when the plan is ready.' : 'Link Discord in Profile to be told when the plan is ready.' }}</dd></div></dl></div><div class="step-block" :class="{ needs: !newCoordination }"><h4 class="step-block-title">Your approval</h4><div class="step-checks"><label class="check"><input v-model="newCoordination" type="checkbox" /><span><strong>Start planning.</strong><span class="check-detail">I approve {{ newCoordinator.name }} coordination and enabled recovery routes. This starts planning only.</span></span></label><label class="check"><input v-model="newApiPlanning" type="checkbox" data-testid="new-api-planning" /><span><strong>Allow paid API planning</strong> <span class="req">(optional)</span><span class="check-detail">I separately approve API planning charges for the selected planner and enabled recovery routes. Leave unchecked for memberships and reviewed free models.</span></span></label></div></div><div v-if="newMissing.length" class="missing small" role="status" data-testid="new-missing"><strong>Still needed to submit:</strong><ul><li v-for="m in newMissing" :key="m.text"><button v-if="m.step !== newStep" type="button" class="link" @click="newStep = m.step">{{ m.text }}</button><template v-else>{{ m.text }}</template></li></ul></div></section><p v-if="error" class="notice-warn" role="alert">{{ error }}</p><div class="dialog-actions"><button type="button" class="btn" @click="newDialog = false">Cancel</button><button type="button" class="btn" :disabled="busy" @click="create(false)">Save draft</button><span class="spacer" /><button v-if="newStepIndex > 0" type="button" class="btn" data-testid="new-back" @click="moveNewStep(-1)">Back</button><button v-if="nextNewStep" type="button" class="btn primary" data-testid="new-next" @click="moveNewStep(1)">Next: {{ nextNewStep.title }}</button><button v-show="!nextNewStep" class="btn primary" :disabled="busy || !!newMissing.length">{{ submitting ? `Submitting to ${newCoordinator.name}…` : `Submit to ${newCoordinator.name}` }}</button></div></form></ModalShell>
    <ProjectReviewDialog v-if="confirmation && project" v-model:coordination="coordination" v-model:paid-planner="paidPlanner" v-model:paid-work="paidWork" v-model:fresh="planFresh"
      :mode="confirmation" :project-id="project.id" :revision="project.revision" :title="draft.title" :working-dir="draft.working_dir" :planning-bias="draft.planning_bias"
      :planner-agent="draft.planner_agent" :planner-model="draft.planner_model" :dispatch-mode="draft.dispatch_mode" :delegator="draft.coordinator_agent && draft.coordinator_agent !== 'auto' && draft.coordinator_model ? agentLabel(draft.coordinator_agent) : delegator?.delegator ? agentLabel(delegator.delegator) : ''"
      :stories="stories" :titles="nodeTitles" :repository="draft.repository" :needs-paid-work="needsPaidWork" :standards-check="project.standards_check" :fixed="standardsFixed" :error="error" :busy="busy" @close="confirmation = null; standardsFixed = []" @confirm="confirmAction" @fix="fixStandards" />
    <ModalShell class="project-dialog" v-if="accepting" labelledby="accept-handoff-title" @close="accepting = null"><form @submit.prevent="accept"><h2 id="accept-handoff-title">{{ integrationReview ? 'Confirm prerequisite integration' : 'Accept story handoff' }}</h2><p><strong>{{ accepting.title }}</strong></p><p class="muted">Verify its definition of done in the task and review artifacts/checks. Edit the summary below into the context the next agent should receive.</p><p v-if="integrationReview" class="notice-warn">Resolve the prerequisite changes in this story workspace, then verify the integrated files. Confirming this records your decision; the story remains Failed until you explicitly retry it and review its result.</p><RouterLink :to="`/tasks?card=${accepting.card_id}`">Open task and run evidence</RouterLink><p v-if="project?.workspaces[accepting.node_key]" class="notice-warn">Review the story branch {{ project.workspaces[accepting.node_key]?.branch }}. Review and select each changed file below, or commit your reviewed changes locally before acceptance. Dependent stories receive the accepted commits. Nothing is merged into the source repository.</p><div v-if="artifact?.files.length" class="choices"><h3>Files for this local snapshot</h3><p class="small muted">Select only after reviewing these changes. Untracked file contents must be checked in the workspace; the diff below covers tracked files. Every changed file must be selected or committed/reverted outside MCD.</p><label v-for="file in artifact.files" :key="file" class="check"><input v-model="selectedFiles" type="checkbox" :value="file" />{{ file }}</label><details><summary>Review tracked changes</summary><pre>{{ artifact.diff || 'No tracked diff. Inspect the new files in the workspace.' }}</pre></details></div><section v-if="artifact?.output"><h3>Proposed Markdown document</h3><p class="workspace-path">{{ artifact.output.path }}</p><pre class="output-preview">{{ artifact.output.markdown }}</pre><label class="check"><input v-model="outputReviewed" type="checkbox" />I reviewed this document against the story’s definition of done.</label></section><label>Verified handoff<textarea v-model="handoff" class="input" rows="8" required maxlength="12000" placeholder="Changes and paths, checks/results, decisions, remaining risks and next steps" /></label><p v-if="error" class="notice-warn" role="alert">{{ error }}</p><div class="dialog-actions"><button type="button" class="btn" @click="accepting = null">Keep in review</button><button class="btn primary" :disabled="busy || !handoff.trim() || !artifact || (!!artifact.output && !outputReviewed)">{{ integrationReview ? 'Confirm integration' : 'Accept handoff' }}</button></div></form></ModalShell>
    <ModalShell class="project-dialog" v-if="retierDialog" labelledby="retier-title" @close="retierDialog = false">
      <form @submit.prevent="retierProject">
        <h2 id="retier-title">Use lower-cost models</h2>
        <p><strong>{{ retierableTasks.length }} unstarted Claude or Codex stories</strong> in this paused revision will be amended.</p>
        <div class="review-stories">
          <article><strong>Claude Haiku 5.5</strong><p>Replaces the current Claude model on eligible queued stories.</p></article>
          <article><strong>Codex GPT-6 Luna</strong><p>Replaces the current Codex model on eligible queued stories.</p></article>
        </div>
        <p class="notice-warn">Running, completed, review, failed and human stories are unchanged. Scope, dependencies, workspaces, security gates, publication gates and required human decisions remain unchanged. Resume dispatch separately after reviewing this amendment.</p>
        <label class="check"><input v-model="retierAcknowledged" type="checkbox" />I approve these lower-cost routes for the listed unstarted stories in this revision.</label>
        <p v-if="error" class="notice-warn" role="alert">{{ error }}</p>
        <div class="dialog-actions"><button type="button" class="btn" @click="retierDialog = false">Keep paused</button><button class="btn primary" :disabled="busy || !retierAcknowledged">Apply model change</button></div>
      </form>
    </ModalShell>
    <ModalShell class="project-dialog" v-if="repairing" labelledby="repair-execution-title" @close="repairing = null">
      <form @submit.prevent="repairExecution">
        <h2 id="repair-execution-title">Repair unfinished execution story</h2>
        <p><strong>#{{ repairing.card_id }} {{ repairing.title }}</strong></p>
        <p>{{ repairing.incomplete_reason }}</p>
        <p>The read-only result remains in run history but will not be accepted. MCD will retry the same scope and definition of done in <strong>Edit workspace</strong> mode on the approved lower-cost primary route shown in the project map.</p>
        <p class="notice-warn">This expands this story from inspection to local workspace execution. Dependencies, workspace, human decisions, security gates and publication gates remain unchanged. The project stays paused until you resume it separately.</p>
        <label class="check"><input v-model="repairAcknowledged" type="checkbox" />I approve repairing this inconsistent assignment and retrying its existing scope as an execution task.</label>
        <p v-if="error" class="notice-warn" role="alert">{{ error }}</p>
        <div class="dialog-actions"><button type="button" class="btn" @click="repairing = null">Keep in review</button><button class="btn primary" :disabled="busy || !repairAcknowledged">Repair &amp; queue retry</button></div>
      </form>
    </ModalShell>
  </section>
</template>
<style scoped>
.planning-route-group { display: grid; gap: var(--gap); margin-top: var(--gap); padding: var(--gap); border: 1px solid var(--surface-border); border-radius: var(--surface-radius); background: var(--agent-glass); }
.planning-route-group > label { margin: 0; color: var(--text); font-weight: var(--font-weight-strong); }
.planning-help { margin: 0; font-size: var(--font-size-sm); color: var(--text-muted); line-height: var(--line-height); }
.planning-help-links { display: flex; flex-wrap: wrap; gap: var(--gap-sm) var(--gap-lg); padding-top: var(--gap-sm); border-top: 1px solid var(--surface-border); font-size: var(--font-size-sm); line-height: var(--line-height); }


.welcome ol { list-style: none; counter-reset: step; display: grid; grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr)); gap: var(--gap-sm); margin: var(--gap) 0; padding: 0; }
.welcome ol li { counter-increment: step; display: grid; gap: var(--gap-xs); padding: var(--gap); border: 1px solid var(--surface-border); border-radius: var(--radius); background: var(--panel); font-size: var(--font-size-sm); }
.welcome ol li::before { content: counter(step); display: grid; place-items: center; width: 1.5rem; height: 1.5rem; border-radius: 50%; background: var(--accent-soft); color: var(--accent); font-weight: var(--font-weight-strong); }
.output-preview { white-space: pre-wrap; overflow-wrap: anywhere; max-height: 24rem; overflow: auto; padding: var(--gap); border: 1px solid var(--surface-border); border-radius: var(--radius); }

.project-dialog :deep(.modal-panel) { padding: var(--gap-lg); }
/* Project progress: where it stands and the one next action. Everything else is under More in the heading. */
.project-path { display: grid; gap: var(--gap); }
.path-next { display: flex; align-items: center; justify-content: space-between; gap: var(--gap); flex-wrap: wrap; }
.path-next p { margin: 0; flex: 1 1 16rem; }
.header-more { position: relative; }
.header-more > summary { list-style: none; cursor: pointer; }
.header-more > summary::-webkit-details-marker { display: none; }
.header-more .more-list { position: absolute; right: 0; z-index: 5; display: grid; gap: var(--gap-xs); min-width: 14rem; margin-top: var(--gap-xs); padding: var(--gap-sm); border: 1px solid var(--surface-border); border-radius: var(--radius); background: var(--panel-raised); box-shadow: var(--shadow); }
.header-more .more-list .btn { justify-content: flex-start; width: 100%; }
/* Story editor: fields grouped by question, with what a story still needs before submission marked in place. */
.node-editor .editor-group { margin: var(--gap-lg) 0 0; padding-top: var(--gap-sm); border-top: 1px solid var(--surface-border); color: var(--text); font-size: var(--font-size-sm); font-weight: var(--font-weight-strong); text-transform: uppercase; letter-spacing: 0.04em; }
.node-editor fieldset > .editor-group:first-child { margin-top: var(--gap-sm); padding-top: 0; border-top: 0; }
.node-editor .editor-group + label, .node-editor .editor-group + .form-grid, .node-editor .editor-group + .choices { margin-top: var(--gap-sm); }
.node-editor .needs-you { padding-left: var(--gap-sm); border-left: 3px solid var(--warn); }
.node-editor .req-note { color: var(--warn); }
.node-editor .field-hint { line-height: var(--line-height); }
.story-gaps { margin-top: var(--gap); white-space: normal; }
.story-gaps ul { margin: var(--gap-xs) 0 0; padding-left: var(--gap-lg); }
.story-gaps .link { padding: 0; border: 0; background: none; color: var(--accent); font: inherit; text-decoration: underline; cursor: pointer; }
.map-node .node-gap { color: var(--warn); font-weight: var(--font-weight-strong); }
/* Stories & runs: grouped by what needs the person, with a status chip and one main action per row. */
.work-summary { margin: var(--gap-sm) 0 0; font-weight: var(--font-weight-strong); }
.work-help { margin-top: var(--gap-sm); }
.work-help p { margin: var(--gap-xs) 0 0; }
.work-group { margin-top: var(--gap-lg); }
.work-group-title { margin: 0; font-size: var(--font-size); font-weight: var(--font-weight-strong); }
.work-needs > .work-group-title, .work-planning-failed > .work-group-title { color: var(--warn); }
.work-row { align-items: flex-start; margin-top: var(--gap-sm); }
.work-main { display: grid; gap: var(--gap-xs); min-width: 0; flex: 1 1 18rem; justify-items: start; }
.work-row h4 { margin: 0; font-size: var(--font-size); }
.work-reason { margin: 0; color: var(--warn); overflow-wrap: anywhere; }
.status-chip { display: inline-flex; align-items: center; gap: var(--gap-xs); padding: 0 var(--gap-sm); border: 1px solid var(--status-color, var(--surface-border)); border-radius: var(--radius-pill); background: color-mix(in srgb, var(--status-color, transparent) 12%, transparent); font-size: var(--font-size-xs); font-weight: var(--font-weight-strong); line-height: 1.6; }
.work-actions { justify-content: flex-end; }
.more-actions { position: relative; }
.more-actions > summary { list-style: none; cursor: pointer; padding: 0 var(--gap); }
.more-actions > summary::-webkit-details-marker { display: none; }
.more-actions .more-list { display: grid; gap: var(--gap-xs); margin-top: var(--gap-xs); }
/* New project wizard: one step at a time. A step or field that still needs the person is highlighted; what the template filled is not. */
.new-project .new-steps { margin-top: var(--gap); }
.new-project .dialog-section { margin-top: var(--gap-lg); }
.new-project .dialog-section > h3 { margin: 0; font-size: var(--font-size-lg); }
.new-project .dialog-section > p { margin: var(--gap-sm) 0 0; }
.new-project .dialog-section > .step-note { margin: var(--gap-xs) 0 0; }
.new-project .step-block > label, .new-project .step-block > div.needs-you, .new-project .step-block > .check { margin-top: var(--gap); }
.new-project .step-block > .step-block-title + label { margin-top: var(--gap-sm); }
.new-project .step-block .plain { margin-top: var(--gap-sm); }
.new-project .new-choices.step-block > summary { margin-top: 0; padding: 0; }
.new-project .needs-you { padding-left: var(--gap-sm); border-left: 3px solid var(--warn); }
.new-project div.needs-you { margin-top: var(--gap); }
.new-project .spacer { flex: 1; }
.new-project .link { padding: 0; border: 0; background: none; color: var(--accent); font: inherit; text-decoration: underline; cursor: pointer; }
.new-project .req { color: var(--text-muted); font-weight: var(--font-weight); }
.new-project .import-row { display: grid; gap: var(--gap-xs); margin-top: var(--gap); justify-items: start; }
.new-project .import-row p { margin: 0; }
.new-project .import-row :deep(.intake) { margin: 0; }
.new-project .reference-drop { display: grid; justify-items: center; gap: var(--gap-xs); margin-top: var(--gap-sm); padding: var(--gap); border: 2px dashed var(--surface-border); border-radius: var(--radius); text-align: center; }
.new-project .reference-drop.over { border-color: var(--accent); background: var(--accent-soft); }
.new-project .reference-drop p { margin: 0; }
.new-project .reference-list { list-style: none; display: grid; gap: var(--gap-xs); margin: var(--gap-sm) 0 0; padding: 0; }
.new-project .reference-list li { display: flex; align-items: center; justify-content: space-between; gap: var(--gap); overflow-wrap: anywhere; }
.new-project .new-choices > summary { display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--gap-xs) var(--gap-sm); margin-top: var(--gap); }
.new-project .missing { margin-top: var(--gap); padding: var(--gap-sm) var(--gap); border-left: 3px solid var(--warn); border-radius: var(--radius); background: var(--warn-soft); }
.new-project .missing ul { margin: var(--gap-xs) 0 0; padding-left: var(--gap-lg); }
.project-dialog h2 { font-size: var(--font-size-xl); }
.project-dialog p { line-height: var(--line-height); }
.project-dialog .dialog-actions { padding-top: var(--gap-lg); border-top: 1px solid var(--glass-border); }
@media (max-width: 600px) {
  .project-dialog :deep(.modal-panel) { padding: var(--gap); }
}
.project-main > * + .card, .project-main > .card + * { margin-top: var(--gap); }

.page-header,.project-heading,.actions,.map-toolbar,.editor-title,.work-row,.dialog-actions{display:flex;align-items:center;justify-content:space-between;gap:var(--gap);flex-wrap:wrap}.page-header p{margin-bottom:0}.project-layout{display:grid;grid-template-columns:var(--project-library-width) minmax(0,1fr);gap:var(--gap-lg);margin-top:var(--gap-lg);align-items:start}.project-index{position:sticky;top:var(--gap)}h2{font-size:var(--font-size-lg);margin:0 0 var(--gap)}h3{font-size:var(--font-size);margin:0 0 var(--gap-sm)}.project-link{display:grid;gap:var(--gap-xs);width:100%;text-align:left;padding:var(--gap);margin-bottom:var(--gap-sm);background:transparent;color:var(--text);border:1px solid var(--surface-border);border-radius:var(--radius);cursor:pointer;font:inherit;overflow-wrap:anywhere}.project-link.selected{background:var(--nav-active);border-color:var(--accent)}.project-link small,.node-top,.map-node small{color:var(--text-muted);font-size:var(--font-size-xs)}.project-main{min-width:0}.project-heading{flex-direction:row;background:var(--agent-glass)}.eyebrow{color:var(--accent);font-size:var(--font-size-xs);letter-spacing:var(--eyebrow-spacing)}.project-heading h2{margin-top:var(--gap-sm)}.status-label,.dirty{font-size:var(--font-size-xs);color:var(--accent)}.planning-label{display:inline-block;padding:var(--gap-xs) var(--gap-sm);border-radius:var(--radius-pill);background:var(--accent-soft);font-size:var(--font-size-sm);font-weight:var(--font-weight-strong)}.dirty{margin-left:var(--gap);color:var(--warn)}.tabs{display:flex;gap:var(--gap-sm);margin:var(--gap) 0;flex-wrap:wrap}.tabs .active{border-color:var(--accent);background:var(--accent-soft)}.brief-panel{margin-bottom:var(--gap)}summary{cursor:pointer;color:var(--text);padding:var(--gap-sm) 0}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--gap)}.full{grid-column:1/-1}label{display:grid;gap:var(--gap-sm);color:var(--text-muted);font-size:var(--font-size-sm);margin-top:var(--gap)}textarea{resize:vertical}.map-layout{display:grid;grid-template-columns:minmax(0,1fr) var(--project-editor-width);gap:var(--gap)}.map-panel{min-width:0;padding:var(--gap)}.map-legend{margin:var(--gap-sm) 0}.map-scroll{overflow:auto;max-height:var(--project-map-height);min-height:var(--project-map-min-height);border:1px solid var(--surface-border);border-radius:var(--radius);background:var(--glass-bg);overscroll-behavior:contain}.map-canvas{position:relative;transform-origin:top left;background-image:radial-gradient(var(--surface-border) 1px,transparent 1px);background-size:var(--project-grid-size) var(--project-grid-size)}.connections{position:absolute;inset:0;pointer-events:none;overflow:visible}.connections path{fill:none;stroke:var(--accent);stroke-width:2;opacity:.6}.connections marker path{fill:var(--accent);stroke:none}.connections .dependency-edge{stroke:var(--brand-to);stroke-dasharray:6 5;opacity:.8}.map-node{position:absolute;display:grid;gap:var(--gap-xs);width:var(--project-node-width);height:var(--project-node-height);text-align:left;padding:var(--gap);color:var(--text);border:1px solid var(--surface-border);border-radius:var(--surface-radius);background:var(--agent-glass);box-shadow:var(--surface-shadow);font:inherit;cursor:grab;touch-action:none}.map-node.phase{background:var(--card-glass);border-left:var(--nav-indicator-width) solid var(--brand-to)}.map-node.selected{border-color:var(--accent);background:var(--agent-glass-selected)}.map-node strong{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:var(--font-size-sm);line-height:var(--line-height)}.map-node small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.node-top{display:flex;justify-content:space-between;gap:var(--gap-xs)}.map-empty{position:absolute;top:var(--project-empty-top);left:var(--gap-lg);max-width:var(--project-editor-width);color:var(--text-muted)}.human-action{display:grid;gap:var(--gap-sm);margin:var(--gap-sm) 0;padding:var(--gap-sm);border-left:3px solid var(--accent);background:var(--accent-soft)}.human-action p{margin:0}.human-action .actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--gap-sm)}.node-editor{min-width:0;max-height:var(--project-editor-height);overflow:auto;position:sticky;top:var(--gap)}fieldset{border:0;padding:0;margin:0;min-width:0}.check{display:flex;align-items:flex-start;gap:var(--gap-sm)}.check input{margin-top:var(--gap-xs);flex-shrink:0;accent-color:var(--accent)}.choices{margin-top:var(--gap)}.choices>span{color:var(--text-muted);font-size:var(--font-size-sm)}.welcome{line-height:var(--line-height)}.welcome h2{margin-top:var(--gap)}.welcome ol{list-style:decimal;padding-left:var(--gap-lg)}.welcome li{margin:var(--gap-sm) 0}.memory-entry,.work-row{border-top:1px solid var(--surface-border);padding:var(--gap) 0;margin-top:var(--gap)}.memory-entry header{display:grid;gap:var(--gap-xs)}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:var(--font-size-sm);line-height:var(--line-height)}.review-stories{max-height:var(--project-review-height);overflow:auto}.review-stories article{border-top:1px solid var(--surface-border);padding:var(--gap-sm) 0}.review-stories p{font-size:var(--font-size-sm);margin:var(--gap-xs) 0}.dialog-actions{justify-content:flex-end;margin-top:var(--gap-lg)}.work-row h3{margin:var(--gap-xs) 0}.route-choice{display:grid;gap:var(--gap-sm);margin:var(--gap-sm) 0;padding:var(--gap-sm);border:1px solid var(--surface-border);border-radius:var(--radius)}.workspace-path{display:block;overflow-wrap:anywhere}.submission-note{margin-top:var(--gap-lg);font-size:var(--font-size-sm)}.small{font-size:var(--font-size-xs)}
@media(max-width:1200px){.map-layout{grid-template-columns:1fr}.node-editor{position:static;max-height:none}.project-layout{grid-template-columns:var(--project-library-small) minmax(0,1fr)}}
@media(max-width:760px){.project-layout{grid-template-columns:1fr}.project-index{position:static}.project-index .project-link{display:inline-grid;width:var(--project-library-small);margin-right:var(--gap-sm)}.project-index{max-height:var(--project-phone-library-height);overflow:auto}.form-grid{grid-template-columns:1fr}.project-heading .actions{width:100%}.map-scroll{max-height:var(--project-phone-map-height)}.map-toolbar .btn{font-size:var(--font-size-xs)}}
</style>

<style scoped>
.live-project{margin-top:var(--gap);background:var(--card-glass)}.live-summary{display:flex;align-items:center;justify-content:space-between;gap:var(--gap);flex-wrap:wrap}.project-bubble{display:flex;align-items:center;gap:var(--gap-sm);flex-wrap:wrap;padding:var(--gap-sm) var(--gap);border:1px solid var(--status-color,var(--surface-border));border-radius:var(--surface-radius);background:color-mix(in srgb,var(--status-color,var(--accent)) 12%,transparent)}.live-project progress{width:100%;height:8px;margin-top:var(--gap);accent-color:var(--ok)}.status-running,.status-active,.status-planning,.status-dispatching{--status-color:var(--accent)}.status-review,.status-approval,.status-human,.status-paused{--status-color:var(--warn)}.status-done,.status-complete{--status-color:var(--ok)}.status-failed,.status-planning_failed{--status-color:var(--danger)}.status-queued{--status-color:var(--brand-to)}.status-blocked,.status-backlog,.status-draft{--status-color:var(--text-muted)}.status-dot{display:inline-block;width:9px;height:9px;flex-shrink:0;border-radius:50%;background:var(--status-color,var(--text-muted))}.status-legend{display:flex;flex-wrap:wrap;gap:var(--gap);margin:var(--gap) 0;color:var(--text-muted)}.status-legend span,.node-live-status{display:flex;align-items:center;gap:var(--gap-sm)}.map-node{border-left:4px solid var(--status-color,var(--surface-border));background:linear-gradient(color-mix(in srgb,var(--status-color,var(--accent)) 11%,transparent),color-mix(in srgb,var(--status-color,var(--accent)) 4%,transparent)),var(--agent-glass)}.map-node.phase{border-left-color:var(--status-color,var(--brand-to))}.map-node .node-top>span:last-child{color:var(--status-color,var(--text-muted))}.project-link{border-left:3px solid var(--status-color,var(--surface-border))}.node-live-status{font-size:var(--font-size-sm);flex-wrap:wrap}.node-live-status a{margin-left:auto}
.project-link.opening small { color: var(--accent); }
.project-link.opening small::before { content: ''; display: inline-block; width: 0.6rem; height: 0.6rem; margin-right: 0.35rem; border-radius: 50%; border: 2px solid var(--accent); border-right-color: transparent; vertical-align: -0.05rem; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .project-link.opening small::before { animation: none; } }
</style>
