import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Behavior, createMemory} from '../src/behavior.mjs'
import {PetStateMachine} from '../src/pet-state-machine.mjs'

const core = 'idle working thinking tool_running waiting approval_enter approval_hold approved success failed offline sleep'.split(' ')
const classic = {id: 'legacy', clips: Object.fromEntries(core.map(k => ['motion.' + k, k.toUpperCase()]))}
const motions = {}
function add(group, seconds, keys) {
  for (const key of keys.split(' ')) motions[key] = {group, seconds, loop: false, weight: 1, interrupt: .5}
}
add('transition', 1.3, 'focus wake settle')
add('work', 3.6, 'working_1 working_2 working_3 thinking_1 thinking_2 thinking_3 tool_running_1 tool_running_2 tool_running_3')
add('life', 4, 'life_1 life_2 life_3 life_4')
add('touch', 1.6, 'touch_head touch_body touch_side touch_repeat drag land')
add('secret', 4.5, 'secret_1 secret_2')
add('result', 2.3, 'success_1 failed_1')
const pack = {id: 'test', motions, clips: {...classic.clips, ...Object.fromEntries(Object.keys(motions).map(k => ['motion.' + k, k.toUpperCase()]))}}
const start = Date.UTC(2026, 0, 1)
function fixture(p = pack, opts = {}) {
  let now = start, seq = 0
  const clock = () => now, b = new Behavior(p, {clock, seed: 1405, ...opts})
  const host = new PetStateMachine(clock)
  const sync = () => {
    const {state, token} = host.snapshot()
    return b.sync(state, token)
  }
  function event(type, payload = {}, session_id = 'a') {
    host.ingest({schema_version: 'pet.events.v1', type, event_id: 'e' + (++seq), sequence: seq, session: {session_id}, payload})
    return sync()
  }
  const ask = (request_id, sid) => event('approval.requested', {approval: {
    request_id, risk: 'low', summary: '虚构审批', expires_at: new Date(now + 30000).toISOString(),
    options: [{id:'approve',label:'单次'}, {id:'reject',label:'拒绝'}]
  }}, sid)
  return {b, host, event, ask, sync, tick(ms, opt) { now += ms; sync(); return b.tick(opt) }}
}

test('请求抢占拖动和预演，提交不点头；只有同一会话、同一请求的有效回执能触发批准', () => {
  const {b, host, ask, tick, event} = fixture()
  b.preview('life_1')
  assert.equal(ask('q').key, 'approval_enter')
  const asking = tick(699)
  assert.equal(asking.key, 'approval_enter')
  assert.equal(tick(10, {finished: false}).key, 'approval_enter')
  const hold = tick(21, {finished: true})
  assert.equal(hold.key, 'approval_hold')
  assert.equal(hold.fade, 0)
  assert.equal(b.interact('head'), hold)
  assert.equal(b.preview('approved'), hold)
  assert.ok(host.respond(host.snapshot().prompt, 'approve'))
  assert.equal(tick(1200), hold)
  assert.equal(event('approval.resolved', {request_id: 'q', decision: 'approve'}, 'b'), hold)
  assert.equal(event('approval.resolved', {request_id: 'q', decision: 'reject'}).key, 'idle')
  assert.equal(b.interact('drag').key, 'drag')
  assert.equal(ask('second').key, 'approval_enter')
  assert.equal(b.interact('land').key, 'approval_enter')
  assert.equal(event('approval.resolved', {request_id: 'second', decision: 'approve'}).key, 'approved')
  assert.equal(event('tool.started').key, 'approved')
  assert.equal(tick(1200).reason, 'resume')
})

test('超时、撤回、断线与角色切换都不会产生批准动作；减弱动态保留等待姿态', () => {
  const {b, ask, event, host, tick} = fixture()
  b.configure({reduced: true})
  assert.equal(ask('exp').key, 'approval_hold')
  const pending = host.snapshot().prompt
  const next = new Behavior(classic, {reduced: true})
  assert.equal(next.sync(host.snapshot().state, host.snapshot().token).key, 'approval_hold')
  assert.equal(tick(30000).key, 'idle')
  assert.equal(host.respond(pending, 'approve'), null)
  assert.equal(event('approval.resolved', {request_id:'exp',decision:'approve'}).key, 'idle')
  ask('cancel')
  assert.equal(event('approval.resolved', {request_id:'cancel',decision:'cancel'}).key, 'idle')
  ask('disconnect')
  assert.equal(event('connection.changed', {online:false}, 'net').key, 'offline')
  assert.equal(host.snapshot().count, 0)
})

test('30 分钟单状态按冷却选池，连续工作不自动入睡；固定种子可重播', () => {
  function run(seed, personality, focus = false) {
    const {b, tick, event} = fixture({...pack, personality}, {seed, focus})
    const timeline = []
    let frame = event('tool.started')
    for (let n = 0; n < 18000; n++) {
      assert.equal(event('tool.progress'), frame)
      const next = tick(100)
      if (frame.serial !== next.serial) {
        frame = next
        if (!frame.quiet) timeline.push([n, frame.key])
      }
      assert.notEqual(frame.key, 'sleep')
      assert.equal(b.state, 'tool_running')
    }
    return timeline
  }
  const a = run(41)
  assert.deepEqual(a, run(41))
  assert.notDeepEqual(a, run(8))
  assert.equal(new Set(a.map(([, key]) => key)).size, 4)
  assert.ok(a.length > 25)
  for (let i = 1; i < a.length; i++) {
    assert.notEqual(a[i][1], a[i-1][1])
    assert.ok(a[i][0] - a[i-1][0] > 80)
  }
  assert.ok(run(41, {activity: 1, calm: 0}).length > run(41, {activity: 0, calm: 1}).length)
  assert.equal(run(41, {}, true).length, 0)
})

test('短工具调用连发不重启循环，稳定后转到新的姿势，任务结束收工再待机', () => {
  const {event, tick, b} = fixture()
  event('run.started')
  const seen = new Set()
  for (let i = 0; i < 100; i++) {
    event(i % 2 ? 'tool.started' : 'tool.finished')
    seen.add(tick(80).serial)
  }
  assert.ok(seen.size <= 3)
  assert.match(tick(1600).key, /^tool_running/)
  assert.match(event('run.succeeded').key, /^success/)
  assert.equal(tick(2300).key, 'settle')
  assert.equal(tick(1300).key, 'idle')
  assert.equal(b.state, 'idle')
})

test('切换设置不会把结束动作锁死在空闲状态，也不重计收工时间', () => {
  for (const flag of ['focus','reduced']) {
    for (const outcome of ['run.succeeded','run.failed']) {
      const {event,tick,b} = fixture()
      event('run.started')
      const shot = event(outcome)
      tick(1400)
      assert.equal(b.configure({[flag]:true}).key, shot.key)
      tick(200)
      assert.equal(b.configure({[flag]:false}).key, shot.key)
      assert.equal(tick(700).key, 'settle')
      assert.equal(tick(1300).key, 'idle')
    }
  }
})

test('危险信号优先于自发睡眠；不对等待重复催问，不因提交重启等待动作', () => {
  const {b, tick, ask, event} = fixture()
  tick(6000)
  assert.equal(tick(1800000).key, 'sleep')
  assert.equal(b.state, 'idle')
  assert.equal(ask('q').key, 'approval_enter')
  assert.equal(tick(800).key, 'approval_hold')
  event('approval.resolved', {request_id: 'q', decision: 'cancel'})
  event('input.requested', {choice: {
    request_id:'x', summary:'虚构问题', expires_at:new Date(start + 9000000).toISOString(),
    options:[{id:'1',label:'甲'}, {id:'2',label:'乙'}]
  }})
  const waiting = tick(3300)
  assert.equal(waiting.key, 'waiting')
  assert.equal(waiting.quiet, true)
  assert.equal(tick(1800000), waiting)
})

test('分区、连续点击、彩蛋、拖起保持、落地、靠边冷却与入睡唤醒', () => {
  const {b, tick} = fixture()
  for (const kind of ['head', 'side', 'body']) {
    assert.equal(b.interact(kind).key, 'touch_' + kind)
    tick(1700)
  }
  b.interact('head')
  tick(250)
  assert.equal(b.interact('side').key, 'touch_repeat')
  tick(260)
  b.interact('body')
  tick(260)
  assert.match(b.interact('body').key, /^secret_/)
  tick(5000)
  assert.equal(b.interact('drag').key, 'drag')
  assert.equal(tick(15000).key, 'drag')
  assert.equal(b.interact('land').key, 'land')
  tick(1700)
  assert.equal(b.interact('edge').reason, 'edge')
  tick(1700)
  assert.notEqual(b.interact('edge').reason, 'edge')
  assert.equal(tick(1800000).key, 'sleep')
  assert.equal(b.interact('body').key, 'wake')
})

test('只持久化计数和分钟摘要；跨重启问候、关闭、清零和储存故障', () => {
  let raw
  const storage = { getItem: () => raw, setItem: (_, v) => { raw = v } }
  const memory = createMemory(storage)
  const {b, tick, ask} = fixture(pack, {memory})
  tick(1234)
  b.interact('head')
  b.interact('side')
  ask('must-not-persist')
  assert.deepEqual(JSON.parse(raw), {enabled: true, pets: {test: {visits:1, touches:2, lastSeen:start}}})
  const restart = () => new Behavior(pack, {memory:createMemory(storage), clock: () => start + 6 * 3600000})
  const next = restart()
  assert.equal(next.tick().reason, 'return')
  next.memory.reset()
  assert.deepEqual(JSON.parse(raw), {enabled:true, pets:{}})
  assert.notEqual(restart().tick().reason, 'return')
  next.memory.enable(false)
  const disabled = restart()
  disabled.interact('head')
  assert.equal(disabled.memory.enabled, false)
  assert.deepEqual(JSON.parse(raw), {enabled:false})
  disabled.memory.enable(true)
  disabled.interact('head')
  assert.equal(restart().memory.read('test').touches, 1)
  const broken = createMemory({getItem: () => '{', setItem: () => {throw Error()}})
  assert.doesNotThrow(() => fixture(pack, {memory:broken}).b.interact('body'))
})

test('v1 可在缺少新动作时展示所有核心状态；残缺的可选池不会空白', () => {
  const {b, event, tick} = fixture(classic)
  for (const type of ['run.started', 'agent.thinking', 'tool.started', 'run.succeeded']) {
    assert.ok(core.includes(event(type).key))
    assert.ok(core.includes(tick(5000).key))
  }
  for (const kind of ['drag','land','head','side','body','edge']) {
    assert.ok(core.includes(b.interact(kind).key))
  }
  assert.equal(b.preview('missing').key, 'idle')
  assert.equal(b.preview('thinking').key, 'thinking')
  assert.equal(b.preview(null).key, 'idle')
})
