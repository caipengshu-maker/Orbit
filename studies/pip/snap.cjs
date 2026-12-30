const {app,BrowserWindow}=require('electron')
const fs=require('fs'), path=require('path')
app.setPath('userData',path.join(__dirname,'profile'))
app.whenReady().then(async()=>{
 const win=new BrowserWindow({show:false,width:850,height:850,webPreferences:{backgroundThrottling:false}})
 win.webContents.on('console-message',(_,a)=>console.log(a.message))
 await win.loadFile(path.join(__dirname,'study.html'))
 const run=js=>win.webContents.executeJavaScript(js)
 await run('boot()')
 async function snap(key,time,tuned=true){
   const url=await run(`sample(${time},${tuned})`)
   fs.writeFileSync(path.join(__dirname,key+'.png'),Buffer.from(url.split(',')[1],'base64'))
 }
 await snap('before',0,false)
 await run('finish()')
 for (const [i,t] of [0,1.2,2.6,3.45].entries())await snap('after'+i,t)
 if(process.argv.includes('--clip')){
   fs.mkdirSync(path.join(__dirname,'frames'),{recursive:true})
   for(let i=0;i<165;i++)await snap('frames/p'+i,i/30)
 }
 app.quit()
}).catch(err=>{console.error(err);app.exit(1)})
