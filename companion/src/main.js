import './styles.css'
import {Stage,catalog} from './stage.js'
import {icon} from './icons.js'
import {categories,loops} from '../desktop/pack.mjs'
import {PetStateMachine} from '../../src/pet-state-machine.mjs'

const $=s=>document.querySelector(s), ui=window.orbit
const doc=document.documentElement,host=!!ui?.host
for(const el of document.querySelectorAll('[data-icon]'))el.append(icon(el.dataset.icon))
const states={idle:'待机',working:'工作中',thinking:'思考中',tool_running:'调用工具',waiting_for_input:'等待选择',requesting_approval:'权限审批',success:'已完成',failed:'遇到问题',offline:'已离线',sleep:'休眠',approved:'已允许'}
const hues={working:'#367fec',thinking:'#8860e0',tool_running:'#00a3aa',waiting_for_input:'#bf69c5',requesting_approval:'#f68b19',success:'#1eaa70',failed:'#df5045',offline:'#94989f',sleep:'#8480b9',approved:'#1eaa70'}
const modes={idle:'session.started',working:'run.started',thinking:'agent.thinking',tool_running:'tool.started',waiting_for_input:'input.requested',requesting_approval:'approval.requested',success:'run.succeeded',failed:'run.failed',sleep:'session.sleep',offline:'connection.changed'}
const clock=s=>`${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`
let prefs={}
try{
  const saved=JSON.parse(localStorage.getItem('style-v1'))
  if(saved&&typeof saved==='object'&&!Array.isArray(saved))prefs=saved
}catch{}
if(!prefs.colors||typeof prefs.colors!=='object')prefs.colors={}
let stage,pack,packs,machine=new PetStateMachine(),seq=0,motion,token,currentQ,cycle=0,step=0,mini=false,requestNo=0,lastHover
const save=()=>{try{localStorage.setItem('style-v1',JSON.stringify(prefs))}catch{}}
const card=$('#prompt')
let lastHeight
function sizeCard(){
  const height=card.hidden?0:Math.min(330,card.scrollHeight+2)
  if(height!==lastHeight){lastHeight=height;ui?.prompt(height)}
}
new ResizeObserver(sizeCard).observe(card)
const mode=(small,transition)=>{
  const changed=mini!==small
  mini=small;lastHover=undefined;doc.classList.toggle('mini',mini)
  if(small&&card.parentElement!==$('main'))$('main').append(card)
  if(!small&&card.parentElement!==$('aside'))$('aside').prepend(card)
  sizeCard()
  if(stage){
    stage.mini=mini;stage.resize()
    if(changed){
      stage.skip()
      if(mini&&stage.intro){
        if(stage.cue?.reason==='preview')stage.preview(null)
        stage.enter()
      }
      stage.draw(0)
    }
  }
  if(transition)requestAnimationFrame(()=>requestAnimationFrame(()=>ui.present(transition)))
  $('#scene').ariaLabel=small?'拖动伙伴移动位置，双击打开控制台':'三维伙伴，拖动旋转，双击恢复视角'
}
mode(!!ui?.mini)
$('#modeLabel').textContent=host?'dsh 已连接':'本地预览';doc.classList.toggle('live',host)
$('#activity').hidden=!host
$('#dock').hidden=!ui;$('#dock').onclick=()=>ui.layout(true)
$('#openStudio').onclick=()=>ui.layout(false)
ui?.onLayout(mode)
function entryButton(playing){
  const b=$('#arrival')
  b.hidden=!stage?.intro||!stage.canEnter()||(mini&&!playing)
  b.textContent=playing?'跳过登场':'重播登场'
}
$('#arrival').onclick=()=>{
  if(stage?.arrival)stage.skip()
  else if(stage?.canEnter()){
    stop();stage.preview(null);stage.enter()
  }
}
$('#expression').onchange=e=>{
  if(!stage)return
  stage.previewExpression=e.target.checked;stage.expression?.reset();stage.dirty=true
}
const btn=(label,cb)=>{const b=document.createElement('button');b.textContent=label;b.onclick=cb;return b}
const groups={core:'基本状态',work:'专注工作',life:'自主生活',touch:'触碰互动',result:'任务结果',transition:'状态过渡',secret:'专属彩蛋'}
const coreNames={...states,waiting:'等待回答',approval_enter:'审批进场',approval_hold:'静候审批',approved:'收到批准'}
let selectedPanel,edgeTimer,resetTimer
function panel(name){
  if(selectedPanel==='libraryMotion')stage?.preview(null)
  if(selectedPanel==='motion')stop()
  selectedPanel=name
  for(const b of $('#tabs').children){
    const id=b.dataset.panel
    b.hidden=host?['motion','libraryMotion'].includes(id):id==='activity'
    b.setAttribute('aria-pressed',id===name);$('#'+id).hidden=id!==name
  }
  if(name==='options')showBond()
}
for(const b of $('#tabs').children)b.onclick=()=>panel(b.dataset.panel)
panel(host?'activity':'motion')
function theme(dark){
  doc.classList.toggle('dark',dark)
  $('#theme').setAttribute('aria-pressed',dark);$('#theme').replaceChildren(icon(dark?'sun':'moon'))
}
theme(prefs.dark??matchMedia('(prefers-color-scheme: dark)').matches)
$('#theme').onclick=()=>{prefs.dark=!doc.classList.contains('dark');theme(prefs.dark);save()}
function showBond(){
  const memory=stage?.memory
  $('#memory').checked=!!memory?.enabled;$('#forget').disabled=!memory?.enabled
  $('#bond').textContent=memory?.enabled&&pack?`${pack.display_name} · 互动 ${memory.read(pack.id).touches} 次`:'未记录'
}
$('#memory').onchange=e=>{stage?.memory.enable(e.target.checked);showBond()}
$('#forget').onclick=()=>{
  if(resetTimer){clearTimeout(resetTimer);resetTimer=null;stage?.memory.reset();showBond();$('#forget').textContent='重置全部记录';return}
  $('#forget').textContent='再次点击确认清除'
  resetTimer=setTimeout(()=>{$('#forget').textContent='重置全部记录';resetTimer=null},4000)
}
function showClips(){
  const list=categories[$('#group').value]??[]
  $('#clips').replaceChildren(...list.filter(k=>pack.clips['motion.'+k]).map(key=>{
    const m=pack.motions?.[key],label=m?.label??coreNames[key]??key
    const b=btn(label,()=>{
      if(host||currentQ)return
      stop();demo('idle');stage?.preview(key)
      indicateClip()
    })
    b.dataset.motion=key
    const d=m?.seconds??stage?.clips?.[key]?.getClip().duration
    const small=document.createElement('small');small.textContent=(loops.includes(key)?'↻ ':'')+(d?d.toFixed(1)+'s':'')
    b.append(small);return b
  }))
  indicateClip()
}
function indicateClip(){
  const preview=stage?.cue?.reason==='preview'?stage.cue.key:null
  for(const b of $('#clips').children)b.setAttribute('aria-pressed',b.dataset.motion===preview)
  $('#endPreview').disabled=!preview
  $('#previewHint').textContent=reduce.checked?'减弱动态效果已开启，展示关键姿势。':preview?'正在试演 · '+(pack.motions?.[preview]?.label??coreNames[preview]):'选择动作试演，↻ 表示循环。'
}
$('#group').onchange=showClips
$('#endPreview').onclick=()=>{stage?.preview(null);indicateClip()}
function info(){
  $('#story').textContent=pack.description??''
  const names={activity:'活跃',curiosity:'好奇',affinity:'亲近',calm:'沉稳'}
  $('#traits').replaceChildren(...Object.entries(names).map(([k,n])=>{
    const line=document.createElement('div'),bar=document.createElement('meter')
    line.textContent=n;bar.value=pack.personality?.[k]??.5;bar.ariaLabel=n
    line.append(bar);return line
  }))
  $('#traits').hidden=!pack.personality
  const last=$('#group').value
  $('#group').replaceChildren(...Object.entries(groups).flatMap(([k,title])=>{
    const n=categories[k].filter(key=>pack.clips['motion.'+key]).length
    return n?[new Option(`${title} · ${n}`,k,false,k===last)]:[]
  }))
  $('[data-panel=libraryMotion]').textContent='动作库 '+Object.keys(pack.clips).length
  showClips();showBond()
}
function updatePalette(i){
  stage?.color(i);prefs.colors[pack.id]=i;save();$('#paletteLabel').textContent=pack.materials.presets[i].name
  Array.from($('#swatches').children).forEach((b,n)=>b.setAttribute('aria-pressed',i===n))
}
async function select(p){
  const serial=++requestNo
  if(pack?.id===p.id&&stage?.model){stage.serial++;$('#load').hidden=true;return}
  $('#load').hidden=false;$('#load').textContent='正在唤醒伙伴…'
  const presets=p.materials.presets,index=presets[prefs.colors[p.id]]?prefs.colors[p.id]:0
  let error
  try{if(stage&&!(await stage.load(p,index)))return}catch(e){error=e;console.error(e)}
  if(serial!==requestNo)return
  if(error&&p.local)notice(`${p.display_name} 的模型校验失败，已保留可用伙伴。`)
  if(error&&pack){$('#load').hidden=true;return}
  pack=p;prefs.id=p.id;save()
  $('#serial').textContent=`${String(packs.indexOf(p)+1).padStart(2,'0')}  /  ${p.id.toUpperCase()}`
  $('#name').textContent=p.display_name;$('#role').textContent=p.role
  $('#still').src=p.poster;$('#still').hidden=!!stage&&!error
  doc.classList.toggle('fallback',!$('#still').hidden)
  if(!stage||error){$('#load').textContent=error?'模型无法加载 · 静态预览':'3D 加速不可用 · 静态预览'}else $('#load').hidden=true
  for(const b of $('#fleet').children)b.setAttribute('aria-pressed',b.dataset.id===p.id)
  $('#swatches').replaceChildren(...presets.map(({name,colors:[a,b,c]},i)=>{
    const el=btn('',()=>updatePalette(i));el.title=name;el.setAttribute('aria-label',name)
    const span=document.createElement('span');span.style.background=`linear-gradient(137deg,${a} 0% 46%,${b} 46% 72%,${c} 72%)`
    el.append(span);return el
  }))
  updatePalette(index);info()
  $('#layer').hidden=!stage?.expression?.active
  entryButton(!!stage?.arrival)
}
function emit(type,payload={}){
  machine.ingest({schema_version:'pet.events.v1',event_id:'studio-'+(++seq),sequence:seq,session:{session_id:'studio'},type,payload});refresh()
}
function demo(state){
  if(host)return
  if(stage?.cue?.reason==='preview')stage.preview(null)
  machine=new PetStateMachine();token=null
  const meta={request_id:'demo-'+seq,expires_at:new Date(Date.now()+120000).toISOString()}
  if(state==='requesting_approval')emit(modes[state],{approval:{...meta,risk:'low',summary:'允许读取当前项目的构建结果吗？',options:[{id:'reject',label:'拒绝'},{id:'approve',label:'仅允许一次'}]}})
  else if(state==='waiting_for_input')emit(modes[state],{choice:{...meta,summary:'这次要生成哪种报告？',options:[{id:'compact',label:'简报'},{id:'all',label:'完整报告'}]}})
  else emit(modes[state],state==='offline'?{online:false}:{})
}
function answer(q,id){
  if(machine.snapshot().prompt!==q)return
  const command=machine.respond(q,id);if(!command)return
  stop();refresh(true)
  if(host){ui.respond(command);return}
  const local=machine
  setTimeout(()=>{
    if(machine!==local)return
    emit(q.approval?'approval.resolved':'input.resolved',{request_id:q.requestId,decision:command.decision,option_id:command.option_id})
    if(command.decision!=='reject')setTimeout(()=>{if(machine===local)emit('run.succeeded')},1800)
  },580)
}
function showQuestion(q,count){
  currentQ=q;card.hidden=!q;doc.classList.toggle('asking',!!q)
  if(!q)return sizeCard()
  $('#purpose').textContent=(host?'':'模拟 · ')+(q.approval?'需要审批':'请做选择')+(count>1?` · ${count} 项`:'')
  $('#summary').textContent=q.summary
  $('#hint').textContent=q.sent?'已提交，等待确认…':q.hostOnly?'当前请求由 dsh 处理':q.approval?(q.risk==='low'?'低风险':'中风险')+' · 授权仅对本次操作有效':'选择后将立即提交'
  $('#answers').replaceChildren(...(q.sent?[]:q.options.map(o=>{
    const b=btn(o.label,()=>answer(q,o.id));b.dataset.option=o.id;return b
  })))
  $('#answers').classList.toggle('stack',q.options.length===3||q.options.some(o=>o.label.length>7))
  if(host)panel('activity')
  if(!mini){$('aside').scrollTop=0;window.scrollTo(0,0)}
  sizeCard()
}
function celebrate(){
  const fx=$('#fx');fx.replaceChildren()
  if($('#reduce').checked||prefs.focus)return
  for(let i=0;i<24;i++){
    const el=document.createElement('i'),a=i*Math.PI/12,t=.35+.13*(i%4)/4
    el.style.background=['#ff7335','#4bc1ac','#e5aa18','#778ceb','#ff9a84'][i%5];fx.append(el)
    const x=fx.clientWidth*t*Math.cos(a),y=fx.clientHeight*t*Math.sin(a)
    el.animate([{transform:'scale(.3)',opacity:0},{opacity:.96,offset:.28},{transform:`translate(${x}px,${y-38}px) rotate(${i*65}deg)`,opacity:.95,offset:.65},{transform:`translate(${x*1.12}px,${y+20}px) rotate(${i*98}deg) scale(.4)`,opacity:0}],{duration:1080+i%4*75,delay:170+i%3*40,fill:'both'}).finished.then(()=>el.remove())
  }
}
let result
function ingestHost(event){
  if(!machine.ingest(event))return
  if(event.type==='run.succeeded'||event.type==='run.failed'){
    result={state:event.type==='run.succeeded'?'success':'failed',
      at:new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit',hour12:false})}
  }else if(event.type==='run.started'||event.type==='connection.changed')result=null
  refresh()
}
$('#dismiss').onclick=()=>{result=null;refresh()}
function refresh(force=false){
  if(selectedPanel==='libraryMotion'&&pack)indicateClip()
  const snap=machine.snapshot(),{state,prompt,count,active,start}=snap
  if(force||currentQ!==prompt||$('#prompt').dataset.count!==String(count)){
    $('#prompt').dataset.count=count;showQuestion(prompt,count)
  }
  if(prompt)$('#timer').textContent=clock(Math.max(0,Math.ceil((prompt.deadline-Date.now())/1000)))
  if(snap.token!==token){
    motion=state;token=snap.token;stage?.set(state,token)
    entryButton(!!stage?.arrival)
    doc.dataset.state=state
    for(const b of $('#states').children)b.setAttribute('aria-pressed',b.dataset.state===state)
    if(state==='success')celebrate();else $('#fx').replaceChildren()
  }
  const recent=state==='idle'&&result,shown=recent?recent.state:state
  if($('#stateLabel').textContent!==states[shown]){
    $('#stateLabel').textContent=states[shown]
    doc.style.setProperty('--led',hues[shown]??'#23b282')
  }
  $('#dismiss').hidden=!recent
  if(recent)$('#dismiss').textContent=recent.at+'  ×'
  const busy=['working','tool_running','thinking'].includes(state)
  if(host){
    $('#running').textContent=active;$('#pending').textContent=count;$('#hostState').textContent=states[shown]
    $('#liveHint').textContent=prompt?'请求由 dsh 发起，提交后等待宿主确认。':busy?'任务在后台运行，需要你时会弹出提醒。':recent?`上一轮任务于 ${recent.at} 结束。可在 dsh 查看详情。`:'收到新任务后，伙伴会自动切换动作。'
    $('#modeLabel').textContent=state==='offline'?'dsh 已离线':'dsh 已连接'
  }
  $('#elapsed').hidden=!busy
  if(busy)$('#elapsed').textContent=(active>1?active+' 项 · ':'')+clock(Math.max(0,Math.floor((Date.now()-start)/1000)))
}
const sequence=Object.keys(modes)
function stop(){clearTimeout(cycle);cycle=0;$('#play').replaceChildren(icon('play'),'连续播放')}
function advance(){
  const key=sequence[step++%sequence.length];demo(key)
  cycle=setTimeout(advance,({offline:3000,sleep:4800,success:2020,failed:2080,requesting_approval:4100})[key]??3500)
}
$('#play').onclick=()=>{if(cycle)return stop();step=0;$('#play').replaceChildren(icon('pause'),'暂停预演');advance()}
for(const key of sequence){const b=btn(states[key],()=>{stop();demo(key)});b.dataset.state=key;b.prepend(icon(key));$('#states').append(b)}
const canvas=$('#scene')
let drag
canvas.onpointerdown=e=>{
  if(e.button!==0||drag||!e.isPrimary)return
  clearTimeout(edgeTimer)
  canvas.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,sx:e.screenX,sy:e.screenY,yaw:stage?.yaw,pitch:stage?.pitch}
  stage?.track()
  if(mini)ui.drag('start');else if(stage)stage.dragging=true
}
canvas.onpointermove=e=>{
  if(!drag){
    if(stage?.motion==='idle'){
      const b=canvas.getBoundingClientRect()
      stage.track(2*(e.clientX-b.left)/b.width-1,2*(e.clientY-b.top)/b.height-1)
    }
    return
  }
  if(!drag.moved&&Math.hypot(e.screenX-drag.sx,e.screenY-drag.sy)<4)return
  if(mini&&!drag.moved)stage?.interact('drag')
  drag.moved=true
  if(mini){
    stage?.push((e.screenX-(drag.px??drag.sx))/24,(e.screenY-(drag.py??drag.sy))/24)
    drag.px=e.screenX;drag.py=e.screenY
    return ui.drag('move')
  }
  if(stage){stage.yaw=drag.yaw-(e.clientX-drag.x)*.011;stage.pitch=Math.min(.86,Math.max(-.14,drag.pitch+(e.clientY-drag.y)*.006));stage.view()}
}
canvas.onpointerleave=()=>stage?.track()
canvas.onpointerup=e=>{
  if(drag&&!drag.moved){
    const rect=canvas.getBoundingClientRect(),u=(e.clientX-rect.left-rect.width/2)/Math.min(rect.width,rect.height)
    stage?.touch(u+.5,(e.clientY-rect.top)/rect.height)
  }
}
canvas.onlostpointercapture=()=>{if(mini&&drag?.moved)stage?.interact('land');drag=null;if(stage)stage.dragging=false;if(mini)ui.drag('end')}
canvas.ondblclick=()=>mini?ui.layout(false):stage?.reset()
canvas.onkeydown=e=>{if(!stage||mini)return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){stage.yaw+=e.key==='ArrowLeft'?-.19:.19;stage.view();e.preventDefault()}}
function zoom(delta){if(stage&&!mini){stage.zoom=Math.min(1.65,Math.max(.7,stage.zoom+delta));stage.view()}}
$('#zoomin').onclick=()=>zoom(.1);$('#zoomout').onclick=()=>zoom(-.1);$('#reset').onclick=()=>stage?.reset()
canvas.onwheel=e=>{if(!mini){e.preventDefault();zoom(-Math.sign(e.deltaY)*.065)}}
const reduce=$('#reduce')
reduce.checked=prefs.reduce??matchMedia('(prefers-reduced-motion: reduce)').matches
$('#focus').checked=!!prefs.focus
reduce.onchange=$('#focus').onchange=()=>{prefs.focus=$('#focus').checked;prefs.reduce=reduce.checked;save();doc.classList.toggle('reduced',reduce.checked);stage?.configure(prefs.focus,reduce.checked);entryButton(!!stage?.arrival)}
function notice(s){
  $('#notice').textContent=s;$('#notice').hidden=!s
}
function addPack(p){
  const el=btn(p.display_name,()=>select(p));el.dataset.id=p.id
  const img=new Image();img.alt='';img.draggable=false
  img.onload=()=>{
    const c=document.createElement('canvas');c.width=c.height=100
    const ctx=c.getContext('2d');ctx.drawImage(img,0,0,100,100)
    const rgba=ctx.getImageData(0,0,100,100).data
    let l=100,r=0,t=100,b=0
    for(let i=0;i<10000;i++)if(rgba[i*4+3]>40){
      const x=i%100,y=Math.floor(i/100)
      l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)
    }
    img.style.scale=Math.min(1.85,86/Math.max(1,r-l+1,b-t+1))
  }
  img.src=p.poster;el.prepend(img);$('#fleet').append(el)
  $('#total').textContent=packs.length
}
$('#import').hidden=!ui
$('#import').onclick=async()=>{
  notice('');$('#import').disabled=true
  try{
    const {pack:p,error}=await ui.importPack()
    if(error)notice(error)
    if(p){
      p.local=true;p.poster=new URL('./characters/local/'+p.id+'/'+p.runtime.preview,document.baseURI).href
      packs.push(p);addPack(p)
      if(!currentQ){await select(p);$('#fleet').lastElementChild.scrollIntoView({block:'nearest'})}
    }
  }catch{notice('导入失败，请检查角色文件夹')}
  finally{$('#import').disabled=false}
}
async function boot(){
  if(host)ui.onEvent(ingestHost)
  ui?.onEdge(edge=>{
    clearTimeout(edgeTimer)
    if(stage&&edge){stage.edge=edge*.89;edgeTimer=setTimeout(()=>{if(mini)stage.interact('edge')},Math.max(1800,1000*(pack.motions?.land?.seconds??1.6)+300))}
  })
  refresh();setInterval(refresh,250)
  const lib=await catalog();packs=lib.packs
  if(lib.skipped)notice(`已跳过 ${lib.skipped} 个不可用的角色包`)
  for(const pack of packs)addPack(pack)
  try{stage=new Stage(canvas);stage.mini=mini;stage.onEntry=entryButton}catch(e){console.error(e)}
  reduce.onchange();stage?.set(motion||'idle',token)
  await select(packs.find(p=>p.id===prefs.id)??packs.find(p=>p.id===lib.defaultId)??packs[0])
  if(stage&&!stage.model)for(const other of packs){if(other!==pack)await select(other);if(stage.model)break}
  doc.dataset.ready=pack.id;ui?.ready()
  window.addEventListener('pagehide',()=>stage?.close(),{once:true})
}
boot().catch(e=>{console.error(e);$('#load').hidden=false;$('#load').textContent='无法启动伙伴，请检查角色包及应用文件。'})
if(ui){
  doc.classList.add('native')
  const bar=document.createElement('div');bar.className='native-buttons'
  for(const [action,label,sign] of [['minimize','最小化','−'],['close',host?'返回桌面':'关闭','×']]){
    const b=btn(sign,()=>ui.window(action));b.title=label;b.setAttribute('aria-label',label);bar.append(b)
  }
  $('header').append(bar)
  window.addEventListener('pointermove',e=>{
    if(!mini||drag)return
    const bounds=canvas.getBoundingClientRect()
    const active=!!e.target.closest?.('#prompt,#badge,#arrival')||Math.hypot((e.clientX-bounds.left-bounds.width/2)/113,(e.clientY-bounds.top-bounds.height/2)/108)<1
    if(active!==lastHover){lastHover=active;ui.hover(active)}
  })
  window.addEventListener('keydown',e=>{if(e.key==='Escape'&&!mini)ui.layout(true)})
}
