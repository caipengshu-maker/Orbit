// node scripts/film/mechanics.cjs [--source=characters/helio] [--out=previews/helio] [--proof | --stills | --film]
// The inspection film has a single GLB clock. Two extra cameras follow the
// shafts without changing their poses. No screen capture or desktop window.
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const fs=require('node:fs')
const cp=require('node:child_process')
const {createHash}=require('node:crypto')
const root=path.resolve(__dirname,'../..')
const opts=process.argv.slice(2)
const arg=(key,fallback)=>opts.find(v=>v.startsWith('--'+key+'='))?.slice(key.length+3)??fallback
const source=path.resolve(root,arg('source','characters/helio'))
const out=path.resolve(root,arg('out','previews/helio'))
const evidence=opts.some(v=>v.startsWith('--out='))?path.join(out,'transmission.json'):path.join(root,'evidence','helio-transmission.json')
const cache=path.join(root,'.work','mechanics')
const proof=opts.includes('--proof')
if(!process.versions.electron){
  fs.mkdirSync(cache,{recursive:true})
  fs.mkdirSync(out,{recursive:true})
  const run=cp.spawnSync(path.resolve(root,'companion/node_modules/electron/dist/electron.exe'),[__filename,...opts],{cwd:root,windowsHide:true,stdio:'inherit'})
  if(run.error)throw run.error
  process.exitCode=run.status??1
}else{
  const {app,BrowserWindow}=require('electron')
  app.setPath('userData',path.join(cache,'profile'))
  for(const flag of ['disable-renderer-backgrounding','disable-background-timer-throttling','disable-background-networking'])app.commandLine.appendSwitch(flag)
  app.whenReady().then(async()=>{
    const win=new BrowserWindow({show:false,width:640,height:360,webPreferences:{webgl:true,backgroundThrottling:false}})
    const page=win.webContents
    page.on('render-process-gone',()=>app.exit(2))
    page.on('console-message',e=>{if(['warning','error'].includes(e.level))console.log(e.message)})
    await win.loadFile(path.join(__dirname,'mechanics.html'))
    const call=(fn,...args)=>page.executeJavaScript(`window.${fn}(...${JSON.stringify(args)})`)
    const pack=JSON.parse(fs.readFileSync(path.join(source,'character.manifest.json'),'utf8'))
    const file=path.join(source,pack.runtime.model)
    const digest=createHash('sha256').update(fs.readFileSync(file)).digest('hex')
    if(digest!==pack.runtime.sha256)throw Error('GLB digest mismatch')
    const meta=await call('inspect',pack,pathToFileURL(file).href)
    console.log(digest,meta)
    if(!opts.includes('--film')){
      for(const plate of ['silhouette','portrait','colors','exploded','assembly']){
        const png=await call('plate',plate)
        fs.writeFileSync(path.join(out,`${plate}.png`),Buffer.from(png,'base64'))
        console.log(plate)
      }
    }
    if(!opts.includes('--stills')){
      const filename='transmission.mp4'
      const {fps,count}=meta
      let encode,closed
      if(!proof){
        encode=cp.spawn('ffmpeg',['-hide_banner','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-threads','4','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-movflags','+faststart','-y',path.join(cache,filename)],{stdio:['pipe','inherit','inherit'],windowsHide:true})
        closed=new Promise(resolve=>encode.once('close',resolve))
        for(const proc of [encode,encode.stdin])proc.on('error',e=>{console.error(e);app.exit(3)})
      }
      const requested=[0,25,48,74,93,102,118,132,164,count-1]
      for(const frame of proof?requested:Array.from({length:count},(_,i)=>i)){
        const img=Buffer.from(await call('transmission',frame),'base64')
        if(proof)fs.writeFileSync(path.join(cache,`proof-${frame}.jpg`),img)
        if(frame===118)fs.writeFileSync(path.join(out,'transmission.jpg'),img)
        if(encode&&!encode.stdin.write(img))await new Promise(resolve=>encode.stdin.once('drain',resolve))
        if(frame%30===0)console.log(`frame ${frame}/${count}`)
      }
      if(encode){
        encode.stdin.end()
        if(await closed!==0)throw Error('ffmpeg error')
        const audit=await call('shaftAudit')
        fs.mkdirSync(path.dirname(evidence),{recursive:true})
        fs.copyFileSync(path.join(cache,filename),path.join(out,filename))
        fs.writeFileSync(evidence,JSON.stringify({...meta,model:pack.runtime.model,sha256:digest,...audit},null,2)+'\n')
      }
    }
    app.exit(0)
  }).catch(e=>{console.error(e);app.exit(1)})
}
