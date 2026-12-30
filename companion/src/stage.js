import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {setupLight,Finish} from './finish.js'
import {Expression} from './expression.js'
import {Arrival} from './arrival.js'
import {Behavior,createMemory} from '../../src/behavior.mjs'
import {checkPack,loops} from '../desktop/pack.mjs'

// Orthographic envelope measured across the clips by scripts/framing.mjs, plus breathing room.
// [initial yaw, pitch, width/rest width, height/rest height, vertical shift]
const target=new T.Vector3()
// Maximum yaw, pitch, nod, tilt (radians). Extra animation is applied
// only during rendering and never written back into the source clips.
const url=(s)=>new URL('./characters/'+s,document.baseURI).href
async function read(file,bin=false){
  const res=await fetch(url(file))
  if(!res.ok)throw new Error('无法读取 '+file)
  return bin?res.arrayBuffer():res.json()
}
export async function catalog(){
  const index=await read('registry.json')
  const results=await Promise.allSettled(index.characters.map(async ({id,manifest})=>{
    if(!/^[a-z0-9_-]+$/.test(id)||manifest!==id+'/character.manifest.json')throw Error('无效的角色路径')
    const pack=checkPack(await read(manifest))
    if(pack.id!==id)throw Error('角色 ID 不符')
    pack.poster=url(id+'/'+pack.runtime.preview)
    return pack
  }))
  const packs=results.filter(r=>r.status==='fulfilled').map(r=>r.value)
  const extra=await window.orbit?.library?.()??{packs:[],skipped:0}
  for(const pack of extra.packs){
    if(packs.some(p=>p.id===pack.id))continue
    packs.push({...checkPack(pack),poster:url('local/'+pack.id+'/'+pack.runtime.preview),local:true})
  }
  return {packs,defaultId:index.default_character,skipped:extra.skipped+results.filter(r=>r.status==='rejected').length}
}
function dispose(root){
  const mats=new Set()
  root.traverse(o=>{o.geometry?.dispose(); if(o.material)for(const m of [o.material].flat())mats.add(m)})
  for(const m of mats){for(const v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose()}
  root.removeFromParent()
}
export class Stage {
  constructor(canvas){
    this.canvas=canvas;this.scene=new T.Scene();this.camera=new T.OrthographicCamera(-2,2,2,-2,.02,60)
    this.r=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'low-power'})
    this.r.setClearColor(0,0);setupLight(this)
    this.serial=0;this.motion='idle';this.yaw=0;this.pitch=.21;this.zoom=1;this.dirty=true
    this.aim=new T.Vector2();this.look=new T.Vector2()
    this.basePose=new T.Quaternion();this.turn=new T.Quaternion();this.angles=new T.Euler()
    this.memory=createMemory();this.inertia=new T.Vector2();this.velocity=new T.Vector2();this.impulse=new T.Vector2()
    this.pivot=new T.Group();this.scene.add(this.pivot)
    this.rendered=0
    this.last=0;this.observer=new ResizeObserver(()=>this.resize());this.observer.observe(canvas)
    this.tick=now=>{
      this.frame=requestAnimationFrame(this.tick)
      if(!this.model||document.hidden)return
      const quiet=this.cue?.quiet||this.cue?.key==='sleep'
      const interacting=this.look.distanceToSquared(this.aim)>.001||this.inertia.lengthSq()>.001
      const fps=this.arrival?30:this.dragging?60:this.mini?(quiet&&!interacting?this.focus?10:15:30):60
      if(!this.dirty&&(this.reduced||now-this.last<1000/fps-1.5))return
      // A layout IPC may run after the compositor timestamp of this RAF.
      // Negative time would clamp a one-shot action to the first sample.
      this.draw(T.MathUtils.clamp((now-this.last)/1000,0,.15));this.last=Math.max(this.last,now)
    }
    this.frame=requestAnimationFrame(this.tick)
  }
  resize(){
    const {clientWidth:w,clientHeight:h}=this.canvas
    if(!w||!h)return
    this.r.setPixelRatio(Math.min(devicePixelRatio*(this.mini?1.35:1.15),2))
    this.r.setSize(w,h,false)
    this.aspect=w/h;this.view();this.dirty=true
  }
  view(){
    if(!this.size)return
    if(!this.aspect)return
    const [yaw,pitch,width,height]=this.framing
    const rotated=Math.min(1,Math.abs(Math.sin(this.yaw-yaw))*1.5+Math.abs(this.pitch-pitch))
    const across=this.size.x*width, depth=Math.hypot(this.size.z,this.size.x)*1.05
    const span=Math.max(this.size.y*height+Math.max(0,this.pitch-pitch)*this.size.z*.48,
      (across+rotated*Math.max(0,depth-across))/this.aspect)
    const h=span/(2*this.zoom),w=h*this.aspect
    Object.assign(this.camera,{left:-w,right:w,top:h,bottom:-h})
    const center=this.middle
    this.camera.position.set(Math.sin(this.yaw)*Math.cos(this.pitch)*10,Math.sin(this.pitch)*10,Math.cos(this.yaw)*Math.cos(this.pitch)*10).add(center)
    this.camera.lookAt(center);this.camera.updateProjectionMatrix();this.dirty=true
  }
  reset(){if(!this.framing)return;[this.yaw,this.pitch]=this.framing;this.zoom=1;this.view()}
  async load(pack,index=0){
    const serial=++this.serial
    const changed=pack.id!==this.pack?.id
    const raw=await read((pack.local?'local/':'')+pack.id+'/'+pack.runtime.model,true)
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),n=>n.toString(16).padStart(2,'0')).join('')
    if(digest!==pack.runtime.sha256)throw Error('角色校验失败，请重新安装角色包')
    if(serial!==this.serial)return false
    const gltf=await new GLTFLoader().parseAsync(raw,'')
    if(serial!==this.serial){dispose(gltf.scene);return false}
    const model=gltf.scene,mixer=new T.AnimationMixer(model),clips={}
    for(const [key,name] of Object.entries(pack.clips)){
      const clip=T.AnimationClip.findByName(gltf.animations,name)
      if(!clip){dispose(model);throw Error('动作缺失：'+name)}
      clips[key.split('.')[1]]=mixer.clipAction(clip)
    }
    const entry=pack.stage?.arrival,track=entry&&T.AnimationClip.findByName(gltf.animations,entry.clip)
    if(entry&&!track){dispose(model);throw Error('缺少登场轨道')}
    this.releaseRig()
    this.intro=track?mixer.clipAction(track):null
    if(this.model){this.mixer.stopAllAction();this.mixer.uncacheRoot(this.model);dispose(this.model)}
    Object.assign(this,{pack,clips,model,mixer,action:null,retired:new Map(),materials:new Set()})
    this.pivot.add(model)
    model.traverse(o=>{if(o.isMesh)this.materials.add(o.material)})
    const box=new T.Box3().setFromObject(model,true)
    this.framing=pack.stage?.framing??[.35,.215,1.7,1.4,.04]
    this.size=box.getSize(new T.Vector3());this.middle=box.getCenter(new T.Vector3());this.middle.y+=this.size.y*this.framing[4]
    this.middle.z*=.55
    this.body=model.getObjectByName(pack.anchors.fx_body);this.baseY=this.body?.getWorldPosition(target).y??1
    this.head=model.getObjectByName(pack.anchors.gaze)?.parent
    this.reaction=pack.stage?.reaction??[.13,.08,.1,.07]
    const nodes=list=>(list??[]).map(name=>model.getObjectByName(T.PropertyBinding.sanitizeNodeName(name))).filter(Boolean)
    this.eyes=nodes(pack.stage?.eyes);this.fins=nodes(pack.stage?.secondary)
    this.finBase=this.fins.map(()=>new T.Quaternion())
    this.look.set(0,0);this.aim.set(0,0);this.inertia.set(0,0);this.velocity.set(0,0);this.impulse.set(0,0)
    this.behavior=new Behavior(pack,{memory:this.memory,reduced:this.reduced,focus:this.focus})
    this.cue=null
    this.finish=new Finish(this)
    this.expression=new Expression(this)
    this.color(index);this.reset();this.resize();this.set(this.motion,this.token)
    if(this.intro){
      // Prime the shader cache offscreen, including on cold desktop launch.
      const target=new T.WebGLRenderTarget(8,8)
      try{this.r.setRenderTarget(target);this.r.render(this.scene,this.camera)}
      finally{this.r.setRenderTarget(null);target.dispose()}
    }
    if(this.mini&&changed)this.enter()
    this.draw(0)
    this.canvas.dataset.rendered=pack.id
    this.canvas.dataset.geometry=String(this.r.info.memory.geometries)
    this.canvas.dataset.textures=String(this.r.info.memory.textures)
    return true
  }
  color(index){
    if(!this.pack)return
    const {slots,presets}=this.pack.materials,colors=(presets[index]??presets[0]).colors
    for(const m of this.materials){
      const i=slots.indexOf(m.name)
      if(i>=0){m.color.set(colors[i]);if(m.name==='eye')m.emissive.set(colors[i])}
    }
    this.dirty=true
  }
  set(state,token){
    this.motion=state;this.token=token
    if(!this.canEnter())this.skip()
    if(state!=='idle')this.expression?.reset()
    if(state!=='idle'||this.reduced){this.aim.set(0,0);this.impulse.set(0,0)}
    if(['waiting_for_input','requesting_approval','approved','offline'].includes(state)){
      for(const v of [this.look,this.inertia,this.velocity])v.set(0,0)
    }
    if(this.behavior){
      const cue=this.behavior.sync(state,token)
      if(!this.arrival)this.apply(cue)
    }
  }
  configure(focus,reduced){
    this.focus=focus;this.reduced=reduced
    if(reduced){this.skip();this.expression?.reset()}
    if(reduced)for(const v of [this.aim,this.look,this.velocity,this.inertia,this.impulse])v.set(0,0)
    if(this.behavior){
      const cue=this.behavior.configure({focus,reduced})
      if(!this.arrival)this.apply(cue)
    }
    this.dirty=true
  }
  interact(kind){
    if(this.arrival)return
    if(this.behavior)this.apply(this.behavior.interact(kind))
  }
  preview(key){
    if(key)this.skip()
    if(this.behavior)this.apply(this.behavior.preview(key))
  }
  touch(x,y){
    const [top,side]=this.pack?.stage?.zones??[.48,.26]
    this.interact(Math.abs(x-.5)>side?'side':y<top?'head':'body')
  }
  push(x,y){
    if(this.reduced||this.cue?.key!=='drag')return
    this.impulse.set(x,y).clampLength(0,1)
  }
  apply(cue){
    if(!cue||cue.serial===this.cue?.serial)return
    this.cue=cue
    const {key,quiet,loop,fade}=cue
    this.canvas.dataset.clip=key
    this.canvas.dataset.reason=cue.reason
    const holdSame=quiet&&!this.reduced&&this.action===this.clips[key]&&key!=='approval_hold'&&key!=='sleep'
    if(!holdSame)this.play(key,fade,loop)
    this.dirty=true
    const a=this.action
    // Hold one readable beat between major actions, never the mechanical
    // two-second tool cycle. Only low-amplitude layers remain animated here.
    if(this.reduced||quiet&&key!=='approval_hold'&&key!=='sleep'){
      if(!holdSame)a.time=a.getClip().duration*({idle:0,working:.23,tool_running:.29,thinking:.31,waiting:.28,offline:.55,approval_hold:0}[key]??.42)
      a.paused=true
    }
    this.mixer.update(0)
  }
  track(x=0,y=0){
    if(this.reduced||!this.head||this.motion!=='idle')return
    if(this.arrival)return
    if(this.expression?.active)this.expression.track(x,y)
    else this.aim.set(x,y).clampLength(0,1)
  }
  play(name,duration,loop=loops.includes(name)){
    const to=this.clips[name]??this.clips.idle,from=this.action
    this.retired.delete(to)
    if(from && from!==to){
      if(duration){from.fadeOut(duration);this.retired.set(from,this.mixer.time+duration)}
      else from.stop()
    }
    if(!duration){for(const a of this.retired.keys())a.stop();this.retired.clear()}
    this.action=to;to.reset().setEffectiveWeight(1);to.clampWhenFinished=!loop
    to.setLoop(loop?T.LoopRepeat:T.LoopOnce,loop?Infinity:1)
    if(from&&from!==to&&duration)to.fadeIn(duration)
    to.play();this.dirty=true
  }
  releaseRig(){
    this.arrival?.close();this.arrival=null
    this.expression?.close();this.finish?.close()
    this.onEntry?.(false)
  }
  canEnter(){
    return this.intro&&!this.reduced&&['idle','working','thinking','tool_running'].includes(this.motion)
  }
  enter(){
    if(!this.canEnter())return false
    this.skip()
    this.reset();this.expression.reset()
    this.mixer.stopAllAction();this.retired.clear()
    this.intro.reset().setLoop(T.LoopOnce,1).play();this.intro.clampWhenFinished=true
    this.arrival=new Arrival(this)
    this.onEntry?.(true)
    this.last=performance.now();this.dirty=true
    return true
  }
  skip(){
    if(!this.arrival)return
    this.arrival.close();this.arrival=null;this.intro.stop()
    this.cue=this.action=null;this.onEntry?.(false)
    this.apply(this.behavior.tick())
    this.dirty=true
  }
  draw(dt){
    if(!this.model)return
    if(this.arrival){
      if(this.arrival.time+dt<this.intro.getClip().duration){
        this.mixer.update(Math.max(0,dt));this.arrival.draw(this.intro.time)
        this.finish.update(this.arrival.time<4.51)
        this.r.render(this.scene,this.camera)
        this.canvas.dataset.frames=String(++this.rendered)
        this.dirty=false
        return
      }
      this.skip();dt=0
    }
    if(!this.reduced){
      this.mixer.update(dt)
      for(const [a,t] of this.retired)if(this.mixer.time>=t){a.stop();this.retired.delete(a)}
      this.apply(this.behavior.tick({finished:this.action?.paused===true}))
    }
    this.expression.begin(dt)
    const {energy,emotion,reason,quiet,key}=this.cue
    const overlay=!this.reduced&&reason!=='preview'&&!['approval_enter','approval_hold','sleep','approved'].includes(key)
    if(overlay&&this.head&&!this.expression.active){
      const [yaw,pitch,nod,tilt]=this.reaction
      const t=this.mixer.time,breath=Math.sin(t*1.67+.47*Math.sin(t*.63)),drift=Math.sin(t*.68)*Math.sin(t*1.73)
      const amount=(quiet?energy:.15*energy)
      this.look.lerp(this.aim,1-Math.exp(-dt*(7+this.behavior.curiosity*5)))
      this.basePose.copy(this.head.quaternion)
      const gaze=reason==='edge'?this.edge??0:0
      this.angles.set(pitch*this.look.y+nod*breath*amount*.48,yaw*(this.look.x+gaze+drift*amount),tilt*drift*amount,'YXZ')
      this.head.quaternion.multiply(this.turn.setFromEuler(this.angles))
      const blink=Math.max(0,1-Math.abs((t+.16*Math.sin(.7*t))%5.23-3.1)/.122)
      this.lid=(1-(quiet?.88*blink:0))*(1+(({bright:.16,warm:-.09,concerned:-.15,focused:-.1,curious:.14})[emotion]??0)*energy)
      for(const e of this.eyes)e.scale.y*=this.lid
      this.fins.forEach((o,i)=>{
        this.finBase[i].copy(o.quaternion)
        o.quaternion.multiply(this.turn.setFromAxisAngle(axis,(.07*Math.sin(t*2.03+i*1.7)+.11*drift)*amount))
      })
    }
    // A critically damped follow-through on a separate root, never a second
    // writer to the authored skeleton. Integrate in small steps on slow GPUs.
    if(overlay){
      for(let rem=dt;rem>0;rem-=.01){
        const h=Math.min(.01,rem)
        this.velocity.addScaledVector(this.impulse,145*h).addScaledVector(this.inertia,-145*h).multiplyScalar(Math.exp(-15*h))
        this.inertia.addScaledVector(this.velocity,h)
        this.impulse.multiplyScalar(Math.exp(-7*h))
      }
      this.pivot.rotation.set(this.inertia.y*.086,0,this.inertia.x*.118)
      this.pivot.position.y=Math.abs(this.inertia.x)*this.size.y*.027
    }
    try{this.finish.update();this.r.render(this.scene,this.camera)}finally{this.expression.end()}
    this.rendered++
    if(this.rendered%10===0||this.reduced)this.canvas.dataset.frames=String(this.rendered)
    this.pivot.rotation.set(0,0,0);this.pivot.position.y=0
    if(overlay&&this.head&&!this.expression.active){
      this.head.quaternion.copy(this.basePose)
      for(const e of this.eyes)e.scale.y/=this.lid
      this.fins.forEach((o,i)=>o.quaternion.copy(this.finBase[i]))
    }
    this.dirty=false
  }
  close(){
    this.releaseRig()
    cancelAnimationFrame(this.frame);this.observer.disconnect();this.serial++
    this.mixer?.stopAllAction();dispose(this.scene);this.env.dispose();this.r.dispose()
  }
}
const axis=new T.Vector3(0,0,1)
