const {app,protocol,BrowserWindow,ipcMain,Menu,Tray,nativeImage,screen,session,dialog}=require('electron')
const path=require('node:path'),fs=require('node:fs')
const {readHost}=require('./electron-channel.cjs')
const {readFile}=require('node:fs/promises')
const host=process.argv.includes('--host-stdio')
const content=path.resolve(__dirname,'../dist'),icon=path.join(__dirname,'orbit.png')
const flags=process.argv.includes('--desktop')
let small=host||flags,question=false,above=false,drag=null,win,tray,ready=false,hidden=false,ignore=false,origin,channel,cardHeight=0
const mark=path.join(app.getPath('appData'),'Orbit')
app.setName('Orbit');app.setAppUserModelId('studio.orbit.agentpet')
if(!app.commandLine.hasSwitch('user-data-dir'))app.setPath('userData',mark)
const store=path.join(app.getPath('userData'),'position.json')
let library
app.commandLine.appendSwitch('disable-background-networking')
app.commandLine.appendSwitch('disable-component-update')
app.commandLine.appendSwitch('disable-features','MediaRouter')
protocol.registerSchemesAsPrivileged([{scheme:'orbit',privileges:{standard:true,secure:true,supportFetchAPI:true,corsEnabled:true}}])
const types={'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png'}
async function asset(req){
  const u=new URL(req.url),name=u.pathname.slice(1),mime=types[path.extname(name)]
  if(u.host!=='app'||!mime||!/^(?:index\.html|(?:assets|characters)\/[A-Za-z0-9._\/-]+)$/.test(name)||name.includes('..'))return new Response('',{status:404})
  try{
    const local=name.startsWith('characters/local/')
    const [, ,id,file,...other]=name.split('/')
    if(local&&other.length)return new Response('',{status:404})
    const data=local?await library.asset(id,file):await readFile(path.join(content,name))
    return new Response(data,{headers:{'Content-Type':mime,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}})
  }catch{return new Response('',{status:404})}
}
function remember(){if(origin)try{fs.writeFileSync(store,JSON.stringify(origin))}catch{}}
function initial(){
  try{const p=JSON.parse(fs.readFileSync(store,'utf8'));if(Number.isSafeInteger(p.x)&&Number.isSafeInteger(p.y))return p}catch{}
  const a=screen.getPrimaryDisplay().workArea
  return {x:a.x+a.width-158,y:a.y+a.height-148}
}
function clamp(x,min,max){return Math.round(Math.max(min,Math.min(x,max)))}
function box(){
  const {x,y,width:w,height:h}=screen.getDisplayNearestPoint(origin).workArea
  const width=question?344:256,height=question?Math.min(595,cardHeight+265,h):248
  origin.x=clamp(origin.x,x+128,x+w-128);origin.y=clamp(origin.y,y+124,y+h-124)
  above=question&&origin.y-y<h/2
  return {x:clamp(origin.x-width/2,x,x+w-width),y:clamp(origin.y-(above?124:height-124),y,y+h-height),width,height}
}
function studio(){
  const {x,y,width:w,height:h}=screen.getDisplayNearestPoint(origin).workArea
  const width=Math.min(w,1180),height=Math.min(h,835)
  return {x:x+Math.round((w-width)/2),y:y+Math.round((h-height)/2),width,height}
}
let presentation=0,pending=0
function present(id){
  if(!pending||pending!==id||win.isDestroyed())return
  pending=0;win.setOpacity(1)
}
function layout(next,focus=false){
  const changed=small!==next;small=next;drag=null;ignore=false;win.setIgnoreMouseEvents(false)
  if(changed&&next){
    // Do not let DWM scale a stale studio surface into the transparent window.
    win.setOpacity(0)
    const id=pending=++presentation
    setTimeout(()=>present(id),1000).unref()
  }else if(!small)present(pending)
  win.setSkipTaskbar(small);win.setAlwaysOnTop(small||question,'floating')
  if(small||changed)win.setBounds(small?box():studio())
  win.webContents.send('layout',{small,above,transition:pending})
  if(focus){hidden=false;if(small)win.showInactive();else{win.show();win.focus()}}
  if(changed)remember()
}
function connect(){
  channel=readHost(event=>win.webContents.send('event',event),()=>app.quit())
  if(!channel.ready())app.exit(1)
}
function toggle(){
  if(hidden){hidden=false;win.showInactive()}else{hidden=true;win.hide()}
}
function controls(){
  const menu=Menu.buildFromTemplate([
    {label:'打开控制台',click:()=>layout(false,true)},
    {label:'放到桌面',click:()=>layout(true,true)},
    {label:'显示 / 隐藏伙伴',click:toggle},
    {type:'separator'},{label:host?'退出伙伴，交回 dsh':'退出 Orbit',click:()=>app.quit()}
  ])
  tray=new Tray(nativeImage.createFromPath(icon).resize({width:32,height:32}))
  tray.setContextMenu(menu);tray.setToolTip(host?'Orbit · dsh 桌面伙伴':'Orbit · 本地预览');tray.on('click',()=>layout(!small,true))
  win.webContents.on('context-menu',()=>menu.popup({window:win}))
}
function ipc(){
  const on=(key,fn)=>ipcMain.on(key,(e,v)=>{if(!win.isDestroyed()&&e.sender===win.webContents&&e.senderFrame===win.webContents.mainFrame)fn(v)})
  const handle=(key,fn)=>ipcMain.handle(key,e=>{
    if(!win.isDestroyed()&&e.sender===win.webContents&&e.senderFrame===win.webContents.mainFrame)return fn()
    throw Error('窗口不可用')
  })
  handle('library',()=>library.list().catch(()=>({packs:[],skipped:1})))
  let choosing=false
  handle('import',async()=>{
    if(small||question||choosing)return {error:'请先处理当前请求'}
    choosing=true
    try{
      // Unparented: opening the picker must not make a new host request unanswerable.
      const r=await dialog.showOpenDialog({title:'选择包含 character.manifest.json 的角色文件夹',properties:['openDirectory']})
      if(r.canceled)return {}
      return {pack:await library.add(r.filePaths[0])}
    }catch(e){return {error:e.code?'无法读取完整的角色文件夹':e instanceof SyntaxError?'文件格式错误':e.message}}
    finally{choosing=false}
  })
  on('ready',()=>{
    if(ready)return
    ready=true;layout(small)
    if(app.isPackaged||!process.env.ORBIT_TEST_HIDDEN)win.showInactive()
    if(host)connect()
  })
  on('respond',v=>{if(host&&ready&&v?.schema_version==='pet.commands.v1'&&['approval.respond','choice.respond'].includes(v.command)&&!channel.send(v))app.exit(1)})
  on('layout',v=>layout(!!v,true))
  on('present',present)
  on('prompt',v=>{
    if(!Number.isFinite(v)||cardHeight===v)return
    cardHeight=clamp(v,0,350);question=cardHeight>0;layout(small)
    if(question&&hidden){hidden=false;win.showInactive()}
    if(question&&win.isMinimized())win.restore()
  })
  on('hover',v=>{if(!small||drag||ignore===!v)return;ignore=!v;win.setIgnoreMouseEvents(ignore,{forward:true})})
  on('window',v=>{if(v==='minimize')win.minimize();if(v==='close')host?layout(true):app.quit()})
  on('drag',phase=>{
    if(!small)return
    const p=screen.getCursorScreenPoint()
    if(phase==='start')drag={x:p.x-origin.x,y:p.y-origin.y}
    if(phase==='move'&&drag){origin={x:p.x-drag.x,y:p.y-drag.y};const prev=above;win.setBounds(box());if(prev!==above)win.webContents.send('layout',{small,above})}
    if(phase==='end'){
      drag=null;remember()
      const a=screen.getDisplayNearestPoint(origin).workArea
      const edge=origin.x-a.x<=139?1:a.x+a.width-origin.x<=139?-1:0
      win.webContents.send('edge',edge)
    }
  })
}
app.whenReady().then(async()=>{
  const {library:createLibrary}=await import('./library.mjs')
  const index=JSON.parse(await readFile(path.join(content,'characters/registry.json'),'utf8'))
  library=createLibrary(path.join(app.getPath('userData'),'characters'),index.characters.map(x=>x.id))
  protocol.handle('orbit',asset)
  session.defaultSession.setPermissionRequestHandler((_w,_p,cb)=>cb(false))
  session.defaultSession.setPermissionCheckHandler(()=>false)
  session.defaultSession.webRequest.onBeforeRequest({urls:['http://*/*','https://*/*','ws://*/*','wss://*/*']},(_,cb)=>cb({cancel:true}))
  origin=initial();app.setAppUserModelId('studio.orbit.agentpet')
  win=new BrowserWindow({...(small?box():studio()),icon,show:false,title:'Orbit',transparent:true,frame:false,backgroundColor:'#00000000',resizable:false,hasShadow:false,
    skipTaskbar:small,alwaysOnTop:small,fullscreenable:false,maximizable:false,autoHideMenuBar:true,
    webPreferences:{preload:path.join(__dirname,'preload.cjs'),sandbox:true,contextIsolation:true,nodeIntegration:false,spellcheck:false,
      additionalArguments:[...(host?['--orbit-live']:[]),...(small?['--orbit-mini']:[])]}})
  win.setMenu(null);controls();ipc()
  win.webContents.setWindowOpenHandler(()=>({action:'deny'}));win.webContents.on('will-navigate',e=>e.preventDefault())
  win.webContents.on('before-input-event',(e,input)=>{if(input.key==='F5'||(input.control&&input.key.toLowerCase()==='r'))e.preventDefault()})
  win.webContents.on('render-process-gone',(_e,details)=>{if(details.reason!=='clean-exit')app.exit(1)})
  screen.on('display-removed',()=>layout(small));screen.on('display-metrics-changed',()=>layout(small))
  win.on('closed',()=>app.quit());win.loadURL('orbit://app/index.html')
  setTimeout(()=>{if(!ready&&!win.isDestroyed()){if(host)app.exit(1);else win.show()}},15000).unref()
}).catch(e=>{console.error(e);app.exit(1)})
app.on('before-quit',()=>{channel?.close();remember();tray?.destroy()})
