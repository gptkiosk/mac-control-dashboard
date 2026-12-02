// Development-only synthetic Media studio. No real API, provider or project folder.
import { createApp, h } from 'vue'
import { createRouter, createMemoryHistory } from 'vue-router'
import MediaGeneratePanel from '../../src/components/MediaGeneratePanel.vue'
import '../../src/styles/main.css'
const plan = (estimate: number) => ({ endpoint: 'fal-ai/example', estimate_usd: estimate })
const plans = { draft: plan(0.08), standard: plan(0.12), premium: plan(0.15) }
const PIXEL = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360"><rect width="640" height="360" fill="#3a4660"/><text x="320" y="190" fill="#cbd5e1" font-size="28" text-anchor="middle">synthetic picture</text></svg>')
const base = { kind: 'image', world: null, prompt: 'A synthetic prompt.', inbox: null, waiting_for_stills: [], plans, plan_sha256: 'a'.repeat(64), width: 1600, height: 900, history: [] }
const own = { tool: 'Codex images (made by the operator, added in Media studio)', model: '' }
const state = { added: false }
const slots = () => [
  { ...base, name: 'hallway-conference', purpose: 'Inline illustration after the opening text.', published: false, candidates: state.added ? ['hallway-conference-1.png'] : [], candidate_made_with: { 'hallway-conference-1.png': own } },
  { ...base, name: 'header-banner', purpose: 'Header picture.', published: true, published_bytes: 285000, candidates: [], made_with: { tool: 'fal (run by MCD)', model: 'fal-ai/nano-banana-2/edit' }, history: [{ ts: 1, event: 'published', detail: 'assets/img/header-banner.jpg' }] },
]
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
window.fetch = async (input, init) => {
  const url = String(input instanceof Request ? input.url : input).replace(location.origin, '')
  if (url.startsWith('/api/media/slots')) return json({ working_dir: '/synthetic/site', slots: slots(), own_source: new URLSearchParams(location.search).get('source') === 'fal' ? null : 'Codex images', own_max_bytes: 30 * 1024 * 1024, cost: { spent_usd: 0.12, spent_runs: 1 }, storage: { published_bytes: 285000, unused_bytes: 0, unused_count: 0 }, summary: { published: 1, skipped: 0, pending: 1, total: 2, complete: false, text: '' } })
  if (url === '/api/media/ledger') return json({ runs: 1, done: 1, estimated_usd: 0.12, unpriced: 0, repeats: 0, repeat_usd: 0, note: 'Estimates are not invoices.' })
  if (url.startsWith('/api/media/candidate?') && init?.method === 'POST') { state.added = true; return json({ candidate: 'hallway-conference-1.png', slot: 'hallway-conference' }, 201) }
  if (url.startsWith('/api/media/candidate?') || url.startsWith('/api/media/published')) return fetch(PIXEL)
  return json({ detail: 'Isolated UI fixture: this call is not simulated.' }, 404)
}
const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/:rest(.*)*', component: { render: () => null } }] })
createApp({ render: () => h('main', { style: 'max-width: 60rem; margin: 0 auto; padding: 1.5rem' }, [h(MediaGeneratePanel, { keySaved: true, workingDir: '/synthetic/site' })]) }).use(router).mount('#app')
