// Deterministic desktop preview. No dsh process, UI, or real approval is involved.
import { PetStateMachine, shots } from './pet-state-machine.mjs'

let now = Date.now(), sequence = 0
const machine = new PetStateMachine(() => now)
function show(label) {
  const { state, count } = machine.snapshot()
  console.log(`${label.padEnd(24)} → ${state}${count ? ' · 待处理 ' + count : ''}`)
}
function emit(type, payload = {}) {
  if (!machine.ingest({
    schema_version: 'pet.events.v1', event_id: `demo-${++sequence}`, sequence, type,
    emitted_at: new Date(now).toISOString(), session: { session_id: 'demo' }, payload
  })) throw Error(`事件未被接受：${type}`)
  show(type)
}

emit('session.started')
emit('run.started')
emit('agent.thinking')
emit('approval.requested', { approval: {
  request_id: 'demo-1', risk: 'low', expires_at: new Date(now + 30_000).toISOString(),
  summary: '允许读取构建结果吗？', options: [{ id: 'reject', label: '拒绝' }, { id: 'approve', label: '仅允许一次' }]
} })
const command = machine.respond(machine.snapshot().prompt, 'approve')
show(command.command)
emit('approval.resolved', { request_id: command.request_id, decision: command.decision })
emit('tool.started')
now += shots.approved
show('确认动作播放完毕')
emit('tool.finished')
emit('run.succeeded')
now += shots.success
show('完成动作播放完毕')
