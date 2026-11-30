<script setup lang="ts">
// One row of numbered steps, shared by every step-by-step form and by a project's progress line. A step that still needs the person is
// highlighted; a step a template or default already covers is not. Interactive steps are buttons that jump to the step; a progress line
// (interactive off) only shows where things stand.
export interface WizardStep { id: string; title: string; note: string; needs?: boolean }
const props = withDefaults(defineProps<{ steps: WizardStep[]; current: string; label: string; interactive?: boolean; done?: string[]; testid?: string }>(), { interactive: true, done: () => [], testid: 'wizard-step' })
const emit = defineEmits<{ select: [id: string] }>()
const spoken = (step: WizardStep, index: number) => `Step ${index + 1}, ${step.title}: ${step.needs ? 'needs you' : step.note}`
</script>

<template>
  <ol class="wizard-steps" :aria-label="label">
    <li v-for="(step, index) in steps" :key="step.id">
      <component
        :is="interactive ? 'button' : 'div'"
        :type="interactive ? 'button' : undefined"
        class="wizard-step"
        :class="{ current: step.id === current, needs: !!step.needs, done: props.done.includes(step.id), static: !interactive }"
        :aria-current="step.id === current ? 'step' : undefined"
        :aria-label="spoken(step, index)"
        :data-testid="`${testid}-${step.id}`"
        @click="interactive && emit('select', step.id)"
      >
        <span class="step-number" aria-hidden="true">{{ props.done.includes(step.id) ? '✓' : index + 1 }}</span>
        <span class="step-title">{{ step.title }}</span>
        <span class="step-state">{{ step.needs ? 'Needs you' : step.note }}</span>
      </component>
    </li>
  </ol>
</template>

<style scoped>
.wizard-steps { list-style: none; display: grid; grid-template-columns: repeat(auto-fit, minmax(8rem, 1fr)); gap: var(--gap-sm); margin: 0; padding: 0; }
.wizard-step { display: grid; grid-template-columns: auto 1fr; gap: 0 var(--gap-sm); align-items: center; width: 100%; height: 100%; min-height: var(--touch-target); padding: var(--gap-sm); border: 1px solid var(--surface-border); border-radius: var(--radius); background: transparent; color: var(--text-muted); font: inherit; font-size: var(--font-size-sm); text-align: left; box-sizing: border-box; }
button.wizard-step { cursor: pointer; }
.step-number { grid-row: span 2; display: grid; place-items: center; width: 1.5rem; height: 1.5rem; border-radius: 50%; background: var(--accent-soft); color: var(--accent); font-weight: var(--font-weight-strong); }
.step-title { color: var(--text); font-weight: var(--font-weight-strong); }
.step-state { font-size: var(--font-size-xs); color: var(--text-muted); }
.wizard-step:not(.static) .step-state, .wizard-step.done .step-state { color: var(--ok); }
.wizard-step.done .step-number { background: var(--ok-soft); color: var(--ok); }
.wizard-step.needs { border-color: var(--warn); }
.wizard-step.needs .step-state { color: var(--warn); font-weight: var(--font-weight-strong); }
.wizard-step.current { border-color: var(--accent); background: var(--accent-soft); }
.wizard-step.current.needs { border-color: var(--warn); }
</style>
