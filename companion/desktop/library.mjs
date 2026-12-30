// Only the three verified payloads are copied. No scripts, links or external resources.
import {createHash,randomUUID} from 'node:crypto'
import {lstat,mkdir,readFile,writeFile,rename,readdir,rm} from 'node:fs/promises'
import {join,resolve} from 'node:path'
import {checkPack,stageNodes} from './pack.mjs'
const hash=b=>createHash('sha256').update(b).digest('hex')
const manifest='character.manifest.json'
function must(ok,msg){if(!ok)throw Error(msg)}
async function dir(p){const stat=await lstat(p);must(stat.isDirectory()&&!stat.isSymbolicLink(),'请选择普通文件夹')}
async function file(root,name,size){
  const path=join(root,name),stat=await lstat(path)
  must(stat.isFile()&&!stat.isSymbolicLink()&&stat.size>0&&stat.size<=size,'资源过大或不是普通文件')
  const data=await readFile(path);must(data.length===stat.size,'文件已变化，请重试');return data
}
function image(p,b){
  must(b.length>32&&b.toString('hex',0,8)==='89504e470d0a1a0a'&&b.toString('ascii',12,16)==='IHDR'&&
    [16,20].every(i=>b.readUInt32BE(i)>0&&b.readUInt32BE(i)<=4096)&&b.toString('ascii',b.length-8,b.length-4)==='IEND','需要完整的 PNG 预览图')
  must(!p.runtime.preview_sha256||hash(b)===p.runtime.preview_sha256,'预览图与摘要不符')
}
function model(p,b){
  must(hash(b)===p.runtime.sha256,'模型与摘要不符')
  const end=20+b.readUInt32LE(12)
  must(b.toString('ascii',0,4)==='glTF'&&b.readUInt32LE(4)===2&&b.readUInt32LE(8)===b.length&&b.toString('ascii',16,20)==='JSON'&&end+8<b.length&&b.toString('ascii',end+4,end+8)==='BIN\0'&&end+8+b.readUInt32LE(end)===b.length,'需要 GLB 2.0 模型')
  const d=JSON.parse(b.toString('utf8',20,end))
  must(d.asset?.version==='2.0'&&d.buffers?.length===1&&d.buffers[0].uri==null&&!d.images?.length&&!d.textures?.length&&!d.extensionsRequired?.length,'只支持内嵌缓冲与离线纯材质')
  must(d.buffers[0].byteLength<=b.length-end-8&&d.nodes?.length<=4096&&d.meshes?.length>0&&d.meshes.length<=2048&&d.animations?.length<=128,'模型规模异常')
  const nodes=new Set(d.nodes.map(n=>n.name)),materials=new Set(d.materials.map(m=>m.name))
  const animations=new Map(d.animations.map(a=>[a.name,a]))
  const required=[...Object.values(p.anchors),...stageNodes(p.stage)]
  must(required.every(k=>nodes.has(k)),'模型缺少锚点或微动节点')
  const entry=p.stage?.arrival,groups=new Set(entry?.groups.map(g=>g.node)),used=new Set()
  must(p.materials.slots.every(k=>materials.has(k)),'模型缺少材质槽')
  const numeric=(x,cap)=>Number.isSafeInteger(x)&&x>=0&&x<=cap
  must(d.bufferViews.every(v=>v.buffer===0&&numeric(v.byteLength,d.buffers[0].byteLength)&&numeric(v.byteOffset??0,d.buffers[0].byteLength-v.byteLength))&&d.accessors.every(a=>numeric(a.count,1500000)&&!a.sparse&&d.bufferViews[a.bufferView]),'模型缓冲或采样异常')
  const seen=new Set()
  function visit(i,depth,group){
    must(d.nodes[i]&&!seen.has(i)&&depth<96,'模型层级无效');seen.add(i)
    if(groups.has(d.nodes[i].name))group=d.nodes[i].name
    if(entry&&d.nodes[i].mesh!=null){must(group,'网格缺少登场遮挡');used.add(group)}
    for(const child of d.nodes[i].children??[])visit(child,depth+1,group)
  }
  for(const i of d.scenes[d.scene??0].nodes)visit(i,0)
  must(used.size===groups.size,'登场分组为空')
  must(required.every(name=>seen.has(d.nodes.findIndex(n=>n.name===name))),'节点不在活动场景')
  const clips=Object.entries(p.clips)
  if(entry)clips.push(['arrival',entry.clip])
  for(const [key,name] of clips){
    const a=animations.get(name)
    must(a?.channels?.length&&a.channels.every(c=>seen.has(c.target.node)&&['rotation','translation','scale'].includes(c.target.path)&&a.samplers?.[c.sampler]),'动作缺失或目标无效：'+key)
    for(const s of a.samplers){
      const t=d.accessors[s.input],v=d.accessors[s.output]
      must(t?.type==='SCALAR'&&v&&t.count>=2&&t.count===v.count&&(s.interpolation??'LINEAR')==='LINEAR','请使用线性变换轨道')
      const seconds=key==='arrival'?entry.seconds:p.motions?.[key.slice(7)]?.seconds
      if(seconds&&t.max)must(Math.abs(t.max[0]-seconds)<.001,'动作时长与清单不符')
    }
  }
}
export function library(folder,reserved=[]){
  const root=resolve(folder),allowed=new Map()
  let importing=false
  const inspect=async src=>{
    await dir(src)
    const obj=checkPack(JSON.parse((await file(src,manifest,256*1024)).toString('utf8')))
    must(!reserved.includes(obj.id)&&!['local','registry'].includes(obj.id)&&!/^(com|lpt)[0-9]$/i.test(obj.id),'请为角色使用未占用的 ID')
    return obj
  }
  async function readAsset(pack,src,name){
    await dir(src)
    const glb=name===pack.runtime.model
    must(glb||name===pack.runtime.preview,'资源不在清单内')
    const data=await file(src,name,(glb?48:8)*1024*1024)
    if(glb)model(pack,data);else image(pack,data)
    return data
  }
  return {
    // The offline authoring validator exercises the exact desktop import rules
    // without adding files to the user's library.
    async inspect(src){
      const p=await inspect(src)
      const raw=await readAsset(p,src,p.runtime.model)
      const png=await readAsset(p,src,p.runtime.preview)
      return {p,raw,png}
    },
    async list(){
      await mkdir(root,{recursive:true});await dir(root)
      const packs=[];let skipped=0
      for(const name of await readdir(root)){
        if(name.startsWith('.'))continue
        try{
          const src=join(root,name),p=await inspect(src)
          must(p.id===name,'文件夹 ID 不一致')
          // Do not read unselected models at startup. The handler revalidates every served buffer.
          await readAsset(p,src,p.runtime.preview)
          const modelInfo=await lstat(join(src,p.runtime.model));must(modelInfo.isFile()&&modelInfo.size<=48*1024*1024,'模型文件异常')
          allowed.set(p.id,p);packs.push(p)
        }catch{skipped++;allowed.delete(name)}
      }
      return {packs,skipped}
    },
    async asset(id,name){const p=allowed.get(id);must(p,'未注册的角色');await dir(root);return readAsset(p,join(root,id),name)},
    async add(src){
      must(!importing,'正在导入，请稍后再试');importing=true
      let tmp
      try{
        await mkdir(root,{recursive:true});await dir(root)
        const p=await inspect(src)
        must(!(await readdir(root)).some(k=>k.toLowerCase()===p.id),'这个角色已经在库中')
        const modelData=await readAsset(p,src,p.runtime.model),png=await readAsset(p,src,p.runtime.preview)
        p.runtime.preview_sha256=hash(png)
        tmp=join(root,'.stage-'+randomUUID());await mkdir(tmp)
        for(const [key,data] of [[manifest,JSON.stringify(p,null,2)+'\n'],[p.runtime.model,modelData],[p.runtime.preview,png]])await writeFile(join(tmp,key),data,{flag:'wx'})
        await rename(tmp,join(root,p.id));tmp=null;allowed.set(p.id,p);return p
      }finally{importing=false;if(tmp)await rm(tmp,{recursive:true,force:true})}
    }
  }
}
