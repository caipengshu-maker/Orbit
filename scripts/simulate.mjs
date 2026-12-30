// Deterministic, headless presentation replay using the production state machine.
// The record contains animation decisions, not raw host events or command data.
import assert from 'node:assert/strict'
import {readFileSync, mkdirSync, writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {PetStateMachine} from '../src/pet-state-machine.mjs'
import {Behavior} from '../src/behavior.mjs'

const root = fileURLToPath(new URL('../', import.meta.url))
const read = file => JSON.parse(readFileSync(join(root, file), 'utf8'))
const cast = read('characters/registry.json').characters.map(c => read('characters/' + c.manifest))
const origin = Date.UTC(2026, 0, 1), seed = 0x0b175eac, resolution = 100
const halfHour = 1800000, day = 8 * 3600000
const scenarios = {
  idle: '空闲', working: '持续工作', thinking: '持续思考', tool_running: '持续工具',
  burst: '短工具连发', waiting_for_input: '等待回答', requesting_approval: '审批等待',
  mixed: '交替工作与抢占'
}
const summary = []
const directories = join(root, 'evidence')
mkdirSync(directories, {recursive:true})
for (const pack of cast) {
  const traces = {}
  for (const [scenario, description] of Object.entries(scenarios)) {
    const duration = scenario === 'mixed' ? day : halfHour
    let t = 0, sequence = 0, count = 0, lastSerial = -1, lastKey, lastAt, lastScheduled
    let interrupts = 0, resumes = 0, grants = 0, repeats = 0, shortest = Infinity
    let scheduledGap = Infinity, resultBreaks = 0
    let prev, expected = 'idle'
    const clock = () => origin + t
    const b = new Behavior(pack, {clock, seed})
    const host = new PetStateMachine(clock)
    const trace = [], distinct = new Set()
    const allowMotion = () => !b.frame.quiet && !['request', 'question', 'receipt', 'focus', 'settle'].includes(b.frame.reason)
    const send = (type, payload = {}) => {
      const frame = {type, payload, sequence: ++sequence, event_id: String(sequence), schema_version: 'pet.events.v1', session: {session_id: 'sim'}}
      assert.ok(host.ingest(frame), 'invalid fixture at ' + t + 'ms')
      const {state, token} = host.snapshot()
      b.sync(state, token)
    }
    const prompt = (approval, ms) => {
      const data = {request_id: 'sim-' + t, expires_at: new Date(clock() + ms).toISOString(), summary: '模拟请求',
        risk: 'low', options: [{id:'reject',label:'甲'},{id:'approve',label:'乙'}]}
      send(approval ? 'approval.requested' : 'input.requested', {[approval ? 'approval' : 'choice']:data})
      assert.equal(b.tick().key, approval ? 'approval_enter' : 'waiting')
    }
    if (scenario === 'working' || scenario === 'burst') send('run.started')
    if (scenario === 'thinking') send('agent.thinking')
    if (scenario === 'tool_running') send('tool.started')
    if (scenario === 'waiting_for_input' || scenario === 'requesting_approval') prompt(scenario === 'requesting_approval', halfHour + 5000)

    for (; t < duration; t += resolution) {
      if (scenario === 'burst') send(t % 400 < 200 ? 'tool.started' : 'tool.finished')
      if (scenario === 'tool_running' && t % 500 === 0) send('tool.progress')
      if (scenario === 'mixed') {
        // One 20-minute cycle: long task, a 200 ms chatter burst, three different
        // resolutions, choice, completion and enough time at rest for a nap.
        const cycle = 1200000, offset = t % cycle
        const actions = {
          0: 'run.started', 43000: 'agent.thinking', 87000: 'tool.started',
          159000: 'tool.finished', 198000: 'tool.started', 287000: 'tool.finished',
          300000: (Math.floor(t / cycle) % 3 ? 'run.succeeded' : 'run.failed')
        }
        if (actions[offset]) send(actions[offset])
        if (offset >= 159100 && offset < 171100) send(offset % 400 < 200 ? 'tool.started' : 'tool.finished')
        if ([600, 93000, 191000].includes(offset)) {
          prompt(true, offset === 191000 ? 3100 : 15000)
          interrupts++
          expected = offset === 600 ? 'approved' : offset === 93000 ? 'idle' : 'working'
        }
        if ([1800, 94200, 192200].includes(offset)) {
          const command = host.respond(host.snapshot().prompt, 'approve')
          assert.ok(command)
          assert.equal(host.respond(host.snapshot().prompt, 'approve'), null)
          assert.equal(b.frame.key, 'approval_hold')
        }
        if (offset === 3600 || offset === 96000) {
          send('approval.resolved', {request_id:host.snapshot().prompt.requestId, decision:offset === 3600 ? 'approve' : 'cancel'})
          assert.equal(b.state, expected)
          if (offset === 96000) send('tool.started')
        }
        if (offset === 194100) {
          assert.equal(host.snapshot().prompt, undefined)
          assert.equal(host.snapshot().state, expected)
        }
        if (offset === 221000) {prompt(false, 15000); interrupts++}
        if (offset === 224000) send('input.resolved', {request_id:host.snapshot().prompt.requestId, option_id:'reject'})
      }
      const {state, token} = host.snapshot()
      b.sync(state, token)
      const frame = b.tick()
      assert.ok(pack.clips['motion.' + frame.key])
      if (state !== 'idle') assert.notEqual(frame.key, 'sleep')
      if (frame.key === 'approved') assert.equal(state, 'approved')
      if (state === 'requesting_approval') assert.ok(['approval_enter','approval_hold'].includes(frame.key))
      if (state === 'waiting_for_input') assert.equal(frame.key, 'waiting')
      if (prev && ['requesting_approval','waiting_for_input','approved'].includes(prev) && !['requesting_approval','waiting_for_input','approved'].includes(state)) resumes++
      prev = state
      if (frame.serial === lastSerial) continue
      if (frame.reason === 'receipt') grants++
      trace.push([t, state, frame.key, frame.reason, Number(frame.quiet)])
      lastSerial = frame.serial
      if (allowMotion()) {
        count++
        if (lastAt != null) shortest = Math.min(shortest, t - lastAt)
        if (['variation','life','secret'].includes(frame.reason)) {
          if (lastScheduled != null) scheduledGap = Math.min(scheduledGap, t - lastScheduled)
          lastScheduled = t
        }
        if (frame.reason === 'result' && lastAt != null && t - lastAt < 8000) resultBreaks++
        if (lastKey === frame.key) repeats++
        distinct.add(frame.key)
        lastKey = frame.key
        lastAt = t
      }
    }
    if (scenario === 'mixed') {
      assert.equal(grants, 24)
      assert.equal(resumes, 96)
      if (pack.schema_version === 'pet.character.v3') assert.equal(repeats, 0)
    } else {
      assert.equal(grants, 0)
      if (pack.schema_version === 'pet.character.v3') {
        if (['working','thinking','tool_running'].includes(scenario)) {
          assert.ok(distinct.size >= 3 && count >= 10 && count < 160)
          assert.ok(shortest >= 8000)
        }
        assert.equal(repeats, 0)
        if (scenario === 'waiting_for_input' || scenario === 'requesting_approval') assert.equal(trace.length, 2)
      }
    }
    if (pack.schema_version === 'pet.character.v3') assert.ok(scheduledGap>=8000, `${pack.id}/${scenario}: scheduled actions too close`)
    summary.push({id:pack.id, scenario, description, ms:duration, events:sequence, transitions:trace.length, count,
      shortestAutonomousMs:isFinite(scheduledGap) ? scheduledGap : null, resultBreaks,
      distinct:distinct.size, repeats, shortestMs:isFinite(shortest) ? shortest : null, interrupts, resumes, grants})
    traces[scenario] = trace
  }
  writeFileSync(join(directories, `simulation-${pack.id}.json`), JSON.stringify({seed, resolution, schema:pack.schema_version,
    id:pack.id, columns:['ms','state','key','reason','quiet'], traces}) + '\n')
  console.log(pack.id, pack.schema_version, '7 × 30min + 8h simulated')
}
writeFileSync(join(directories, 'simulation.json'), JSON.stringify({seed, resolution, summary}, null, 2) + '\n')
const report = `# Orbit · 行为调度回放

纯逻辑模拟，未启动桌面端或公司工具，不计为实机运行时间。每只以固定种子 ${seed}、时钟步长 ${resolution} ms，运行七段各 30 分钟与一段 8 小时回放。输入均为虚构事件；为观察长时间安静等待，专用测试请求的有效期刻意延长至 30 分 5 秒，不改变产品的超时设置。

显著动作按非静候片段计，扣除必须的请求、询问、确认、进场专注与收工过渡。相邻重复指连续两次显著动作选择同一键，间隔按它们的开始时刻计算；不把审批等待、休眠呼吸等基础循环计入。8 小时轨迹包括固定的外部触发和打断；抢占与恢复分别按新请求、离开请求或批准状态计。每轮包含提交后批准、撤回、超时及单选，重复点击不能再提交。常规短工具连发每秒 10 个事件，持续工具每秒 2 条进度。

重新生成：\`node scripts/simulate.mjs\`。汇总数据见 [simulation.json](simulation.json)。各行角色链接为逐次调度轨迹，列为毫秒、宿主状态、片段、原因、是否静候。

${summary.filter(s=>s.scenario==='mixed'&&s.shortestAutonomousMs).length ? `8 小时混合回放中，自动换姿、生活动作和彩蛋之间的最短间隔为 ${Math.min(...summary.filter(s=>s.scenario==='mixed'&&s.shortestAutonomousMs).map(s=>s.shortestAutonomousMs))/1000} 秒。宿主结果到达会直接打断当前表演，不受自主动作的间隔限制。各场景最短自主间隔见 \`shortestAutonomousMs\`，距前一显著动作不足 8 秒就收到结果的次数见 \`resultBreaks\`。` : ''}

|伙伴|场景|事件|调度变化|显著动作|种类|相邻重复|最短间隔 (秒)|抢占 / 恢复 / 确认|
|---|---|---:|---:|---:|---:|---:|---:|---:|
${summary.map(s => `|[${s.id}](simulation-${s.id}.json)|${s.description}|${s.events}|${s.transitions}|${s.count}|${s.distinct}|${s.repeats}|${s.shortestMs ? s.shortestMs / 1000 : '—'}|${s.interrupts} / ${s.resumes} / ${s.grants}|`).join('\n')}
`
writeFileSync(join(directories, 'simulation.md'), report)
