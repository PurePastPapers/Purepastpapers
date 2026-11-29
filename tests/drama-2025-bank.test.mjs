import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
for (const id of ['EDUQAS_A690QS_2018_JUNE_C3', 'EDUQAS_A690QS_2019_JUNE_C3', 'EDUQAS_A690QS_2020_AUTUMN_C3', 'EDUQAS_A690QS_2025_JUNE_C3']) {
const pack = JSON.parse(readFileSync(new URL(`../data/packs/drama/${id}.json`, import.meta.url)));
test(`${id} preserves routes, marks and official sources`, () => {
  const paper = pack.papers[0], groups = paperChoiceGroups(paper);
  const questions = new Map(pack.questions.map(q => [q.question_id, q]));
  assert.deepEqual(groups.map(g => g.options.length), [5, 5]);
  for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) {
    const selected = paperQuestionSelection(paper, groups, [[a], [b]], questions);
    assert.deepEqual(selected.map(id => questions.get(id).marks), [10, 30, 40, 40]);
    assert.equal(paperSessionQuestionIds(paper, selected, questions).length, 4);
  }
  for (const q of pack.questions) {
    assert.match(q.context.official_resources[0].url, /#page=\d+$/);
    assert.match(q.provenance.scheme_source_url, /#page=\d+$/);
  }
});

}
