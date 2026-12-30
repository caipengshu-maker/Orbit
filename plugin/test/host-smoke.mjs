// Run with a local copy of the *published* dsh CLI's node_modules (see README).
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { resolve, join } from 'node:path'
import { tmpdir } from 'node:os'
import { mkdtempSync } from 'node:fs'
import { pathToFileURL, fileURLToPath } from 'node:url'
import { EventEmitter, once } from 'node:events'
import { attach } from '../index.mjs'
import { Desktop } from '../desktop.mjs'
import { PetStateMachine } from '../../src/pet-state-machine.mjs'

if (!process.argv[2]) throw Error('Expected path to a local test project with @deepseek-ai/dsh installed')
const local = createRequire(resolve(process.argv[2], 'package.json'))
const load = name => import(pathToFileURL(local.resolve('@deepseek-ai/' + name)))
const [{ Context }, { ArraySessionData, SessionDataService }, { Session, SessionStore },
  { checkSessionLog }, { SessionProjectionRegistry }, { ApprovalService, setApprovalPolicy }, { UserQuestionService }] =
  await Promise.all(['cordis', 'dsh-session-data', 'dsh-session-store', 'dsh-session',
    'dsh-session-projection', 'dsh-user-approval', 'dsh-user-questions'].map(load))

const ctx = new Context()
for (const service of [SessionDataService, SessionStore, SessionProjectionRegistry, ApprovalService, UserQuestionService]) {
  await ctx.plugin(service)
}
const data = new ArraySessionData(checkSessionLog('orbit-test', undefined, undefined, undefined, 'snapshot'), ctx.sessionData)
const session = Session.fromData(data, { mode: 'create' })
const leave = ctx.sessions.enter(session)
ctx.sessions.announce(session)
const agent = { session, id: 'test-agent' }
ctx.provide('agents', new Map([[agent.id, agent]]))

const events = []
const machine = new PetStateMachine()
const windowMode = process.argv.includes('--window')
const fixture = filename => fileURLToPath(new URL(filename, import.meta.url))
const desktop = windowMode ? new Desktop(fixture('../../companion/node_modules/electron/dist/electron.exe'), [
  fixture('window-fixture.cjs'), '--host-stdio', '--orbit-window-test',
  '--user-data-dir=' + mkdtempSync(join(tmpdir(), 'orbit-test-'))
]) : Object.assign(new EventEmitter(), { ready: true, close() {} })
const forward = desktop.send?.bind(desktop)
desktop.send = (event) => {
  if (event.type !== 'session.started') events.push(event)
  assert.equal(machine.ingest(event), true)
  if (forward) return forward(event)
  const { state, prompt } = machine.snapshot()
  if (event.type === 'approval.requested') {
    assert.equal(state, 'requesting_approval')
    desktop.emit('command', machine.respond(prompt, 'approve'))
    assert.equal(machine.snapshot().state, 'requesting_approval')
    assert.equal(machine.respond(prompt, 'approve'), null)
  } else if (event.type === 'input.requested') {
    assert.equal(state, 'waiting_for_input')
    desktop.emit('command', machine.respond(prompt, prompt.options[1].id))
  }
  return true
}
const close = attach(ctx, desktop, { timeoutSeconds: 15,
  permissions: { test_tool: { risk: 'low', summary: '允许查看构建状态' } } })
async function check() {
  if (windowMode) {
    const signal = AbortSignal.timeout(20_000)
    const ready = once(desktop, 'ready', { signal })
    const broken = once(desktop, 'disconnect', { signal }).then(() => { throw Error('Window detached before handshake') })
    desktop.start()
    await Promise.race([ready, broken])
  }
  const ask = () => ctx.approval.request({ agent, toolName: 'test_tool', reason: 'private' })
  session.append('turn/start', { turn: 1 })
  assert.equal(await ask(), 'allowed-once')
  assert.equal(machine.snapshot().state, 'approved')
  setApprovalPolicy(session, 'never')
  assert.equal(await ask(), 'rejected')
  const answer = await ctx.userQuestions.ask({ agent, questions: [
    { id: 'language', question: '选择语言', options: [{ label: '中文' }, { label: '英文' }] }
  ] })
  assert.deepEqual(answer, { answers: [{ id: 'language', selected: ['英文'] }] })
  assert.equal(machine.snapshot().count, 0)
  session.append('turn/end', { turn: 1, reason: { kind: 'completed' } })
  assert.equal(machine.snapshot().state, 'success')
  assert.deepEqual(events.map(e => e.type), [
    'run.started', 'approval.requested', 'approval.resolved', 'input.requested', 'input.resolved', 'run.succeeded'
  ])
  assert.equal(events[1].payload.approval.request_id, events[2].payload.request_id)
  assert.equal(events[2].payload.decision, 'approve')
  assert.ok(!JSON.stringify(events).includes('private'))
}
try {
  await check()
} finally {
  const stopped = windowMode && desktop.ready && once(desktop, 'disconnect', { signal: AbortSignal.timeout(5000) })
  close()
  leave()
  await ctx.fiber.dispose()
  if (stopped) await stopped
}
console.log('PASS: real dsh Session, host policy, single-use grant, approval audit and choice with',
  windowMode ? 'Orbit Electron controls' : 'Orbit state machine')
