import { spawnSync } from 'node:child_process'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmdirSync, rmSync, writeFileSync } from 'node:fs'
import { basename, dirname, join, relative, resolve } from 'node:path'

export async function checkSetup(setup, zip, version, root) {
  const qa = resolve(root,'.work',process.env.ORBIT_SETUP_QA_DIR || 'qa/setup')
  assert.match(relative(resolve(root,'.work'),qa),/^[a-zA-Z0-9_-]+(?:\\[a-zA-Z0-9_-]+)*$/)
  mkdirSync(qa,{recursive:true})
  assert.equal(realpathSync(qa),resolve(realpathSync(root),relative(root,qa)))
  const lab = mkdtempSync(join(qa,'安装 测试-'))
  const programs = join(lab,'Local/Programs')
  const target = join(programs,'Orbit')
  const record = join(lab,'uninstall.json')
  const shortcut = join(lab,'Start/Orbit 桌面伙伴.lnk')
  const data = join(lab,'Roaming/Orbit')
  const log = join(lab,'Orbit-Setup.log')
  const remove = join(target,'Uninstall.exe')
  const text = p => readFileSync(p,'utf8')
  const env = {...process.env, ORBIT_SETUP_TEST_ROOT:lab, APPDATA:join(lab,'Roaming'), LOCALAPPDATA:join(lab,'Local')}
  writeFileSync(join(lab,'.orbit-qa'),'Orbit installer test')
  mkdirSync(data,{recursive:true})
  writeFileSync(join(data,'user.json'),'preserved')
  function run(binary, args=[], expected=0) {
    const test = spawnSync(binary,['--test','--silent',...args],
      {env, cwd:binary === remove ? target : lab, windowsHide:true, timeout:180000})
    if (test.error) throw test.error
    assert.equal(test.status,expected,existsSync(log) ? text(log) : lab)
    assert.equal(text(join(data,'user.json')),'preserved')
  }
  run(setup)
  assert(existsSync(shortcut))
  assert(existsSync(remove))
  const values = JSON.parse(text(record))
  assert.equal(values.DisplayVersion,version)
  assert.equal(values.InstallLocation,target)
  assert.equal(values.QuietUninstallString,`"${remove}" --silent`)
  const link = spawnSync('powershell.exe',['-NoProfile','-NonInteractive','-Command',`
    $ErrorActionPreference = 'Stop'
    $item = (New-Object -ComObject WScript.Shell).CreateShortcut($env:ORBIT_QA_LINK)
    if($item.TargetPath -ne $env:ORBIT_QA_APP -or $item.WorkingDirectory -ne $env:ORBIT_QA_DIR) { exit 1 }`],
    {env:{...env,ORBIT_QA_LINK:shortcut, ORBIT_QA_APP:join(target,'Orbit.exe'), ORBIT_QA_DIR:target},
      windowsHide:true,timeout:15000,cwd:lab})
  if (link.error) throw link.error
  assert.equal(link.status,0,'Incorrect Start Menu shortcut target or working directory')
  const list = text(join(target,'SHA256SUMS.txt')).trim().split(/\r?\n/)
  for (const line of list) {
    const [,hash,entry] = /^([a-f0-9]{64})  (.+)$/.exec(line)
    assert.equal(createHash('sha256').update(readFileSync(join(target,entry))).digest('hex'),hash,entry)
  }
  const extra = join(target,'自定义文件.txt')
  writeFileSync(extra,'保留')
  run(setup,[],1)
  assert.equal(text(extra),'保留')
  rmSync(extra)
  const tool = readFileSync(remove)
  writeFileSync(remove,'本地改过的文件')
  run(setup,['--uninstall'],1)
  assert.equal(text(remove),'本地改过的文件')
  writeFileSync(remove,tool)
  // A failed integration write must restore the original program directory
  // and shortcut, even after the directory rename has committed.
  const previous = readFileSync(shortcut)
  const registration = readFileSync(record)
  rmSync(record)
  mkdirSync(record)
  run(setup,['--uninstall'],1)
  assert.deepEqual(readFileSync(shortcut),previous)
  assert(existsSync(remove) && existsSync(join(target,'Orbit.exe')))
  rmdirSync(record)
  writeFileSync(record,registration)
  rmSync(join(target,'versions.json'))
  run(setup)
  assert.equal(JSON.parse(text(join(target,'versions.json'))).orbit,version)
  run(remove)
  assert(!existsSync(target) && !existsSync(shortcut) && !existsSync(record))
  assert.deepEqual(readdirSync(programs),[],text(log))
  run(setup)
  run(setup,['--uninstall'])
  assert(!existsSync(target) && !existsSync(shortcut) && !existsSync(record))
  assert.deepEqual(readdirSync(programs),[])
  const digest = path => createHash('sha256').update(readFileSync(path)).digest('hex')
  writeFileSync(join(qa,'evidence.json'), JSON.stringify({
    date:new Date(), zip:basename(zip), zipSHA256:digest(zip), installerSHA256:digest(setup),
    version, files:list.length, registry:'redirected', log:text(log).replaceAll(lab,'<test-root>')
  },null,2)+'\n')
  assert(dirname(realpathSync(lab)) === qa && basename(lab).startsWith('安装 测试-'))
  rmSync(lab,{recursive:true,force:true})
  console.log(`PASS: installer, ${list.length} files, upgrade, preservation and removal`)
}
