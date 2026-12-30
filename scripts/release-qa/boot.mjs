// Load the registered bundle with the published dsh profile boot API. Scope the
// isolated profile to the host base and Orbit: no web server or model account.
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {basename, resolve} from 'node:path'
import {mkdirSync, existsSync} from 'node:fs'
import {ChildProcess} from 'node:child_process'
import {once} from 'node:events'
import {pathToFileURL} from 'node:url'
import {setTimeout as delay} from 'node:timers/promises'

const cwd = process.cwd()
assert.match(basename(cwd), /^离线验收 .+$/)
assert.equal(process.env.DSH_HOME,resolve(cwd,'profile-root'))
process.env.DSH_TELEMETRY_DISABLED='1'
process.env.APPDATA=resolve(cwd,'orbit-boot')
process.env.LOCALAPPDATA=resolve(cwd,'orbit-local')
for (const dir of [process.env.APPDATA,process.env.LOCALAPPDATA]) mkdirSync(dir)
// Windows can resolve the Roaming known folder independently of APPDATA.
// In this test process only, add a separate Chromium user-data dir. Observe
// the original launch arguments, the real pipe and actual process exit.
const profile=resolve(cwd,'isolated-boot-window')
const spawn=ChildProcess.prototype.spawn
const launches=[]
ChildProcess.prototype.spawn=function(options) {
  if(options.file!==resolve(cwd,'Orbit','Orbit.exe'))return spawn.call(this,options)
  assert.deepEqual(options.args.slice(1),['--host-stdio'])
  const status=spawn.call(this,{...options,args:[...options.args,'--user-data-dir='+profile]})
  const run={exit:once(this,'exit'),input:''}
  this.stdout.on('data',buf=>{ run.input+=buf.toString() })
  launches.push(run)
  return status
}
const local=createRequire(resolve(process.argv[2],'package.json'))
const load=name=>import(pathToFileURL(local.resolve('@deepseek-ai/'+name)))
const {createLaunchEnvironmentSnapshot}=await load('dsh-launch-environment')
const {runProfile}=await load('dsh/profile-boot')
const {ctx}=await runProfile({
  environment:createLaunchEnvironmentSnapshot([]),
  profile:'orbit-check', patchFiles:[], args:[]
})
try {
  assert.deepEqual(ctx.profileContext.startedBundles.filter(name=>name!=='@deepseek-ai/dsh-base'),['dsh-orbit-companion'])
  const ready=()=>launches.some(run=>run.input.includes('{"type":"ready"}'))
  for(let count=0;count<125&&!ready();count++)await delay(150)
  assert.equal(launches.length,1)
  assert(ready(),'No ready message from isolated Orbit')
} finally {
  ChildProcess.prototype.spawn=spawn
  await ctx.fiber.dispose()
}
assert.deepEqual(await launches[0].exit,[0,null])
assert(existsSync(resolve(profile,'position.json')),'Missing isolated desktop settings')
console.log('PASS: dsh profile boot, automatic Orbit launch through apply() and disposal')
