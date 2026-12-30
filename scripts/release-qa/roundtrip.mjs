// Invoked by release-check.mjs under the fixture's Node runtime.
// No app modifications or debugging interfaces. All requests are fixtures.
import assert from 'node:assert/strict'
import { spawn, execFile } from 'node:child_process'
import { randomUUID } from 'node:crypto'
import { EventEmitter, once } from 'node:events'
import { existsSync, mkdirSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { basename, dirname, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { promisify } from 'node:util'
import { fileURLToPath, pathToFileURL } from 'node:url'

const [fixture, linked, dest] = process.argv.slice(2)
const cwd = process.cwd()
assert.equal(dest, resolve(cwd, 'Orbit'))
assert.match(basename(cwd), /^离线验收 .+$/)
assert.equal(process.env.DSH_HOME, resolve(cwd, 'profile-root'))
const local = createRequire(resolve(fixture, 'package.json'))
const load = name => import(pathToFileURL(local.resolve('@deepseek-ai/' + name)))
const [{Context}, {ArraySessionData, SessionDataService}, {Session, SessionStore},
  {checkSessionLog}, {SessionProjectionRegistry}, {ApprovalService, setApprovalPolicy}, {UserQuestionService},
  {attach, apply}, {Desktop}] = await Promise.all([
  ...['cordis', 'dsh-session-data', 'dsh-session-store', 'dsh-session', 'dsh-session-projection',
    'dsh-user-approval', 'dsh-user-questions'].map(load),
  import(pathToFileURL(resolve(linked, 'index.mjs'))), import(pathToFileURL(resolve(linked, 'desktop.mjs')))
])
assert.equal(typeof apply, 'function')
const executable = new Desktop().executable
assert.equal(executable, resolve(dest, 'Orbit.exe'))
console.log('Testing published dsh', JSON.parse(readFileSync(resolve(fixture, 'node_modules/@deepseek-ai/dsh/package.json'))).version)

const ctx = new Context()
for (const service of [SessionDataService, SessionStore, SessionProjectionRegistry, ApprovalService, UserQuestionService]) {
  await ctx.plugin(service)
}
const data = new ArraySessionData(checkSessionLog('orbit-release', undefined, undefined, undefined, 'snapshot'), ctx.sessionData)
const session = Session.fromData(data, {mode: 'create'})
const leave = ctx.sessions.enter(session)
ctx.sessions.announce(session)
const agent = {session, id: 'orbit-fixture'}
ctx.provide('agents', new Map([[agent.id, agent]]))
const events = []
const commands = []
const profile = resolve(cwd, 'Orbit QA')
mkdirSync(profile)
const allowed = /^(APPDATA|LOCALAPPDATA|USERPROFILE|USERNAME|SYSTEMROOT|WINDIR|PROGRAMDATA|PROGRAMFILES(?:\(X86\))?|TEMP|TMP|HOMEDRIVE|HOMEPATH|COMSPEC|NUMBER_OF_PROCESSORS|PROCESSOR_ARCHITECTURE|LANG|OS)$/i
const child = spawn(executable, ['--host-stdio', '--force-renderer-accessibility', '--user-data-dir=' + profile], {
  cwd: dest, windowsHide: true, env: Object.fromEntries(Object.entries(process.env).filter(([key]) => allowed.test(key))),
  stdio: ['pipe', 'pipe', 'ignore']
})
const finished = once(child, 'exit')
const desktop = Object.assign(new EventEmitter(), {
  ready: false,
  send(event) {
    if (!this.ready || !child.stdin.writable) return false
    events.push(event)
    child.stdin.write(JSON.stringify(event) + '\n')
    return true
  },
  close() { child.stdin.end() }
})
child.stdin.on('error', () => desktop.emit('disconnect'))
child.once('exit', () => { desktop.ready = false; desktop.emit('disconnect') })
const tag = randomUUID().slice(0,8)
const approval = `模拟测试 ${tag} 读取示例结果`
const question = `模拟测试 ${tag} 选择语言`
const close = attach(ctx, desktop, {
  timeoutSeconds: 20, permissions: {orbit_test_tool: {risk: 'low', summary: approval}}
})
const input = createInterface({input: child.stdout})
const waitReady = once(desktop, 'ready', {signal: AbortSignal.timeout(20_000)})
input.on('line', line => {
  if (!line.trim()) return
  const record = JSON.parse(line)
  if (record.type === 'ready') {
    assert.equal(desktop.ready, false)
    desktop.ready = true
    desktop.emit('ready')
  } else {
    commands.push(record)
    desktop.emit('command', record)
  }
})
const automation = fileURLToPath(new URL('orbit-window.ps1', import.meta.url))
const inspect = (text, button) => promisify(execFile)('powershell.exe', [
  '-NoProfile', '-NonInteractive', '-File', automation, String(child.pid), executable, text, ...(button ? [button] : [])
], {windowsHide:true, timeout:12_000})
const watchdog = setTimeout(() => child.kill(), 48_000)
try {
  await Promise.race([waitReady, finished.then(([code]) => { throw Error(`Orbit exited before ready (${code})`) })])
  assert.equal(events[0]?.type, 'session.started')
  session.append('turn/start', {turn: 1})
  await inspect('工作中')
  const request = () => ctx.approval.request({agent, toolName:'orbit_test_tool', reason:'redacted-test-reason'})
  const [outcome] = await Promise.all([request(), inspect(approval, '仅允许一次')])
  assert.equal(outcome, 'allowed-once')
  setApprovalPolicy(session, 'never')
  assert.equal(await request(), 'rejected')
  const [response] = await Promise.all([
    ctx.userQuestions.ask({agent, questions: [
      {id:'language', question, options:[{label:'中文'},{label:'英文'}]}
    ]}), inspect(question, '英文')
  ])
  assert.deepEqual(response, {answers:[{id:'language', selected:['英文']}]})
  session.append('turn/end', {turn:1, reason:{kind:'completed'}})
  assert.deepEqual(events.map(e => e.type), ['session.started', 'run.started', 'approval.requested',
    'approval.resolved', 'input.requested', 'input.resolved', 'run.succeeded'])
  assert.equal(events[3].payload.decision, 'approve')
  assert.equal(events[5].payload.option_id, 'o2')
  assert.ok(!JSON.stringify(events).includes('redacted-test-reason'))
  assert.deepEqual(commands.map(m => m.command), ['approval.respond','choice.respond'])
  for (const [i,kind] of ['approval','choice'].entries()) {
    const command = commands[i]
    assert.equal(command.schema_version, 'pet.commands.v1')
    assert.equal(command.session.session_id, session.id)
    assert.equal(command.request_id, events[2 + i * 2].payload[kind].request_id)
    assert.equal(command.request_id, events[3 + i * 2].payload.request_id)
  }
  // Only the retained result, after the one-shot animation, has a dismissal button.
  await inspect('已完成', '清除上次任务结果')
  await inspect('待机')
  console.log('PASS: real Orbit.exe ready, working badge, approval, dsh audit, never policy, choice, retained result and dismissal')
} finally {
  close()
  leave()
  await ctx.fiber.dispose()
  const timeout = setTimeout(() => child.kill(), 5000)
  const [code, signal] = await finished
  clearTimeout(timeout)
  clearTimeout(watchdog)
  assert.equal(signal, null)
  assert.equal(code, 0, `Window exited with code ${code}`)
  assert.ok(existsSync(resolve(profile, 'position.json')), 'App did not persist into the isolated profile')
  console.log('PASS: normal exit on stdin EOF, isolated desktop profile')
}
