// Keep the editorial index and the five-frame contact sheets in the same order.
import {readFileSync, mkdirSync, writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
const root=resolve(import.meta.dirname,'..')
const read=file=>JSON.parse(readFileSync(resolve(root,'characters',file),'utf8'))
const dir=resolve(root,'docs/motions')
mkdirSync(dir,{recursive:true})
const triggers={
  idle:'启动、空闲换姿',working:'开工、连续工作',thinking:'思考',tool_running:'工具执行',
  waiting:'收到问题',approval_enter:'审批进场',approval_hold:'进场后等回执',approved:'仅批准回执',
  success:'成功',failed:'失败',offline:'宿主标记离线',sleep:'空闲入睡或宿主休眠',
  life:'空闲生活池',secret:'低频彩蛋或连续触碰',touch_head:'触碰头部',touch_body:'触碰身体',
  touch_side:'触碰侧面、靠边',touch_repeat:'短时连点',drag:'拖起后保持',land:'放下缓冲',
  wake:'睡醒、久别重逢',focus:'开始任务',settle:'收工回到空闲'
}
const groups={core:'核心',work:'工作',life:'生活',touch:'互动',result:'结果',transition:'过渡',secret:'彩蛋'}
const actors=[]
for(const {id,manifest} of read('registry.json').characters){
  const pack=read(manifest)
  if(!pack.motions)continue
  if(!/^[a-z0-9_-]+$/.test(id))throw Error('Invalid character ID')
  const motions=[]
  const rows=[`# ${pack.display_name} · ${pack.role}（${id}）`, '',pack.description,'',
    `在控制台选中${pack.display_name}，打开「动作库」按组点选试演。图板编号从左至右、从上至下；每格为片段 10%、30%、50%、70%、90% 时刻。帧号按 30 fps 计，含首尾。`,'',
    '“可打断”指片段开始后允许普通换姿、相同触摸重触发等的时间。真实请求立即覆盖；审批进场接静候，提交后等宿主，确认和结果服从事件时限。冷却用于自主选取，不限制手动试演。循环表示素材首尾可接，工作、等待与待机由调度器控制播放次数。','',
    '| 图板 | 组 · 动作 | 键 | 触发 | 秒 | 循环 | 可打断（秒） | 冷却（秒） | 工程帧 |',
    '| --- | --- | --- | --- | ---: | :---: | ---: | ---: | ---: |']
  Object.entries(pack.motions).forEach(([key,m],i)=>{
    const page=Math.floor(i/15)+1
    const cue=triggers[key]??triggers[key.replace(/_\d+$/,'')]
    if(!cue)throw Error(key)
    const link=`[${page} · ${String(i+1).padStart(2,'0')}](../../previews/motions/${id}-${page}.jpg)`
    const range=m.frame?`${m.frame}–${m.frame+Math.round(m.seconds*30)}`:'—'
    motions.push({key,label:m.label,group:groups[m.group],cue,seconds:m.seconds,loop:m.loop,range})
    rows.push(`| ${link} | ${groups[m.group]} · ${m.label} | \`${key}\` | ${cue} | ${m.seconds} | ${m.loop?'可':'否'} | ${+(m.interrupt*m.seconds).toFixed(3)} | ${m.cooldown} | ${range} |`)
  })
  const entry=pack.stage?.arrival
  if(entry)rows.push('',`另列：[破界实录](../../previews/Orbit-arrival.mp4) · ${entry.seconds} 秒，Blender 工程帧 ${entry.frame}–${entry.frame+Math.round(entry.seconds*30)}。独立登场不参与常规动作计数、随机调度或审批。`)
  writeFileSync(resolve(dir,id+'.md'),rows.join('\n')+'\n')
  actors.push({id,name:pack.display_name,role:pack.role,description:pack.description,motions})
}
// Keep file:// use possible without permitting network access or reading adjacent JSON at runtime.
const template=readFileSync(resolve(root,'scripts/film/gallery.html'),'utf8')
const data=JSON.stringify(actors).replaceAll('<','\\u003c')
writeFileSync(resolve(root,'previews/index.html'),template.replace('<!--CATALOG-->',()=>data))
