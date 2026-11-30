import { afterEach, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import ProjectIntake from '@/components/ProjectIntake.vue'
import { stubFetch } from './helpers'
afterEach(()=>vi.unstubAllGlobals())

const intake={answer_limit:1200,total_answer_limit:6000,questions:[
  {id:'lessons',label:'Number of lessons',prompt:'Number of lessons',type:'integer',min:1,max:12,default:3,required:false},
  {id:'level',label:'Reading level',prompt:'Reading level',type:'choice',options:['grade 6-8','adult'],required:true},
  {id:'pictures',label:'Illustrations',prompt:'Illustrations',type:'boolean',default:false,required:false},
  {id:'subject',label:'Subject',prompt:'What is it about?',type:'text',max:200,required:true},
  {id:'audience',label:'Who is it for?',prompt:'Who will use it?',required:false}]}

it('shows template settings as controls with only allowed values, and drops values the template does not allow',async()=>{
  stubFetch(()=>({body:intake}))
  const w=mount(ProjectIntake,{props:{projectType:'demo',modelValue:{lessons:'40',level:'adult',subject:'Forces'}}})
  await flushPromises()
  expect(w.emitted('update:modelValue')!.at(-1)![0]).toEqual({level:'adult',subject:'Forces'})   // 40 is outside 1 to 12
  const box=w.get('fieldset.settings')
  expect(box.get('input[type="number"]').attributes()).toMatchObject({min:'1',max:'12'})
  expect(box.findAll('option').map(o=>o.text())).toEqual(['grade 6-8','adult'])
  await w.setProps({modelValue:{subject:'Forces'}})
  await box.get('input[type="checkbox"]').setValue(true)
  expect(w.emitted('update:modelValue')!.at(-1)![0]).toEqual({subject:'Forces',pictures:'yes'})
  expect(w.get('textarea').attributes('maxlength')).toBe('200')
})

it('is not ready until a required setting without a default is chosen',async()=>{
  stubFetch(()=>({body:intake}))
  const w=mount(ProjectIntake,{props:{projectType:'demo',modelValue:{subject:'Forces'}}})
  await flushPromises()
  expect(w.emitted('ready')!.at(-1)![0]).toBe(false)
  await w.setProps({modelValue:{subject:'Forces',level:'adult'}})
  expect(w.emitted('ready')!.at(-1)![0]).toBe(true)
})

it('names the required answers still missing, highlights only those, and shows a setting\'s own guidance',async()=>{
 stubFetch(()=>({body:{...intake,questions:[...intake.questions,{id:'depth',label:'Depth',prompt:'How deep the unit goes.',type:'integer',min:1,max:5,default:2,required:false}]}}))
 const w=mount(ProjectIntake,{props:{projectType:'demo',modelValue:{}}})
 await flushPromises()
 expect(w.emitted('missing')!.at(-1)![0]).toEqual(['Subject','Reading level'])
 expect(w.findAll('.needs-you').map(n=>n.get('span').text().split(' (required)')[0])).toEqual(['Subject','Reading level'])   // defaults and optional answers are not highlighted
 const hints=w.findAll('.hint').map(h=>h.text())
 expect(hints).toEqual(['1 to 12','How deep the unit goes.','1 to 5'])                                  // a range tag per number; a prompt that repeats its label is not shown twice
 await w.setProps({modelValue:{subject:'Forces',level:'adult'}})
 expect(w.emitted('missing')!.at(-1)![0]).toEqual([]);expect(w.findAll('.needs-you')).toHaveLength(0)
})

it('offers a choice setting in the themed dropdown and saves what is picked',async()=>{
 stubFetch(()=>({body:intake}))
 const w=mount(ProjectIntake,{props:{projectType:'demo',modelValue:{subject:'Forces'}},attachTo:document.body})
 await flushPromises()
 const control=w.get('fieldset.settings [role=combobox]')
 expect(control.attributes('aria-label')).toBe('Reading level');expect(control.text()).toContain('Choose…')
 await w.get('fieldset.settings select').setValue('adult')
 expect(w.emitted('update:modelValue')!.at(-1)![0]).toEqual({subject:'Forces',level:'adult'})
 w.unmount()
})
