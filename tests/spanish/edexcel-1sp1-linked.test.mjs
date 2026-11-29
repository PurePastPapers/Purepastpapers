import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
import { questionsForTier } from '../../js/engine/tiers.js';
const load = code => JSON.parse(readFileSync(new URL(`../../data/packs/spanish/EDX_1SP1_SAMPLE_1_${code}.json`, import.meta.url)));
for (const code of ['2F','2H','3F','3H','4F','4H']) test(`${code}: linked questions, matching tier and complete paper choices`, () => {
  const {papers:[paper], questions} = load(code), byId = new Map(questions.map(q => [q.question_id,q]));
  assert.equal(paper.resources_only, false);
  assert.deepEqual(paper.question_ids, questions.map(q => q.question_id));
  assert.equal(questionsForTier(questions,paper.tier,new Map([[paper.paper_id,paper]])).length,questions.length);
  assert.equal(questionsForTier(questions,paper.tier === 'Higher' ? 'Foundation' : 'Higher',new Map()).length,0);
  for (const q of questions) {
    if (code.startsWith('2')) { assert.equal(q.context.official_resources[1].kind, 'recording_download'); assert.match(q.provenance.recording_start, /^\d+:\d\d$/); }
    assert.equal(q.tier,paper.tier); assert.ok(q.context.official_resources[0].url.startsWith(paper.official_source_url+'#page='));
    assert.ok(q.provenance.scheme_source_url.startsWith(paper.official_source_url+'#page='));
    assert.ok(q.primary_spec_points.length); assert.equal(q.scheme_question_number,q.question_number);
  }
  const groups=paperChoiceGroups(paper);
  for (const selection of groups.length ? [[0,0],[0,1],[1,0],[1,1]] : [[]]) {
    const ids=paperQuestionSelection(paper,groups,selection.map(i=>[i]),byId);
    assert.equal(ids.reduce((sum,id)=>sum+byId.get(id).marks,0),50);
    assert.deepEqual(paperSessionQuestionIds(paper,ids,byId),ids);
  }
});
