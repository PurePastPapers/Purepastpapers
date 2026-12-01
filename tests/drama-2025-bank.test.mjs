import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { linkGroups } from '../js/engine/linked-parts.js';
import { testEntries, testPool } from '../js/engine/practice-modes.js';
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

test('June 2025 Love and Information links the two character choices as one 40-mark route', () => {
  const id = 'EDUQAS_A690QS_2025_JUNE_C3';
  const pack = JSON.parse(readFileSync(new URL(`../data/packs/drama/${id}.json`, import.meta.url)));
  const catalogue = JSON.parse(readFileSync(new URL(`../data/drama-assets/${id}.json`, import.meta.url))).assets;
  const [paper] = pack.papers;
  const questions = new Map(pack.questions.map(q => [q.question_id, q]));
  const a = `${id}_Q04_A`, b = `${id}_Q04_B`;
  linkGroups(questions, new Map([[paper.paper_id, paper]]));
  const pool = testPool(pack.questions, new Map([[paper.paper_id, paper]]));
  const [group] = testEntries([questions.get(b)], pool, questions);
  assert.deepEqual(group.part_ids, [a, b]);
  assert.equal(group.marks, 40);
  assert.equal(questions.get(`${id}_Q05_B`).linked_group, undefined);
  assert.deepEqual(paperChoiceGroups(paper)[0].options[3], [a, b]);
  assert.ok(catalogue['Q4_a.webp'].height < catalogue['Q4_context.webp'].height);
  assert.ok(catalogue['Q4_b.webp'].height < catalogue['Q4_context.webp'].height);
  for (const part of group.parts) {
    assert.match(part.context.stem_image_url, /\/Q4_context\.webp$/);
    assert.equal(part.context.official_resources.find(source => source.kind === 'extract_pdf').label, 'Required extract (PDF pages 17–18, opens at page 17)');
  }
});
