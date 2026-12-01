import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';
test('all June 2025 Psychology questions resolve to verified inline crops',()=>{
 for(const comp of ['P1','P2']){
  const pid=`AQA_8182_2025_JUNE_${comp}`;
  const pack=JSON.parse(fs.readFileSync(`data/packs/gcsepsych/${pid}.json`));
  const bundle=JSON.parse(fs.readFileSync(`data/gcsepsych-assets/${pid}.json`));
  for(const q of pack.questions){
   for(const path of [q.content.question_image_url, q.content.mark_scheme_image_url]) {
   assert.ok(path,`${q.question_id} missing inline prompt or mark scheme`);
   const name=path.split('/').at(-1),asset=bundle.assets[name];
   assert.ok(asset,`${q.question_id} missing image catalogue entry`);
   const bytes=Buffer.from(asset.base64,'base64');
   assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),asset.sha256);
   }
  }
 }
});
