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
  for(const q of pack.questions){assert.deepEqual(validateQuestion(q,{specIndex:index,paperIds:new Set([paper.paper_id]),subjectId:sid}),[]); assert.ok(q.context.full_question_pdf_url); assert.equal(q.context.official_scheme_required, true); assert.match(q.provenance.scheme_source_url, /#page=\d+$/); assert.doesNotMatch(q.content.mark_scheme_html, /<a\b/i); assert.doesNotMatch(q.context.shared_stem_html, /<pre\b|style=/i); assert.match(q.context.shared_stem_html, /film/i); assert.match(q.content.mark_scheme_html, /AO1: (10|20) marks/); assert.match(q.content.mark_scheme_html, /<h4>Official indicative content<\/h4>/); assert.ok(q.content.mark_scheme_html.split('<h4>Official indicative content</h4>')[1].length > 100); assert.equal(q.context.mark_scheme_resources.length, 1); assert.match(q.context.mark_scheme_resources[0].url, /#page=\d+$/); assert.match(q.context.mark_scheme_resources[0].label, /indicative content/i); count++;}
  const groups=paperChoiceGroups(paper); assert.equal(groups.length,paper.paper_code==='C1'?3:4);
  const selected=paperQuestionSelection(paper,groups,groups.map(()=>[0]),byId);
  assert.equal(selected.length,groups.length); assert.deepEqual(paperSessionQuestionIds(paper,selected,byId),selected);
 }
 assert.equal(count,126);
});
