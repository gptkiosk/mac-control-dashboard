<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { getJson } from '@/lib/api'
import AppSelect from '@/components/AppSelect.vue'
interface Question { id: string; label: string; prompt: string; required?: boolean; type?: 'integer' | 'choice' | 'multi' | 'boolean' | 'text'; min?: number; max?: number; options?: string[]; default?: unknown; allowed?: string }
interface Intake { questions: Question[]; answer_limit: number; total_answer_limit: number }
const props = defineProps<{ projectType?: string | null; modelValue: Record<string, string>; disabled?: boolean; optional?: boolean }>()
const emit = defineEmits<{ 'update:modelValue': [value: Record<string, string>]; ready: [value: boolean]; missing: [labels: string[]] }>()
const data = ref<Intake | null>(null), loading = ref(false), error = ref('')
const cache = new Map<string, Record<string, string>>()
let request = 0, loadedType = ''
const required = computed(() => data.value?.questions.filter(q => q.required && !typed(q)) || [])
const extras = computed(() => data.value?.questions.filter(q => !q.required && !typed(q)) || [])
const settings = computed(() => data.value?.questions.filter(typed) || [])
const total = computed(() => Object.values(props.modelValue).reduce((n, value) => n + value.length, 0))
const ready = computed(() => !!data.value && !loading.value && !error.value && total.value <= data.value.total_answer_limit &&
  (props.optional || [...required.value, ...settings.value.filter(q => q.required)].every(q => props.modelValue[q.id]?.trim())))
watch(ready, value => emit('ready', !!value), { immediate: true })
// The required answers still empty, by label, so the form around this one can say what is left.
const missing = computed(() => props.optional ? [] : [...required.value, ...settings.value.filter(q => q.required)].filter(q => !props.modelValue[q.id]?.trim()).map(q => q.label))
watch(missing, value => emit('missing', value), { immediate: true })
// A setting's own guidance: the template's prompt when it says more than the label, and the allowed range as a short tag.
const about = (q: Question) => q.prompt && q.prompt.trim() !== q.label.trim() ? q.prompt.trim() : ''
const range = (q: Question) => q.type !== 'integer' ? '' : q.min !== undefined && q.max !== undefined ? `${q.min} to ${q.max}` : q.min !== undefined ? `${q.min} or more` : q.max !== undefined ? `Up to ${q.max}` : ''
watch(() => props.projectType, async kind => {
  const id = ++request
  if (loadedType) cache.set(loadedType, { ...props.modelValue })
  const initial = !loadedType ? { ...props.modelValue } : {}
  const common = Object.fromEntries(Object.entries(props.modelValue).filter(([key]) => ['audience', 'boundaries'].includes(key)))
  data.value = null; error.value = ''; loading.value = true
  try {
    const result = await getJson<Intake>(`/api/projects/coordinator?operation=intake_questions&project_type=${encodeURIComponent(kind || '')}`)
    if (request !== id) return
    data.value = result; loadedType = kind || 'general'
    const source = { ...initial, ...cache.get(loadedType), ...common }
    if (!props.disabled) emit('update:modelValue', Object.fromEntries(result.questions.filter(q => source[q.id] && allowed(q, source[q.id]!)).map(q => [q.id, source[q.id]!])) )
  } catch { if (request === id) error.value = 'Intake questions could not load. Try again by selecting the template, or save a draft.' }
  finally { if (request === id) loading.value = false }
}, { immediate: true })
function answer(id: string, event: Event) {
  emit('update:modelValue', { ...props.modelValue, [id]: (event.target as HTMLTextAreaElement).value })
}
// A template setting keeps only a value its template allows; the server checks again on save.
function allowed(q: Question, value: string) {
  if (q.type === 'integer') return /^-?\d+$/.test(value.trim()) && +value >= (q.min ?? -Infinity) && +value <= (q.max ?? Infinity)
  if (q.type === 'choice') return !!q.options?.includes(value)
  if (q.type === 'multi') return value.split(',').map(v => v.trim()).filter(Boolean).every(v => q.options?.includes(v))
  if (q.type === 'boolean') return ['yes', 'no'].includes(value)
  return true
}
// A required setting the template gave no value for: the one kind of setting the person must fill.
const unset = (q: Question) => !props.optional && !!q.required && !shown(q).trim()
function typed(q: Question) { return !!q.type && q.type !== 'text' }
const shown = (q: Question) => props.modelValue[q.id] ?? (q.default === undefined ? '' : q.type === 'boolean' ? (q.default ? 'yes' : 'no') : Array.isArray(q.default) ? q.default.join(', ') : String(q.default))
function set(id: string, value: string) { emit('update:modelValue', { ...props.modelValue, [id]: value }) }
function toggle(q: Question, option: string, on: boolean) {
  const now = new Set(shown(q).split(',').map(v => v.trim()).filter(Boolean)); if (on) now.add(option); else now.delete(option)
  set(q.id, (q.options || []).filter(o => now.has(o)).join(', '))
}
</script>
<template>
  <section class="project-intake" aria-label="Project details">
    <p v-if="loading" class="muted small" role="status">Loading template questions…</p>
    <p v-if="error" role="alert">{{ error }}</p>
    <template v-if="data">
      <div v-if="required.length" class="block answers">
        <h4 class="block-title">Your answers</h4>
        <p class="block-note">{{ optional ? 'Optional, because your brief is complete.' : 'Only you can supply these. “Help me decide” is fine.' }} Do not enter passwords or API keys.</p>
        <label v-for="q in required" :key="q.id" class="field" :class="{ 'needs-you': !optional && !modelValue[q.id]?.trim() }"><span class="field-title">{{ q.label }}<span v-if="!optional" class="tag"> (required)</span></span><span v-if="optional" class="muted small">Optional for an existing brief</span>
          <textarea class="input" rows="3" :value="modelValue[q.id] || ''" :placeholder="q.prompt" :maxlength="q.type === 'text' ? q.max : data.answer_limit" :required="!optional" :disabled="disabled" @input="answer(q.id, $event)" />
        </label>
      </div>
      <fieldset v-if="settings.length" class="settings block"><legend class="block-title">Template settings</legend>
        <p class="block-note">Already set by the template. Change only what you want.</p>
        <div class="settings-grid">
          <template v-for="q in settings" :key="q.id">
            <label v-if="q.type === 'integer'" class="field compact" :class="{ 'needs-you': unset(q) }"><span class="field-title">{{ q.label }}<span v-if="q.required && !optional" class="tag"> (required)</span></span><span v-if="about(q)" class="hint about">{{ about(q) }}</span><span class="number-row"><input class="input" type="number" :min="q.min" :max="q.max" step="1" :value="shown(q)" :disabled="disabled" @input="set(q.id, ($event.target as HTMLInputElement).value)" /><span v-if="range(q)" class="hint range">{{ range(q) }}</span></span></label>
            <label v-else-if="q.type === 'choice'" class="field wide" :class="{ 'needs-you': unset(q) }"><span class="field-title">{{ q.label }}<span v-if="q.required && !optional" class="tag"> (required)</span></span><span v-if="about(q)" class="hint about">{{ about(q) }}</span><AppSelect :model-value="shown(q)" :disabled="disabled" :aria-label="q.label" placeholder="Choose…" @update:model-value="set(q.id, String($event))"><option v-if="!shown(q)" value="">Choose…</option><option v-for="o in q.options" :key="o" :value="o">{{ o }}</option></AppSelect></label>
            <label v-else-if="q.type === 'boolean'" class="field wide check"><input type="checkbox" :checked="shown(q) === 'yes'" :disabled="disabled" @change="set(q.id, ($event.target as HTMLInputElement).checked ? 'yes' : 'no')" /><span><span class="field-title">{{ q.label }}</span><span v-if="about(q)" class="hint about"> {{ about(q) }}</span></span></label>
            <fieldset v-else class="multi field wide"><legend class="field-title">{{ q.label }}</legend><span v-if="about(q)" class="hint about">{{ about(q) }}</span><label v-for="o in q.options" :key="o" class="check"><input type="checkbox" :checked="shown(q).split(', ').includes(o)" :disabled="disabled" @change="toggle(q, o, ($event.target as HTMLInputElement).checked)" />{{ o }}</label></fieldset>
          </template>
        </div>
      </fieldset>
      <details v-if="extras.length" class="block extras"><summary class="block-title">More details <span class="tag">(optional)</span></summary>
        <label v-for="q in extras" :key="q.id" class="field"><span class="field-title">{{ q.label }}</span>
          <textarea class="input" rows="2" :value="modelValue[q.id] || ''" :placeholder="q.prompt" :maxlength="q.type === 'text' ? q.max : data.answer_limit" :disabled="disabled" @input="answer(q.id, $event)" />
        </label>
      </details>
      <p v-if="total > data.total_answer_limit" role="alert">Keep these answers under {{ data.total_answer_limit.toLocaleString() }} characters in total.</p>
      <p class="muted small foot">The template's stories, checks and sign-offs stay as published. Nothing chosen here approves spending; paid actions have their own approval.</p>
    </template>
  </section>
</template>
<style scoped>
.project-intake { min-width: 0; display: grid; gap: var(--gap); }
.block { min-width: 0; display: grid; gap: var(--gap-sm); margin: 0; padding: var(--gap); border: 1px solid var(--surface-border); border-radius: var(--surface-radius); background: var(--agent-glass); }
.block-title { margin: 0; padding: 0; color: var(--text); font-size: var(--font-size); font-weight: var(--font-weight-strong); }
legend.block-title { float: left; width: 100%; }
legend.block-title + * { clear: both; }
.block-note { color: var(--text-muted); font-size: var(--font-size-sm); }
.settings-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--gap); align-items: start; }
.field { min-width: 0; display: grid; gap: var(--gap-xs); align-content: start; color: var(--text-muted); font-size: var(--font-size-sm); }
.field.wide { grid-column: 1 / -1; }
.field-title { color: var(--text); font-weight: var(--font-weight-strong); }
.tag { color: var(--text-muted); font-weight: var(--font-weight); }
.hint { color: var(--text-muted); font-size: var(--font-size-sm); font-weight: var(--font-weight); line-height: var(--line-height); }
.number-row { display: flex; align-items: center; gap: var(--gap-sm); }
.number-row .input { width: 6.5rem; }
.range { white-space: nowrap; padding: 0 var(--gap-sm); border: 1px solid var(--surface-border); border-radius: var(--radius-pill); font-size: var(--font-size-xs); }
.multi { min-width: 0; display: grid; gap: var(--gap-xs); border: 0; padding: 0; margin: 0; }
.check { display: flex; align-items: flex-start; gap: var(--gap-sm); }
.check input { margin-top: var(--gap-xs); flex-shrink: 0; accent-color: var(--accent); }
textarea { width: 100%; min-width: 0; resize: vertical; box-sizing: border-box; }
.needs-you { padding-left: var(--gap-sm); border-left: 3px solid var(--warn); }
p { margin: 0; } summary { cursor: pointer; }
.extras .field { margin-top: var(--gap-sm); }
.foot { line-height: var(--line-height); }
@media (max-width: 600px) { .settings-grid { grid-template-columns: 1fr; } .block { padding: var(--gap-sm); } }
</style>
