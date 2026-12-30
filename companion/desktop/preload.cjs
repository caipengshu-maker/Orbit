const {contextBridge,ipcRenderer}=require('electron')
const listen=(name,fn)=>ipcRenderer.on(name,(_,value)=>fn(value))
contextBridge.exposeInMainWorld('orbit',{
  host:process.argv.includes('--orbit-live'),mini:process.argv.includes('--orbit-mini'),
  library:()=>ipcRenderer.invoke('library'),importPack:()=>ipcRenderer.invoke('import'),onEdge:fn=>listen('edge',fn),
  ready:()=>ipcRenderer.send('ready'),onEvent:fn=>listen('event',fn),respond:response=>ipcRenderer.send('respond',response),
  onLayout:fn=>listen('layout',({small,above,transition})=>{document.documentElement.classList.toggle('above',above);fn(small,transition)}),
  present:id=>ipcRenderer.send('present',id),
  layout:small=>ipcRenderer.send('layout',!!small),prompt:height=>ipcRenderer.send('prompt',height),
  drag:phase=>ipcRenderer.send('drag',phase),hover:interactive=>ipcRenderer.send('hover',!!interactive),
  window:mode=>ipcRenderer.send('window',mode)
})
