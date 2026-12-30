import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {setupLight,Finish} from '../../companion/src/finish.js'

const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
const r=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:true})
const scene=new T.Scene(),stage={scene,r},camera=new T.OrthographicCamera(-2,2,2,-2,.01,64)
const black=new T.MeshBasicMaterial({color:0,toneMapped:false})
const meshes=[],materials=new Map(),audit=[]
const vec=(...xyz)=>new T.Vector3(...xyz)
const node=id=>stage.model.getObjectByName('Helio_'+id)
const point=id=>node(id).getWorldPosition(vec())
const fps=30
let mixer,action,scale,center,span,view
r.setClearColor(0,0)
setupLight(stage)
window.inspect=async(pack,url)=>{
  const gltf=await new GLTFLoader().parseAsync(await(await fetch(url)).arrayBuffer(),'')
  const model=gltf.scene
  scene.add(model)
  const body=model.getObjectByName(pack.anchors.fx_body),baseY=body.getWorldPosition(vec()).y
  const box=new T.Box3().setFromObject(model,true),size=box.getSize(vec())
  Object.assign(stage,{pack,model,size,body,baseY})
  stage.finish=new Finish(stage)
  const [yaw,pitch]=pack.stage.framing
  view={yaw,pitch}
  model.traverse(mesh=>{
    if(!mesh.isMesh)return
    meshes.push(mesh)
    const m=mesh.material,slot=pack.materials.slots.indexOf(m.name)
    if(slot<0||materials.has(m))return
    materials.set(m,slot)
  })
  mixer=new T.AnimationMixer(model)
  const key='secret_1',clip=T.AnimationClip.findByName(gltf.animations,pack.clips['motion.'+key])
  action=mixer.clipAction(clip)
  action.setLoop(T.LoopOnce);action.clampWhenFinished=true;action.play()
  at(0);color(0)
  const full=fit(yaw,pitch)
  center=full.center;span=Math.max(full.width,full.height)*1.13
  return {key,clip:clip.name,seconds:clip.duration,label:pack.motions[key].label,fps,count:Math.round(clip.duration*fps),resolution:[1920,1080],renderer:'Orbit WebGL · offline inspection · three synchronized cameras'}
}
function at(t){
  mixer.setTime(t)
  stage.model.updateMatrixWorld(true)
}
function color(index){
  const {colors}=stage.pack.materials.presets[index]
  for(const [m,slot] of materials){
    m.color.set(colors[slot]);if(m.name==='eye')m.emissive.set(colors[slot])
  }
}
function isolate(...names){
  for(const mesh of meshes)mesh.visible=!names.length
  for(const name of names)node(name).traverse(o=>{if(o.isMesh)o.visible=true})
}
function orient(yaw,pitch,mid){
  camera.position.set(Math.sin(yaw)*Math.cos(pitch)*10,Math.sin(pitch)*10,Math.cos(yaw)*Math.cos(pitch)*10).add(mid)
  camera.lookAt(mid);camera.updateMatrixWorld()
}
// Tight bounds in lens space. A world-aligned AABB introduces different margins
// for opposite cameras, which misrepresents the profile in the silhouette chart.
function fit(yaw=0,pitch=0){
  orient(yaw,pitch,vec())
  const p=vec(),m=new T.Matrix4(),box=new T.Box3()
  for(const mesh of meshes){
    if(!mesh.visible)continue
    m.multiplyMatrices(camera.matrixWorldInverse,mesh.matrixWorld)
    const pos=mesh.geometry.attributes.position
    for(let k=0;k<pos.count;k++)box.expandByPoint(p.fromBufferAttribute(pos,k).applyMatrix4(m))
  }
  const {x:width,y:height}=box.getSize(vec())
  return {center:box.getCenter(vec()).applyMatrix4(camera.matrixWorld),width,height,yaw,pitch}
}
function draw(x,y,w,h,lens,margin=1.03){
  const {yaw,pitch,center}=lens,units=lens.units??Math.max(lens.width/w,lens.height/h)*margin
  orient(yaw,pitch,center)
  camera.left=-w*units/2;camera.right=-camera.left;camera.top=h*units/2;camera.bottom=-camera.top
  camera.updateProjectionMatrix()
  const W=Math.ceil(w*scale),H=Math.ceil(h*scale)
  if(r.domElement.width!==W||r.domElement.height!==H)r.setSize(W,H,false)
  r.render(scene,camera)
  ctx.drawImage(r.domElement,x,y,w,h)
  return p=>{
    const v=p.clone().project(camera)
    return [x+(1+v.x)*w/2,y+(1-v.y)*h/2]
  }
}

const white='#f7f3e6',gold='#ddb673',green='#114a44',ink='#182d2e'
function text(s,x,y,size,fill,align='left',font='Microsoft YaHei UI',weight=400){
  ctx.font=`${weight} ${size}px "${font}", "Microsoft YaHei", sans-serif`
  ctx.textAlign=align;ctx.textBaseline='alphabetic'
  ctx.fillStyle=fill;ctx.fillText(s,x,y)
}
function line(x1,y1,x2,y2,stroke,width=1){
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()
}
function ring(x,y,r,stroke,width=1){
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()
}
function dot(x,y,r,c){
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=c;ctx.fill()
}
function title(title,caption,folio,dark=true,film=false){
  scale=film?1:1.5
  if(canvas.width!==1920*scale){canvas.width=1920*scale;canvas.height=1080*scale}
  ctx.setTransform(scale,0,0,scale,0,0)
  const bg=ctx.createRadialGradient(610,392,45,720,463,1270)
  bg.addColorStop(0,dark?'#183d3c':'#fffcf4');bg.addColorStop(1,dark?'#09161d':'#eeeae1')
  ctx.fillStyle=bg;ctx.fillRect(0,0,1920,1080)
  const fg=dark?white:ink,detail=dark?gold:green,hairline=dark?'#9b906f80':'#2f484838'
  text('衔曦',66,86,46,fg,'left','SimSun',700)
  line(188,43,188,88,hairline)
  text(title,218,85,36,fg,'left','Microsoft YaHei UI',500)
  text(caption,1845,82,24,detail,'right')
  line(68,120,1852,120,hairline)
  line(68,986,1852,986,hairline)
  text('ORBIT     /     3.1                     11    HELIO',68,1039,22,detail,'left','Segoe UI',600)
  text('发行模型   ·   WebGL 离屏渲染',960,1039,22,fg,'center')
  text('PLATE    /    '+folio,1852,1039,22,detail,'right','Segoe UI',600)
  return {fg,detail,hairline}
}
function silhouette(){
  const {fg,detail,hairline}=title('正交剪影','同姿势   /   同比例   /   无发光','01',false)
  scene.overrideMaterial=black
  const lenses=[0,Math.PI/2,Math.PI].map(yaw=>fit(yaw,0))
  const units=Math.max(...lenses.map(l=>Math.max(l.width/558,l.height/662)))*1.02
  for(let i=0;i<3;i++){
    const x=362+598*i
    draw(x-286,182,572,660,{...lenses[i],units})
    line(x-228,865,x+228,865,hairline)
    text(['正面','右侧','背面'][i],x,917,30,fg,'center')
    text(['0°','90°','180°'][i],x,957,20,detail,'center','Segoe UI',500)
  }
  scene.overrideMaterial=null
}
function colors(){
  const {fg,hairline}=title('六色同照','盘身听息   /   同焦距   /   同光位','02',false)
  const lens=fit(view.yaw,view.pitch)
  for(const [i,preset] of stage.pack.materials.presets.entries()){
    const x=359+(i%3)*602,y=131+Math.floor(i/3)*423
    color(i)
    draw(x-220,y,440,345,lens,1.022)
    text(preset.name,x-176,y+390,28,fg,'left','Microsoft YaHei UI',600)
    for(const [n,c] of preset.colors.entries()){
      const xpos=x+15+n*31
      dot(xpos,y+380,12,c);ring(xpos,y+380,12,hairline)
    }
  }
  color(0)
}
function portrait(){
  const {fg,detail,hairline}=title('眉骨与游丝','御翠鎏金   /   头部总成','03')
  isolate('Head')
  draw(66,150,1072,740,fit(-.18,.12),1.05)
  line(1168,168,1168,940,hairline)
  draw(1220,164,620,640,{center:point('IrisL'),yaw:-.33,pitch:.09,units:.00087})
  text('音叉角与双须',600,937,30,fg,'center')
  text('机械虹膜',1530,889,30,fg,'center')
  text('眼睑、眉甲、眼尾印',1530,937,22,detail,'center')
  isolate()
}
// Pull out only real, independently keyed parts, perpendicular to their backing.
// Restore each local transform so that isolation cannot leak into the film.
function explodeRow(root,groups,y,yaw,pitch){
  isolate(root)
  const moved=[]
  for(const [names,distance] of groups){
    for(const name of names){
      const obj=node(name)
      moved.push([obj,obj.position.clone()])
      obj.position.z+=distance
    }
  }
  stage.model.updateMatrixWorld(true)
  const positions=[point(root),...groups.map(([names])=>point(names[0]))]
  const project=draw(380,y,1424,330,fit(yaw,pitch),1.03)
  const anchors=positions.map(project)
  for(const [k,[x,y0]] of anchors.entries()){
    if(k<anchors.length-1){
      const [x1,y1]=anchors[k+1]
      ctx.setLineDash([5,9])
      line(x,y0,x1,y1,'#ffdd9955',1.4)
      ctx.setLineDash([])
    }
    dot(x,y0,3,gold)
    text((root==='Sun'?['朱砂内胆','左右光闸','十二刻环']:['轴座','擒纵轮  ·  18 齿','星盘  ·  12 齿'])[k],x,y+367,25,white,'center')
  }
  for(const [obj,p] of moved)obj.position.copy(p)
  stage.model.updateMatrixWorld(true)
  isolate()
}
function exploded(){
  const {fg,detail,hairline}=title('轴向分解','沿各自轴线移出   /   保留部件原始尺寸比','04')
  for(const [i,root] of ['Escutcheon','Sun'].entries()){
    const y=148+i*422
    isolate(root)
    draw(84,y+33,240,234,fit(-.07,.07),1.03)
    text(i?'曦核':'胸前轮组',204,y+313,29,fg,'center')
    text('合装',204,y+354,21,detail,'center')
    line(360,y+8,360,y+360,hairline)
    explodeRow(root,i?[[['ShutterL','ShutterR'],.96],[['Orbit','Ephemeris0','Ephemeris1','Ephemeris2'],2.10]]:[[['Escape'],.91],[['Zodiac'],1.85]],y,-.83,.22)
  }
  line(68,550,1852,550,hairline)
}
function assembly(){
  const {fg,detail,hairline}=title('龙身分件','按原关节拆分   /   三组各自取景','05')
  // Preserve every local rotation; offsets here are presentation translations
  // in world space. The short dashed segments run from actual socket to pivot.
  function group(names,shifts,lens,x,y,w,h){
    isolate(...names)
    const displaced=[]
    for(const [name,offset] of Object.entries(shifts)){
      stage.model.updateMatrixWorld(true)
      const obj=node(name),from=point(name),to=from.clone().add(vec(...offset))
      displaced.push({obj,from,to,rest:obj.position.clone()})
      obj.position.copy(obj.parent.worldToLocal(to.clone()))
      stage.model.updateMatrixWorld(true)
    }
    stage.model.updateMatrixWorld(true)
    const project=draw(x,y,w,h,fit(...lens),1.04)
    for(const {obj,from,to,rest} of displaced){
      const a=project(from),b=project(to)
      ctx.setLineDash([5,6])
      line(...a,...b,'#f1d7a080',1.5)
      ctx.setLineDash([])
      dot(...a,3,detail);ring(...b,4,detail,1.5)
      obj.position.copy(rest)
    }
    stage.model.updateMatrixWorld(true)
    isolate()
  }
  group(['Head'],{
    HornL:[-.26,.4,.02],HornR:[.2,.38,-.04],Mandible:[.04,-.46,.02],
    WhiskerL:[-.38,-.25,.09],WhiskerR:[.42,-.17,.04],
    SocketL:[-.79,.08,.12],IrisL:[-1.22,.05,.23],BrowL:[-.86,.39,.1]
  },[-.14,.125],64,154,835,665)
  line(923,171,923,929,hairline)
  text('头甲',476,879,30,fg,'center')
  text('音叉角、眉甲、眼座与虹膜、游丝须、下颌',476,931,22,detail,'center')
  group(['Link07','Link08','Link09'],{
    Link07:[-.43,.12,0],Link09:[.47,.05,0],Corona08:[-.03,-.4,0]
  },[-.26,-.17],961,133,863,302)
  text('第八至十脊节   ·   着甲与活动日冕',1397,495,25,fg,'center')
  line(988,546,1837,546,hairline)
  group(['BoomL','BraceL','HandL'],{
    BoomL:[-.38,.1,0],HandL:[.32,0,0],DigitL1:[.73,-.19,0],
    DigitL2:[.78,.02,0],DigitL3:[.72,.23,0]
  },[-.3,.19],961,571,863,307)
  text('肩杆、肘杆、掌托与三指',1397,935,25,fg,'center')
}
window.plate=key=>{
  at(0);color(0);isolate()
  ;({silhouette,colors,exploded,portrait,assembly})[key]()
  return canvas.toDataURL('image/png').split(',')[1]
}
function angle(id){
  return node(id).rotation.z*180/Math.PI
}
function signed(a){
  return `${Math.abs(a)<.05?'':a<0?'−':'+'}${Math.abs(a).toFixed(1)}°`
}
window.transmission=i=>{
  const t=i/fps
  at(t)
  const {fg,detail,hairline}=title('日食归环','连续原速   /   全身与局部同步','06',true,true)
  isolate()
  draw(57,130,1106,822,{...view,center,units:span/813})
  line(1168,162,1168,932,hairline)
  for(const [k,name] of ['Escutcheon','Sun'].entries()){
    isolate(name)
    draw(1180,133+k*424,645,312,{yaw:0,pitch:0,center:point(name),units:(k?.74:.66)/312})
  }
  isolate()
  const a=angle('Escape'),b=angle('Zodiac'),c=angle('Orbit')
  const gap=node('ShutterR').position.x-node('ShutterL').position.x
  audit.push({frame:i,escape:a,zodiac:b,orbit:c,shutter:gap})
  text('同轴反转',1502,479,26,fg,'center')
  text('擒纵轮',1283,521,23,detail)
  text(signed(a),1464,521,23,detail,'right','Consolas')
  text('星盘',1530,521,23,detail)
  text(signed(b),1719,521,23,detail,'right','Consolas')
  line(1232,551,1803,551,hairline)
  text('曦核开合',1502,900,26,fg,'center')
  text('刻环',1283,942,23,detail)
  text(signed(c),1464,942,23,detail,'right','Consolas')
  text('光闸间距',1530,942,23,detail)
  text(gap.toFixed(4),1719,942,23,detail,'right','Consolas')
  const duration=action.getClip().duration
  const x0=79,x1=827,pos=x0+(x1-x0)*i/(Math.round(duration*fps)-1)
  line(x0,947,x1,947,hairline,2)
  line(x0,947,pos,947,detail,2)
  dot(pos,947,5,detail)
  text(`${t.toFixed(2)}   /   ${duration.toFixed(2)} s`,1101,955,24,fg,'right','Consolas')
  return canvas.toDataURL('image/jpeg',.982).split(',')[1]
}
window.shaftAudit=()=>{
  const peak=Math.max(...audit.map(s=>Math.abs(1.5*s.escape+s.zodiac)))
  if(!Number.isFinite(peak)||peak>.03||Math.max(...audit.map(s=>Math.abs(s.escape)))<90)throw Error('Check counter-rotation: '+peak)
  if(Math.max(...audit.map(s=>s.shutter))<.24||Math.min(...audit.map(s=>s.shutter))>.002)throw Error('Incomplete shutter travel')
  return {maxCounterRotationErrorDeg:peak,units:'Angles in local degrees; shutter separation in GLB scene units.',samples:audit.map(s=>Object.fromEntries(Object.entries(s).map(([key,n])=>[key,+n.toFixed(5)])))}
}
