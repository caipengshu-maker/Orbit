// Windows only. Run against a locally built Orbit ZIP, never an untrusted archive.
// node scripts/release-check.mjs [release/Orbit-3.1.0-win-x64.zip] [dshFixtureRoot]
// Fixture: engine/node_modules/node-win-x64/bin/node.exe (Node 24),
// full/node_modules/@deepseek-ai/dsh and a prepared pm-temp pnpm cache.
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createReadStream, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, statSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

assert.equal(process.platform, 'win32', 'This check runs on a Windows desktop')
const scripts = dirname(fileURLToPath(import.meta.url))
const root = dirname(scripts)
const {version}=JSON.parse(readFileSync(resolve(root,'package.json')))
const zip = resolve(process.argv[2] ?? resolve(root, `release/Orbit-${version}-win-x64.zip`))
const fixture = resolve(process.argv[3] ?? resolve(root, '.work/host'))
const node = resolve(fixture, 'engine/node_modules/node-win-x64/bin/node.exe')
const host = resolve(fixture, 'full')
const dsh = resolve(host, 'node_modules/@deepseek-ai/dsh/lib/bin.js')
for (const file of [zip, node, dsh, resolve(host, 'node_modules/.bin/dsh.cmd')]) {
  assert.ok(existsSync(file), `Missing input: ${file}`)
}
async function sha256(file) {
  const hash = createHash('sha256')
  for await (const bytes of createReadStream(file)) hash.update(bytes)
  return hash.digest('hex')
}
const digest = await sha256(zip)
if (existsSync(zip + '.sha256')) {
  assert.equal(readFileSync(zip + '.sha256', 'utf8').trim().split(/\s+/)[0].toLowerCase(), digest)
}
console.log('SHA256:', digest)
const work = resolve(root, '.work/release-qa')
mkdirSync(work, { recursive: true })
const run = mkdtempSync(resolve(work, '离线验收 '))
console.log('Test directory:', run)
const dest = resolve(run, 'Orbit')
const exe = resolve(dest, 'Orbit.exe')
const env = {
  ...process.env, DSH_HOME: resolve(run, 'profile-root'), PNPM_HOME: resolve(fixture, 'pm-temp'),
  CI: 'true', npm_config_offline: 'true', ORBIT_QA_ZIP: zip, ORBIT_QA_DEST: run
}
const searchPath = Object.keys(env).find(k => k.toLowerCase() === 'path')
env[searchPath] = [dirname(node), resolve(host, 'node_modules/.bin'), env[searchPath]].join(';')
const execute = (command, args, capture = false) => {
  const child = spawnSync(command, args, {
    cwd: run, windowsHide: true, env, timeout: 60_000, encoding: 'utf8',
    stdio: capture ? ['ignore','pipe','pipe'] : 'inherit', maxBuffer: 8 * 1024 * 1024
  })
  if (child.error) throw child.error
  assert.equal(child.status, 0, child.stderr || `Failed: ${command} (${child.status})`)
  return child.stdout
}
execute('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command',
  '$ErrorActionPreference="Stop"; Add-Type -AssemblyName System.IO.Compression.FileSystem; ' +
  '[IO.Compression.ZipFile]::ExtractToDirectory($env:ORBIT_QA_ZIP, $env:ORBIT_QA_DEST)'])

const files = readdirSync(run, { recursive: true, withFileTypes: true }).filter(f => f.isFile())
const inventory = files.map(f => resolve(f.parentPath, f.name).slice(run.length + 1).replaceAll('\\', '/'))
const checksums = readFileSync(resolve(dest, 'SHA256SUMS.txt'), 'utf8').trimEnd().split(/\r?\n/)
const expected = new Map(checksums.map(line => {
  const [,hash, file] = /^([a-f0-9]{64})  (.+)$/.exec(line) ?? []
  assert.ok(hash && file, 'Invalid SHA256SUMS.txt entry')
  return ['Orbit/' + file, hash]
}))
assert.equal(checksums.length, expected.size, 'Duplicate file in SHA256SUMS.txt')
for (const file of inventory) {
  assert.ok(file.startsWith('Orbit/'), `Unexpected archive root: ${file}`)
  assert.doesNotMatch(file, /(?:^|\/)(?:\.work|test|node_modules|bd1|walle|eve|bender|default_app\.asar)(?:\/|$)|(?:fixture|\.test\.|\.blend$)/i)
  if (file === 'Orbit/SHA256SUMS.txt') continue
  assert.equal(await sha256(resolve(run, file)), expected.get(file), `Missing or incorrect checksum for ${file}`)
  expected.delete(file)
}
assert.equal(expected.size, 0, `Missing files in ZIP: ${[...expected.keys()].join(', ')}`)
assert.ok(statSync(exe).size > 1_000_000, 'Missing executable')
assert.equal(JSON.parse(readFileSync(resolve(dest, 'resources/app/package.json'))).main, 'desktop/main.cjs')
console.log(`PASS: extracted ${files.length} files, app entry, inventory and ${checksums.length} checksums`)

const profile = resolve(env.DSH_HOME, 'profiles/web')
const bundle = 'dsh-orbit-companion'
const linked = resolve(profile, 'node_modules', bundle)
const pkg = resolve(profile, 'package.json')
const patch = resolve(profile, 'cordis.patch.yml')
const backup = resolve(env.DSH_HOME, 'orbit-backups/web')
const snapshots = () => existsSync(backup) ? readdirSync(backup) : []
const install = mode => {
  const before = existsSync(pkg) ? readFileSync(pkg, 'utf8') : null
  const previous = snapshots()
  const args = ['-NoProfile', '-NonInteractive', '-File', resolve(dest, 'plugin/install.ps1'), '-Profile', 'web']
  if (mode === 'preview') args.push('-WhatIf')
  if (mode === 'remove') args.push('-Uninstall')
  execute('powershell.exe', args)
  if (mode === 'preview') {
    assert.deepEqual(snapshots(), previous)
    assert.ok(!existsSync(profile), 'WhatIf created a profile')
    return
  }
  if (before !== null) {
    const delta = snapshots().filter(name => !previous.includes(name))
    assert.equal(delta.length, 1)
    assert.equal(readFileSync(resolve(backup, delta[0], 'package.json'), 'utf8'), before)
  }
  assert.equal(JSON.parse(readFileSync(pkg)).dsh.profile.bundles.filter(x => x === bundle).length, mode === 'remove' ? 0 : 1)
  if (mode === 'remove') return
  assert.equal(realpathSync(linked), realpathSync(resolve(dest, 'plugin')))
}
const dump = () => execute(node, [dsh, '--profile', 'web', '--dump-config'], true)
install('preview')
install('add')
writeFileSync(patch, '- id: orbit-companion\n  config:\n    timeoutSeconds: 95\n    permissions:\n      read_status:\n        risk: low\n        summary: 查看当前构建状态\n')
install('reinstall')
const config = dump()
assert.match(config, /name: dsh-orbit-companion/)
assert.match(config, /timeoutSeconds: 95/)
assert.match(config, /summary: 查看当前构建状态/)
console.log('PASS: WhatIf, offline install, local link, backup, reinstall, configuration overlay')
try {
  execute(node, ['--preserve-symlinks', resolve(scripts, 'release-qa/roundtrip.mjs'), host, linked, dest])
  const bootArgs=['-NoProfile','-NonInteractive','-File',resolve(dest,'plugin/install.ps1'),'-Profile','orbit-check']
  execute('powershell.exe',bootArgs)
  try {
    execute(node,[resolve(scripts,'release-qa/boot.mjs'),host])
  } finally {
    execute('powershell.exe',[...bootArgs,'-Uninstall'])
  }
} finally {
  writeFileSync(patch, '[]\n')
  install('remove')
  assert.doesNotMatch(dump(), /name: dsh-orbit-companion/)
  console.log('PASS: offline uninstall and removal from merged configuration')
}
console.log('PASS: Orbit Windows distribution', digest)
const dshVersion=JSON.parse(readFileSync(resolve(host,'node_modules/@deepseek-ai/dsh/package.json'))).version
assert.match(dshVersion,/^[\w.+-]+$/)
const evidence=resolve(root,'evidence')
mkdirSync(evidence,{recursive:true})
writeFileSync(resolve(evidence,'release-'+dshVersion+'.json'),JSON.stringify({
  verifiedAt:new Date(), sha256:digest, archiveFiles:files.length, checksums:checksums.length,
  versions:JSON.parse(readFileSync(resolve(dest,'versions.json'))),dsh:dshVersion,
  node:execute(node,['--version'],true).trim(),isolatedDSHHome:true,offlineInstall:true,
  tests:['inventory','WhatIf','local link','backup','reinstall','configuration overlay',
    'roundtrip.mjs','boot.mjs','uninstall','removal from merged configuration'],
  fixture:'public dsh, synthetic requests only',passed:true
},null,2)+'\n')
