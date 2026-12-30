const {app,BrowserWindow}=require('electron')
const fs=require('node:fs'),path=require('node:path')
const root=path.join(__dirname,'../..'),work=path.join(root,'.work/acting31')
app.setPath('userData',path.join(work,'profile'))
app.whenReady().then(async()=>{
  const win=new BrowserWindow({show:false,width:560,height:540,webPreferences:{backgroundThrottling:false}})
  win.webContents.on('console-message',v=>{if(v.level==='error')console.error(v.message)})
  await win.loadFile(path.join(__dirname,'inspect.html'))
  const args=process.argv.slice(2)
  const ids=args.filter(arg=>!arg.startsWith('--'))
  if(!ids.length)ids.push(...JSON.parse(fs.readFileSync(path.join(root,'characters/registry.json'),'utf8')).characters.map(c=>c.id))
  const revision=args.find(arg=>arg.startsWith('--out='))?.slice(6)||'frames'
  for(const id of ids){
    if(!/^[a-z0-9_-]+$/.test(id)||!/^[a-z0-9_-]+$/.test(revision))throw Error('Invalid output name')
    const dir=args.includes('--candidate')?'.work/finish31/':'./'
    const compare=args.includes('--compare')&&fs.existsSync(path.join(root,'.work/review31/base/characters',id,'character.manifest.json'))
    const passes=compare?(id==='pip'?['classic','acting','finish','both']:['classic','both']):['both']
    for(const mode of passes){
      const out=path.join(work,revision,id+(mode==='both'?'':'-'+mode))
      fs.mkdirSync(out,{recursive:true})
      const opts={full:args.includes('--full'),familiar:args.includes('--familiar'),compare,mode}
      const {shots,record}=await win.webContents.executeJavaScript(`run(...${JSON.stringify([dir,id,opts])})`)
      for(const shot of shots){
        const png=shot.source.split(',')[1]
        delete shot.source
        fs.writeFileSync(path.join(out,shot.name==='sample'?String(shot.index)+'.png':shot.name+'.png'),Buffer.from(png,'base64'))
      }
      fs.writeFileSync(path.join(out,'record.json'),JSON.stringify({...record,shots},null,2))
      console.log(dir,id,mode,shots.length)
    }
  }
  app.quit()
}).catch(e=>{console.error(e);app.exit(1)})
