// node scripts/film/check.cjs — test the generated, offline reader, not its template.
const fs=require('node:fs')
const path=require('node:path')
const crypto=require('node:crypto')
const {spawnSync}=require('node:child_process')
const assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..')
const previews=path.join(root,'previews')
const page=path.join(previews,'index.html')
const out=path.join(root,'evidence')
const profiles=path.join(root,'.work','film','gallery')
const viewports=[[1280,850],[390,844]]
const films={cast:'Orbit-motion.mp4',live:'Orbit-live.mp4',arrival:'Orbit-arrival.mp4',eclipse:'Orbit-eclipse.mp4',drive:'helio/transmission.mp4'}
const plates=['silhouette','colors','portrait','exploded','assembly'].map(id=>`helio/${id}.png`)
const hash=file=>crypto.createHash('sha256').update(fs.readFileSync(path.join(previews,file))).digest('hex')
const groups={core:'核心',work:'工作',life:'生活',touch:'互动',result:'结果',transition:'过渡',secret:'彩蛋'}
const triggers={idle:'启动、空闲换姿',working:'开工、连续工作',thinking:'思考',tool_running:'工具执行',
  waiting:'收到问题',approval_enter:'审批进场',approval_hold:'进场后等回执',approved:'仅批准回执',
  success:'成功',failed:'失败',offline:'宿主标记离线',sleep:'空闲入睡或宿主休眠',life:'空闲生活池',
  secret:'低频彩蛋或连续触碰',touch_head:'触碰头部',touch_body:'触碰身体',
  touch_side:'触碰侧面、靠边',touch_repeat:'短时连点',drag:'拖起后保持',land:'放下缓冲',
  wake:'睡醒、久别重逢',focus:'开始任务',settle:'收工回到空闲'}
const catalog=()=>require('../../characters/registry.json').characters.map(({id,manifest})=>{
  const pack=require(path.join(root,'characters',manifest))
  assert.equal(id,pack.id)
  const motions=Object.entries(pack.motions).map(([key,{label,seconds,loop,frame}])=>({
    key,label,seconds,loop,range:frame?`${frame}–${frame+Math.round(seconds*30)}`:'—',
    group:groups[pack.motions[key].group],cue:triggers[key]??triggers[key.replace(/_\d+$/,'')]
  }))
  return {id,name:pack.display_name,role:pack.role,description:pack.description,motions}
})

// Decode each pair once; compare the same crops asserted in the browser below.
function compareArtwork(nativeImage,actors){
  const differences=[]
  for(const {id,motions} of actors){
    for(let page=1;page<=Math.ceil(motions.length/15);page++){
      const read=kind=>nativeImage.createFromPath(path.join(previews,kind,`${id}-${page}.jpg`))
      const large=read('detail'),small=read('motions')
      const count=Math.min(15,motions.length-(page-1)*15)
      assert.deepEqual(large.getSize(),{width:1080,height:232*count},`${id}-${page}: detail`)
      assert.deepEqual(small.getSize(),{width:1740,height:1688},`${id}-${page}: board`)
      for(let i=0;i<count;i++){
        const a=large.crop({x:0,y:i*232,width:1080,height:232}).resize({width:540,height:116,quality:'best'}).toBitmap()
        const b=small.crop({x:30+i%3*570,y:188+Math.floor(i/3)*315,width:540,height:116}).toBitmap()
        const diff=[0,0,0]
        for(let j=0;j<a.length;j+=4)for(let c=0;c<3;c++)diff[c]+=Math.abs(a[j+c]-b[j+c])
        differences.push({clip:`${id}/${motions[(page-1)*15+i].key}`,delta:Math.max(...diff)/(540*116)})
      }
    }
  }
  const worst=differences.sort((a,b)=>b.delta-a.delta)[0]
  assert.ok(worst.delta<10,`Check different or shifted artwork: ${JSON.stringify(worst)}`)
  return {method:'Max RGB channel mean absolute error (8-bit) per strip, Electron best-quality 1080×232 → 540×116 vs. corresponding board crop.',
    count:differences.length,worst:worst.clip,max:+worst.delta.toFixed(5),
    mean:+(differences.reduce((n,d)=>n+d.delta,0)/differences.length).toFixed(5)}
}

// Runs without Node access, inside the actual reader. Test independent of the
// reader's globals so a stale embedded catalog cannot verify itself.
async function inspectBook(actors,width,height){
  const get=id=>document.getElementById(id)
  const ensure=(ok,what)=>{if(!ok)throw Error(`${width}×${height}: ${what}`)}
  const num=i=>String(i+1).padStart(2,'0')
  const pressed=e=>e.getAttribute('aria-pressed')==='true'
  const visible=(e,inView=false)=>{
    const r=e.getBoundingClientRect()
    ensure(e.checkVisibility()&&r.width>0&&r.height>0&&r.left>=-1&&r.right<=document.documentElement.clientWidth+1&&
      (!inView||r.top>=-1&&r.bottom<=document.documentElement.clientHeight+1),`layout: ${e.id||e.textContent}`)
  }
  const fit=()=>ensure(document.documentElement.scrollWidth<=innerWidth,`overflow ${document.documentElement.scrollWidth}px`)
  const select=get('select')
  const pick=key=>{
    select.value=key
    select.dispatchEvent(new Event('change',{bubbles:true}))
    ensure(select.value===key,`select ${key}`)
  }
  const cast=JSON.parse(get('data').textContent),buttons=[...get('cast').children]
  const grid=new Set(),details=new Set(),boardFiles=new Set(),detailFiles=new Set(),keys=new Set()
  const verify=async(f,c,key,comparison)=>{
    const i=c.motions.findIndex(m=>m.key===key),m=c.motions[i],index=i%15,page=1+Math.floor(i/15)
    const hint=`${c.id}:${key}:${comparison?'grid':'single'}`
    const caption=f.querySelector('.caption'),label=f.querySelector('.label'),strip=f.querySelector('.strip')
    ensure(label.firstElementChild.textContent===(comparison?c.name:num(i))&&label.lastElementChild.textContent===m.label,`${hint} title`)
    ensure(f.querySelector('figcaption .muted').textContent===`${m.seconds.toFixed(2)} 秒　·　${m.loop?'循环':'单次'}`,`${hint} seconds`)
    ensure(f.querySelector('.info').lastElementChild.textContent===key&&caption.textContent.includes(`工程帧 ${m.range}`),`${hint} key/frame`)
    ensure(f.querySelector('.ticks').textContent==='10%30%50%70%90%',`${hint} ticks`)
    const board=`motions/${c.id}-${page}.jpg`
    ensure(caption.querySelector('a').getAttribute('href')===board,`${hint} link`)
    const image=strip.querySelector('img'),src=image.getAttribute('src')
    ensure(src===(comparison?board:`detail/${c.id}-${page}.jpg`),`${hint} source`)
    if(!image.complete)await image.decode()
    const iw=image.naturalWidth,ih=image.naturalHeight
    ensure(iw===(comparison?1740:1080)&&ih===(comparison?1688:232*Math.min(15,c.motions.length-(page-1)*15)),`${hint} decoded ${iw}×${ih}`)
    visible(strip)
    const r=strip.getBoundingClientRect(),s=image.getBoundingClientRect()
    const actual=[(r.x-s.x)*iw/s.width,(r.y-s.y)*ih/s.height,r.width*iw/s.width,r.height*ih/s.height]
    const expected=comparison?[30+index%3*570,188+Math.floor(index/3)*315,540,116]:[0,232*index,1080,232]
    ensure(actual.every((v,j)=>Math.abs(v-expected[j])<=1),`${hint} crop ${actual} vs ${expected}`)
    ;(comparison?grid:details).add([src,...actual.map(Math.round)].join(':'))
    ;(comparison?boardFiles:detailFiles).add(src)
  }
  ensure(location.protocol==='file:'&&innerWidth===width&&innerHeight===height,`viewport ${innerWidth}×${innerHeight}, ${location.protocol}`)
  ensure(cast.length===actors.length&&buttons.length===actors.length,'character count')
  for(const id of ['read','watch','select','prev','next','compare'])visible(get(id))
  let total=0,pages=0
  for(const [j,c] of actors.entries()){
    const button=buttons[j],entry=cast[j]
    ensure(entry.id===c.id&&entry.name===c.name&&entry.role===c.role&&entry.description===c.description,`${c.id} metadata`)
    ensure(button.textContent===c.name&&entry.motions.length===c.motions.length,`${c.id} character`)
    const icon=button.querySelector('img')
    await icon.decode()
    ensure(icon.naturalWidth>0&&icon.getAttribute('src')===`blender/${c.id}.png`,`${c.id} icon`)
    button.scrollIntoView({block:'nearest'})
    visible(button,true)
    const hit=button.getBoundingClientRect()
    ensure(button.contains(document.elementFromPoint(hit.x+hit.width/2,hit.y+hit.height/2)),`${c.id} covered`)
    button.click()
    ensure(pressed(button)&&buttons.filter(pressed).length===1&&get('name').textContent.includes(c.name),`${c.id} selection`)
    ensure(select.options.length===c.motions.length,`${c.id} option count`)
    pick(c.motions[0].key)
    get('prev').click()
    ensure(select.value===c.motions.at(-1).key,`${c.id} wrap back`)
    get('next').click()
    ensure(select.value===c.motions[0].key,`${c.id} wrap forward`)
    for(const [i,m] of c.motions.entries()){
      const data=entry.motions[i],option=select.options[i]
      ensure(Object.entries(m).every(([k,v])=>data[k]===v),`${c.id}/${m.key} catalog`)
      ensure(option.value===m.key&&option.label.includes(m.label)&&option.parentElement.label===data.group,`${c.id}/${m.key} option`)
      pick(m.key)
      ensure(get('reels').children.length===1,`${c.id} single reel`)
      await verify(get('reels').firstElementChild,c,m.key,false)
      fit()
      keys.add(m.key)
      total++
    }
    pages+=Math.ceil(c.motions.length/15)
  }
  get('compare').click()
  ensure(pressed(get('compare')),'compare')
  for(const key of keys){
    const available=actors.filter(c=>c.motions.some(m=>m.key===key))
    if(![...select.options].some(o=>o.value===key))buttons[actors.indexOf(available[0])].click()
    pick(key)
    const reels=[...get('reels').children]
    ensure(reels.length===available.length,`${key} compare count`)
    await Promise.all(reels.map((f,i)=>verify(f,available[i],key,true)))
    fit()
  }
  ensure(grid.size===total&&details.size===total&&boardFiles.size===pages&&detailFiles.size===pages,'duplicate or missing crops')
  get('compare').click()
  const last=actors.at(-1)
  buttons.at(-1).click()
  const index=Math.max(0,last.motions.findIndex(m=>m.key==='secret_1'))
  pick(last.motions[index].key)
  const preview=get('reels').querySelector('.strip')
  await preview.querySelector('img').decode()
  await document.fonts.ready
  scrollTo(0,0)
  preview.scrollIntoView({block:'nearest'})
  // Image decode precedes compositor submission. Wait for the selected reel to
  // paint before taking a screenshot of this hidden window.
  for(let i=0;i<3;i++)await new Promise(requestAnimationFrame)
  const r=preview.getBoundingClientRect()
  const rect={x:Math.round(r.x),y:Math.round(r.y),width:Math.round(r.width),height:Math.round(r.height)}
  return {grid:{count:total,unique:grid.size,boards:boardFiles.size},details:{pages:detailFiles.size,unique:details.size},last:last.id,index,rect}
}

function checkCapture(nativeImage,image,{last,index,rect}){
  const page=path.join(previews,'detail',`${last}-${Math.floor(index/15)+1}.jpg`)
  // Use a common size for both viewports: the compositor rounds fractional
  // source coordinates differently when the thumbnails are scaled for mobile.
  const width=120,height=26
  const sample=img=>img.resize({width,height,quality:'best'}).toBitmap()
  const a=sample(nativeImage.createFromPath(page).crop({x:0,y:232*(index%15),width:1080,height:232}))
  let mae=Infinity,offset=0,b
  // A long sprite sheet can round up or down by a pixel when scaled as
  // a single surface. Allow exactly that much vertical registration error.
  for(const dy of [0,-1,1]){
    const pixels=sample(image.crop({...rect,y:rect.y+dy}))
    let error=0
    for(let j=0;j<a.length;j+=4)for(let c=0;c<3;c++)error+=Math.abs(a[j+c]-pixels[j+c])
    const value=error/(width*height*3)
    if(value<mae){mae=value;offset=dy;b=pixels}
  }
  const dark=[0,0,0,0,0]
  for(let j=0;j<a.length;j+=4){
    if(Math.min(b[j],b[j+1],b[j+2])<210)dark[Math.floor((j/4%width)*5/width)]++
  }
  assert.ok(dark.every(n=>n>width*height*.001)&&mae<8,`Stale or empty screenshot: dark pixels ${dark}, MAE ${mae}`)
  return {sampleSize:[width,height],verticalOffset:offset,darkPixels:dark,meanAbsoluteError:+mae.toFixed(5)}
}

async function inspectFilms(films,plates){
  const get=id=>document.getElementById(id)
  const video=get('video'),results=[]
  video.muted=true
  const ensure=(ok,what)=>{if(!ok)throw Error(`video ${what}`)}
  const event=(name,ready)=>new Promise((resolve,reject)=>{
    const signal=AbortSignal.timeout(15000)
    const done=()=>{clear();resolve()}
    const fail=()=>{clear();reject(Error(`${name} ${video.src} ${video.error?.message||'timed out'}`))}
    function clear(){
      signal.removeEventListener('abort',fail)
      video.removeEventListener(name,done)
      video.removeEventListener('error',fail)
    }
    signal.addEventListener('abort',fail)
    video.addEventListener(name,done)
    video.addEventListener('error',fail)
    if(ready?.())done()
  })
  for(const [name,source] of Object.entries(films)){
    const id=name+'Film'
    get('watch').click()
    const button=get(id)
    ensure(button?.checkVisibility()&&button.getBoundingClientRect().right<=innerWidth,`${id} button`)
    button.click()
    ensure(button.getAttribute('aria-pressed')==='true'&&video.checkVisibility()&&document.documentElement.scrollWidth<=innerWidth,`${id} layout`)
    ensure(video.getAttribute('src')===source&&get('raw').href===video.src&&video.src.startsWith('file:')&&get('about').textContent,`${id} source: ${video.src}`)
    if(video.readyState<1)await event('loadedmetadata',()=>video.readyState>=1)
    ensure(isFinite(video.duration)&&video.duration>0&&video.videoWidth>0&&video.videoHeight>0,`${id} metadata`)
    ensure(get('about').textContent.startsWith(`${+video.duration.toFixed(2)} 秒`),`${id} displayed duration`)
    await Promise.all([event('playing'),video.play()])
    const start=video.currentTime
    do{await event('timeupdate')}while(video.currentTime<=start+.03&&!video.ended)
    ensure(video.currentTime>start,`${id} progress`)
    const target=video.duration/2,seeked=event('seeked')
    video.currentTime=target
    await seeked
    const time=video.currentTime
    ensure(Math.abs(time-target)<.25&&!video.paused&&video.readyState>=2,`${id} seek: ${time} vs ${target}`)
    results.push([video.videoWidth,video.videoHeight,video.duration,+time.toFixed(4)])
    if(name==='drive'){
      const links=[...get('plates').querySelectorAll('a')]
      ensure(links.length===plates.length,'mechanism plate count')
      for(const src of plates){
        const link=links.find(a=>a.getAttribute('href')===src)
        ensure(link?.checkVisibility()&&link.href.startsWith('file:')&&link.getBoundingClientRect().right<=innerWidth,src)
        const image=new Image()
        image.src=link.href
        await image.decode()
        ensure(image.naturalWidth===2880&&image.naturalHeight===1620,`${src} resolution`)
      }
    }
    get('read').click()
    ensure(video.paused&&!video.checkVisibility()&&get('book').checkVisibility(),`${id} pause`)
  }
  return results
}

if(!process.versions.electron){
  const executable=require('../../companion/node_modules/electron')
  const run=spawnSync(executable,[__filename],{stdio:'inherit',cwd:root,windowsHide:true})
  if(run.error)throw run.error
  process.exitCode=run.status??1
}else{
  const {app,BrowserWindow,nativeImage}=require('electron')
  fs.mkdirSync(profiles,{recursive:true})
  app.setPath('userData',profiles)
  app.commandLine.appendSwitch('disable-background-networking')
  app.commandLine.appendSwitch('disable-renderer-backgrounding')
  app.commandLine.appendSwitch('disable-background-timer-throttling')
  app.commandLine.appendSwitch('force-device-scale-factor','1')
  app.on('window-all-closed',()=>{})
  app.whenReady().then(async()=>{
    const actors=catalog(),problems=[],images={},measurements=[]
    const pageSHA256=hash('index.html')
    const mediaSHA256=Object.fromEntries([...Object.values(films),...plates,'Orbit-motion.jpg','Orbit-desktop.png','helio/transmission.jpg'].map(file=>[file,hash(file)]))
    assert.equal(new Set(Object.values(films).map(file=>mediaSHA256[file])).size,Object.keys(films).length,'Each film needs its own footage')
    for(const [width,height] of viewports){
      const win=new BrowserWindow({show:false,width,height,useContentSize:true,enableLargerThanScreen:true,
        webPreferences:{backgroundThrottling:false,partition:`gallery-${width}`,sandbox:true}})
      const wc=win.webContents
      wc.on('console-message',e=>{if(e.level==='error')problems.push(e.message)})
      wc.on('render-process-gone',(_,info)=>{console.error(info.reason);app.exit(2)})
      wc.session.webRequest.onBeforeRequest({urls:['http://*/*','https://*/*','ws://*/*','wss://*/*']},(d,next)=>{
        problems.push(d.url);next({cancel:true})
      })
      const run=(fn,...args)=>wc.executeJavaScript(`(${fn})(...${JSON.stringify(args)})`,true)
      await win.loadFile(page,{hash:'film=constructor'})
      assert.equal(await wc.executeJavaScript(`document.getElementById('video').getAttribute('src')`),films.cast,'unknown film fallback')
      await wc.executeJavaScript(`document.getElementById('read').click()`)
      const book=await run(inspectBook,actors,width,height)
      const screenshot=width===viewports[0][0]?`gallery-${book.last}.png`:'gallery-mobile.png'
      const image=await wc.capturePage(undefined,{stayHidden:true})
      assert.deepEqual(image.getSize(),{width,height},screenshot)
      const capture=checkCapture(nativeImage,image,book)
      images[screenshot]=image.toPNG()
      const videos=await run(inspectFilms,films,plates)
      measurements.push({width,height,...book,screenshot,capture,videos})
      console.log(`${width}×${height} ${book.grid.count} clips × 2 views; ${videos.length} local videos played, sought and paused`)
      win.destroy()
    }
    assert.deepEqual(problems,[])
    const imageComparison=compareArtwork(nativeImage,actors)
    const {grid,details,videos,screenshot}=measurements[0]
    const report={engine:process.versions.electron,grid,details,videos,blockedRequestsOrErrors:problems,
      verifiedAt:new Date().toISOString(),pageSHA256,protocol:'file:',viewports,
      method:'Both viewports: checked manifest entries, selection, wrapping, measured image crops, labels and frame ranges in both views. Blocked network, played each local video and sought to its midpoint; returning to the book paused it.',
      videoOrder:Object.keys(films),videoColumns:['width','height','durationSeconds','seekSeconds'],mediaSHA256,
      screenshot,imageComparison,measurements}
    fs.mkdirSync(out,{recursive:true})
    for(const [name,buffer] of Object.entries(images))fs.writeFileSync(path.join(out,name),buffer)
    fs.writeFileSync(path.join(out,'gallery.json'),JSON.stringify(report,null,2)+'\n')
    console.log('Verified offline gallery.',imageComparison)
    app.exit(0)
  }).catch(e=>{console.error(e);app.exit(1)})
}
