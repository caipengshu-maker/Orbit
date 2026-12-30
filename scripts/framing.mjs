// Exact projected GLB geometry over every baked frame, in the default view.
// A transformed box can only reject an interior mesh, never certify an extremum.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {GLTFLoader} from '../companion/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {AnimationMixer, LoopOnce, Box3, Vector3, OrthographicCamera, Matrix4} from '../companion/node_modules/three/build/three.module.js'
const read=p=>readFileSync(new URL('../characters/'+p,import.meta.url))
const registry=JSON.parse(read('registry.json'))
const ids=process.argv.filter(s=>s.startsWith('--id=')).map(s=>s.slice(5))
const out=[]
for(const id of ids.length?ids:registry.characters.map(x=>x.id)){
  const pack=JSON.parse(read(id+'/character.manifest.json')), data=read(id+'/'+pack.runtime.model)
  const {scene,animations}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'')
  const mixer=new AnimationMixer(scene),c=new OrthographicCamera(),rest=new Box3().setFromObject(scene,true)
  const size=rest.getSize(new Vector3()),mid=rest.getCenter(new Vector3())
  const [yaw,pitch,width,height,shift]=pack.stage?.framing??[.35,.215,1.7,1.4,.04]
  mid.z*=.55;mid.y+=size.y*shift
  c.position.set(Math.sin(yaw)*Math.cos(pitch)*10,Math.sin(pitch)*10,Math.cos(yaw)*Math.cos(pitch)*10).add(mid)
  c.lookAt(mid);c.updateMatrixWorld()
  const mat=new Matrix4(),meshes=[],frames=[]
  scene.traverse(node=>{if(node.isMesh){
    const geo=node.geometry;geo.computeBoundingBox()
    meshes.push({node,p:geo.attributes.position,mid:geo.boundingBox.getCenter(new Vector3()),half:geo.boundingBox.getSize(new Vector3()).multiplyScalar(.5)})
  }})
  for(const clip of animations){
    const action=mixer.clipAction(clip).reset().setLoop(LoopOnce,1);action.clampWhenFinished=true;action.play()
    const last=Math.round(clip.duration*30)
    let x1=Infinity,x2=-Infinity,y1=Infinity,y2=-Infinity,low=Infinity
    const extremes=[],parts=[]
    for(let i=0;i<=last;i++){
      mixer.setTime(clip.duration*i/last);scene.updateMatrixWorld(true)
      for(const {node,p,mid:b,half:h} of meshes){
        const m=mat.multiplyMatrices(c.matrixWorldInverse,node.matrixWorld).elements,g=node.matrixWorld.elements
        const cx=b.x*m[0]+b.y*m[4]+b.z*m[8]+m[12],cy=b.x*m[1]+b.y*m[5]+b.z*m[9]+m[13]
        const dx=h.x*Math.abs(m[0])+h.y*Math.abs(m[4])+h.z*Math.abs(m[8]),dy=h.x*Math.abs(m[1])+h.y*Math.abs(m[5])+h.z*Math.abs(m[9])
        const floor=b.x*g[1]+b.y*g[5]+b.z*g[9]+g[13]-h.x*Math.abs(g[1])-h.y*Math.abs(g[5])-h.z*Math.abs(g[9])
        if(cx-dx>=x1&&cx+dx<=x2&&cy-dy>=y1&&cy+dy<=y2&&floor>=low)continue
        for(let j=0;j<p.count;j++){
          const x=p.getX(j),y=p.getY(j),z=p.getZ(j)
          const u=x*m[0]+y*m[4]+z*m[8]+m[12],v=x*m[1]+y*m[5]+z*m[9]+m[13],base=x*g[1]+y*g[5]+z*g[9]+g[13]
          if(u<x1){x1=u;extremes[0]=i}if(u>x2){x2=u;extremes[1]=i}
          if(v<y1){y1=v;extremes[2]=i}if(v>y2){y2=v;extremes[3]=i}
          if(base<low){low=base;extremes[4]=i;parts[0]=node.parent.name+'/'+node.name}
        }
      }
    }
    action.stop()
    const row={clip:clip.name,samples:last+1,x1,x2,y1,y2,low,extremes,lowest:parts[0]}
    frames.push(row)
    if(process.argv.includes('--verbose'))console.log(clip.name,...[x1,x2,y1,y2,low].map(n=>n.toFixed(3)),extremes.join('/'),row.lowest)
  }
  const min=k=>Math.min(...frames.map(x=>x[k])),max=k=>Math.max(...frames.map(x=>x[k]))
  const maxW=2*Math.max(-min('x1'),max('x2'))/size.x,maxH=(max('y2')-min('y1'))/size.y,offset=shift+(min('y1')+max('y2'))*.5/(Math.cos(pitch)*size.y)
  const needH=2*Math.max(-min('y1'),max('y2'))/size.y
  const ratios=[1,256/212,1.65,.85].map(aspect=>{
    const span=Math.max(size.y*height,size.x*width/aspect)
    return {aspect,x:maxW*size.x/(span*aspect),y:needH*size.y/span}
  })
  const worst=Math.max(...ratios.flatMap(r=>[r.x,r.y]))
  const stats={id,maxW,maxH,offset,needH,worst,low:min('low'),samples:frames.reduce((sum,c)=>sum+c.samples,0)}
  console.log(JSON.stringify(stats));out.push({...stats,ratios,frames})
  if(worst>1)process.exitCode=1
}
if(!ids.length){mkdirSync('evidence',{recursive:true});writeFileSync('evidence/framing.json',JSON.stringify(out,(_,n)=>typeof n==='number'?+n.toFixed(6):n,2)+'\n')}
