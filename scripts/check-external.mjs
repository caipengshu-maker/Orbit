import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {mkdirSync,mkdtempSync,rmSync} from 'node:fs'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {library} from '../companion/desktop/library.mjs'
import registry from '../characters/registry.json' with {type:'json'}
import manifest from '../characters/helio/character.manifest.json' with {type:'json'}

const root=fileURLToPath(new URL('../',import.meta.url))
mkdirSync(join(root,'.work'),{recursive:true})
const folder=mkdtempSync(join(root,'.work','external-helio-'))
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
try{
  const reserved=registry.characters.filter(p=>p.id!=='helio').map(p=>p.id)
  const before=library(folder,reserved)
  await before.add(join(root,'characters','helio'))
  const restarted=library(folder,reserved),{packs,skipped}=await restarted.list()
  assert.equal(skipped,0)
  assert.equal(packs.length,1)
  assert.equal(packs[0].id,'helio')
  assert.equal(packs[0].materials.presets.length,6)
  assert.equal(packs[0].stage.arrival.seconds,5.2)
  const raw=await restarted.asset('helio',manifest.runtime.model)
  const png=await restarted.asset('helio',manifest.runtime.preview)
  assert.equal(hash(raw),manifest.runtime.sha256)
  assert.equal(hash(png),manifest.runtime.preview_sha256)
  await assert.rejects(()=>library(folder,registry.characters.map(p=>p.id)).add(join(root,'characters','helio')))
  const report={verifiedAt:new Date().toISOString(),method:'desktop library import into an empty temporary directory; new library instance; re-read both assets; then duplicate against all built-in IDs',
    importedId:'helio',reopened:true,skipped,modelBytes:raw.length,modelSHA256:hash(raw),previewBytes:png.length,previewSHA256:hash(png),duplicateBuiltInIdRejected:true}
  console.log(JSON.stringify(report,null,2))
}finally{rmSync(folder,{recursive:true,force:true})}
