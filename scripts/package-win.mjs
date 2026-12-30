// Run `npm run release` on Windows x64. Only ship the registered packs and
// the runtime entry points. Preparing the archive never modifies Electron itself.
import { readFileSync, writeFileSync, copyFileSync, mkdirSync, readdirSync, existsSync, realpathSync, mkdtempSync, renameSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { dirname, join, relative, resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'
import * as R from 'resedit'
import assert from 'node:assert/strict'

const root = fileURLToPath(new URL('../', import.meta.url))
process.chdir(root)
assert(process.platform === 'win32' && process.arch === 'x64', 'Windows x64 is required')
const json = file => JSON.parse(readFileSync(file, 'utf8'))
const { version } = json('package.json')
const app = json('companion/package.json')
assert.equal(version, app.version)
assert.equal(version, json('plugin/package.json').version)
assert.match(version, /^\d+\.\d+\.\d+$/)
const release = resolve('release')
mkdirSync(release, { recursive: true })
assert.equal(realpathSync(release), join(realpathSync(root), 'release'))
const stage = mkdtempSync(join(release, '.pack-'))
const folder = join(stage, 'Orbit')
const runtime = 'companion/node_modules/electron/dist'
const dest = name => {
  const file = resolve(folder, name)
  assert(file.startsWith(folder + sep))
  mkdirSync(dirname(file), {recursive: true})
  return file
}
const copy = (src, name = src) => copyFileSync(src, dest(name))
const store = (name, data) => writeFileSync(dest(name), data)
const hash = file => createHash('sha256').update(readFileSync(file)).digest('hex')
const build = `Orbit-${version}-win-x64`

function executable() {
  const exe = R.NtExecutable.from(readFileSync(join(runtime, 'electron.exe')), {ignoreCert:true})
  const res = R.NtExecutableResource.from(exe)
  const icon = R.Data.IconFile.from(readFileSync('companion/desktop/orbit.ico'))
  const groups = R.Resource.IconGroupEntry.fromEntries(res.entries)
  assert(groups.length)
  for (const {id, lang} of groups)
    R.Resource.IconGroupEntry.replaceIconsForResource(res.entries,id,lang,icon.icons.map(x=>x.data))
  const info = R.Resource.VersionInfo.fromEntries(res.entries)[0]
  for (const language of info.getAvailableLanguages()) {
    info.setFileVersion(version,language.lang)
    info.setProductVersion(version,language.lang)
    info.setStringValues(language, {
      CompanyName:'Orbit', FileDescription: app.description, OriginalFilename:'Orbit.exe',
      ProductName:app.productName, InternalName:'Orbit', ProductVersion:version, FileVersion:version,
      LegalCopyright:'Orbit · Includes Electron and Chromium. See bundled licenses.'
    })
  }
  info.outputToResourceEntries(res.entries)
  res.outputResource(exe)
  store('Orbit.exe',Buffer.from(exe.generate()))
}

function files(path) {
  return readdirSync(path,{recursive:true, withFileTypes:true})
    .filter(e=>e.isFile()).map(e=>relative(path,join(e.parentPath,e.name)).split(sep).join('/')).sort()
}

console.log('Preparing',build)
executable()
for(const name of files(runtime)){
  if(/^(?:LICENSE|LICENSES\.chromium\.html|[a-z0-9_.-]+\.(?:dll|pak|bin|dat|json)|locales\/[a-zA-Z0-9-]+\.pak)$/i.test(name))
    copy(join(runtime,name),name)
}
copy('companion/node_modules/three/LICENSE','LICENSE.three.txt')
const resources = 'resources/app/'
const {name,productName,description,main,type} = app
store(resources+'package.json',JSON.stringify({name,productName,version,description,main,type},null,2)+'\n')
for (const item of ['main.cjs','preload.cjs','electron-channel.cjs','library.mjs','pack.mjs','orbit.png','orbit.ico'])
  copy('companion/desktop/'+item,resources+'desktop/'+item)
const dist = 'companion/dist/'
const registry = 'characters/registry.json'
assert.deepEqual(json(dist+registry),json(registry))
const allowed = new Set([registry,'index.html'])
for (const {id,manifest} of json(registry).characters) {
  const pack = json('characters/'+manifest)
  assert.equal(pack.id,id)
  assert.match(id,/^[a-z0-9_-]+$/)
  assert.equal(pack.runtime.sha256,hash(dist+'characters/'+id+'/'+pack.runtime.model))
  for (const file of ['characters/'+manifest, ...[pack.runtime.model,pack.runtime.preview].map(f=>'characters/'+id+'/'+f)]) {
    assert.equal(hash(file),hash(dist+file), 'Stale build: '+file)
    allowed.add(file)
  }
}
for (const file of files(dist)) {
  assert(allowed.has(file)||/^assets\/[\w-]+\.(css|js)$/.test(file),'Unexpected file in renderer: '+file)
  copy(dist+file,resources+'dist/'+file)
}
for (const item of ['README.md','package.json','install.ps1','index.mjs','desktop.mjs','prompts.mjs','cordis.patch.yml'])
  copy('plugin/'+item)
copy('README.md','使用说明.md')
for (const file of ['PET-EVENTS-V1.md','CHARACTER-PACK-SPEC.md','docs/installation.md']) copy(file)
store('versions.json',JSON.stringify({
  orbit:version, platform:'win32-x64', electron:readFileSync(join(runtime,'version'),'utf8').trim(),
  three:json('companion/node_modules/three/package.json').version,
  protocol:'pet.events.v1', characters:json(registry).characters.map(c=>c.id)
},null,2)+'\n')
const list = files(folder)
assert(list.includes('locales/zh-CN.pak') && list.includes('locales/en-US.pak'))
store('SHA256SUMS.txt',list.map(f=>`${hash(join(folder,f))}  ${f}\n`).join(''))
const zip = build+'.zip'
const cmd = spawnSync('python',['scripts/archive.py',folder,join(stage,zip)],{stdio:'inherit',windowsHide:true})
if(cmd.error)throw cmd.error
assert.equal(cmd.status,0,'ZIP verification failed')
writeFileSync(join(stage,zip+'.sha256'),hash(join(stage,zip))+'  '+zip+'\n')
// A previously deployed local link must never lose files. Keep prior builds.
const old = ['Orbit',zip,zip+'.sha256'].filter(f=>existsSync(join(release,f)))
if (old.length) {
  const previous = mkdtempSync(join(release,'.previous-'))
  for(const file of old){
    const path=join(release,file)
    assert.equal(realpathSync(path),path)
    renameSync(path,join(previous,file))
  }
  console.log('Preserved previous build:',previous)
}
for(const file of ['Orbit',zip,zip+'.sha256'])renameSync(join(stage,file),join(release,file))
console.log('Ready:',join(release,zip),list.length+1,'files')
