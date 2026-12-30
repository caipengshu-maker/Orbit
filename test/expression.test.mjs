import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {AnimationMixer, PropertyBinding, Vector2} from '../companion/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../companion/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {Behavior, createMemory} from '../src/behavior.mjs'
import {ExpressionClock} from '../src/expression.mjs'
import {Expression} from '../companion/src/expression.js'
import {Stage} from '../companion/src/stage.js'

const neutral = {key:'idle', reason:'rest', serial:1, quiet:true, emotion:'neutral', energy:.34}
const touch = {...neutral, key:'touch_head', reason:'touch', quiet:false, emotion:'warm', energy:.85}
const json = file => JSON.parse(readFileSync(file, 'utf8'))
const personality = {activity:.82, curiosity:.96, calm:.42, affinity:.88}

test('微表情按时间取样：10/15/30/60 fps 与掉帧下，耳、眼、头依次响应；慢眨、双眨与移开可复播', () => {
  function run(fps, seed) {
    let now = 0
    const score = new ExpressionClock(personality, {seed, clock: () => now})
    score.sample(neutral, {started:0})
    assert.ok(score.track(.8, -.6))
    const series = [], blink = new Map()
    for (let i = 0; i <= 240 * fps; ++i) {
      now = 1000 * i / fps
      const f = score.sample(neutral, {started:0})
      if (i % (fps / 5) === 0) series.push([f.ear, f.x, f.turn, f.open, f.blink])
      if (f.blink > .1) blink.set(score.blink.at, score.blink)
    }
    assert.ok(series[1][0] > series[1][1] && series[1][1] > 0 && !series[1][2])
    assert.ok(series[2][1] > series[2][2] && series[2][2] > 0)
    assert.ok(series[4][2] > .95)
    assert.ok(series.slice(30).some(row => row[1] < -.15))
    assert.ok([...blink.values()].some(b => b.repeat))
    assert.ok([...blink.values()].some(b => b.slow))
    assert.ok(blink.size > 18 && blink.size < 70)
    return series
  }
  const reference = run(60, 37)
  for (const fps of [30, 15, 10, 5]) assert.deepEqual(run(fps, 37), reference)
  assert.notDeepEqual(run(10, 41), reference)
})

test('熟悉度影响试探和靠近，松手后慢睁再看人；连击、宿主抢占和未叠加的预演不继承余韵', () => {
  function pet(bond, interrupt) {
    let now = 0
    const score = new ExpressionClock(personality, {seed:37, clock: () => now})
    const frames = []
    for (now of [0, 220, 680, 1530, 1740, 1950, 2340, 2800, 3810]) {
      const down = now < 1600
      const cue = down ? touch : {...neutral, serial:2}
      if (interrupt && now === 1740) score.sample({...cue, key:interrupt, serial:21}, {started:now})
      frames.push(score.sample(cue, {seconds:1.6, started:down ? 0 : 1600, bond}))
    }
    return frames
  }
  const first = pet(.13), friend = pet(.97)
  assert.ok(first[1].shy > friend[1].shy && first[2].lift < friend[2].lift)
  assert.ok(first[4].warm > first[5].warm && first[5].meet === 0 && first[6].meet === 1)
  assert.ok(friend[7].meet > first[7].meet && !friend[8].meet)
  for (const key of ['approval_enter','waiting','sleep','secret_1','drag','touch_repeat','focus','failed']) {
    const after = pet(.97, key)
    assert.ok(!after[4].warm && !after[6].meet, key)
  }
})

async function rig(pack) {
  const data = readFileSync(`characters/${pack.id}/${pack.runtime.model}`)
  const {scene:model, animations} = await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset, data.byteOffset + data.length), '')
  const mixer = new AnimationMixer(model), clips = {}, materials = new Set()
  for (const [k, name] of Object.entries(pack.clips)) clips[k.slice(7)] = mixer.clipAction(animations.find(a => a.name === name))
  model.traverse(o => { if (o.material) materials.add(o.material) })
  const find = name => model.getObjectByName(PropertyBinding.sanitizeNodeName(name))
  let now = 0
  const clock = () => now, memory = createMemory(null), behavior = new Behavior(pack, {clock, seed:37, memory})
  const stage = {model, pack, materials, behavior, motion:'idle', action:clips.idle, clips, clock,
    eyes:pack.stage.eyes.map(find), fins:pack.stage.secondary.map(find), head:find(pack.anchors.gaze).parent,
    aim:new Vector2(), look:new Vector2(), reaction:pack.stage.reaction, retired:new Map(), cue:behavior.frame}
  stage.pose = (time, cue) => {
    now = time
    stage.cue = cue?.() ?? behavior.tick()
    stage.action = clips[stage.cue.key]
    mixer.stopAllAction()
    stage.action.reset().play()
    stage.action.time = stage.cue.quiet ? 0 : (now - behavior.started) / 1000
    mixer.update(0)
  }
  stage.setNow = value => { now = value }
  stage.mixer = mixer
  return stage
}

function poseOf(nodes) {
  return nodes.map(o => [o.visible, ...o.position, ...o.quaternion, ...o.scale])
}

test('实际 GLB：静候允许微动，表情层逐帧归还变换、可见性和眼灯；单眼等比开合，原片和审批独占', async () => {
  const registry = json('characters/registry.json')
  for (const {manifest} of registry.characters) {
    const pack = json('characters/' + manifest)
    const s = await rig(pack)
    const baseMaterials = [...s.materials], ex = new Expression(s, {seed:37})
    assert.ok(ex.active, pack.id)
    const nodes = [s.head, ...s.eyes, ...s.fins, ...ex.detail, ...ex.cheeks, ...ex.smiles, ...ex.brows]
    assert.ok(nodes.every(Boolean), `${pack.id}：映射指向不存在的关节`)
    const lights = () => [...s.materials].map(m => m.emissiveIntensity)
    s.pose(6100)
    assert.equal(s.cue.quiet, true)
    assert.equal(ex.track(.84, -.67), true)
    s.pose(6880)
    const before = poseOf(nodes), saved = lights()
    ex.begin(.1)
    assert.notDeepEqual(poseOf(nodes), before)
    if (s.eyes.length === 1) assert.ok(Math.abs(s.eyes[0].scale.x - s.eyes[0].scale.y) < 1e-6)
    ex.end()
    assert.deepEqual(poseOf(nodes), before, pack.id)
    assert.deepEqual(lights(), saved)
    s.pose(7100, () => s.behavior.interact('head'))
    s.pose(7600)
    const authored = poseOf(s.eyes)
    ex.begin(.1)
    if (pack.stage.expression.authoredEyes.includes('touch_head')) assert.deepEqual(poseOf(s.eyes), authored)
    ex.end()
    s.pose(7700, () => s.behavior.preview('touch_head'))
    s.pose(8000)
    for (const change of [() => {}, () => s.pose(8120, () => s.behavior.sync('requesting_approval')), () => s.pose(9010)]) {
      change()
      const still = poseOf(nodes)
      ex.begin(.1)
      assert.equal(ex.sample, null)
      assert.deepEqual(poseOf(nodes), still)
      ex.end()
    }
    assert.equal(s.cue.key, 'approval_hold')
    ex.close()
    assert.deepEqual([...s.materials], baseMaterials)
    assert.equal(new Expression({...s, pack:{...pack, stage:undefined}}).active, false)
    assert.equal(new Expression({...s, pack:{...pack, stage:{eyes:[]}}}).active, false)
  }
})

test('真实触摸片段在混合和低帧率中保持可见眼形；关闭记忆或减弱动态会清除余韵', async () => {
  const pack = json('characters/pip/character.manifest.json')
  const ms = Math.round(pack.motions.touch_head.seconds * 1000)
  for (const fps of [60, 30, 15, 10]) {
    const s = await rig(pack)
    const ex = new Expression(s, {seed:37})
    s.pose(6100)
    ex.begin(1/fps); ex.end()
    const from = s.action, action = s.clips.touch_head
    s.canvas = {dataset:{}}
    s.play = Stage.prototype.play
    const apply = Stage.prototype.apply.bind(s)
    apply(s.behavior.interact('head'))
    let blendedIn = false, blendedOut = false
    for (let i = 0; i <= (ms + 400) * fps / 1000; ++i) {
      s.setNow(6100+i*1000/fps)
      s.mixer.update(i ? 1/fps : 0)
      for (const [clip,end] of s.retired) if (s.mixer.time >= end) {
        clip.stop()
        s.retired.delete(clip)
      }
      apply(s.behavior.tick())
      const before = poseOf(s.eyes)
      ex.begin(1/fps)
      if (from.getEffectiveWeight() > .05 && action.getEffectiveWeight() > .05) {
        if (s.cue.key === 'touch_head') blendedIn = true
        if (s.cue.key === 'idle') blendedOut = true
      }
      for (let j = 0; j < 2; ++j) {
        const pupil = s.eyes[j], smile = ex.smiles[j]
        assert.ok((pupil.visible && pupil.scale.x > .34 && pupil.position.z > .682) ||
          (smile.visible && smile.scale.x > .34 && smile.position.z > .7), `眼形断裂：${fps} fps 的第 ${i} 帧`)
      }
      ex.end()
      assert.deepEqual(poseOf(s.eyes), before)
    }
    if (fps > 10) assert.ok(blendedIn, `未混入触摸：${fps} fps`)
    assert.ok(blendedOut, `未混回待机：${fps} fps`)
    assert.ok(ex.sample.warm > .6)
    s.behavior.memory.enable(false)
    s.setNow(6600 + ms)
    apply(s.behavior.tick())
    ex.begin(.05)
    assert.equal(ex.sample.warm, 0)
    ex.end()
    s.reduced = true
    ex.begin(.05)
    assert.equal(ex.sample, null)
    ex.close()
  }
})
