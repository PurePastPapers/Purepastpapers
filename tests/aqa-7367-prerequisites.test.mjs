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

test('November 2020 places the blank Argand axes in part (c) and links the identity from part (b) to (d)', () => {
  const { questions, part } = paperBank('2020_NOVEMBER_01');
  const plotted = questions.get(part('Q06_U03'));
  const proof = questions.get(part('Q06_U04'));
  assert.match(plotted.content.question_image_url, /_with_response_grid\.webp$/);
  assert.equal(plotted.provenance.source_regions.length, 2);
  assert.equal(plotted.provenance.source_regions[1].page, 8);
  assert.deepEqual(proof.provenance.context_regions, questions.get(part('Q06_U01')).provenance.context_regions);
  assert.deepEqual(expandLinkedIds([part('Q06_U03')], questions), [part('Q06_U03')]);
  assert.deepEqual(expandLinkedIds([part('Q06_U04')], questions), ['Q06_U02', 'Q06_U04'].map(part));
});

test('June 2022 Mechanics supplies the buffer, crate and rod prerequisites only where required', () => {
  const { questions, part } = paperBank('2022_JUNE_3M');
  for (const [suffixes, marks] of [
    [['Q05_U01', 'Q05_U02'], [2, 2]],
    [['Q08_U01', 'Q08_U02', 'Q08_U03'], [4, 2, 2]],
    [['Q09_U03', 'Q09_U04'], [3, 6]],
  ]) {
    const ids = suffixes.map(part);
    assert.deepEqual(expandLinkedIds([ids.at(-1)], questions), ids);
    assert.deepEqual(ids.map(id => questions.get(id).marks), marks);
  }
  for (const suffix of ['Q04_U02', 'Q07_U03', 'Q07_U04', 'Q09_U02']) {
    const id = part(suffix);
    assert.deepEqual(expandLinkedIds([id], questions), [id]);
    assert.match(questions.get(id).context.full_question_image_url, /_full\.webp$/);
  }
});

function expectSequence(paper, question, units, marks) {
  const { questions, part } = paperBank(paper);
  const ids = units.map(n => part(`Q${String(question).padStart(2, '0')}_U0${n}`));
  assert.deepEqual(expandLinkedIds([ids.at(-1)], questions), ids);
  assert.deepEqual(ids.map(id => questions.get(id).marks), marks, ids.at(-1));
}

test('7367 algebra and modelling use the student’s actual earlier results in printed order', () => {
  for (const [paper, qn, units, caps] of [
    ['2022_JUNE_01', 5, [1, 2], [5, 1]],
    ['2022_JUNE_01', 8, [1, 2, 3, 4], [2, 4, 3, 2]],
    ['2022_JUNE_01', 11, [2, 3, 4], [3, 6, 5]],
    ['2023_JUNE_01', 6, [1, 2, 3, 4], [2, 2, 4, 3]],
    ['2023_JUNE_01', 16, [1, 2], [4, 7]],
    ['2023_JUNE_02', 6, [1, 2], [2, 3]],
    ['2024_JUNE_01', 5, [1, 2], [3, 2]],
    ['2025_JUNE_01', 15, [1, 2], [4, 5]],
    ['2025_JUNE_02', 17, [2, 3], [7, 4]],
  ]) expectSequence(paper, qn, units, caps);
});

test('7367 independent alternatives and unrelated siblings stay out of the working set', () => {
  for (const row of [
    ['2022_JUNE_01', 9, [4, 5], [2, 4]],
    ['2022_JUNE_01', 9, [3, 6], [2, 2]],
    ['2022_JUNE_01', 10, [1, 2], [6, 2]],
    ['2022_JUNE_01', 10, [1, 3], [6, 4]],
    ['2023_JUNE_01', 9, [2, 3], [2, 3]],
    ['2023_JUNE_02', 8, [3], [1]],
    ['2024_JUNE_02', 15, [2], [4]],
    ['2025_JUNE_01', 12, [1, 3, 4], [5, 3, 3]],
    ['2025_JUNE_01', 12, [2], [2]],
    ['2025_JUNE_02', 11, [2, 3], [4, 3]],
    ['2025_JUNE_02', 17, [4], [1]],
  ]) expectSequence(...row);
});

test('7367 Q18 uses measured extensions for the derivation and gives the equation for the next task', () => {
  expectSequence('2024_JUNE_01', 18, [1, 2], [3, 3]);
  expectSequence('2024_JUNE_01', 18, [3], [5]);
  expectSequence('2024_JUNE_01', 18, [4], [1]);
  for (const [paper, suffixes] of [
    ['2024_JUNE_01', ['Q18_U02', 'Q18_U03', 'Q18_U04']],
    ['2025_JUNE_01', ['Q12_U03', 'Q12_U04']],
  ]) {
    const { questions, part } = paperBank(paper);
    const saved = suffixes.map(part);
    assert.deepEqual(retiredLinkedMembers(`LINKED_${saved[0]}`, questions), saved);
  }
});

test('7367 printed assumptions and results are shown without adding a second scored task', () => {
  for (const [paper, qn, unit, phrase] of [
    ['2022_JUNE_01', '07', 2, 'non-singular'],
    ['2024_JUNE_01', '13', 3, 'cosine'],
    ['2024_JUNE_01', '16', 2, 'triangle'],
    ['2024_JUNE_02', '14', 2, 'non-singular'],
  ]) {
    const { questions, part } = paperBank(paper);
    const before = questions.get(part(`Q${qn}_U01`));
    const target = questions.get(part(`Q${qn}_U0${unit}`));
    const example = target.context.intros?.find(item => item.label.includes(phrase));
    assert.equal(example?.image_url, before.content.question_image_url, target.question_id);
    assert.ok(!expandLinkedIds([target.question_id], questions).includes(before.question_id));
  }
});

test('June 2019 Discrete requires the annotated flow and completed activity network only when used', () => {
  const {questions, part} = paperBank('2019_JUNE_3D');
  for (const refs of [['Q07_U03', 'Q07_U04'], ['Q08_U01', 'Q08_U02'], ['Q07_U05'], ['Q08_U04']]) {
    assert.deepEqual(expandLinkedIds([part(refs.at(-1))], questions), refs.map(part));
  }
});
