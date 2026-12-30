// Inspect the same GLBs and evaluate the same scene graph as the desktop renderer.
import { createHash } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import * as T from '../companion/node_modules/three/build/three.module.js'
import { GLTFLoader } from '../companion/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import { shots } from '../src/pet-state-machine.mjs'
import { checkPack,stageNodes } from '../companion/desktop/pack.mjs'
import { library } from '../companion/desktop/library.mjs'

const base = resolve(import.meta.dirname, '../characters')
const collection=['pip','forge','luma','beat','ink','fold','mochi','nova','mio','zip','helio']
const json = async path => JSON.parse(await readFile(path, 'utf8'))
const loops = ['idle', 'working', 'thinking', 'tool_running', 'waiting', 'approval_hold', 'offline', 'sleep']
const once = { approval_enter: 700, ...shots }
const intents = [...loops, ...Object.keys(once)]
const fps = 30, seamTolerance = 1e-4
const unique = list => new Set(list).size === list.length
const text = s => typeof s === 'string' && s.length > 0 && s === s.trim()
function check(ok, message) { if (!ok) throw Error(message) }

function checkManifest(pack, id) {
  // The shipping collection must pass the full contract. Add-on packs can opt
  // into extended motion groups incrementally, even when bundled via registry.
  checkPack(pack,collection.includes(id)||(!process.argv.includes('--all')&&!process.argv.includes('--external')&&pack.schema_version==='pet.character.v3'))
  if(collection.includes(id)){
    check(pack.asset_version==='3.1.0'&&pack.stage.expression&&pack.stage.finish,'内置角色缺少 3.1 资产或舞台声明')
    check(!!pack.stage.arrival===(id==='helio'),'专属登场声明错误')
  }
  if(id==='helio'){
    check(pack.materials.slots.join()==='primary,secondary,accent,jade,seal,eye','御翠鎏金槽位错误')
    const first=pack.materials.presets[0]
    check(first.name==='御翠鎏金'&&first.colors.join()==='#075B46,#071F20,#D5AF65,#27A47B,#B33129,#FFF0C6','御翠鎏金默认色错误')
  }
  check(pack.id === id, '清单 id 不匹配')
  for (const field of ['asset_version', 'display_name', 'role']) check(text(pack[field]), `缺少 ${field}`)
  for (const [field, extension] of [['model', '.glb'], ['preview', '.png']]) {
    const name = pack.runtime?.[field]
    check(text(name) && /^[a-zA-Z0-9_-][a-zA-Z0-9_.-]*$/.test(name) &&
      !name.includes('..') && name.endsWith(extension), `无效的 runtime.${field}`)
  }
  const clips = intents.map(intent => pack.clips?.['motion.' + intent])
  check(clips.every(text) && unique(clips),
    `clips 应准确映射 ${intents.length} 个独立动作，缺少：${intents.filter((k, i) => !text(clips[i])).join(', ') || '无'}`)
  const { slots, presets } = pack.materials ?? {}
  check(Array.isArray(slots) && slots.every(text) && unique(slots) &&
    ['primary', 'secondary', 'accent', 'eye'].every(s => slots.includes(s)), '材质槽缺失或重复')
  check(Array.isArray(presets) && presets.length && unique(presets.map(p => p.name)), '配色名称为空或重复')
  for (const { name, colors } of presets) {
    check(text(name) && Array.isArray(colors) && colors.length === slots.length &&
      colors.every(c => /^#[a-fA-F0-9]{6}$/.test(c)), `配色 ${name} 应逐槽提供 #RRGGBB`)
  }
}

function checkFiles(raw, png, runtime) {
  check(createHash('sha256').update(raw).digest('hex') === runtime.sha256, 'runtime.sha256 与 GLB 不符')
  if(runtime.preview_sha256)check(createHash('sha256').update(png).digest('hex')===runtime.preview_sha256,'预览摘要不符')
  check(png.length > 32 && png.toString('hex', 0, 8) === '89504e470d0a1a0a' &&
    png.toString('ascii', 12, 16) === 'IHDR' && png.readUInt32BE(16) && png.readUInt32BE(20) &&
    png.toString('ascii', png.length - 8, png.length - 4) === 'IEND', '预览图不是完整的 PNG')
  check(raw.length > 20 && raw.toString('ascii', 0, 4) === 'glTF' && raw.readUInt32LE(4) === 2 &&
    raw.readUInt32LE(8) === raw.length && raw.toString('ascii', 16, 20) === 'JSON', '无效的 GLB 2.0 文件头')
  // No additional files or remote URLs are part of the Vite asset list.
  const doc = JSON.parse(raw.toString('utf8', 20, 20 + raw.readUInt32LE(12)))
  check(doc.buffers?.length === 1 && !doc.buffers[0].uri && !doc.images?.length,
    '离线校验使用单一内嵌缓冲区和纯材质，请移除图片纹理和外部资源')
}
function checkScene(scene, pack) {
  const nodes = [], names = new Map(), materials = new Map()
  let triangles = 0, meshes = 0
  scene.traverse(node => {
    nodes.push(node)
    if (node.name) {
      check(!names.has(node.name), `节点重名：${node.name}`)
      names.set(node.name, node)
    }
    if (!node.isMesh) return
    meshes++
    const { geometry, material } = node
    const vertices = geometry.attributes.position
    check(vertices?.count && vertices.itemSize === 3, `${node.name} 缺少顶点坐标`)
    for (const [attribute, data] of Object.entries(geometry.attributes)) {
      check(data.array.every(Number.isFinite), `${node.name}.${attribute} 含无效数值`)
    }
    const index = geometry.index
    if (index) check(index.array.every(i => i < vertices.count), `${node.name} 索引超出顶点范围`)
    const count = index?.count ?? vertices.count
    check(count && count % 3 === 0, `${node.name} 三角面数量异常`)
    triangles += count / 3
    check(material?.color?.isColor, `${node.name} 需要可着色的单一材质`)
    materials.set(material.name, material)
  })
  check(meshes > 0, '缺少可渲染的网格')
  for (const slot of pack.materials.slots) {
    check(materials.has(slot), `未使用材质槽 ${slot}`)
  }
  check(materials.get('eye').emissive?.isColor, 'eye 材质不支持自发光')
  const anchors = ['gaze', 'fx_head', 'fx_body', 'shadow', 'status'].map(key => {
    const name = pack.anchors?.[key]
    check(text(name) && names.has(name), `未找到锚点 ${key}: ${name}`)
    return name
  })
  check(unique(anchors), '多个锚点指向同一节点')
  for(const key of stageNodes(pack.stage))
    check(names.has(T.PropertyBinding.sanitizeNodeName(key)),`叠加节点缺失：${key}`)
  const bounds = new T.Box3().setFromObject(scene, true)
  check(bounds.getSize(new T.Vector3()).toArray().every(x => x > 0 && Number.isFinite(x)), '模型尺寸异常')
  return { nodes, meshes, triangles }
}
function checkTracks(scene, clip) {
  check(clip.tracks.length && unique(clip.tracks.map(t => t.name)), `${clip.name} 轨道为空或重复`)
  for (const track of clip.tracks) {
    const label = `${clip.name} / ${track.name}`
    const { nodeName, propertyName } = T.PropertyBinding.parseTrackName(track.name)
    const target = T.PropertyBinding.findNode(scene, nodeName)
    check(target && ['position', 'quaternion', 'scale'].includes(propertyName) && target[propertyName],
      `${label} 无法绑定到节点变换`)
    const width = propertyName === 'quaternion' ? 4 : 3
    const { times, values } = track
    check(times.length >= 2 && values.length === times.length * width && values.every(Number.isFinite),
      `${label} 关键帧维数或数值错误`)
    check(times[0] === 0 && Math.abs(times.at(-1) - clip.duration) < 1e-5 &&
      times.every((v, i) => Number.isFinite(v) && (!i || v > times[i - 1])), `${label} 时间轴不完整或不递增`)
    if (propertyName === 'quaternion') {
      const q = new T.Quaternion()
      for (let i = 0; i < values.length; i += width) {
        check(Math.abs(q.fromArray(values, i).length() - 1) < 1e-4, `${label} 第 ${i / width} 帧四元数未归一化`)
      }
    }
  }
}

// Compare evaluated world transforms, not raw quaternion signs or channel order.
function deviation(a, b) {
  let max = 0
  for (let i = 0; i < a.length; i++) max = Math.max(max, Math.abs(a[i] - b[i]))
  return max
}
function evaluate(mixer, scene, nodes, clip) {
  const action = mixer.clipAction(clip)
  action.clampWhenFinished = true
  action.setLoop(T.LoopOnce, 1).play()
  const frames = Math.ceil(clip.duration * fps - 1e-5)
  const pose = new Float64Array(nodes.length * 16)
  let first, movement = 0
  for (let i = 0; i <= frames; i++) {
    mixer.setTime(i === frames ? clip.duration : i / fps)
    scene.updateMatrixWorld(true)
    for (let n = 0; n < nodes.length; n++) nodes[n].matrixWorld.toArray(pose, n * 16)
    check(pose.every(Number.isFinite), `${clip.name} 第 ${i} 帧姿态无效`)
    if (!i) first = pose.slice()
    else movement = Math.max(movement, deviation(first, pose))
  }
  action.stop()
  check(movement > 1e-5, `${clip.name} 没有产生变换`)
  return { first, last: pose, samples: frames + 1 }
}

// Compare local joint paths instead of counting moving descendants. Uniform phase
// samples and L2 normalization remove speed and amplitude as differentiators.
function signature(clip,key){
  const paths=new Map()
  let norm=0
  for(const track of clip.tracks){
    const interpolant=track.createInterpolant(),a=[],start=interpolant.evaluate(0).slice()
    let previous=start
    for(let i=1;i<=32;i++){
      const v=interpolant.evaluate(clip.duration*i/32).slice()
      if(v.length===4&&v.reduce((sum,x,j)=>sum+x*previous[j],0)<0)
        for(let j=0;j<4;j++)v[j]*=-1
      for(let j=0;j<v.length;j++){const d=v[j]-start[j];a.push(d);norm+=d*d}
      previous=v
    }
    paths.set(track.name,a)
  }
  check(norm>1e-7,`${key} 运动不足`)
  return {key,paths,norm:Math.sqrt(norm)}
}
function compare(list){
  const pairs=[]
  for(let i=1;i<list.length;i++)for(let j=0;j<i;j++){
    const a=list[i],b=list[j]
    let dot=0
    for(const [name,path] of a.paths){
      const other=b.paths.get(name)
      if(other)for(let k=0;k<path.length;k++)dot+=path[k]*other[k]
    }
    const similarity=Math.abs(dot)/(a.norm*b.norm)
    check(similarity<.999995,`几乎相同的运动：${a.key} / ${b.key}`)
    pairs.push({a:a.key,b:b.key,similarity:+similarity.toFixed(5)})
  }
  pairs.sort((a,b)=>b.similarity-a.similarity)
  return {pairs:pairs.length,closest:pairs[0],review:pairs.filter(x=>x.similarity>=.94)}
}
function checkMotion({ scene, animations }, nodes, pack) {
  const mixer = new T.AnimationMixer(scene)
  const clips = new Map(animations.map(clip => [clip.name, clip]))
  check(clips.size === animations.length, 'GLB 有同名动作')
  let tracks = 0, samples = 0, maxLoopGap = 0, enterEnd, holdStart,idleStart,arrival
  const actions=Object.keys(pack.clips).map(k=>k.slice(7))
  const samplesByKey=[]
  for (const key of actions) {
    const name = pack.clips['motion.' + key], clip = clips.get(name)
    check(clip, `GLB 缺少动作 ${name}`)
    check(Number.isFinite(clip.duration) && clip.duration >= 1 / fps && clip.duration <= 60, `${name} 时长超出范围`)
    if (key in once) check(Math.abs(clip.duration * 1000 - once[key]) < 1, `${name} 应为 ${once[key]} 毫秒`)
    checkTracks(scene, clip)
    if(pack.motions?.[key])check(Math.abs(clip.duration-pack.motions[key].seconds)<.001,`${key} 时长与清单不符`)
    samplesByKey.push(signature(clip,key))
    const pose = evaluate(mixer, scene, nodes, clip)
    tracks += clip.tracks.length
    samples += pose.samples
    if (loops.includes(key)) {
      const gap = deviation(pose.first, pose.last)
      check(gap <= seamTolerance, `${name} 首尾姿态不连续，偏差 ${gap}`)
      maxLoopGap = Math.max(maxLoopGap, gap)
    }
    if (key === 'approval_enter') enterEnd = pose.last
    if (key === 'approval_hold') holdStart = pose.first
    if (key === 'idle') idleStart=pose.first
  }
  if(pack.stage?.arrival){
    const a=pack.stage.arrival,clip=clips.get(a.clip)
    checkTracks(scene,clip)
    const pose=evaluate(mixer,scene,nodes,clip)
    const idleGap=deviation(pose.last,idleStart)
    check(idleGap<=seamTolerance,`登场落位接待机不连续 ${idleGap}`)
    check(Math.abs(clip.duration-a.seconds)<.001,'登场时长不符')
    arrival={clip:a.clip,idleGap,seconds:a.seconds,groups:a.groups.length,tracks:clip.tracks.length,samples:pose.samples}
    compare([...samplesByKey,signature(clip,'arrival')])
  }
  const approvalGap = deviation(enterEnd, holdStart)
  check(approvalGap <= seamTolerance, `审批进场与等待动作不连续，偏差 ${approvalGap}`)
  return { intents: actions.length, tracks, samples, loops: loops.length, maxLoopGap, approvalGap,arrival,...compare(samplesByKey) }
}
async function validate({ id, manifest }, root=base) {
  check(text(id) && /^[a-z0-9_-]+$/.test(id) && manifest === `${id}/character.manifest.json`, '角色路径不符合目录规范')
  const {p:pack,raw,png} = await library(root).inspect(resolve(root,id))
  checkManifest(pack, id)
  checkFiles(raw, png, pack.runtime)
  const gltf = await new GLTFLoader().parseAsync(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength), '')
  const { nodes, meshes, triangles } = checkScene(gltf.scene, pack)
  const motion = checkMotion(gltf, nodes, pack)
  return { id, display_name: pack.display_name, meshes, triangles, presets: pack.materials.presets.length, ...motion }
}

const report = { ok: false, characters: [], errors: [] }
try {
  const registry = await json(resolve(base, 'registry.json'))
  check(registry.schema_version === 'pet.character.registry.v1' && Array.isArray(registry.characters) &&
    registry.characters.length, '角色目录为空或版本错误')
  const ids = registry.characters.map(c => c.id)
  check(unique(ids) && ids.includes(registry.default_character), '角色 ID 重复或缺少默认角色')
  if(process.argv.includes('--all'))check(registry.default_character==='pip'&&collection.every((id,i)=>ids[i]===id),'内置角色缺失或顺序错误')
  const only=process.argv.filter(a=>a.startsWith('--id=')).map(x=>x.slice(5))
  const targets=only.length?only.map(id=>({id,manifest:id+'/character.manifest.json'})):registry.characters
  const results = await Promise.allSettled(targets.map(p=>validate(p)))
  results.forEach((result, i) => {
    if (result.status === 'rejected') report.errors.push(`${targets[i].id}: ${result.reason.message}`)
    else report.characters.push(result.value)
  })
  report.classic=await validate({id:'pip-classic',manifest:'pip-classic/character.manifest.json'},resolve(base,'../test/fixtures'))
  if(process.argv.includes('--all'))for(const id of collection){
    const entry=report.characters.find(c=>c.id===id)
    check(entry?.intents>=45&&entry.presets>=(id==='helio'?6:5),`${id} 未达到动作或配色门槛`)
  }
} catch (error) {
  report.errors.push(`registry: ${error.message}`)
}
report.ok = !report.errors.length
console.log(JSON.stringify(report, null, 2))
if (!report.ok) process.exitCode = 1
