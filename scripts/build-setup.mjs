// Build a single offline EXE with the .NET Framework compiler already on Windows.
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createReadStream, copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
import { checkSetup } from './installer/check.mjs'

const root = fileURLToPath(new URL('../', import.meta.url))
const src = join(root, 'scripts/installer')
const [input, test] = process.argv.slice(2)
assert(input?.toLowerCase().endsWith('.zip') && (!test || test === '--test') && process.argv.length <= 4,
  'node scripts/build-setup.mjs <Orbit ZIP> [--test]')
assert.equal(process.platform, 'win32')
const zip = resolve(input)
const {version} = JSON.parse(readFileSync(join(root,'package.json'), 'utf8'))
assert.match(version, /^\d+\.\d+\.\d+$/)
const filename = `Orbit-${version}-setup-x64.exe`
const target = join(dirname(zip), filename)
const compiler = join(process.env.SystemRoot, 'Microsoft.NET/Framework64/v4.0.30319/csc.exe')
assert(existsSync(compiler), 'Windows x64 .NET Framework 4.x csc.exe not found')
async function sha256(path) {
  const hash = createHash('sha256')
  for await (const chunk of createReadStream(path)) hash.update(chunk)
  return hash.digest('hex')
}
const digest = await sha256(zip)
if (existsSync(zip + '.sha256')) {
  assert.equal(readFileSync(zip + '.sha256','utf8').trim().split(/\s+/)[0].toLowerCase(), digest,
    'ZIP and .sha256 do not match')
}
const work = mkdtempSync(join(tmpdir(), 'Orbit-Build-'))
try {
  copyFileSync(zip, join(work, 'payload.zip'))
  assert.equal(await sha256(join(work,'payload.zip')), digest)
  // Check the version before publishing an installer. Python is already used by archive.py.
  const info = spawnSync('python', ['-c', `import json,zipfile,sys
with zipfile.ZipFile('payload.zip') as z:
    meta=json.loads(z.read('Orbit/versions.json'))
    if meta['orbit']!=sys.argv[1] or meta['platform']!='win32-x64': raise ValueError('wrong package version or platform')
    for key in ('Orbit.exe','resources/app/package.json','plugin/install.ps1','SHA256SUMS.txt'):
        z.getinfo('Orbit/'+key)`, version], {cwd:work, windowsHide:true, stdio:'inherit'})
  if(info.error) throw info.error
  assert.equal(info.status,0,'Unexpected Orbit archive')
  writeFileSync(join(work, 'Build.cs'), `
using System.Reflection;
[assembly:AssemblyTitle("Orbit")]
[assembly:AssemblyDescription("Orbit · 离线安装与维护")]
[assembly:AssemblyProduct("Orbit")]
[assembly:AssemblyCompany("Orbit")]
[assembly:AssemblyVersion("${version}.0")]
[assembly:AssemblyFileVersion("${version}.0")]
static class Build {
    internal const string Version = "${version}";
    internal const string Digest = "${digest}";
}
`)
  function compile(output, resources) {
    const run = spawnSync(compiler, ['/nologo','/target:winexe','/platform:x64','/optimize+',
      '/codepage:65001','/warnaserror+', '/out:'+output, '/win32icon:'+join(root,'companion/desktop/orbit.ico'),
      '/win32manifest:'+join(src,'setup.manifest'),
      '/r:System.IO.Compression.dll', '/r:System.Web.Extensions.dll',
      '/r:System.Windows.Forms.dll','/r:System.Drawing.dll','/r:Microsoft.CSharp.dll',
      ...resources,'Build.cs',...['Installer.cs','SetupWindow.cs','Integration.cs'].map(n=>join(src,n))],
    {cwd:work, windowsHide:true, stdio:'inherit',timeout:120000})
    if (run.error) throw run.error
    assert.equal(run.status,0, `Could not build ${output}`)
  }
  compile('Uninstall.exe', ['/define:REMOVE'])
  compile(filename, ['/resource:payload.zip,Orbit.zip', '/resource:Uninstall.exe,Orbit.Maintenance'])
  const built = join(work, filename), hash = await sha256(built)
  if (test) await checkSetup(built, zip, version, root)
  copyFileSync(built, target)
  assert.equal(await sha256(target), hash)
  writeFileSync(target + '.sha256', `${hash}  ${basename(target)}\n`)
  console.log('Ready:', target, hash)
} finally {
  // Only the private, unique compiler directory created by this invocation.
  assert(dirname(work) === tmpdir() && basename(work).startsWith('Orbit-Build-'))
  rmSync(work, {recursive:true,force:true})
}
