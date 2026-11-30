import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
for (const [id, count] of [['EDUQAS_A690QS_SAM_C3', 5], ['EDUQAS_A690QS_2027_AEMS_C3', 6]]) {
  const pack = JSON.parse(readFileSync(new URL(`../data/packs/drama/${id}.json`, import.meta.url)));
  test(`${id} preserves original options and 120-mark selections`, () => {
    const paper = pack.papers[0], groups = paperChoiceGroups(paper);
    const questions = new Map(pack.questions.map(q => [q.question_id, q]));
    assert.equal(paper.is_official_sample, true);
    assert.deepEqual(groups.map(g => g.options.length), [count, count]);
    for (let a = 0; a < count; a++) for (let b = 0; b < count; b++) {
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
