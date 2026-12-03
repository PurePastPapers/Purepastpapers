// Read-only structural and content integrity checks for AQA 7262 packs.
import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
const dir='data/packs/aqadrama';
const files=fs.readdirSync(dir).filter(x=>x.endsWith('.json')).sort();
assert.equal(files.length,7);
const spec=JSON.parse(fs.readFileSync('data/specs/AQA_ALEVEL_DRAMA_7262.json'));
const valid=new Set(spec.sections.flatMap(s=>s.topics.flatMap(t=>t.points.map(p=>p.id))));
let total=0,unavailable=0;
for(const file of files){
 const pack=JSON.parse(fs.readFileSync(`${dir}/${file}`));const paper=pack.papers[0],qs=pack.questions;
 const assets=JSON.parse(fs.readFileSync(`data/aqadrama-assets/${paper.paper_id}.json`)).assets;
 const byId=new Map(qs.map(q=>[q.question_id,q])); assert.equal(byId.size,qs.length);
 assert.deepEqual(paper.question_ids,qs.map(q=>q.question_id)); assert.equal(paper.total_marks,80);
 assert.ok(paper.full_paper_pdf_url && paper.full_mark_scheme_pdf_url && paper.resource_booklet_pdf_url);
 assert.equal(paper.choice_groups.length,2);assert.deepEqual(paper.choice_choose,[1,1]);
 for(const [id,asset] of Object.entries(assets)) assert.equal(crypto.createHash('sha256').update(Buffer.from(asset.base64,'base64')).digest('hex'),asset.sha256,`${file} ${id}`);
 for(const q of qs){
  assert.ok(['A','B','C'].includes(q.section)); assert.equal(q.qualification_code,'7262');assert.ok(q.primary_spec_points.every(x=>valid.has(x)));
  assert.equal(q.marks,q.section==='B'?10:25);assert.ok(q.content.question_image_url && q.content.mark_scheme_html.includes('scheme_'));
  for(const path of [q.content.question_image_url,q.context.stem_image_url,...[...q.content.mark_scheme_html.matchAll(/data-math-image="([^"]+)/g)].map(x=>x[1])].filter(Boolean)){
   assert.ok(assets[path.split('/').at(-1)],`${file} ${q.question_number}: ${path}`);
  }
  if(q.section==='B') assert.ok(q.context.official_resources.some(x=>x.label.includes('insert')));
  if(q.context.required_stimulus_unavailable) unavailable++;
 }
 const groups=paperChoiceGroups(paper);assert.equal(groups.length,2);
 for(const option of groups[0].options){
  assert.equal(option.length,4);const selected=option.map(id=>byId.get(id));assert.ok(selected.every(Boolean));
  assert.deepEqual(selected.map(x=>x.section),['A','B','B','B']);assert.equal(selected.reduce((x,q)=>x+q.marks,0),55);
  const a=Number(selected[0].question_number),b=Number(selected[1].question_number.split('.')[0]);
  assert.ok(!(a>=13&&b===20));if(paper.year===2025)assert.ok(!(a>=13&&[21,22].includes(b)));
 }
 const available=groups[0].options.findIndex(o=>o.every(id=>!byId.get(id).context.required_stimulus_unavailable));
 if(available>=0){const selected=paperQuestionSelection(paper,groups,[[available],[0]],byId);assert.ok(selected);assert.equal(selected.map(id=>byId.get(id).marks).reduce((a,b)=>a+b,0),80);assert.equal(paperSessionQuestionIds(paper,selected,byId).length,4+1);}
 assert.equal(paper.coverage_status,qs.some(q=>q.context.required_stimulus_unavailable)?'partial':'complete');
 total+=qs.length;
}
assert.equal(total,264);assert.equal(unavailable,30);
console.log(`${files.length} AQA papers, ${total} units, ${total-unavailable} eligible, ${unavailable} unavailable; assets, source links, marks and choice rules checked.`);
