// Development-only synthetic project for the progress line and the Review & submit steps. No real API, planner, run or provider.
// Add ?state=draft|planning|planning_failed|review|active|paused|complete to see each stage (default: review).
import { createApp, h } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import ProjectsView from '../../src/views/ProjectsView.vue'
import { arrange, emptyProject, newNode } from '../../src/lib/projects'
import '../../src/styles/main.css'

const state = new URLSearchParams(location.search).get('state') || 'review'
const planned = !['draft', 'planning', 'planning_failed'].includes(state)
const nodes = planned ? arrange([
  { ...newNode('phase', 0), key: 'ph', title: 'Write the book' },
  { ...newNode('story', 1, 'ph'), key: 's0', title: 'Draft the outline', description: 'List the chapters and one line on each.', acceptance: 'outline.md exists with at least five chapters.', scope: 'Only outline.md. No chapter text.' },
  { ...newNode('story', 2, 'ph'), key: 's1', title: 'Write chapter one', description: 'Write the first chapter from the outline.', acceptance: 'chapter-1.md exists and follows the outline.', scope: '', depends_on: ['s0'] },
]) : []
const project = { model_lock: false, id: 1, document: { ...emptyProject('/fixture/scratch/project-1'), title: 'Synthetic illustrated book', brief: 'A synthetic brief.', nodes }, revision: 1, state,
  approved_revision: ['active', 'paused', 'complete'].includes(state) ? 1 : null, can_resume_plan: false, pipeline: null, error: null, updated_at: 1,
  standards_check: state === 'review' ? { source: 'starter', problems: ['s1: risk low is below the standards minimum medium for area content'], areas: ['content'], fixable: 1 } : null,
  handoff_approval: { mode: 'manual', manifest_hash: 'b'.repeat(64), eligible: [], excluded: [] }, tasks: [], memory: [], workspaces: {}, artifacts: {} }
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
window.fetch = async (input, init) => {
  const url = new URL(String(input), location.origin)
  if (init?.method && init.method !== 'GET') return json({ detail: 'Fixture only: nothing is saved, planned or submitted.' }, 403)
  switch (url.pathname) {
    case '/api/projects': return json({ projects: [{ id: 1, title: project.document.title, state, revision: 1, updated_at: 1 }] })
    case '/api/projects/1': return json(project)
    case '/api/media/project/1': return json({ available: false })
    // A synthetic packet so the Project packet section can be checked in the Workspace tab.
    case '/api/projects/1/packet': return json({ folder: '/fixture/packets/project-1', start_here: '# START HERE\n\nSynthetic packet for the fixture project.\nRead PROJECT.md, then STORIES.md.', manifest: {
      schema: 'fixture', generator: { product: 'Fixture', version: '0.0.0' }, freshness: { generated_at: 1790000000, state: 'current', reasons: [] },
      workspace: { path: '/fixture/scratch', branch: null, head: null }, living_docs: { path: 'docs/project', files: [] },
      documents: [{ path: 'START-HERE.md', purpose: 'Where to begin and what to read first.', bytes: 1420, truncated: false }, { path: 'PROJECT.md', purpose: 'The brief, constraints and current state.', bytes: 5210, truncated: false }, { path: 'STORIES.md', purpose: 'Every story with its scope and definition of done.', bytes: 18400, truncated: true }],
      assets: [{ kind: 'reference', path: 'refs/one.png' }, { kind: 'reference', path: 'refs/two.png' }, { kind: 'slot', slot: 'header', published: false }], limits: { source_map: '120 files mapped, none omitted', omitted_files: 0 } } })
    case '/api/workdirs': return json({ workdirs: [{ path: '/fixture/scratch', branch: null }], scratch_root: '/fixture/scratch' })
    case '/api/agents': return json({ agents: [{ id: 'claude', name: 'Claude Code', available: true, default_model: null }, { id: 'codex', name: 'Codex', available: true, default_model: null }] })
    case '/api/profile': return json({ discord_linked: false, preferences: { planning_bias: 50, notify_plans: false, working_dir: '/fixture/scratch' } })
    case '/api/roles': return json({ delegator: 'hermes', revision: 'f'.repeat(64) })
    default: return json({ detail: 'Fixture only: this route has no synthetic data.' }, 404)
  }
}
const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/:all(.*)*', component: { render: () => null } }] })
void router.push('/projects?project=1').then(() => createApp({ render: () => h('main', { style: 'max-width:1440px;margin:auto;padding:24px' }, [
  h('p', { class: 'muted small' }, `Isolated UI fixture. One synthetic project in state "${state}"; nothing is saved, planned or submitted.`),
  h('button', { type: 'button', class: 'btn', onClick: () => { document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light' } }, 'Toggle light/dark preview'),
  h(ProjectsView),
]) }).use(createPinia()).use(router).mount('#app'))
