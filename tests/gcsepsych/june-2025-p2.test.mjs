import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import {createSpecIndex} from '../../js/engine/spec-index.js'; import {validateQuestion,validatePaper} from '../../js/data/schema.js';
const sid='AQA_GCSE_PSYCH_8182'; const pack=JSON.parse(fs.readFileSync('data/packs/gcsepsych/AQA_8182_2025_JUNE_P2.json')); const [paper]=pack.papers; const byId=new Map(pack.questions.map(q=>[q.question_id,q])); const index=createSpecIndex(); index.add(JSON.parse(fs.readFileSync(`data/specs/${sid}.json`)));
test('June 2025 Paper 2 covers every printed section and links questions and schemes',()=>{
 assert.equal(pack.questions.length,31); assert.deepEqual(validatePaper(paper,{questionsById:byId,subjectId:sid}),[]);
 for(const q of pack.questions){assert.deepEqual(validateQuestion(q,{specIndex:index,paperIds:new Set([paper.paper_id]),subjectId:sid}),[]); assert.equal(new URL(q.provenance.scheme_source_url).hash,`#page=${q.provenance.scheme_page}`); assert.equal(q.context.official_resources[0].kind,'question_pdf');}
 for(const section of ['A','B','C','D'])assert.equal(pack.questions.filter(q=>q.section===section).reduce((s,q)=>s+q.marks,0),25);
 const six=pack.questions.find(q=>q.question_number==='6.2'); assert.equal(six.provenance.source_page,10);
 const eleven=pack.questions.find(q=>q.question_number==='11.3'); assert.equal(eleven.provenance.source_page,16);
});
