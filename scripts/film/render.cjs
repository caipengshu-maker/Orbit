// node scripts/film/render.cjs [--proof]  (requires companion's Electron and ffmpeg)
const path=require('node:path')
const fs=require('node:fs')
const cp=require('node:child_process')
const root=path.resolve(__dirname,'../..')
const cache=path.join(root,'.work/film'),out=path.join(root,'previews')
const proof=process.argv.includes('--proof')
const detail=process.argv.includes('--detail')
const boards=process.argv.includes('--boards')||detail
const dimensions='1920x1080'
const executable=path.resolve(root,'companion/node_modules/electron/dist/electron.exe')
if (!process.versions.electron) {
  fs.mkdirSync(cache,{recursive:true})
  fs.mkdirSync(out,{recursive:true})
  const run=cp.spawnSync(executable,[__filename,...process.argv.slice(2)],{stdio:'inherit',cwd:root,windowsHide:true})
  if(run.error)throw run.error
  process.exitCode=run.status??1
} else {
  const {app,BrowserWindow}=require('electron')
  app.setPath('userData',path.join(cache,'profile'))
  app.commandLine.appendSwitch('disable-renderer-backgrounding')
  app.commandLine.appendSwitch('disable-background-timer-throttling')
  app.commandLine.appendSwitch('disable-background-networking')
  app.whenReady().then(async()=>{
    const win=new BrowserWindow({show:false,width:640,height:360,webPreferences:{webgl:true,backgroundThrottling:false}})
    const wc=win.webContents
    wc.on('console-message',d=>{if(d.level==='error'||d.level==='warning')console.log(d.message)})
    wc.on('render-process-gone',()=>app.exit(2))
    await win.loadFile(path.join(__dirname,'studio.html'))
    const js=expr=>wc.executeJavaScript(expr)
    const ids=process.argv.filter(s=>s.startsWith('--id=')).map(s=>s.slice(5))
    const registry=require('../../characters/registry.json')
    if(!ids.length)ids.push(...registry.characters.map(c=>c.id))
    const active=await js(`window.prepare(${JSON.stringify(ids)})`)
    if(!ids.every(id=>active.includes(id)))throw Error('Missing actors')
    if(boards){
      const directory=path.join(out,detail?'detail':'motions')
      fs.mkdirSync(directory,{recursive:true})
      for(const id of active){
        const count=Object.keys(require(`../../characters/${id}/character.manifest.json`).motions).length
        for(let i=0;i<Math.ceil(count/15);i++){
          const image=await js(`window.${detail?'detail':'board'}(${JSON.stringify(id)},${i})`)
          fs.writeFileSync(path.join(directory,`${id}-${i+1}.jpg`),Buffer.from(image,'base64'))
        }
        console.log(count,'× 5',id)
      }
      app.exit(0);return
    }
    const [fps,count,requested]=await js('window.timeline()')
    let encode
    if(!proof){
      encode=cp.spawn('ffmpeg',['-hide_banner','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-','-an','-s',dimensions,'-c:v','libx264','-threads','6','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-movflags','+faststart','-y',path.join(cache,'Orbit-motion.mp4')],{stdio:['pipe','inherit','inherit'],windowsHide:true})
      encode.on('error',e=>{console.error(e);app.exit(3)})
      encode.stdin.on('error',e=>{console.error(e);app.exit(4)})
    }
    const frames=proof?requested.filter(i=>i<count):Array.from({length:count},(_,i)=>i)
    const begin=Date.now()
    for (const i of frames) {
      const data=Buffer.from(await js(`window.draw(${i})`),'base64')
      if(proof||requested.includes(i))fs.writeFileSync(path.join(cache,`${String(i).padStart(4,'0')}.jpg`),data)
      if(encode&&!encode.stdin.write(data))await new Promise(resolve=>encode.stdin.once('drain',resolve))
      if(i===20||i%60===0)console.log(`${i}/${count}`,Math.round((Date.now()-begin)/100)/10+'s')
    }
    if(encode){
      const closed=new Promise(resolve=>encode.once('close',resolve))
      encode.stdin.end()
      if(await closed!==0)throw Error('encoding failed')
      fs.copyFileSync(path.join(cache,'Orbit-motion.mp4'),path.join(out,'Orbit-motion.mp4'))
      fs.copyFileSync(path.join(cache,'0050.jpg'),path.join(out,'Orbit-motion.jpg'))
    }
    console.log('Done',frames.length,'frames in',(Date.now()-begin)/1000,'s')
    app.exit(0)
  }).catch(e=>{console.error(e);app.exit(1)})
}
