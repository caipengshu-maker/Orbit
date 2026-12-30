const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const round=x=>Math.round(x*100)/100
const avg=xs=>round(xs.reduce((a,b)=>a+b,0)/xs.length)
module.exports=async q=>{
  if(q.movie)return record(q)
  const {app,root,ids,select,mini,click,sleep,get,runs,js,w,mode,wait}=q
  const id=mode==='performance'?ids[0]:mode.slice('performance-'.length)
  const report={start:new Date(),electron:process.versions.electron,platform:process.platform,
    cpu:'sum of Electron app.getAppMetrics percentCPUUsage, 5s sampling',
    memory:'MiB; mb = sum of working sets incl. shared pages; privateMiB = sum of Windows privateBytes, not necessarily resident',
    runs,stages:[],id,initialReadyPlus250Ms:Date.now()-q.start}
  assert(ids.includes(id))
  const measure=()=>{
    const all=app.getAppMetrics()
    const processes=all.map(({type,memory:m})=>{
      assert(Number.isFinite(m.privateBytes))
      return {type,mb:round(m.workingSetSize/1024),privateMiB:round(m.privateBytes/1024)}
    })
    return {cpu:round(all.reduce((n,x)=>n+x.cpu.percentCPUUsage,0)),
      mb:round(all.reduce((n,x)=>n+x.memory.workingSetSize,0)/1024),
      privateMiB:round(all.reduce((n,x)=>n+x.memory.privateBytes,0)/1024),processes}
  }
  for(let i=0;i<2;i++)for(const id of ids){
    const t=Date.now()
    await select(id)
    const entry=runs.at(-1)
    if(i===1){
      const previous=runs.at(-1-ids.length)
      assert.deepEqual([entry.geometries,entry.textures],[previous.geometries,previous.textures])
    }
    entry.switchMs=Date.now()-t;await sleep(250);Object.assign(entry,measure())
  }
  await select(id);assert.equal(runs.find(r=>r.id===id).geometries,runs.at(-1).geometries)
  await mini()
  if((await get()).arrivalTime){
    const entry=[]
    while((await get()).arrivalTime){
      entry.push({ms:Date.now()-q.start,...measure()});await sleep(250)
    }
    report.entry=entry
  }
  // Use the entire Electron process tree at 300 seconds, alongside the more
  // frequent in-app counters. The reader validates the runner and child PIDs.
  const resident=new Promise((resolve,reject)=>setTimeout(()=>{
    require('node:child_process').execFile('powershell.exe',['-NoProfile','-NonInteractive','-File',
      path.join(root,'scripts/resident.ps1'),'-Runner',String(process.ppid),'-MinimumSeconds','300','-Character',id],
      {windowsHide:true,timeout:20000},(error,stdout,stderr)=>error?reject(new Error(stderr)):resolve(stdout))
  },Math.max(1,302000-(Date.now()-q.start))))
  resident.catch(()=>{})
  report.window=w.getSize()
  const start=Date.now()
  for(const [mode,duration] of [['idle',75],['working',90],['tool_running',60],['focus',40],['reduced',35]]){
    if(['focus','reduced'].includes(mode))await click('#'+(mode==='focus'?'focus':'reduce'))
    else await click('[data-state='+mode+']')
    await sleep(500)
    assert(w.isVisible()&&!await js('document.hidden'))
    const t=Date.now(),frames=+(await get()).frames,samples=[]
    measure()
    while(Date.now()-t<duration*1000){
      await sleep(5000)
      const {frames,clip,reason,state}=await get()
      samples.push({second:round((Date.now()-t)/1000),clip,reason,state,frames:+frames,...measure()})
    }
    const last=samples.at(-1)
    const value={mode,seconds:last.second,fps:round((last.frames-frames)/last.second),
      avgCPU:avg(samples.map(x=>x.cpu)),avgMiB:avg(samples.map(x=>x.mb)),maxMiB:Math.max(...samples.map(x=>x.mb)),
      avgPrivateMiB:avg(samples.map(x=>x.privateMiB)),samples}
    console.log(mode,value.seconds,value.fps,value.avgCPU,value.avgMiB,value.avgPrivateMiB)
    assert(mode==='reduced'?value.fps===0:value.fps>0)
    report.stages.push(value)
  }
  report.miniSeconds=round((Date.now()-start)/1000);report.end=new Date()
  fs.writeFileSync(path.join(root,'evidence',mode+'.json'),JSON.stringify(report,null,2)+'\n')
  await resident
}

async function record({root,select,mini,click,w,snap,sleep,mouse,screen,get,tap,wait}){
  const out=path.join(root,'.work/live')
  fs.mkdirSync(out,{recursive:true})
  await select('pip');await mini();await sleep(400)
  const frames=[],sections=[]
  const origin=w.getBounds(),start=performance.now(),time=()=>Math.round(performance.now()-start)
  async function scene(label,ms,move=null){
    const at=time();sections.push({at,label});console.log(label,at)
    while(time()-at<ms){
      const begin=time()
      if(move)move((begin-at)/ms)
      const img=await snap(),now=time(),{x,y}=w.getBounds()
      const state=await get()
      fs.writeFileSync(path.join(out,frames.length+'.png'),img.toPNG())
      frames.push([now,x-origin.x,y-origin.y,state.state,state.clip])
      await sleep(Math.max(0,32-time()+begin))
    }
  }
  const demo=s=>click(`[data-state=${s}]`)
  await scene('巡风 · 在桌面等你',1400)
  await tap(0,.32);await scene('摸摸耳朵',1800)
  const read=screen.getCursorScreenPoint
  let cursor={x:origin.x+126,y:origin.y+105}
  screen.getCursorScreenPoint=()=>cursor
  mouse('mouseMove',126,105);mouse('mouseDown',126,105);await sleep(55)
  await scene('拖起',1450,t=>{
    cursor={x:origin.x+126-Math.round(170*Math.sin(t*2.4)),y:origin.y+105-Math.round(95*Math.sin(Math.PI*t))}
    mouse('mouseMove',116,97,true)
  })
  mouse('mouseUp',116,97);screen.getCursorScreenPoint=read
  await scene('轻轻落地',1900)
  await demo('thinking');await scene('思考',2550)
  await demo('tool_running');await scene('调用工具',2600)
  await demo('requesting_approval');await scene('需要审批',3550)
  assert.equal((await get()).clip,'approval_hold')
  await click('[data-option=approve]')
  assert.equal((await get()).state,'requesting_approval')
  await scene('等待回执',600)
  await wait(`document.documentElement.dataset.state==='approved'`)
  await scene('本次已允许',1750)
  await scene('完成',2600)
  await demo('waiting_for_input');await scene('等待选择',3000)
  await click('[data-option=all]');await scene('继续工作',2100)
  await scene('收工',3450)
  for(const key of ['touch_head','drag','land','approved','waiting'])
    assert(frames.some(frame=>frame[4]===key),'Missing '+key)
  assert(frames.some(frame=>frame[3]==='success'&&/^success(_[12])?$/.test(frame[4])),'Missing successful result')
  const report={source:'Electron capturePage, preview inputs with simulated host receipt',columns:['ms','dx','dy','state','motion'],durationMs:time(),sections,frames}
  fs.writeFileSync(path.join(root,'evidence/live.json'),JSON.stringify(report)+'\n')
}
