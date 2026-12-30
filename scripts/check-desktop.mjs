import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {writeFileSync,mkdirSync,mkdtempSync,readFileSync} from 'node:fs'
import {randomUUID} from 'node:crypto'
import {join} from 'node:path'
const root=fileURLToPath(new URL('../',import.meta.url)),qa=join(root,'.work/qa')
mkdirSync(qa,{recursive:true})
const fresh=()=>mkdtempSync(join(qa,'user-'))
const profile=fresh(),requested=process.argv[2]
const cases=requested==='arrival-cold'?['arrival-prime','arrival-cold']:requested?[requested]:['studio','restart','recover','hidpi','arrival-qa']
for(const mode of cases){
  if(mode==='recover')writeFileSync(join(profile,'characters','pip-classic','pip.glb'),'damaged QA copy')
  const folder=['hidpi','arrival-qa'].includes(mode)?fresh():profile
  const ticket=randomUUID()
  const check=spawnSync('companion/node_modules/electron/dist/electron.exe',['scripts/desktop-check.cjs',mode,folder],{
    cwd:root,stdio:'inherit',windowsHide:true,env:{...process.env,ORBIT_CASE_TICKET:ticket},timeout:mode.startsWith('performance')?500000:140000
  })
  if(check.error)throw check.error
  if(check.status!==0){process.exitCode=check.status??1;break}
  // Closing a test window can return code 0 before its assertions run.
  if(readFileSync(join(folder,'qa-completed.txt'),'utf8')!==ticket)throw Error('Incomplete desktop case: '+mode)
}
