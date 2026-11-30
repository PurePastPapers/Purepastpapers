import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { validateQuestion, validatePaper } from '../../js/data/schema.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
const sid='EDUQAS_ALEVEL_FILM_A670QS';
const spec=JSON.parse(fs.readFileSync(`data/specs/${sid}.json`));
const index=createSpecIndex(); index.add(spec);
test('reviewed film packs validate and each section chooses one essay',()=>{
 let count=0;
 for(const name of fs.readdirSync('data/packs/film').filter(x=>x.endsWith('.json'))){
  const pack=JSON.parse(fs.readFileSync(`data/packs/film/${name}`)); const [paper]=pack.papers;
  const byId=new Map(pack.questions.map(q=>[q.question_id,q]));
  assert.deepEqual(validatePaper(paper,{questionsById:byId,subjectId:sid}),[]);
  for(const q of pack.questions){assert.deepEqual(validateQuestion(q,{specIndex:index,paperIds:new Set([paper.paper_id]),subjectId:sid}),[]); assert.ok(q.context.full_question_pdf_url); assert.ok(q.provenance.scheme_source_url); count++;}
  const groups=paperChoiceGroups(paper); assert.equal(groups.length,paper.paper_code==='C1'?3:4);
  const selected=paperQuestionSelection(paper,groups,groups.map(()=>[0]),byId);
  assert.equal(selected.length,groups.length); assert.deepEqual(paperSessionQuestionIds(paper,selected,byId),selected);
 }
 assert.equal(count,126);
});
