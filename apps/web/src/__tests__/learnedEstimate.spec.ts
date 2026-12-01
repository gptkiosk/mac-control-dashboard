import { expect, it } from 'vitest'
import { learnedNote } from '@/lib/format'

it('says where a learned estimate comes from and what the plan said', () => {
  expect(learnedNote({ estimate_minutes: 90 })).toBe('')
  expect(learnedNote({ learned_estimate: { minutes: 6, tasks: 12, basis: 'size' }, estimate_minutes: 90, model: 'claude-opus-5-5' }))
    .toBe('Learned from 12 finished tasks on claude-opus-5-5 of this size. The plan said 1h 30m.')
  expect(learnedNote({ learned_estimate: { minutes: 6, tasks: 3, basis: 'model' }, estimate_minutes: null, model: null }))
    .toBe('Learned from 3 finished tasks on this agent’s default model, scaled to this size.')
})
