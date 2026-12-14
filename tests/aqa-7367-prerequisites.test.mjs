import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import {
  expandLinkedIds,
  groupEntry,
  linkGroups,
  retiredLinkedMembers,
  runnerItems,
} from '../js/engine/linked-parts.js';

function paperBank(paperSuffix) {
  const paperId = `AQA_7367_${paperSuffix}`;
  const pack = JSON.parse(readFileSync(
    new URL(`../data/packs/aqaalfmath/${paperId}.json`, import.meta.url),
    'utf8',
  ));
  const questions = new Map(pack.questions.map(question => [question.question_id, question]));
  linkGroups(questions, new Map(pack.papers.map(paper => [paper.paper_id, paper])));
  return { questions, part: suffix => `${paperId}_${suffix}` };
}

test('the June 2025 bakery problem presents its entire graphical and numerical sequence', () => {
  const { questions, part } = paperBank('2025_JUNE_3D');
  const parts = ['Q07_U01', 'Q07_U02', 'Q07_U03', 'Q07_U04', 'Q07_U05'].map(part);
  const [line, region, quantities, profit, critique] = parts;
  assert.deepEqual(expandLinkedIds([critique], questions), parts);
  const group = groupEntry(`LINKED_${line}`, questions);
  assert.deepEqual(group.part_ids, parts);
  assert.deepEqual(group.parts.map(question => question.marks), [1, 1, 2, 1, 1]);
  assert.deepEqual(group.parts.map(question => question.depends_on_question_ids ?? []), [
    [], [line], [region], [quantities], [profit],
  ]);
  // Old saved selections keep their member IDs, and old sessions can still run their exact subset.
  for (const previous of [[region, quantities], [profit, critique]]) {
    assert.deepEqual(retiredLinkedMembers(`LINKED_${previous[0]}`, questions), previous);
    const partial = runnerItems(previous.map(id => questions.get(id)));
    assert.deepEqual(partial.flatMap(item => item.questions.map(question => question.question_id)), previous);
  }
});

test('the cut and interval interpretation each include their own prerequisite', () => {
  for (const [paper, before, dependent, independent] of [
    ['2025_JUNE_3D', 'Q06_U02', 'Q06_U03', 'Q06_U04'],
    ['2024_JUNE_3S', 'Q10_U01', 'Q10_U02', 'Q10_U03'],
  ]) {
    const { questions, part } = paperBank(paper);
    assert.deepEqual(expandLinkedIds([part(dependent)], questions), [part(before), part(dependent)]);
    assert.deepEqual(expandLinkedIds([part(independent)], questions), [part(independent)]);
  }
});

test('the earlier mining model appears in both affected branches without importing their other sibling', () => {
  const { questions, part } = paperBank('2021_NOVEMBER_3D');
  for (const terminal of ['Q03_U03', 'Q03_U04']) {
    assert.deepEqual(expandLinkedIds([part(terminal)], questions), [
      part('Q03_U01'), part('Q03_U02'), part(terminal),
    ]);
  }
});

test('the printed alternative follow-through cases remain independently selectable', () => {
  for (const [paper, suffixes] of [
    ['2025_JUNE_3M', ['Q04_U02', 'Q05_U03']],
    ['2025_JUNE_3S', ['Q06_U02']],
  ]) {
    const { questions, part } = paperBank(paper);
    for (const suffix of suffixes) {
      assert.deepEqual(expandLinkedIds([part(suffix)], questions), [part(suffix)]);
      assert.match(questions.get(part(suffix)).context.full_question_image_url, /_full\.webp$/);
    }
  }
});
