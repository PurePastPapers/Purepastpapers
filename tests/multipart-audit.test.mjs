import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { filterQuestionCards } from '../js/engine/filter-engine.js';
import { expandLinkedIds, linkGroups, runnerItems } from '../js/engine/linked-parts.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const json = (path) => JSON.parse(readFileSync(new URL(`../data/${path}.json`, import.meta.url)));
const bank = (slug, paperId) => {
  const { papers, questions } = json(`packs/${slug}/${paperId}`);
  const questionsById = new Map(questions.map((q) => [q.question_id, q]));
  const papersById = new Map(papers.map((paper) => [paper.paper_id, paper]));
  linkGroups(questionsById, papersById);
  return { questionsById, papersById };
};

test('October 2020 Maths Q11(b) shows the given angle and its own report without requiring Q11(a)', () => {
  const paperId = 'EDX_9MA0_2020_OCTOBER_01';
  const { questionsById } = bank('maths', paperId);
  const a = questionsById.get(`${paperId}_Q11_U01`);
  const b = questionsById.get(`${paperId}_Q11_U02`);
  assert.deepEqual(expandLinkedIds([b.question_id], questionsById), [b.question_id]);
  assert.equal(b.marks, 4);
  assert.match(b.context.shared_stem_html, /0\.635 radians/);
  assert.deepEqual(b.provenance.context_regions[0], a.provenance.context_regions[0]);
  assert.equal(b.provenance.context_regions.length, 2);
  const report = json(`reports/maths/${paperId}`);
  for (const [part, own, sibling] of [[a, 's12a', 's12b'], [b, 's12b', 's12a']]) {
    const { scope, matches } = sectionsFor(part, report);
    assert.equal(scope, 'part');
    assert.deepEqual(matches.find(({ section }) => section.id === own)?.section.pages, [6, 7]);
    assert(!matches.some(({ section }) => section.id === sibling));
  }
});

test('both June 2025 AS Maths transformations show the closing instruction as shared context', () => {
  const paperId = 'EDX_8MA0_2025_JUNE_01';
  const { questionsById } = bank('maths', paperId);
  for (const part of ['U01', 'U02']) {
    const question = questionsById.get(`${paperId}_Q01_${part}`);
    assert.equal(question.marks, 3);
    assert.equal(question.linked_group, undefined);
    assert.deepEqual(question.provenance.context_regions[1], {
      page: 2,
      bbox: [0.038345, 0.6099, 0.961655, 0.647],
    });
  }
});

test('June 2022 Further Maths Decision 1 Q3(c) uses the printed final distance matrix', () => {
  const paperId = 'EDX_9FM0_2022_JUNE_P3D';
  const { questionsById } = bank('fmaths', paperId);
  const c = questionsById.get(`${paperId}_Q03_U03`);
  assert.deepEqual(expandLinkedIds([c.question_id], questionsById), [c.question_id]);
  assert.deepEqual(c.provenance.reviewed_dependencies, []);
  assert.equal(c.provenance.source_lead_in_regions[0].page, 5);
  assert.match(c.provenance.context_bridge_text, /Table 3/);
  assert.equal(c.marks, 4, 'the nested prompts share one tariff');
});

test('June 2023 Further Maths Decision 2 Q8(c) states which options to use', () => {
  const paperId = 'EDX_9FM0_2023_JUNE_P4D';
  const { questionsById } = bank('fmaths', paperId);
  const c = questionsById.get(`${paperId}_Q08_U03`);
  assert.deepEqual(expandLinkedIds([c.question_id], questionsById), [c.question_id]);
  assert.match(c.provenance.context_bridge_text, /options Q, R and S/);
  assert.equal(c.marks, 7, 'the nested prompts share one tariff');
});

test('June 2025 AS Further Maths Decision 1 Q2 groups the pupil-drawn network and completion time', () => {
  const paperId = 'EDX_8FM0_2025_JUNE_27';
  const { questionsById, papersById } = bank('fmaths', paperId);
  const [a, b, c, d] = ['U01', 'U02', 'U03', 'U04'].map((part) => questionsById.get(`${paperId}_Q02_${part}`));
  assert.deepEqual(expandLinkedIds([c.question_id, b.question_id, a.question_id], questionsById),
    [b.question_id, c.question_id, a.question_id]);
  assert.deepEqual(expandLinkedIds([c.question_id, d.question_id], questionsById), [b.question_id, c.question_id, d.question_id]);
  assert.deepEqual(runnerItems([a, b, c, d]).map(({ questions }) => questions.map((q) => q.question_id)),
    [[a.question_id], [b.question_id, c.question_id, d.question_id]]);
  assert.deepEqual(runnerItems([a, b, c]).map(({ questions }) => questions.map((q) => q.question_id)),
    [[a.question_id], [b.question_id, c.question_id]]);
  const criteria = { markBands: [{ min: 6, max: 6 }] };
  const filter = (learned) => filterQuestionCards([a, b, c, d], criteria,
    { learned: new Set(learned), specIndex: createSpecIndex(), papersById }, questionsById);
  const covered = [...b.primary_spec_points, ...c.primary_spec_points];
  const locked = filter(c.primary_spec_points);
  assert.deepEqual(locked.matches, []);
  assert.deepEqual(locked.locked[0].missing, b.primary_spec_points);
  const unlocked = filter(covered);
  assert.equal(unlocked.matches[0].marks, 6);
  assert.deepEqual(unlocked.matches[0].part_ids, [b.question_id, c.question_id]);
  assert.deepEqual(unlocked.locked[0].question.part_ids, [b.question_id, d.question_id]);
});

test('linked practice cards match and sort by their displayed total tariff and difficulty', () => {
  const paperId = 'EDX_9FM0_2023_JUNE_P2';
  const { questionsById, papersById } = bank('fmaths', paperId);
  const group = ['U01', 'U02'].map((part) => questionsById.get(`${paperId}_Q07_${part}`));
  const context = { specIndex: createSpecIndex(), papersById };
  const filter = (questions, criteria) => filterQuestionCards(questions,
    { learnedOnly: false, ...criteria }, context, questionsById);
  assert.notEqual(group[0].difficulty, group[1].difficulty);
  assert.deepEqual(filter(group, { difficulties: [group[1].difficulty] }).matches, []);
  assert.deepEqual(filter(group, { markBands: [{ min: 6, max: 6 }] }).matches, []);
  const { matches } = filter(group, { difficulties: [group[0].difficulty], markBands: [{ min: 8, max: 8 }] });
  assert.deepEqual(matches.map((q) => [q.question_id, q.marks]), [[`LINKED_${group[0].question_id}`, 8]]);
  const independent = { ...group[0], linked_group: undefined, question_id: 'OTHER', marks: 7 };
  assert.deepEqual(filter([...group, independent], { sortBy: 'marks_asc' }).matches.map((q) => q.marks), [7, 8]);
});
