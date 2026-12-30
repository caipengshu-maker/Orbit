// Run the regular packaged renderer. Capture only its own transparent surface.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
module.exports=async q=>{
  const {w,mode,click,js,wait,select,root,dialog,snap,sleep,get,mini,ids,preview,dpi}=q
  const output=path.join(root,'.work',mode)
  fs.mkdirSync(output,{recursive:true})
  const save=(name,data)=>fs.writeFileSync(path.join(root,'evidence',name+'.json'),JSON.stringify(data,null,2)+'\n')
  const demo=x=>click(`[data-state=${x}]`)
  const stop=async()=>{
    const state=await get()
    if(state.arrivalTime)await click('#arrival')
    await wait(`!document.querySelector('#scene').dataset.arrivalTime`)
  }
  if(mode.startsWith('portraits')){
    const results=[]
    for(const id of ids){
      await select(id)
      for(const dark of [false,true]){
        if(await js(`document.documentElement.classList.contains('dark')`)!==dark)await click('#theme')
        await mini();await stop();await sleep(360)
        const pic=await snap(),size=pic.getSize()
        const a=pic.toBitmap()
        let clear=0,solid=0
        for(let i=3;i<a.length;i+=4){if(a[i]<2)clear++;if(a[i]>240)solid++}
        assert(clear>5000&&solid>2600)
        // A window whose left edge lands on half a pixel can report a
        // 257 DIP covering rectangle. Check the actual composited pixels.
        assert.deepEqual(size,{width:256*dpi,height:248*dpi})
        const file=`${id}-${dark?'night':'day'}.png`
        fs.writeFileSync(path.join(output,file),pic.toPNG())
        results.push({file,size,boundsDIP:w.getSize(),solid,clear})
        await mini(false)
      }
    }
    save(mode,{dpi,results})
    return
  }
  if(mode==='arrival-cold'){
    const first=await get()
    assert(first.mini&&first.rendered==='helio'&&first.arrival==='opening')
    assert.equal(await js(`document.querySelector('#paletteLabel').textContent`),'绛雪')
  }else if(mode==='arrival-prime'){
    await select('helio');await click('#swatches button:last-child')
    return
  }else if(mode==='arrival-qa'){
    await select('helio')
    assert(await js(`document.querySelector('#swatches').children.length===6`))
    await click('#arrival')
    await wait(`document.querySelector('#scene').dataset.arrival==='opening'`)
    await click('#swatches button:nth-child(2)')
    await sleep(350);assert(Number((await get()).arrivalTime)>.18);await stop()
    await mini();await stop()
    await click('#swatches button:first-child');await sleep(260)
    assert(!(await get()).arrivalTime)
    await mini(false)
    await click('#arrival');await sleep(180);await select('pip')
    await js(`for(const id of ['helio','forge','helio','pip'])document.querySelector('[data-id='+id+']').click()`)
    await sleep(400)
    assert.equal((await get()).rendered,'pip')
    assert(!(await get()).arrivalTime)
    await select('helio')
    await click('#reduce');await mini();assert(!(await get()).arrivalTime)
    await demo('waiting_for_input');assert(!await js(`document.querySelector('#prompt').hidden`))
    await demo('idle');await mini(false);await click('#reduce')
    await demo('requesting_approval');await mini()
    assert(!(await get()).arrivalTime)
    await demo('idle');await mini(false)
    const observations=[]
    for(const [second,state] of [[0,'requesting_approval'],[.82,'waiting_for_input'],[1.65,'requesting_approval'],[2.62,'offline'],[3.31,'requesting_approval'],[4.18,'failed'],[4.78,'requesting_approval']]){
      await click('#dock')
      await wait(`document.documentElement.classList.contains('mini')&&document.querySelector('#scene').dataset.arrival==='opening'`)
      if(second>0)await wait(`Number(document.querySelector('#scene').dataset.arrivalTime)>=${second}`)
      const before=await get(),t=performance.now()
      await demo(state)
      const after=await get(),stateMs=Math.round(performance.now()-t)
      assert(!after.arrivalTime&&!after.parts&&after.state===state&&after.clip!=='approved')
      const isCard=['requesting_approval','waiting_for_input'].includes(state)
      let image
      if(isCard){
        assert(await js(`!document.querySelector('#prompt').hidden&&document.querySelector('#answers').children.length===2`))
        do {
          image=await snap()
          if(image.getSize().height>320&&image.crop({x:50,y:35,width:80,height:55}).toBitmap().filter((n,i)=>i%4===3&&n>230).length>3100)break
          await sleep(8)
          assert(performance.now()-t<2400,'card not composited')
        }while(true)
      }else image=await snap()
      const captureMs=Math.round(performance.now()-t)
      fs.writeFileSync(path.join(output,'cut-'+second+'.png'),image.toPNG())
      observations.push({second:+before.arrivalTime,state,stateMs,captureMs,isCard,clip:after.clip})
      await demo('idle');await sleep(90);assert(!(await get()).arrivalTime)
      await mini(false)
    }
    await demo('working');await mini();assert((await get()).arrivalTime)
    await demo('thinking');assert((await get()).arrivalTime);await stop()
    assert.equal((await get()).state,'thinking')
    const percentile=xs=>xs.sort((a,b)=>a-b)[Math.ceil(.95*xs.length)-1]
    save('arrival-interrupts',{source:'Local simulated states through the app controls, capturePage pixel confirmation; milliseconds',observations,
      p95StateMs:percentile(observations.map(x=>x.stateMs)),p95CardMs:percentile(observations.filter(x=>x.isCard).map(x=>x.captureMs)),
      exercised:['replay','skip','palette','fast switch','reduced motion','existing question','working to thinking','post cancellation idle']})
    return
  }else
  if(mode==='arrival-study'){
    dialog.showOpenDialog=async()=>({canceled:false,filePaths:[path.resolve(process.argv[4])]})
    await click('#import')
    await wait(`document.querySelector('#scene').dataset.rendered==='helio'||!document.querySelector('#notice').hidden`)
    assert.equal((await get()).rendered,'helio',await js(`document.querySelector('#notice').textContent`))
  }else await select('helio')
  const frames=[],eclipse=mode==='eclipse'
  if(eclipse){await mini();await stop();await sleep(350)}
  const start=performance.now()
  if(!eclipse&&mode!=='arrival-cold')await click('#dock')
  let played=false
  while(performance.now()-start<(eclipse?8100:6600)){
    if(eclipse&&!played&&performance.now()-start>600){
      await preview('secret','secret_1');played=true
    }
    const state=await get()
    if(!state.mini||!w.getOpacity()){await sleep(4);continue}
    const img=await snap(),ms=Math.round(performance.now()-start)
    const {width,height}=img.getSize()
    if(Math.abs(height-248*dpi)>2||!w.getOpacity())continue
    const data=img.toBitmap(),stride=Math.round(width)
    let opaque=0
    for(let i=Math.round(36*dpi);i<Math.round(207*dpi);i++)
      for(let j=0;j<stride;j++)if(data[4*(i*stride+j)+3]>180)opaque++
    assert(opaque<width*height*.61,'opaque rectangle')
    if(!eclipse&&state.arrivalTime&&+state.arrivalTime<.39)assert(opaque<1550*dpi*dpi,'early silhouette or studio surface')
    fs.writeFileSync(path.join(output,frames.length+'.png'),img.toPNG())
    frames.push([ms,state.arrivalTime,state.parts,w.getOpacity(),state.clip,opaque])
    await sleep(6)
  }
  fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames))
  console.log(mode,frames.length,frames[0],frames.at(-1))
  assert.equal(frames.at(-1)[1],'')
  if(eclipse){
    assert(frames.some(r=>r[4]==='secret_1'))
    assert.notEqual(frames.at(-1)[4],'secret_1')
  }else{
    assert.equal(frames[0][2],'')
    assert.equal(frames.find(r=>r[2])?.[2],'claw')
    for(const [part,earliest] of Object.entries({claw:.4,eye:1.25,head:1.6,body:2.15,tail:3.65,core:3.65})){
      const first=frames.find(r=>r[2]?.split(',').includes(part))
      assert(first&&Number(first[1])>=earliest,part)
    }
    assert(frames.some(r=>r[2]==='claw'&&r[5]>450*dpi*dpi))
    assert(frames.some(r=>r[2]?.includes('body')&&!r[2].includes('tail')))
    assert(frames.at(-1)[5]>4000*dpi*dpi)
  }
  save(mode,{dpi,readyMs:start-q.start+performance.timeOrigin,source:'Real transparent Electron BrowserWindow · capturePage from visible surface; local preview',columns:['ms','animationSeconds','parts','opacity','clip','opaqueBodyPixels'],frames})
}
