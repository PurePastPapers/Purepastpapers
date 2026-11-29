import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
for (const id of ['EDUQAS_C690QS_2025_JUNE_C3', 'EDUQAS_C690QS_2023_JUNE_C3', 'EDUQAS_C690QS_2024_JUNE_C3', 'EDUQAS_C690QS_AEMS_2025_C3']) {
const pack = JSON.parse(readFileSync(new URL(`../data/packs/gcsedrama/${id}.json`, import.meta.url)));
test(`${id} keeps the text routes and both live theatre choices`, () => {
  const paper = pack.papers[0], groups = paperChoiceGroups(paper);
  const questions = new Map(pack.questions.map(q => [q.question_id, q]));
  const routes = id.includes('2023') ? 5 : 7;
  assert.deepEqual(groups.map(g => g.options.length), [routes, 2]);
  for (let a = 0; a < routes; a++) for (let b = 0; b < 2; b++) {
    const selected = paperQuestionSelection(paper, groups, [[a], [b]], questions);
    assert.deepEqual(selected.map(id => questions.get(id).marks), [45, 15]);
    assert.equal(paperSessionQuestionIds(paper, selected, questions).length, 2);
  }
  for (const question of pack.questions) {
    assert.match(question.context.official_resources[0].url, /^https:\/\/(?:pastpapers\.download\.wjec\.co\.uk|www\.eduqas\.co\.uk)\/.*#page=\d+$/);
    assert.match(question.provenance.scheme_source_url, /#page=\d+$/);
  }
});

}
