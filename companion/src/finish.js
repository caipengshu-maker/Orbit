import * as T from 'three'

// A fixed photographic booth: a broad key above the eyes, a cool back strip
// and two vertical flags for bevels. Bake once per renderer, never per rig.
export function setupLight(stage){
  const {scene,r}=stage,booth=new T.Scene(),gen=new T.PMREMGenerator(r)
  booth.background=new T.Color(.21,.235,.28)
  const card=(x,y,z,w,h,power,tint)=>{
    const material=new T.MeshBasicMaterial({color:new T.Color(tint).multiplyScalar(power)})
    const panel=new T.Mesh(new T.PlaneGeometry(w,h),material)
    panel.position.set(x,y,z)
    panel.lookAt(0,0,0)
    booth.add(panel)
  }
  card(-3.4,4.7,3.1,6.6,2.65,4.65,0xfff4e8)
  card(3,3.8,-2.4,4.5,2.9,5.25,0xe5f1ff)
  card(4,.84,.2,.62,4.2,3.35,0xd7eeff)
  card(-4,.15,-2,1.1,4.3,2.15,0xffdebd)
  card(0,-4,0,8,8,.15,0xe7dce0)
  stage.env=gen.fromScene(booth,.023)
  scene.environment=stage.env.texture
  scene.environmentIntensity=.84
  gen.dispose()
  for(const o of booth.children){o.geometry.dispose();o.material.dispose()}
  r.toneMapping=T.ACESFilmicToneMapping
  r.toneMappingExposure=.94
  for(const [color,power,x,y,z] of [
    [0xfff1dd,1.83,-5,8,5],[0xd7eaff,.61,4,3,5],
    [0xddeeff,2.33,2,5,-5],[0xffc69d,.49,-5,1,-3]
  ]){
    const light=new T.DirectionalLight(color,power)
    light.position.set(x,y,z)
    scene.add(light)
  }
  scene.add(new T.HemisphereLight(0xfffbf5,0xa098b0,.36))
}

// Brush follows the metal, not the camera. Some lathed parts have no UV set.
// Project the stock's longitudinal axis onto their tangent plane instead of
// allowing the shader to differentiate a constant UV and produce zero normals.
function brush(geometry){
  const {normal,tangent}=geometry.attributes
  if(tangent||!normal)return
  const f=new Float32Array(4*normal.count),n=new T.Vector3(),v=new T.Vector3()
  for(let i=0;i<normal.count;i++){
    n.fromBufferAttribute(normal,i).normalize()
    if(Math.abs(n.y)<.94)v.set(0,1,0)
    else v.set(1,0,0)
    v.addScaledVector(n,-v.dot(n)).normalize().toArray(f,4*i)
    f[4*i+3]=1
  }
  geometry.setAttribute('tangent',new T.BufferAttribute(f,4))
}

// A dyed light guide exports its base RGB twice, at a lower gain for the
// emissive layer. Preserve that gain when the palette edits Color in place.
// Keep independently coloured lights and the expression-controlled eyes apart.
function tintGuide(material){
  const {color,emissive}=material
  if(!emissive||emissive===color||material.name==='eye')return
  const sum=color.r+color.g+color.b
  if(!sum)return
  const gain=(emissive.r+emissive.g+emissive.b)/sum
  if(gain<=0||['r','g','b'].some(c=>Math.abs(emissive[c]-gain*color[c])>1e-6))return
  material.emissiveIntensity*=gain
  material.emissive=color
}

// The body, diffuse pool and individual soles share one instanced draw.
// No shadow-map pass, screen capture or texture is needed on transparent glass.
function ground(count){
  const geometry=new T.PlaneGeometry()
  geometry.setAttribute('density',new T.InstancedBufferAttribute(new Float32Array(count),1))
  const material=new T.ShaderMaterial({
    transparent:true,depthWrite:false,toneMapped:false,
    vertexShader:`
      attribute float density;
      varying vec2 xy; varying float weight;
      void main(){
        xy=2.*position.xy; weight=density;
        gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec2 xy; varying float weight;
      void main(){
        float d=dot(xy,xy);
        float edge=1.-smoothstep(.45,1.,d);
        gl_FragColor=vec4(.012,.009,.016,weight*exp(-3.6*d)*edge);
        #include <colorspace_fragment>
      }`
  })
  const mesh=new T.InstancedMesh(geometry,material,count)
  mesh.frustumCulled=false
  mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
  mesh.renderOrder=-1
  mesh.visible=false
  return mesh
}

export class Finish {
  constructor(stage){
    const {pack,model,scene,size,body,baseY}=stage
    const spec=pack.stage?.finish
    this.body=body
    this.base=baseY
    this.hover=spec?.hover??false
    this.pads=[]
    this.world=new T.Vector3()
    this.matrix=new T.Matrix4()
    this.axis=new T.Vector3()
    const [w,d,p]=pack.stage?.shadow??[1.24,1.16,.9]
    this.width=size.x*w
    this.depth=size.z*d
    this.strength=p
    for(const pad of spec?.contacts??[]){
      const node=model.getObjectByName(T.PropertyBinding.sanitizeNodeName(pad.node))
      if(node)this.pads.push({node,offset:new T.Vector3(...pad.offset),size:pad.size})
    }
    model.traverse(o=>{
      if(!o.isMesh)return
      if(o.material.anisotropy>0)brush(o.geometry)
      if(spec&&o.material.name==='eye')o.material.emissiveIntensity=.78
      if(spec&&pack.materials.slots.includes(o.material.name))tintGuide(o.material)
    })
    this.shadow=ground(this.pads.length+2)
    scene.add(this.shadow)
  }
  ellipse(index,x,z,w,d,density,c=1,s=0){
    // +X across the sole and −Z along its length, rotated about the floor normal.
    this.matrix.set(c*w,s*d,0,x, 0,0,1,-.004, s*w,-c*d,0,z, 0,0,0,1)
    this.shadow.setMatrixAt(index,this.matrix)
    this.shadow.geometry.attributes.density.setX(index,Math.min(.78,density))
  }
  update(hidden=false){
    const {shadow,body,pads,width,depth,strength}=this
    shadow.visible=!!body&&!hidden
    if(!shadow.visible)return
    const center=body.getWorldPosition(this.world)
    const lift=center.y-this.base
    const softness=Math.max(.8,1+lift*(this.hover?.62:.36))
    const weight=Math.min(1.18,Math.exp(-lift*(this.hover?2.2:1.8)))*strength
    const x=center.x*.8,z=center.z*.5
    this.ellipse(0,x,z,width*softness,depth*softness,weight*(pads.length?.21:.34))
    this.ellipse(1,x,z,width*1.51*softness,depth*1.41*softness,weight*.12)
    for(let i=0;i<pads.length;i++){
      const {node,offset,size:[w,d]}=pads[i]
      const point=node.localToWorld(this.world.copy(offset))
      const h=Math.max(0,point.y)
      this.axis.setFromMatrixColumn(node.matrixWorld,0)
      const len=Math.hypot(this.axis.x,this.axis.z)
      const spread=1+Math.min(.72,h*2.9)
      this.ellipse(i+2,point.x,point.z,w*spread,d*spread,.56*strength*Math.exp(-9*h),
        len>.001?this.axis.x/len:1,len>.001?this.axis.z/len:0)
    }
    shadow.instanceMatrix.needsUpdate=true
    shadow.geometry.attributes.density.needsUpdate=true
  }
  close(){
    this.shadow.removeFromParent()
    this.shadow.geometry.dispose()
    this.shadow.material.dispose()
    this.shadow.dispose()
  }
}
