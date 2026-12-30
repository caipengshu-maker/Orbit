import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EventEmitter, once } from 'node:events'
import { fileURLToPath } from 'node:url'
import { attach } from '../index.mjs'
import { Desktop } from '../desktop.mjs'
import { Prompts } from '../prompts.mjs'

const sid = '测试会话 甲'
const session = { id: sid }
const agent = { session }
const question = {
  agent, questions: [{ id: 'q', question: '选择输出格式', options: [{ label: '文档' }, { label: '表格' }] }]
}
const request = { agent, toolName: 'read_status', callId: 'test-id' }
function harness(t, config = {}) {
  const listeners = new Map()
  const ctx = {
    on: (type, fn) => {
      listeners.set(type, fn)
      return () => listeners.delete(type)
    }
  }
  const desktop = new EventEmitter()
  desktop.ready = true
  desktop.close = () => {}
  const events = []
  desktop.send = event => Boolean(events.push(event))
  const close = attach(ctx, desktop, { permissions: {
    read_status: { risk: 'low', summary: '查看构建状态' },
    high_risk: { risk: 'high', summary: '高风险' }
  }, ...config })
  t.after(close)
  const event = (type, data = {}, id = sid) => listeners.get('session/event')({ id }, { type, data })
  const approval = (req = request, next = assert.fail) => listeners.get('approval/request')(req, next)
  const choice = (req = question, next = assert.fail) => listeners.get('user-questions/request')(req, next)
  const msg = (request_id, fields = {}, id = sid) => desktop.emit('command', {
    schema_version: 'pet.commands.v1', session: { session_id: id }, request_id, command: 'approval.respond', ...fields
  })
  const ask = (id, req = request) => event('approval/asked', {
    id, toolName: req.toolName, callId: req.callId, reason: 'not-for-pet'
  }, req.agent.session.id)
  return { listeners, desktop, events, event, ask, approval, choice, msg, close }
}

test('session events carry no transcript, raw input, tool results or error details', t => {
  const { event, events } = harness(t)
  for (const type of ['turn/start', 'step/start', 'user/message', 'tool/call', 'tool/result', 'turn/end']) {
    event(type, { message: 'private', arguments: 'private', reason: { kind: 'error', error: 'private' } })
  }
  assert.deepEqual(events.map(e => e.type),
    ['run.started', 'agent.thinking', 'tool.started', 'tool.finished', 'run.failed'])
  assert.ok(!JSON.stringify(events).includes('private'))
})

test('duplicate answers, unrelated requests and a different session cannot grant', async t => {
  const { ask, events, approval, msg, event } = harness(t)
  ask('a')
  const pending = approval()
  const id = events[0].payload.approval.request_id
  msg(id, { decision: 'approve' }, 'another-session')
  msg(id, { schema_version: undefined, decision: 'approve' })
  msg(id, { schema_version: 'pet.commands.v2', decision: 'approve' })
  msg(id, { command: 'choice.respond', decision: 'approve' })
  msg(id, { decision: 'always' })
  msg('wrong-id', { decision: 'approve' })
  msg(id, { decision: 'reject' })
  msg(id, { decision: 'approve' })
  assert.equal(await pending, 'rejected')
  assert.equal(events.length, 1)
  event('approval/decided', { id: 'a', outcome: 'rejected' })
  assert.deepEqual(events[1].payload, { request_id: id, decision: 'reject' })
})

test('the host decision is authoritative even after a user click', async t => {
  const { ask, approval, events, msg, event } = harness(t)
  ask('a')
  const pending = approval()
  const id = events[0].payload.approval.request_id
  msg(id, { decision: 'approve' })
  assert.equal(await pending, 'allowed-once')
  assert.equal(events.length, 1)
  event('approval/decided', { id: 'wrong-audit', outcome: 'allowed-once' })
  assert.equal(events.length, 1)
  event('approval/decided', { id: 'a', outcome: 'cancelled' })
  assert.equal(events[1].payload.decision, 'cancel')
})

test('unsupported or ambiguous approvals stay in dsh; only safe UI text leaves host', async t => {
  const { ask, approval, events, msg } = harness(t)
  for (const toolName of ['unknown', 'high_risk']) {
    const req = { ...request, toolName }
    ask(toolName, req)
    const result = approval(req, () => 'host')
    const item = events.at(-1).payload.approval
    assert.equal(item.requires_host_confirmation, true)
    assert.deepEqual(item.options, [])
    msg(item.request_id, { decision: 'approve' })
    assert.equal(await result, 'host')
  }
  ask('a')
  ask('b')
  assert.equal(await approval(request, () => 'host'), 'host')
  assert.equal(events.length, 2)
  assert.ok(!JSON.stringify(events).includes('not-for-pet'))
})

test('parallel decisions with distinct audit and call ids cannot cross', async t => {
  const { ask, approval, events, msg, event } = harness(t)
  const second = { ...request, callId: 'call2' }
  ask('a')
  ask('b', second)
  const a = approval()
  const b = approval(second)
  const [x, y] = events.map(e => e.payload.approval.request_id)
  msg(y, { decision: 'approve' })
  msg(x, { decision: 'reject' })
  assert.deepEqual(await Promise.all([a, b]), ['rejected', 'allowed-once'])
  event('approval/decided', { id: 'b', outcome: 'allowed-once' })
  event('approval/decided', { id: 'a', outcome: 'rejected' })
  assert.deepEqual(events.slice(-2).map(e => e.payload.request_id), [y, x])
})

test('closing, loss of pipe, abort and session disposal cannot become grants', async t => {
  for (const mode of ['disconnect', 'abort', 'dispose', 'shutdown']) {
    const { ask, approval, events, msg, listeners, desktop, close } = harness(t)
    const signal = new AbortController()
    ask('a')
    const pending = approval({ ...request, signal: signal.signal })
    if (mode === 'disconnect') desktop.emit('disconnect')
    if (mode === 'abort') signal.abort()
    if (mode === 'dispose') listeners.get('session/disposed')(session)
    if (mode === 'shutdown') close()
    msg(events[0].payload.approval.request_id, { decision: 'approve' })
    assert.equal(await pending, mode === 'abort' ? 'cancelled' : 'unavailable')
  }
})

test('changing policy or crossing a turn boundary invalidates an uncommitted click', async t => {
  for (const boundary of ['approval/policy', 'turn/end', 'turn/start']) {
    const { ask, approval, events, msg, event } = harness(t)
    ask('a')
    const pending = approval()
    msg(events[0].payload.approval.request_id, { decision: 'approve' })
    event(boundary, boundary === 'approval/policy' ? { policy: 'never' } : {})
    assert.equal(await pending, boundary === 'approval/policy' ? 'rejected' : 'unavailable')
  }
})

test('ending the turn closes a question without sending a stale click to the next answerer', async t => {
  const { choice, events, msg, event } = harness(t)
  const pending = choice()
  msg(events[0].payload.choice.request_id, { command: 'choice.respond', option_id: 'o1' })
  event('turn/end', { reason: { kind: 'completed' } })
  await assert.rejects(pending, /withdrawn/)
  assert.equal(events.at(-1).payload.option_id, null)
})

test('handshake and reconnection replay only state, never old decisions', async t => {
  const { desktop, event, events, approval, ask, msg } = harness(t)
  desktop.ready = false
  desktop.send = e => desktop.ready && Boolean(events.push(e))
  event('turn/start')
  event('step/start')
  ask('a')
  assert.equal(await approval(request, () => 'host'), 'host')
  event('approval/decided', { id: 'a', outcome: 'rejected' })
  desktop.ready = true
  desktop.emit('ready')
  assert.deepEqual(events.map(e => e.type), ['agent.thinking'])
  ask('b')
  const pending = approval()
  const id = events.at(-1).payload.approval.request_id
  desktop.ready = false
  desktop.emit('disconnect')
  desktop.ready = true
  desktop.emit('ready')
  msg(id, { decision: 'approve' })
  assert.equal(await pending, 'unavailable')
  assert.deepEqual(events.map(e => e.type), ['agent.thinking', 'approval.requested', 'agent.thinking'])
})

test('expired prompts fail closed, independent of late timers', async t => {
  t.mock.timers.enable({ apis: ['Date', 'setTimeout'], now: 1000 })
  const prompts = new Prompts(() => true, 15)
  const { id, promise } = prompts.ask(sid, 'approval', { options: [{ id: 'approve' }] })
  t.mock.timers.setTime(16_000)
  prompts.receive({ schema_version: 'pet.commands.v1', command: 'approval.respond', session: { session_id: sid }, request_id: id, decision: 'approve' })
  assert.equal(await promise, null)
})

test('only simple complete questions go to the desktop', async t => {
  const { events, choice, msg } = harness(t)
  const pending = choice()
  const item = events[0].payload.choice
  msg(item.request_id, { command: 'choice.respond', option_id: 'not-present' })
  msg(item.request_id, { command: 'choice.respond', option_id: 'o2' })
  assert.deepEqual(await pending, { answers: [{ id: 'q', selected: ['表格'] }] })
  for (const extra of [{ multiSelect: true }, { detail: 'context' }, { intent: { kind: 'approval' } }, { header: 'password may be here' },
    { question: 'password: xyz' }, { options: [{ label: 'token', description: 'context' }, { label: 'secret' }] }]) {
    const args = { agent, questions: [{ ...question.questions[0], ...extra }] }
    assert.equal(await choice(args, () => 'host'), 'host')
    assert.equal(events.at(-2).payload.choice.requires_host_confirmation, true)
  }
  assert.ok(!JSON.stringify(events).includes('password'))
})

test('real child pipes isolate environment, preserve split UTF-8 and close via EOF', { timeout: 6000 }, async t => {
  const desktop = new Desktop(process.execPath, [fileURLToPath(new URL('pipe-child.mjs', import.meta.url))])
  t.after(() => desktop.close())
  const ready = once(desktop, 'ready')
  process.env.ORBIT_SHOULD_NOT_INHERIT = 'marker'
  try { desktop.start() } finally { delete process.env.ORBIT_SHOULD_NOT_INHERIT }
  await ready
  const response = once(desktop, 'command')
  desktop.send({ session: { session_id: sid }, payload: { choice: {
    request_id: 'r', options: [{ id: 'a' }, { id: 'b' }]
  } } })
  const [answer] = await response
  assert.equal(answer.session.session_id, sid)
  assert.equal(answer.option_id, 'b')
  const done = once(desktop, 'disconnect')
  desktop.close()
  await done
})
