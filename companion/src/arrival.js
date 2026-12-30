import * as T from 'three'

const smooth=(v,lo,hi)=>T.MathUtils.smootherstep(v,lo,hi)
const point=new T.Vector3(),v=new T.Vector3(),box=new T.Box3()
const name=T.PropertyBinding.sanitizeNodeName

// The aperture sits behind the articulated actor. A second, narrower lip
// crosses in front of the emerging wrist. Neither pass reads desktop pixels.
function veil(front){
  const c=document.createElement('canvas')
  c.width=c.height=512
  const map=new T.CanvasTexture(c)
  map.colorSpace=T.SRGBColorSpace;map.generateMipmaps=false;map.minFilter=T.LinearFilter
  const mesh=new T.Mesh(new T.PlaneGeometry(),new T.MeshBasicMaterial({
    map,transparent:true,depthWrite:false,depthTest:!front,toneMapped:false
  }))
  mesh.renderOrder=front?50:-50
  return {mesh,g:c.getContext('2d'),front}
}
function paint({mesh,g,front},t,s){
  const open=smooth(t,0,.42),pull=smooth(t,1.13,1.91),shut=smooth(t,3.43,4.56)
  const vanish=1-shut,span=256*(.49*open+.27*pull)*vanish
  mesh.visible=span>.1
  if(!mesh.visible)return
  mesh.position.copy(s.middle).addScaledVector(s.camera.getWorldDirection(v),front?-2:2)
  mesh.quaternion.copy(s.camera.quaternion)
  mesh.scale.setScalar(s.camera.top*2)
  g.clearRect(0,0,512,512);g.save()
  g.translate(255-21*shut,258+37*shut)
  const edge=(side,u)=>{
    const belly=Math.pow(Math.max(0,1-u*u),1.5)
    const crack=(Math.sin(u*13)+.43*Math.sin(39*u)+.34*Math.sin(73*u))*(4.5-2.8*pull)
    const spread=(side===1?82:98)*(1+.21*u)
    return [(24*u+crack)*open*vanish+side*belly*(1.9+smooth(t,.28,1.22)*12+pull*spread)*vanish,span*u]
  }
  const path=(side,from=-1,to=1)=>{
    const p=new Path2D()
    for(let i=0;i<=80;i++)p.lineTo(...edge(side,from+(to-from)*i/80))
    return p
  }
  const stroke=(p,color,width)=>{g.strokeStyle=color;g.lineWidth=width;g.stroke(p)}
  g.lineJoin='round'
  if(!front){
    const mask=path(-1)
    for(let i=0;i<=80;i++)mask.lineTo(...edge(1,1-i/40))
    mask.closePath()
    const grad=g.createRadialGradient(-20,-18,8,0,0,span)
    grad.addColorStop(0,'#020e14');grad.addColorStop(.48,'#071f20');grad.addColorStop(1,'#146653')
    g.fillStyle=grad;g.fill(mask)
    g.save();g.clip(mask)
    for(let j=0;j<5;j++){
      g.beginPath();g.ellipse(-12,0,24+24*j,68+27*j,.44*Math.sin(t*.7+j*.1),0,Math.PI*2)
      g.strokeStyle=j===2?'#e9c68165':'#49bfa454';g.lineWidth=j===2?1.9:1.1;g.stroke()
    }
    g.restore()
    for(const side of [-1,1]){
      const arc=path(side)
      stroke(arc,'#07694c35',16);stroke(arc,'#092c29',6)
      stroke(arc,'#dbac51',3.8);stroke(arc,'#fff1ba',1.35)
      g.save();g.translate(side*(5+8*pull)*vanish,0)
      stroke(path(side,-.85,.82),'#4bc5a6ad',2);g.restore()
    }
  }else{
    g.globalAlpha=(1-smooth(t,1.78,2.28))*smooth(t,.34,.68)
    stroke(path(1,-.15,.5),'#010b11ad',9);stroke(path(1,-.15,.5),'#ffe3a2',2.8)
  }
  g.restore();mesh.material.map.needsUpdate=true
}

// The nearest declared ancestor owns each mesh, including nested finger/iris
// joints. Never hide a parent Object3D: its children may cross the plane first.
export class Arrival {
  constructor(s){
    this.stage=s;this.time=0
    this.veils=[veil(false),veil(true)]
    for(const x of this.veils)s.scene.add(x.mesh)
    this.groups=s.pack.stage.arrival.groups.map(g=>({...g,meshes:[],plane:new T.Plane(),copies:new Map()}))
    const owners=new Map(this.groups.map(g=>[name(g.node),g]))
    s.model.traverse(mesh=>{
      if(!mesh.isMesh)return
      let a=mesh
      while(a&&!owners.has(a.name))a=a.parent
      const group=owners.get(a?.name)
      if(!group)throw Error('未声明的登场网格')
      if(!mesh.geometry.boundingBox)mesh.geometry.computeBoundingBox()
      const {visible,material}=mesh
      group.meshes.push({mesh,visible,material})
    })
    s.r.localClippingEnabled=true
  }
  draw(t){
    const s=this.stage
    this.time=t
    s.model.updateMatrixWorld(true)
    const active=new Set()
    for(const g of this.groups){
      const f=smooth(t,g.start,g.end)
      if(f>0)active.add(g.kind)
      const partial=f>0&&f<1
      if(partial)box.makeEmpty()
      for(const {mesh,material,visible} of g.meshes){
        mesh.visible=visible&&f>0
        if(!partial){mesh.material=material;continue}
        if(!g.copies.has(material)){
          const m=material.clone()
          m.clippingPlanes=[g.plane];g.copies.set(material,m)
        }
        mesh.material=g.copies.get(material)
        mesh.material.color.copy(material.color)
        if(material.emissive)mesh.material.emissive.copy(material.emissive)
        const bounds=mesh.geometry.boundingBox
        for(let j=0;j<8;j++){
          point.set((j&1?bounds.max:bounds.min).x,(j&2?bounds.max:bounds.min).y,(j&4?bounds.max:bounds.min).z)
          box.expandByPoint(point.applyMatrix4(mesh.matrixWorld))
        }
      }
      if(partial){
        // A spatial cut, not a change in scale or opacity. Approach from the
        // tip on the gripping hand and the snout, then across successive ribs.
        const n=g.plane.normal
        if(g.kind==='claw')n.set(-1,.2,.32)
        else if(g.kind==='head')n.set(-.3,.22,1)
        else if(g.kind==='tail')n.set(.82,-.52,.27)
        else n.set(-.36,.4,1)
        n.normalize()
        const half=.5*box.getSize(v).dot(point.set(Math.abs(n.x),Math.abs(n.y),Math.abs(n.z)))
        g.plane.constant=-box.getCenter(point).dot(n)+(2*f-1)*half
      }
    }
    for(const x of this.veils)paint(x,t,s)
    Object.assign(s.canvas.dataset,{arrival:t>=4.55?'settle':'opening',arrivalTime:t.toFixed(3),parts:[...active].join(',')})
  }
  close(){
    for(const g of this.groups){
      for(const {mesh,material,visible} of g.meshes){mesh.visible=visible;mesh.material=material}
      for(const m of g.copies.values())m.dispose()
    }
    for(const {mesh} of this.veils){
      mesh.removeFromParent();mesh.geometry.dispose();mesh.material.map.dispose();mesh.material.dispose()
    }
    this.stage.r.localClippingEnabled=false
    Object.assign(this.stage.canvas.dataset,{arrival:'rest',arrivalTime:'',parts:''})
  }
}
