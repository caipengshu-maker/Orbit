import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {setupLight,Finish} from '../../companion/src/finish.js'
const W=1920,H=1080,FPS=30
const sheet=document.createElement('canvas'),g=sheet.getContext('2d',{alpha:false})
sheet.width=W;sheet.height=H
const r=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
r.setClearColor(0,0);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.02
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.02,60)
setupLight({r,scene})
const data=[],asset=s=>fetch(new URL('../../characters/'+s,import.meta.url))
const V=T.Vector3,point=new V(),black='#1b2027',muted='#656870',orange='#ed591e'
const save=()=>sheet.toDataURL('image/jpeg',.955).split(',')[1]
const ease=u=>.5-.5*Math.cos(Math.PI*Math.min(1,Math.max(0,u)))
function text(label,x,y,size,weight=500,color=black,align='left',space=0){
  g.fillStyle=color;g.textAlign=align;g.textBaseline='middle';g.letterSpacing=space+'px'
  g.font=`${weight} ${size}px "Segoe UI", "Microsoft YaHei UI", sans-serif`;g.fillText(label,x,y)
}
function fill(x,y,w,h,c,round=0){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,round);g.fill()}
function light(x,y,w,h,c,opacity){
  g.save();g.translate(x,y);g.scale(w,h);g.globalAlpha*=opacity
  const grad=g.createRadialGradient(0,0,0,0,0,1);grad.addColorStop(0,c);grad.addColorStop(1,c+'00');g.fillStyle=grad;g.fillRect(-1,-1,2,2);g.restore()
}
window.prepare=async ids=>{
  const {characters}=await (await asset('registry.json')).json()
  for(const {id,manifest} of characters){
    if(ids?.length&&!ids.includes(id))continue
    const pack=await (await asset(manifest)).json()
    if(!pack.motions)continue
    const model=await new GLTFLoader().parseAsync(await (await asset(id+'/'+pack.runtime.model)).arrayBuffer(),'')
    const rig=model.scene,mixer=new T.AnimationMixer(rig),clips={}
    for(const [key,name] of Object.entries(pack.clips)){
      const a=mixer.clipAction(T.AnimationClip.findByName(model.animations,name))
      a.setLoop(T.LoopOnce,1);a.clampWhenFinished=true;clips[key.slice(7)]=a
    }
    const bounds=new T.Box3().setFromObject(rig,true),size=bounds.getSize(new V()),mid=bounds.getCenter(new V())
    mid.y+=size.y*pack.stage.framing[4];mid.z*=.55
    const body=rig.getObjectByName(pack.anchors.fx_body),base=body.getWorldPosition(new V()).y
    rig.visible=false;scene.add(rig)
    const finish=new Finish({scene,pack,model:rig,body,baseY:base,size})
    data.push({id,pack,rig,mixer,clips,mid,size,body,base,finish})
  }
  return data.map(c=>c.id)
}
function actor(c,key,u,x,y,width,height,dy=0,scale=1,res=1.6){
  const [yaw,pitch,w,h]=c.pack.stage.framing,angle=yaw+dy,aspect=width/height
  const span=Math.max(c.size.x*w/aspect,c.size.y*h)/scale
  camera.position.set(Math.sin(angle)*Math.cos(pitch)*10,Math.sin(pitch)*10,Math.cos(angle)*Math.cos(pitch)*10).add(c.mid)
  camera.lookAt(c.mid);camera.left=-span*aspect/2;camera.right=-camera.left;camera.top=span/2;camera.bottom=-camera.top;camera.updateProjectionMatrix();camera.updateMatrixWorld()
  c.rig.visible=true;c.mixer.stopAllAction()
  const a=c.clips[key];a.reset().play();a.time=a.getClip().duration*u;c.mixer.update(0)
  const rw=Math.round(width*res),rh=Math.round(height*res)
  if(r.domElement.width!==rw||r.domElement.height!==rh)r.setSize(rw,rh,false)
  c.finish.update()
  r.render(scene,camera);g.drawImage(r.domElement,x-width/2,y-height/2,width,height);c.rig.visible=false
  c.finish.update(true)
}
window.board=(id,page)=>{
  const c=data.find(c=>c.id===id),items=Object.entries(c.pack.motions).slice(page*15,page*15+15)
  sheet.width=1740;sheet.height=1688;g.imageSmoothingQuality='high'
  fill(0,0,1740,1688,'#f1f0ed')
  text(`Orbit    /    ${c.pack.display_name}    ·    ${id.toUpperCase()}`,36,49,32,700)
  const pages=Math.ceil(Object.keys(c.pack.motions).length/15)
  text(`${FPS} fps      /      10   30   50   70   90 %      /      ${String(page+1).padStart(2,'0')}    —    ${String(pages).padStart(2,'0')}`,1705,49,20,600,muted,'right',1)
  items.forEach(([key,m],i)=>{
    const x=24+(i%3)*570,y=99+Math.floor(i/3)*315
    fill(x,y,551,298,'#fff',20)
    text(String(i+1+page*15).padStart(2,'0'),x+20,y+33,20,700,orange)
    text(m.label,x+63,y+33,24,700);text(key,x+530,y+33,17,600,muted,'right',1)
    for(let j=0;j<5;j++)actor(c,key,.1+.2*j,x+60+j*108,y+147,108,116,0,1,1.8)
    fill(x+20,y+239,510,1,'#dedfe1');text(`F ${m.frame}  –  ${m.frame+Math.round(m.seconds*30)}`,x+20,y+267,17,500,muted)
    text(`${m.seconds.toFixed(2)} s    ·    ${m.loop?'循环':'单次'}`,x+530,y+267,17,600,muted,'right')
  })
  return save()
}
// The single-character reader displays five poses across a full desktop window.
// Render directly at that size; stack 15 strips per page without board captions.
window.detail=(id,page)=>{
  const c=data.find(c=>c.id===id),keys=Object.keys(c.pack.motions).slice(page*15,page*15+15)
  sheet.width=1080;sheet.height=232*keys.length;g.imageSmoothingQuality='high'
  fill(0,0,sheet.width,sheet.height,'#fff')
  keys.forEach((key,i)=>{
    for(let j=0;j<5;j++)actor(c,key,.1+.2*j,108+j*216,i*232+116,216,232,0,1,1.65)
  })
  return save()
}
// Give Nova time to assemble the modules before the final star.
const score={pip:'secret_2',luma:'life_1',mochi:'secret_2',nova:['thinking','success']}
const cuts=[]
window.timeline=()=>{
  cuts.length=0
  let first=108
  const proof=[0,50,105]
  data.forEach((c,i)=>{
    const intro=first
    for(const key of [score[c.id]??(c.clips.secret_1?'secret_1':'success')].flat()){
      const n=Math.round(FPS*c.pack.motions[key].seconds)
      cuts.push({c,i,key,first,n,intro})
      proof.push(...[.1,.38,.62,.85].map(t=>first+Math.round(n*t)))
      first+=n
    }
  })
  proof.push(first+39)
  return [FPS,first+114,proof]
}
function card(x,y,n,align='left'){
  text('Orbit',x,y,n,750,black,align,-n*.044)
  text('3.1',x+n*2.45,y+n*.12,n*.38,600,muted)
}
function cast(f,end){
  fill(0,0,W,H,'#f3f1ee');light(1000,410,1180,740,'#ffffff',.98)
  card(92,96,74)
  text(end?'收工了，明天见。':`${data.length} 位桌面伙伴`,1814,99,39,650,black,'right')
  fill(95,174,1730,2,'#d8d6d4')
  for(const [i,c] of data.entries()){
    const cols=Math.ceil(Math.sqrt(data.length*2.5)),rows=Math.ceil(data.length/cols)
    const row=Math.floor(i/cols),count=Math.min(cols,data.length-row*cols)
    const slot=1710/cols,step=854/rows,unit=Math.min(slot,step*.8)
    const x=W/2+(i%cols-(count-1)/2)*slot,y=186+(row+.42)*step
    const key=end?'success':'idle',m=c.pack.motions[key]
    const u=(f-i*3)/(FPS*m.seconds)
    const scale=end?1:.96+.04*ease((f-i*2)/26)
    actor(c,key,end?Math.min(1,Math.max(0,u)):(u+1+i*.156)%1,x,y,unit,unit,0,scale,1.45)
    text(c.pack.display_name,x,y+unit*.55,28,700,black,'center',3)
    text(c.id.toUpperCase(),x,y+unit*.55+38,17,600,muted,'center',3)
  }
}
window.draw=f=>{
  g.imageSmoothingQuality='high'
  const cut=cuts.find(row=>f>=row.first&&f<row.first+row.n)
  if(!cut){
    const last=cuts.at(-1)
    cast(f<108?f:f-last.first-last.n,f>=108)
    return save()
  }
  const {c,i,key,first,n}=cut,pack=c.pack,t=(f-first)/(n-1),m=pack.motions[key]
  const color=pack.materials.presets[0].colors[0]
  fill(0,0,W,H,'#f1f0ed')
  light(1450,280,1180,1090,color,.24);light(1160,566,984,745,'#ffffff',.9)
  light(1350,1005,1150,532,'#ffffff',.51)
  card(98,96,61)
  text(`${String(i+1).padStart(2,'0')}    /    ${data.length}`,1810,95,26,650,muted,'right',3)
  actor(c,key,t,1285,556,1230,1000,0,1,1.24)
  const x=102+22*(1-ease((f-cut.intro)/15))
  text(c.id.toUpperCase(),x,346,28,650,muted,'left',7)
  text(pack.display_name,x-7,458,118,750,black,'left',5)
  text(pack.role,x,579,40,550,black)
  text(pack.description,x,657,28,500,muted)
  const pens=pack.materials.presets[0].colors
  for(let j=0;j<3;j++)fill(x+j*47,742,40,11,pens[j],5)
  fill(102,897,494,2,'#d1cfcd')
  fill(102,896,Math.max(2,494*t),4,orange,2)
  text(m.label,102,956,31,650,black)
  text(`${m.seconds.toFixed(1)} s`,594,956,26,550,muted,'right')
  return save()
}
