import test from 'node:test'
import assert from 'node:assert/strict'
import {cp,readFile,writeFile,mkdir,mkdtemp,readdir,rm} from 'node:fs/promises'
import {join,resolve} from 'node:path'
import {library} from '../companion/desktop/library.mjs'
const fixture=resolve('test/fixtures/pip-classic')
const manifest='character.manifest.json'
async function context(t){
  const scratch=resolve('.work')
  await mkdir(scratch,{recursive:true})
  const root=await mkdtemp(join(scratch,'library-'))
  t.after(()=>rm(root,{recursive:true,force:true}))
  const src=join(root,'导入 目录'),target=join(root,'库')
  await cp(fixture,src,{recursive:true})
  const p=JSON.parse(await readFile(join(src,manifest)))
  return {src,target,p,save:()=>writeFile(join(src,manifest),JSON.stringify(p)),lib:library(target,['pip'])}
}
test('旧版模型离线导入后可重启；只安装三个资源，忽略未声明能力',async t=>{
  const {src,target,p,save,lib}=await context(t)
  p.stage={eyes:['not-a-node']};p.motions={secret_1:{}}
  await save()
  await writeFile(join(src,'unrelated.txt'),'ignored')
  const added=await lib.add(src)
  assert.equal(added.stage,undefined)
  assert.equal(added.motions,undefined)
  assert.deepEqual((await readdir(join(target,p.id))).sort(),[manifest,'pip.glb','preview.png'])
  await assert.rejects(lib.add(src),/已经在库/)
  const reloaded=library(target,['pip'])
  assert.deepEqual(await reloaded.list(),{packs:[added],skipped:0})
  assert.deepEqual(await reloaded.asset(p.id,p.runtime.model),await readFile(join(src,'pip.glb')))
  await assert.rejects(reloaded.asset(p.id,'unrelated.txt'))
  await writeFile(join(target,p.id,'pip.glb'),'broken')
  await assert.rejects(reloaded.asset(p.id,p.runtime.model),/摘要/)
  await writeFile(join(target,p.id,manifest),'{}')
  assert.deepEqual(await reloaded.list(),{packs:[],skipped:1})
  await assert.rejects(reloaded.asset(p.id,'preview.png'),/未注册/)
})
test('冲突、坏路径、无效动作、损坏的文件不会留下半成品',async t=>{
  const {src,target,p,save,lib}=await context(t)
  for(const id of ['pip','../pip','com1','local','constructor']){
    p.id=id;await save();await assert.rejects(lib.add(src))
  }
  p.id='demo';p.runtime.model='../pip.glb';await save();await assert.rejects(lib.add(src),/路径/)
  p.runtime.model='pip.glb';p.clips['motion.idle']='Unknown';await save()
  await assert.rejects(lib.add(src),/动作/)
  await writeFile(join(src,'pip.glb'),'bad')
  await assert.rejects(lib.add(src),/摘要/)
  assert.deepEqual(await readdir(target),[])
})
test('v3 包缺省取景、性格和互动层时仍可单独安装',async t=>{
  const {target,lib}=await context(t)
  const src=join(target,'..','星簇')
  await cp('characters/nova',src,{recursive:true})
  const p=JSON.parse(await readFile(join(src,manifest)))
  delete p.stage;delete p.personality;p.id='nova-custom'
  await writeFile(join(src,manifest),JSON.stringify(p))
  assert.equal((await lib.add(src)).id,p.id)
  assert.equal((await lib.list()).packs.length,1)
})
