// Shared by Electron's local importer, Vite's renderer and the release checks.
export const loops=['idle','working','thinking','tool_running','waiting','approval_hold','offline','sleep']
export const core=[...loops,'approval_enter','approved','success','failed']
export const categories={
  core, work:['working','thinking','tool_running'].flatMap(x=>[1,2,3].map(n=>x+'_'+n)),
  life:Array.from({length:8},(_,i)=>'life_'+(i+1)),touch:['touch_head','touch_body','touch_side','touch_repeat','drag','land'],
  result:['success_1','success_2','failed_1','failed_2'], transition:['wake','focus','settle'],secret:['secret_1','secret_2','secret_3']
}
export const keys=Object.values(categories).flat()
const text=x=>typeof x==='string'&&x.trim()===x&&x.length>0&&x.length<=100
const list=(arr,min,max)=>Array.isArray(arr)&&arr.length>=min&&arr.length<=max
const all=(arr,n,lo,hi)=>list(arr,n,n)&&arr.every(x=>Number.isFinite(x)&&x>=lo&&x<=hi)
const unique=arr=>new Set(arr).size===arr.length
function check(ok,msg){if(!ok)throw Error(msg)}
const styles=['receiver','treads','foil','sync','sneak','crest','shell','aperture','fluke','brake','orbits']
export function stageNodes(s){
  return [...s?.eyes??[],...s?.secondary??[],...Object.values(s?.expression?.nodes??{}).flat(),
    ...s?.finish?.contacts?.map(c=>c.node)??[],...s?.arrival?.groups?.map(g=>g.node)??[]]
}
function checkStage(s,clips){
  const e=s?.expression,f=s?.finish,a=s?.arrival
  if(e!=null){
    check(styles.includes(e.style)&&all(e.travel,3,0,1)&&all(e.gain,3,.03,2)&&e.gain[0]<=e.gain[1],'表情范围无效')
    check(e.nodes&&Object.keys(e.nodes).length===4&&['brows','smiles','cheeks','detail'].every(k=>{
      const ns=e.nodes[k];return list(ns,0,16)&&unique(ns)&&ns.every(text)
    }),'表情节点无效')
    check(list(e.authoredEyes,0,keys.length)&&unique(e.authoredEyes)&&e.authoredEyes.every(k=>keys.includes(k)&&clips['motion.'+k]),'眼形占用无效')
  }
  if(f!=null)check(typeof f.hover==='boolean'&&list(f.contacts,0,12)&&f.contacts.every(c=>
    text(c?.node)&&all(c.offset,3,-4,4)&&all(c.size,2,.01,6)),'接触阴影无效')
  if(a!=null){
    check(text(a.clip)&&!Object.values(clips).includes(a.clip)&&a.seconds===5.2&&list(a.groups,6,128),'独立登场无效')
    const kinds=['claw','eye','head','body','tail','core'],limits=[.4,1.25,1.6,2.15,3.65,3.65]
    check(a.groups.every(g=>text(g?.node)&&kinds.includes(g.kind)&&all([g.start,g.end],2,limits[kinds.indexOf(g.kind)],a.seconds)&&g.start<g.end)
      &&unique(a.groups.map(g=>g.node))&&kinds.every(k=>a.groups.some(g=>g.kind===k)),'登场分段无效')
  }
}
export function checkPack(p,full=false){
  const modern=p?.schema_version==='pet.character.v3'
  check(modern||p?.schema_version==='pet.character.v1','不支持的清单版本')
  check(text(p.id)&&/^[a-z0-9][a-z0-9_-]{0,47}$/.test(p.id)&&![...Object.getOwnPropertyNames(Object.prototype),'con','prn','aux','nul'].includes(p.id),'无效的 ID')
  check([p.display_name,p.role,p.asset_version].every(text),'缺少名称、角色或版本号')
  for(const [type,ext] of [['model','.glb'],['preview','.png']]){
    const file=p.runtime?.[type]
    check(text(file)&&/^[\w-][\w.-]*$/.test(file)&&!file.includes('..')&&file.endsWith(ext),'资源路径不合法')
  }
  check(/^[0-9a-f]{64}$/.test(p.runtime.sha256),'缺少模型摘要')
  const names=['gaze','fx_head','fx_body','shadow','status'].map(k=>p.anchors?.[k])
  check(names.every(text)&&unique(names),'锚点缺失或重复')
  const {slots,presets}=p.materials??{}
  check(list(slots,4,32)&&slots.every(text)&&unique(slots)&&['primary','secondary','accent','eye'].every(x=>slots.includes(x)),'材质槽无效')
  check(list(presets,full?5:1,48)&&unique(presets.map(x=>x.name))&&presets.every(x=>text(x.name)&&
    list(x.colors,slots.length,slots.length)&&x.colors.every(c=>/^#[\da-fA-F]{6}$/.test(c))),'配色不完整')
  const required=full?keys:core,mapped=Object.values(p.clips??{})
  check(required.every(k=>text(p.clips?.['motion.'+k]))&&mapped.every(text)&&unique(mapped)&&
    Object.keys(p.clips).every(k=>k.startsWith('motion.')&&keys.includes(k.slice(7))),'缺少独立动作或映射重复')
  if(!modern){
    check(!full&&mapped.length===12,'v1 需要十二段核心动作')
    const {stage,personality,motions,...classic}=p
    return classic
  }
  const s=p.stage
  if(full)check(s&&p.motions&&p.personality&&/^[a-f0-9]{64}$/.test(p.runtime.preview_sha256),'缺少扩展字段')
  if(s!=null)check(typeof s==='object'&&!Array.isArray(s),'舞台参数错误')
  if(s?.framing!=null)check(all(s.framing,5,-4,6)&&s.framing[2]>.1&&s.framing[3]>.1,'取景参数错误')
  if(s?.reaction)check(all(s.reaction,4,0,1),'注视参数错误')
  if(s?.zones)check(all(s.zones,2,.05,.95),'交互区错误')
  if(s?.shadow)check(all(s.shadow,3,0,4),'阴影参数错误')
  checkStage(s,p.clips)
  for(const a of [s?.secondary,s?.eyes])if(a!=null)check(list(a,0,32)&&a.every(text)&&unique(a),'微动节点错误')
  if(p.motions)check(Object.keys(p.motions).every(k=>keys.includes(k)&&p.clips['motion.'+k]),'未映射的动作')
  if(p.personality)check(all(['activity','curiosity','affinity','calm'].map(k=>p.personality[k]),4,0,1),'性格参数错误')
  for(const k of Object.keys(p.clips).map(x=>x.slice(7))){
    const m=p.motions?.[k]
    if(!full&&!m&&core.includes(k))continue
    check(m&&text(m.label)&&categories[m.group]?.includes(k)&&m.loop===loops.includes(k)&&
      Number.isFinite(m.seconds)&&m.seconds>=1/30&&m.seconds<=60&&all([m.interrupt],1,0,1)&&
      all([m.cooldown,m.weight],2,0,86400),'动作参数不合法：'+k)
  }
  return p
}
