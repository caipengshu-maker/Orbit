// Drives the normal sandboxed renderer through Electron input and visible controls.
const {app,ipcMain,BrowserWindow,dialog,screen}=require('electron')
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'..'),mode=process.argv[2]||'studio',profile=process.argv[3]
const out=path.join(root,'.work/qa'),evidence=path.join(root,'evidence'),dpi=mode.endsWith('hidpi')?1.5:1
if(mode==='arrival-cold')process.argv.push('--desktop')
for(const dir of [out,evidence])fs.mkdirSync(dir,{recursive:true})
app.setPath('userData',profile)
app.commandLine.appendSwitch('user-data-dir',profile)
app.commandLine.appendSwitch('force-device-scale-factor',String(dpi))
app.commandLine.appendSwitch('disable-renderer-backgrounding')
app.commandLine.appendSwitch('disable-background-timer-throttling')
process.env.ORBIT_TEST_HIDDEN='yes'
const ids=require('../characters/registry.json').characters.map(p=>p.id)
const sleep=ms=>new Promise(res=>setTimeout(res,ms))
const probe=mode.startsWith('performance'),movie=mode==='capture'
const runs=[],start=Date.now(),names=[]
setTimeout(()=>{console.error('Timeout: '+mode);app.exit(1)},probe?490000:125000)
app.on('browser-window-created',(_,w)=>{
  w.webContents.on('console-message',e=>{if(e.level==='error')console.log(e.message)})
  w.webContents.on('did-fail-load',(_,code,desc)=>console.error(code,desc))
  w.webContents.on('did-finish-load',()=>w.webContents.setBackgroundThrottling(false))
})
ipcMain.once('ready',async()=>{
 const w=BrowserWindow.getAllWindows()[0],wc=w.webContents
 const js=code=>wc.executeJavaScript(code)
 const click=sel=>js(`document.querySelector('${sel}').click()`)
 const get=()=>js(`({...document.querySelector('#scene').dataset,state:document.documentElement.dataset.state,mini:document.documentElement.classList.contains('mini')})`)
 const wait=async(expr,limit=6000)=>{
   const until=Date.now()+limit
   do{if(await js(expr))return;await sleep(50)}while(Date.now()<until)
   throw Error('Did not reach '+expr+'; '+JSON.stringify(await get()))
 }
 const snap=()=>wc.capturePage(undefined,{stayAwake:true,stayHidden:true})
 const capture=async(name,ms=320)=>{
   await sleep(ms);wc.invalidate();await sleep(90)
   const marker=await js(`(()=>{const el=document.querySelector('#fleet [aria-pressed=true]');if(!el?.offsetWidth)return null;const z=el.getBoundingClientRect();return z.top>0&&z.bottom<innerHeight?[z.left,z.top+z.height*.5,innerWidth]:null})()`)
   let pic,ready=false
   for(let i=0;i<25;i++){
     pic=await snap()
     if(!marker){ready=true;break}
     const scale=pic.getSize().width/marker[2]
     const px=pic.crop({x:Math.round(marker[0]*scale)-2,y:Math.round(marker[1]*scale),width:7,height:1}).toBitmap()
     if(px.some((v,i)=>i%4===2&&v-px[i-2]>92)){ready=true;break}
     wc.invalidate();await sleep(84)
   }
   assert(ready,'Selected partner not composited: '+name)
   const sz=pic.getSize(),file=path.join(out,name+'.png')
   fs.writeFileSync(file,pic.toPNG());names.push({name,...sz});console.log(name,sz)
   assert(sz.width>200&&sz.height>180)
   const b=pic.toBitmap();let visible=0,transparent=0
   for(let i=3;i<b.length;i+=4){if(b[i]>190)visible++;if(!b[i])transparent++}
   assert(visible>3000,`Blank frame: ${name}`)
   if((await get()).mini)assert(transparent>5000,`No transparency: ${name}`)
 }
 const select=async id=>{
   await js(`document.querySelector('[data-id=${id}]').scrollIntoView({block:'nearest'})`)
   await click('[data-id='+id+']')
   await wait(`document.querySelector('#scene').dataset.rendered==='${id}' && document.querySelector('#fleet [aria-pressed=true]')?.dataset.id==='${id}' && document.querySelector('#load').hidden`)
   const t=await get();runs.push({id,geometries:+t.geometry,textures:+t.textures});assert(+t.geometry>2)
 }
 const key=k=>{for(const type of k==='Enter'?['keyDown','char','keyUp']:['keyDown','keyUp'])wc.sendInputEvent({type,keyCode:type==='char'?'\r':k})}
 const mouse=(type,x,y,left=false)=>wc.sendInputEvent({type,x,y,globalX:w.getBounds().x+x,globalY:w.getBounds().y+y,button:'left',clickCount:1,modifiers:left?['leftButtonDown']:[]})
 const tap=async(x,y)=>{
   const pos=await js(`(()=>{const r=document.querySelector('#scene').getBoundingClientRect();return [Math.round(r.left+r.width*.5+r.height*${x}),Math.round(r.top+r.height*${y})]})()`)
   mouse('mouseMove',...pos);mouse('mouseDown',...pos);mouse('mouseUp',...pos);await sleep(120)
 }
 const fits=async()=>assert(await js(`document.querySelector('aside').scrollHeight<=document.querySelector('aside').clientHeight+2`),'Default controls should fit without scrolling')
 const mini=async(flag=true)=>{await click(flag?'#dock':'#openStudio');await wait(`document.documentElement.classList.contains('mini')===${flag}`);await sleep(230)}
 const preview=async(group,key)=>{
   await click('[data-panel=libraryMotion]')
   await js(`(()=>{const b=document.querySelector('#group');b.value='${group}';b.dispatchEvent(new Event('change'))})()`)
   await click('[data-motion='+key+']');await wait(`document.querySelector('#scene').dataset.clip==='${key}'`)
 }
 try{
   // Only the timed QA run drives the controls without real pointer input.
   // Keep clicks on the user's desktop while this window is appearing there.
   if(mode==='arrival-qa'){
     w.setFocusable(false)
     const ignore=w.setIgnoreMouseEvents.bind(w)
     w.setIgnoreMouseEvents=()=>ignore(true)
     w.setIgnoreMouseEvents(true)
   }
   w.showInactive()
   if(mode!=='arrival-cold')await sleep(250)
   assert(!await js(`document.documentElement.classList.contains('fallback')`))
   if(mode.startsWith('arrival')||mode.startsWith('portraits')||mode==='eclipse'){
     await require('./arrival-check.cjs')({mode,profile,ids,w,wc,app,js,click,snap,select,mini,tap,wait,get,sleep,root,preview,runs,mouse,screen,capture,key,dialog,dpi,start})
   }else if(mode==='studio'){
     await select('pip');await click('#swatches button:first-child');await capture('studio',610);await fits()
     for(const id of ids){await select(id);await capture(id)}
     await js(`for(const id of ['beat','forge','luma','pip','beat','forge'])document.querySelector('[data-id='+id+']').click()`)
     await wait(`document.querySelector('#scene').dataset.rendered==='forge'`);await sleep(350);assert.equal((await get()).rendered,'forge')
     await select('pip');assert.deepEqual(runs.at(-1),runs[0])
     await click('#swatches button:nth-child(5)');await click('[data-state=thinking]');await capture('color');await click('#swatches button:first-child');await click('[data-state=idle]')
     await preview('secret','secret_2');await capture('libraryMotion',680);await click('#endPreview')
     await click('[data-panel=options]');await click('#theme');await capture('options');await click('#theme')
     await click('[data-panel=motion]');await mini()
     await capture('mini');await tap(0,.33);assert.equal((await get()).clip,'touch_head')
     await tap(0,.6);assert.equal((await get()).clip,'touch_repeat')
     await click('[data-state=requesting_approval]');await wait(`!document.querySelector('#prompt').hidden`)
     await capture('request');await wait(`document.querySelector('#scene').dataset.clip==='approval_hold'`)
     await click('[data-option=approve]');assert.equal((await get()).state,'requesting_approval')
     assert(await js(`document.querySelector('#answers').childElementCount===0`))
     await sleep(755);assert.equal((await get()).state,'approved');await capture('accepted',150)
     await mini(false);await click('[data-state=waiting_for_input]');await capture('question');await fits()
     const time=await js(`document.querySelector('#timer').textContent`)
     await mini();await capture('choiceMini');assert.equal(await js(`document.querySelector('#prompt').hidden`),false)
     assert.ok(time>=await js(`document.querySelector('#timer').textContent`))
     await click('[data-option=all]');await sleep(710);assert.equal((await get()).state,'working')
     await mini(false);await click('[data-state=idle]');await click('[data-panel=options]')
     await click('#focus');await click('#reduce');await sleep(300);const staticFrame=(await get()).frames
     await sleep(510);assert.equal((await get()).frames,staticFrame)
     await click('[data-state=requesting_approval]');await select('nova');await mini();await capture('reduced')
     assert.equal((await get()).state,'requesting_approval');await click('[data-option=reject]');await sleep(720)
     assert.notEqual((await get()).state,'approved');await mini(false);await click('[data-state=idle]')
     dialog.showOpenDialog=async()=>({canceled:false,filePaths:[path.join(root,'test/fixtures/pip-classic')]})
     await click('#import');await wait(`document.querySelector('#scene').dataset.rendered==='pip-classic'`)
     await click('#swatches button:nth-child(3)');await click('#theme');await capture('classic')
   }else if(mode==='restart'){
     assert.equal((await get()).rendered,'pip-classic')
     assert(await js(`document.querySelector('#focus').checked&&document.querySelector('#reduce').checked&&document.documentElement.classList.contains('dark')&&document.querySelector('#swatches').children[2].getAttribute('aria-pressed')==='true'`))
     await select('pip');await click('[data-panel=options]')
     assert.match(await js(`document.querySelector('#bond').textContent`),/互动 2 次/)
     await click('#forget');await click('#forget');assert.match(await js(`document.querySelector('#bond').textContent`),/互动 0 次/)
     await click('#memory');await click('#focus');await click('#reduce');await click('#theme');await select('pip-classic')
   }else if(mode==='recover'){
     assert.equal((await get()).rendered,'pip');assert(await js(`!document.querySelector('#memory').checked`))
     await capture('recovery');await click('[data-id=pip-classic]');await sleep(400);assert.equal((await get()).rendered,'pip')
   }else if(mode==='hidpi'){
     assert.equal(await js('devicePixelRatio'),1.5)
     await click('#theme');await capture('hidpi');w.show();w.focus();wc.focus()
     await js(`document.querySelector('[data-id=mochi]').focus()`)
     await wait(`document.hasFocus() && document.activeElement.dataset.id==='mochi'`);key('Enter')
     await wait(`document.querySelector('#scene').dataset.rendered==='mochi'`)
     key('Escape');await wait(`document.documentElement.classList.contains('mini')`);await sleep(300)
     const before=w.getBounds(),a=screen.getDisplayMatching(before).workArea
     const readCursor=screen.getCursorScreenPoint
     let cursor={x:before.x+122,y:before.y+96};screen.getCursorScreenPoint=()=>cursor
     mouse('mouseMove',122,96);mouse('mouseDown',122,96);await sleep(100)
     cursor={x:a.x-40,y:a.y-60};mouse('mouseMove',99,74,true);await sleep(250)
     assert.equal((await get()).clip,'drag');mouse('mouseUp',99,74);await sleep(150)
     assert.equal((await get()).clip,'land');screen.getCursorScreenPoint=readCursor
     const b=w.getBounds();assert(Math.abs(b.x-a.x)<3&&Math.abs(b.y-a.y)<3)
     await wait(`document.querySelector('#scene').dataset.reason==='edge'`);await capture('edge')
     await click('[data-state=requesting_approval]');await capture('topCard')
     assert(await js(`document.documentElement.classList.contains('above') && document.querySelector('#answers').getBoundingClientRect().bottom<=innerHeight`))
     await js(`document.querySelector('[data-option=reject]').focus()`);key('Enter');await sleep(720)
     assert(!await js(`!document.querySelector('#prompt').hidden`));assert.notEqual((await get()).state,'approved')
   }else if(probe||movie){
     await require('./desktop-media.cjs')({mode,movie,w,wc,app,ids,js,click,snap,select,mini,tap,wait,get,sleep,root,preview,runs,mouse,screen,start})
   }else throw Error('Unsupported mode')
   if(!probe&&!movie)fs.writeFileSync(path.join(evidence,'desktop-'+mode+'.json'),JSON.stringify({mode,dpi,seconds:(Date.now()-start)/1000,passed:true,runs,names},null,2)+'\n')
   await wc.session.flushStorageData()
   if(process.env.ORBIT_CASE_TICKET)fs.writeFileSync(path.join(profile,'qa-completed.txt'),process.env.ORBIT_CASE_TICKET)
   console.log('PASS: '+mode);app.quit()
 }catch(e){console.error(e);app.exit(1)}
})
require('../companion/desktop/main.cjs')
