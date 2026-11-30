import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
for (const [year, page] of [[2021, 6], [2022, 8], [2023, 8], [2024, 6]]) {
const pid = `EDUQAS_A690QS_${year}_${year === 2021 ? "AUTUMN" : "JUNE"}_C3`;
const pack = read(`data/packs/drama/${pid}.json`);
const catalogue = read(`data/drama-assets/${pid}.json`).assets;
test(`${year} Drama preserves every route and the compulsory extract`, () => {
  const paper = pack.papers[0], groups = paperChoiceGroups(paper);
  const questions = new Map(pack.questions.map(q => [q.question_id, q]));
  assert.equal(pack.questions.length, 16);
  assert.deepEqual(groups.map(g => g.options.length), [5, 5]);
  for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) {
    const selected = paperQuestionSelection(paper, groups, [[a], [b]], questions);
    assert.deepEqual(selected.map(id => questions.get(id).marks), [10, 30, 40, 40]);
    assert.equal(paperSessionQuestionIds(paper, selected, questions).length, 4);
  }
  for (const q of pack.questions) {
    for (const url of [q.content.question_image_url, q.content.mark_scheme_image_url, q.context.stem_image_url].filter(Boolean)) {
      assert.ok(catalogue[url.split('/').at(-1)], url);
    }
    assert.equal(q.context.official_scheme_required, true);
  }
  assert.ok(pack.questions.at(-1).context.official_resources[0].url.endsWith(`#page=${page}`));
});
}
