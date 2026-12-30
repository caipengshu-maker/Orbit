import { test } from 'node:test'
import assert from 'node:assert/strict'
import { normalizeDshEvent } from '../src/pet-bridge.mjs'
import { PetStateMachine, shots } from '../src/pet-state-machine.mjs'

const start = Date.UTC(2026, 0, 1)
function setup() {
  let now = start, sequence = 0
  const machine = new PetStateMachine(() => now)
  const frame = (type, payload = {}, session_id = 'a') => ({
    schema_version: 'pet.events.v1', event_id: `e-${++sequence}`, sequence, session: { session_id }, type, payload
  })
  const send = (...args) => machine.ingest(frame(...args))
  const approval = (request_id, patch = {}) => ({ approval: {
    request_id, risk: 'medium', summary: '读取构建结果', expires_at: new Date(now + 5000).toISOString(),
    options: [{ id: 'approve', label: '允许' }, { id: 'reject', label: '拒绝' }], ...patch
  } })
  const choice = (request_id, patch = {}) => ({ choice: {
    request_id, summary: '选择语言', expires_at: new Date(now + 5000).toISOString(),
    options: [{ id: 'o1', label: '中文' }, { id: 'o2', label: '英文' }], ...patch
  } })
  return { machine, frame, send, approval, choice, snap: () => machine.snapshot(), tick: ms => { now += ms } }
}

test('工作循环不因进度消息重启；完成、失败动作有独立时长和标识', () => {
  const { send, snap, tick } = setup()
  assert.equal(snap().state, 'idle')
  send('run.started')
  tick(30)
  send('agent.thinking')
  assert.equal(snap().state, 'thinking')
  send('tool.started')
  const tool = snap()
  tick(500)
  send('tool.progress')
  assert.equal(snap().state, 'tool_running')
  assert.equal(snap().token, tool.token)
  assert.equal(snap().changed, tool.changed)
  send('tool.finished')
  assert.equal(snap().state, 'working')
  assert.equal(snap().start, start)
  send('run.succeeded')
  const first = snap().token
  send('run.succeeded', {}, 'b')
  assert.notEqual(snap().token, first)
  tick(shots.success - 1)
  assert.equal(snap().state, 'success')
  tick(1)
  assert.equal(snap().state, 'idle')
  send('run.failed')
  assert.equal(snap().state, 'failed')
  tick(shots.failed)
  assert.equal(snap().state, 'idle')
  send('session.sleep')
  assert.equal(snap().state, 'sleep')
})

test('忽略未知、格式异常及重复事件；不同会话允许独立序号', () => {
  const { machine, frame, approval, snap } = setup()
  const e = frame('run.started')
  for (const invalid of [
    null, {}, { ...e, type: 'unrecognized' }, { ...e, sequence: -1 }, { ...e, sequence: 1.5 },
    { ...e, session: {} }, { ...e, event_id: ' ' }, { ...e, schema_version: 'v2' },
    frame('approval.requested', approval('q', { expires_at: { toString: 1 } })),
    frame('connection.changed', { online: 'no' })
  ]) assert.equal(machine.ingest(invalid), false)
  assert.equal(machine.ingest(e), true)
  assert.equal(machine.ingest({ ...e, type: 'run.failed', sequence: 100 }), false)
  assert.equal(machine.ingest({ ...frame('run.failed'), sequence: e.sequence }), false)
  assert.equal(machine.ingest({ ...frame('run.started', {}, 'b'), sequence: 0 }), true)
  assert.equal(snap().active, 2)
  assert.equal(snap().state, 'working')
})

test('只有当前卡片能发一次指令；宿主回执前不显示已批准，确认动作后切换至最新状态', () => {
  const { machine, send, approval, snap, tick } = setup()
  send('approval.requested', approval('q'))
  const { prompt, token } = snap()
  assert.deepEqual(prompt.options.map(o => o.label), ['拒绝', '仅允许一次'])
  assert.equal(machine.respond({ ...prompt }, 'approve'), null)
  assert.equal(machine.respond(prompt, 'always'), null)
  const cmd = machine.respond(prompt, 'approve')
  assert.ok(cmd.command_id)
  assert.deepEqual(cmd, {
    schema_version: 'pet.commands.v1', command_id: cmd.command_id, command: 'approval.respond',
    session: { session_id: 'a' }, request_id: 'q', sent_at: new Date(start).toISOString(), decision: 'approve'
  })
  assert.equal(machine.respond(prompt, 'reject'), null)
  assert.equal(snap().prompt, prompt)
  assert.equal(snap().prompt.sent, true)
  assert.equal(snap().state, 'requesting_approval')
  assert.equal(snap().token, token)
  assert.equal(send('approval.resolved', { request_id: 'q', decision: 'approve' }), true)
  const approved = snap()
  send('agent.thinking')
  tick(shots.approved - 1)
  send('tool.started')
  assert.equal(snap().state, 'approved')
  assert.equal(snap().token, approved.token)
  tick(1)
  assert.equal(snap().state, 'tool_running')
  assert.equal(machine.respond(prompt, 'approve'), null)
  assert.equal(send('approval.resolved', { request_id: 'q', decision: 'approve' }), false)
  assert.equal(send('approval.requested', approval('q')), false)
})

test('宿主可以撤回或拒绝已点击同意的权限；无效回执不移除卡片', () => {
  const { machine, send, approval, snap } = setup()
  for (const decision of ['reject', 'cancel']) {
    send('approval.requested', approval(decision))
    const { prompt } = snap()
    machine.respond(prompt, 'approve')
    assert.equal(send('approval.resolved', { request_id: decision, decision: 'yes' }), false)
    assert.equal(send('approval.resolved', { request_id: decision, decision }, 'other'), false)
    assert.equal(send('input.resolved', { request_id: decision, option_id: null }), false)
    assert.equal(snap().prompt, prompt)
    assert.equal(send('approval.resolved', { request_id: decision, decision }), true)
    assert.equal(snap().state, 'idle')
    assert.equal(snap().count, 0)
  }
})

test('并发卡片按可操作性和到达先后排序；相同请求号在不同会话互不影响', () => {
  const { machine, send, approval, choice, snap } = setup()
  send('run.started')
  send('run.started', {}, 'b')
  send('approval.requested', approval('passive', { risk: 'high' }))
  const passive = snap().prompt
  send('input.requested', choice('q'))
  const first = snap().prompt
  send('approval.requested', approval('q'), 'b')
  assert.equal(send('input.requested', choice('q')), false)
  assert.equal(snap().count, 3)
  assert.equal(snap().prompt, first)
  assert.equal(snap().state, 'waiting_for_input')
  const response = machine.respond(first, 'o2')
  assert.equal(response.command, 'choice.respond')
  assert.equal(response.option_id, 'o2')
  assert.equal(response.session.session_id, 'a')
  const other = snap().prompt
  assert.equal(other.sid, 'b')
  assert.equal(snap().state, 'requesting_approval')
  send('input.resolved', { request_id: 'q', option_id: 'o2' })
  assert.equal(snap().prompt, other)
  assert.equal(machine.respond(other, 'reject').session.session_id, 'b')
  assert.equal(snap().prompt, passive)
  send('run.succeeded', {}, 'b')
  assert.equal(snap().count, 1)
  assert.equal(snap().prompt, passive)
  send('approval.resolved', { request_id: 'passive', decision: 'cancel' })
  assert.equal(snap().count, 0)
  assert.equal(snap().state, 'success')
})

test('高风险、无许可范围、重复选项及超长文本只能由宿主处理，不泄漏原始内容', () => {
  const { frame, approval, choice, machine, snap } = setup()
  for (const patch of [
    { risk: 'high' }, { risk: undefined }, { requires_host_confirmation: true }, { summary: 'x'.repeat(81) },
    { summary: '标题\u202e隐藏' }, { options: [{ id: 'always', label: '允许' }, { id: 'reject', label: '拒绝' }] }
  ]) {
    const raw = frame('approval.requested', approval('q', patch))
    const { prompt } = normalizeDshEvent(raw)
    assert.equal(prompt.hostOnly, true)
    assert.deepEqual(prompt.options, [])
    assert.notEqual(prompt.summary, raw.payload.approval.summary)
  }
  for (const options of [
    [{ id: 'a', label: '甲' }, { id: 'a', label: '乙' }],
    [{ id: 'a', label: '甲' }, { id: 'b', label: '甲' }],
    [{ id: 'a', label: '甲' }, { id: 'b', label: 'x'.repeat(25) }]
  ]) assert.equal(normalizeDshEvent(frame('input.requested', choice('q', { options }))).prompt.hostOnly, true)
  const source = frame('approval.requested', approval('q', { risk: 'high', reason: 'private' }))
  assert.ok(!JSON.stringify(normalizeDshEvent(source)).includes('private'))
  machine.ingest(source)
  assert.equal(machine.respond(snap().prompt, 'approve'), null)
})

test('到期边界关闭卡片；即使界面暂停刷新，迟到回执也不能触发批准', () => {
  const { machine, send, snap, approval, choice, tick } = setup()
  assert.equal(send('approval.requested', approval('expired', { expires_at: new Date(start).toISOString() })), false)
  send('approval.requested', approval('q'))
  const { prompt } = snap()
  machine.respond(prompt, 'approve')
  tick(5000)
  assert.equal(send('approval.resolved', { request_id: 'q', decision: 'approve' }), false)
  assert.equal(snap().state, 'idle')
  assert.equal(send('approval.requested', approval('q')), false)
  send('input.requested', choice('late'))
  const late = snap().prompt
  tick(5000)
  assert.equal(machine.respond(late, 'o1'), null)
  assert.equal(snap().count, 0)
  send('input.requested', choice('idle'))
  tick(5001)
  assert.equal(snap().prompt, undefined)
})

test('开始或结束一个回合会撤下本会话的所有旧卡片，保留其他会话', () => {
  for (const event of ['run.started', 'run.succeeded', 'run.failed']) {
    const { machine, send, approval, choice, snap } = setup()
    send('approval.requested', approval('old'))
    const stale = snap().prompt
    send('input.requested', choice('another'))
    send('input.requested', choice('other'), 'b')
    send(event)
    assert.equal(snap().count, 1)
    assert.equal(snap().prompt.sid, 'b')
    assert.equal(machine.respond(stale, 'approve'), null)
    assert.equal(send('approval.requested', approval('old')), false)
    assert.equal(send('approval.resolved', { request_id: 'old', decision: 'approve' }), false)
  }
})

test('重复在线通知不撤回请求；断线清空，重连后不复活旧卡片或旧事件', () => {
  const { machine, send, frame, approval, snap } = setup()
  const online = state => send('connection.changed', { online: state }, 'transport')
  const obsolete = frame('run.failed')
  send('approval.requested', approval('q'))
  const { prompt } = snap()
  online(true)
  assert.equal(snap().prompt, prompt)
  const stale = frame('connection.changed', { online: true }, 'transport')
  online(false)
  assert.equal(machine.ingest(stale), false)
  assert.equal(send('run.started'), false)
  assert.equal(snap().state, 'offline')
  assert.equal(snap().count, 0)
  assert.equal(machine.respond(prompt, 'approve'), null)
  online(true)
  assert.equal(snap().state, 'idle')
  assert.equal(machine.ingest(obsolete), false)
  assert.equal(send('approval.requested', approval('q')), false)
  assert.equal(send('approval.resolved', { request_id: 'q', decision: 'approve' }), false)
  assert.equal(send('approval.requested', approval('new')), true)
  assert.equal(snap().prompt.requestId, 'new')
})
