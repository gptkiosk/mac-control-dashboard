// Development-only synthetic Projects page for the New project wizard. No real API, planner, model or provider.
import { createApp, h } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import ProjectsView from '../../src/views/ProjectsView.vue'
import '../../src/styles/main.css'

const types = [
  { id: 'episode', label: 'Illustrated serial episode', summary: 'One serialized episode with a fixed story arc, a factual build story and an illustration style with a colour dial.', failure_points: [], human_signoffs: [], visual_checks: '', local: true },
  { id: 'local-website', label: 'Local website (illustrated site reviewed on this host)', summary: 'Create an illustrated static website and review it in an isolated preview on this computer.', failure_points: [], human_signoffs: [], visual_checks: '' },
  { id: 'other', label: 'Other', summary: 'Nothing fits exactly. The plan says which type it resembles and which gates it keeps.', failure_points: [], human_signoffs: [], visual_checks: '' },
]
const intake: Record<string, unknown[]> = {
  episode: [
    { id: 'build_story', label: 'Build story and real facts', prompt: 'The real build story, commits, bugs, versions, lessons and central analogy for this episode.', required: true },
    { id: 'personal_beat', label: 'Personal and household beat', prompt: 'The real household moment for the cold open and mirror (first names only; note anything not to dramatize).', required: true },
    { id: 'episode', label: 'Episode number', prompt: 'Which episode of the series this is.', type: 'integer', min: 1, max: 200, default: 3, required: false },
    { id: 'step', label: 'Basement step', prompt: 'How far down the thirteen-step arc this episode sits.', type: 'integer', min: 1, max: 13, default: 10, required: false },
    { id: 'dial', label: 'Illustration color dial', prompt: 'How much colour the illustrations carry.', type: 'choice', options: ['monochrome', 'flicker (one small bloom of color)', 'pastel'], default: 'flicker (one small bloom of color)', required: false },
    { id: 'art', label: 'Art source', prompt: 'Where the pictures are made. A generator makes candidates after you approve the spend; the others give you prompts to run yourself.', type: 'choice', options: ['Generator in Media studio', 'Prompts for tool A', 'Prompts for tool B', 'existing images only'], default: 'Generator in Media studio', required: false },
    { id: 'header', label: 'Header picture', prompt: 'Reuse the default banner or make a new 2:1 header.', type: 'choice', options: ['reuse default banner', 'new 2:1 header'], default: 'reuse default banner', required: false },
    { id: 'inline', label: 'Inline pictures', prompt: 'How many illustrations sit in the text.', type: 'integer', min: 1, max: 4, default: 1, required: false },
    { id: 'audience', label: 'Who is it for?', prompt: 'Who will read it?', required: false },
  ],
  'local-website': [
    { id: 'pages', label: 'Pages', prompt: 'Which pages the site needs.', required: true },
    { id: 'audience', label: 'Who is it for?', prompt: 'Who will use it?', required: false },
  ],
  other: [{ id: 'audience', label: 'Who is it for?', prompt: 'Who will use it?', required: false }],
}
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
window.fetch = async (input, init) => {
  const url = new URL(String(input), location.origin)
  if (init?.method && init.method !== 'GET' && url.pathname !== '/api/project-types/suggest') return json({ detail: 'Fixture only: nothing is created, planned or sent.' }, 403)
  switch (url.pathname) {
    case '/api/projects': return json({ projects: [] })
    case '/api/workdirs': return json({ workdirs: [{ path: '/fixture/scratch', branch: null }, { path: '/fixture/repos/site', branch: 'main' }], scratch_root: '/fixture/scratch' })
    case '/api/agents': return json({ agents: [{ id: 'claude', name: 'Claude Code', available: true, default_model: null }, { id: 'codex', name: 'Codex', available: true, default_model: null }] })
    case '/api/profile': return json({ discord_linked: false, preferences: { planning_bias: 50, notify_plans: false, working_dir: '/fixture/scratch' } })
    case '/api/roles': return json({ delegator: 'hermes', revision: 'f'.repeat(64) })
    case '/api/routes': {
      // Synthetic route lists for the Coordinator and Planner pickers: a free route, two memberships, nothing paid.
      const feature = url.searchParams.get('feature') || 'planner'
      const reliability = { attempts: 0, failures: 0, recent_failures: 0, persistent: false }
      const row = (runtime: string, model: string, provider: string, cost_class: string) => ({ runtime, target: '', model, provider, cost_class, ready: true, listed_price: null, reliability })
      const allowed = [row('claude', 'claude-haiku-5-5', 'anthropic', 'subscription'), row('codex', 'gpt-6-luna', 'openai', 'subscription'), ...(feature === 'coordinator' ? [row('hermes', 'vendor/synthetic:free', 'openrouter', 'free')] : [])]
      return json({ feature, label: feature === 'coordinator' ? 'Coordinator' : 'Planner', default: feature === 'coordinator' ? { runtime: 'hermes', model: 'vendor/synthetic:free' } : null, default_note: null,
        default_source: feature === 'coordinator' ? 'configured' : null, allowed, hidden: [], empty_reason: null, scope: { managed: false, managed_error: null, app_saved: true, project: null } })
    }
    case '/api/project-types': return json({ types })
    case '/api/project-types/suggest': return json({ suggested: null })
    case '/api/projects/coordinator':
      if (url.searchParams.get('operation') === 'intake_questions') return json({ questions: intake[url.searchParams.get('project_type') || ''] ?? [], answer_limit: 1200, total_answer_limit: 6000 })
      return json({ detail: 'Fixture only.' }, 403)
    default: return json({ detail: 'Fixture only: this route has no synthetic data.' }, 404)
  }
}
createApp({ render: () => h('main', { style: 'max-width:1440px;margin:auto;padding:24px' }, [
  h('p', { class: 'muted small' }, 'Isolated UI fixture. Synthetic templates only; nothing is created, planned or sent.'),
  h('button', { type: 'button', class: 'btn', onClick: () => { document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light' } }, 'Toggle light/dark preview'),
  h(ProjectsView),
]) }).use(createPinia()).use(createRouter({ history: createMemoryHistory(), routes: [{ path: '/:all(.*)*', component: { render: () => null } }] })).mount('#app')
