import {defineConfig} from 'vite'
import {readFileSync, existsSync} from 'node:fs'
import {resolve, dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..')
const assets=new Map()
function asset(name) {
  const key='characters/'+name
  if(!/^[a-zA-Z0-9_./-]+$/.test(key)||key.includes('..'))throw new Error('Invalid pack path')
  const file=resolve(root,key)
  assets.set(key,file)
  return file
}
const json=f=>JSON.parse(readFileSync(asset(f),'utf8'))
for(const {manifest} of json('registry.json').characters){
  const {runtime}=json(manifest)
  for(const name of [runtime.model,runtime.preview])asset(dirname(manifest)+'/'+name)
}
export default defineConfig({
  base:'./',server:{fs:{allow:[root]}},build:{outDir:'dist',chunkSizeWarningLimit:850},
  plugins:[{name:'orbit-local-packs',
    configureServer(server){server.middlewares.use((req,res,next)=>{
      const key=req.url.split('?')[0].slice(1),path=assets.get(key)
      if(!path||!existsSync(path))return next()
      res.setHeader('Content-Type',key.endsWith('.glb')?'model/gltf-binary':key.endsWith('.png')?'image/png':'application/json')
      res.end(readFileSync(path))
    })},
    generateBundle(){for(const [fileName,file] of assets)this.emitFile({type:'asset',fileName,source:readFileSync(file)})}
  }]
})
