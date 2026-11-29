import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {createSpecIndex} from '../../js/engine/spec-index.js';import {validateQuestion,validatePaper} from '../../js/data/schema.js';
const sid='AQA_GCSE_PSYCH_8182', pack=JSON.parse(fs.readFileSync('data/packs/gcsepsych/AQA_8182_2025_JUNE_P1.json')),[paper]=pack.papers,byId=new Map(pack.questions.map(q=>[q.question_id,q])), index=createSpecIndex();index.add(JSON.parse(fs.readFileSync(`data/specs/${sid}.json`)));
test('June 2025 Paper 1 retains earlier IDs and covers all marks',()=>{
 assert.equal(pack.questions.length,30);assert.deepEqual(paper.question_ids.slice(0,3),['AQA_8182_2025_JUNE_P1_Q01','AQA_8182_2025_JUNE_P1_Q02','AQA_8182_2025_JUNE_P1_Q03']);assert.deepEqual(validatePaper(paper,{questionsById:byId,subjectId:sid}),[]);
 for(const q of pack.questions)assert.deepEqual(validateQuestion(q,{specIndex:index,paperIds:new Set([paper.paper_id]),subjectId:sid}),[]);
 for(const s of ['A','B','C','D'])assert.equal(pack.questions.filter(q=>q.section===s).reduce((a,q)=>a+q.marks,0),25);
 const group=pack.questions.find(q=>q.question_number==='9.2–9.3');assert.equal(group.marks,6);assert.deepEqual(group.provenance.original_parts,['9.2','9.3']);assert.equal(group.provenance.source_page,12);assert.equal(group.provenance.scheme_page,13);
});
