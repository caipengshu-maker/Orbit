// Exercise both ends of a choice request in process, without contacting dsh.
import { choiceFor, Prompts } from '../plugin/prompts.mjs'
import { PetStateMachine } from './pet-state-machine.mjs'

let sequence = 0
const machine = new PetStateMachine()
const send = (session_id, type, payload) => machine.ingest({
  schema_version: 'pet.events.v1', event_id: `demo-${++sequence}`, sequence, type,
  emitted_at: new Date().toISOString(), session: { session_id }, payload
})
const host = new Prompts(send)
const choice = choiceFor({ questions: [{
  id: 'report', question: '需要哪一种报告？', options: [{ label: '简报' }, { label: '完整报告' }]
}] })
const task = host.ask('demo', 'choice', choice)
const { prompt } = machine.snapshot()
console.log(prompt.summary, prompt.options.map(o => o.label).join(' / '))
const command = machine.respond(prompt, 'o2')
console.log('桌宠 → 宿主', JSON.stringify(command))
host.receive(command)
const selected = await task.promise
console.log(`宿主收到：${selected.label}；回执前：${machine.snapshot().state}`)
send('demo', 'input.resolved', { request_id: task.id, option_id: selected.id })
console.log(`回执后：${machine.snapshot().state}；待处理：${machine.snapshot().count}`)
