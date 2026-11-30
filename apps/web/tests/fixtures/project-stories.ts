// Development-only synthetic projects: an active one for the Stories & runs list, and (with ?project=2) a plan in review for the story editor.
// No real API, run, model or provider.
import { createApp, h } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import ProjectsView from '../../src/views/ProjectsView.vue'
import { arrange, emptyProject, newNode } from '../../src/lib/projects'
import '../../src/styles/main.css'

const titles = ['Draft the outline', 'Write chapter one', 'Illustrate chapter one', 'Choose the cover', 'Assemble the book', 'Proofread', 'Publish preview']
const nodes = arrange(titles.map((title, i) => ({ ...newNode('story', i), key: `s${i}`, title, assignee: i === 3 ? 'human' : 'codex', depends_on: i ? [`s${i - 1}`] : [] })))
const story = { role: 'story', revision: 1, agent: 'codex', model: 'synthetic-model', working_dir: '/fixture/scratch/project-1' }
const tasks = [
  { ...story, card_id: 11, node_key: 's0', title: titles[0], column: 'done', run_id: 1, run_stage: 'succeeded' },
  { ...story, card_id: 12, node_key: 's1', title: titles[1], column: 'review', run_id: 2, run_stage: 'succeeded' },
  { ...story, card_id: 13, node_key: 's2', title: titles[2], column: 'failed', run_id: 3, run_stage: 'failed', incomplete_reason: 'Two of five illustrations were not produced.', retry_routes: [{ agent: 'claude', model: 'synthetic-backup' }] },
  { ...story, card_id: 14, node_key: 's3', title: titles[3], column: 'backlog', agent: undefined, model: undefined },
  { ...story, card_id: 15, node_key: 's4', title: titles[4], column: 'running', run_id: 4, run_stage: 'running' },
  { ...story, card_id: 16, node_key: 's5', title: titles[5], column: 'queued', blocked_by: [15] },
  { ...story, card_id: 17, node_key: 's6', title: titles[6], column: 'queued', blocked_by: [16] },
  { ...story, card_id: 9, node_key: 'plan', role: 'planning', title: 'Plan the book', column: 'done', run_id: 0, run_stage: 'succeeded' },
  { ...story, card_id: 8, node_key: 's1', title: 'Write chapter one (first plan)', column: 'failed', superseded: true },
]
const project = { model_lock: false, id: 1, document: { ...emptyProject('/fixture/scratch/project-1'), title: 'Synthetic illustrated book', brief: 'A synthetic brief.', nodes }, revision: 1, state: 'active', approved_revision: 1, pipeline: null, error: null, updated_at: 1,
  handoff_approval: { mode: 'manual', manifest_hash: 'b'.repeat(64), eligible: [], excluded: [] }, tasks, memory: [], workspaces: {}, artifacts: {} }
// A plan still being edited: one complete story, one missing its definition of done and scope, one new and empty.
const planNodes = arrange([
  { ...newNode('phase', 0), key: 'ph', title: 'Write the book' },
  { ...newNode('story', 1, 'ph'), key: 'p0', title: 'Draft the outline', description: 'List the chapters and one line on each.', acceptance: 'outline.md exists with at least five chapters.', scope: 'Only outline.md. No chapter text.' },
  { ...newNode('story', 2, 'ph'), key: 'p1', title: 'Write chapter one', description: 'Write the first chapter from the outline.', depends_on: ['p0'] },
  { ...newNode('story', 3, 'ph'), key: 'p2', title: '' },
])
const plan = { ...project, id: 2, state: 'review', approved_revision: null, tasks: [], document: { ...project.document, title: 'Synthetic plan in review', nodes: planNodes } }
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
window.fetch = async (input, init) => {
  const url = new URL(String(input), location.origin)
  if (init?.method && init.method !== 'GET') return json({ detail: 'Fixture only: nothing is retried, accepted or sent.' }, 403)
  switch (url.pathname) {
    case '/api/projects': return json({ projects: [{ id: 1, title: project.document.title, state: 'active', revision: 1, updated_at: 1 }, { id: 2, title: plan.document.title, state: 'review', revision: 1, updated_at: 1 }] })
    case '/api/projects/1': return json(project)
    case '/api/projects/2': return json(plan)
    case '/api/media/project/1': case '/api/media/project/2': return json({ available: false })
    case '/api/workdirs': return json({ workdirs: [{ path: '/fixture/scratch', branch: null }], scratch_root: '/fixture/scratch' })
    case '/api/agents': return json({ agents: [{ id: 'claude', name: 'Claude Code', available: true, default_model: null }, { id: 'codex', name: 'Codex', available: true, default_model: null }] })
    case '/api/profile': return json({ discord_linked: false, preferences: { planning_bias: 50, notify_plans: false, working_dir: '/fixture/scratch' } })
    case '/api/roles': return json({ delegator: 'hermes', revision: 'f'.repeat(64) })
    default: return json({ detail: 'Fixture only: this route has no synthetic data.' }, 404)
  }
}
const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/:all(.*)*', component: { render: () => null } }] })
void router.push(new URLSearchParams(location.search).get('project') === '2' ? '/projects?project=2' : '/projects?project=1&view=work').then(() => createApp({ render: () => h('main', { style: 'max-width:1440px;margin:auto;padding:24px' }, [
  h('p', { class: 'muted small' }, 'Isolated UI fixture. One synthetic project; nothing is retried, accepted or sent.'),
  h('button', { type: 'button', class: 'btn', onClick: () => { document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light' } }, 'Toggle light/dark preview'),
  h(ProjectsView),
]) }).use(createPinia()).use(router).mount('#app'))
