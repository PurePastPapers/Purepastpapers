import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

function openPaper(bank, paperId) {
  const read = (kind) => JSON.parse(readFileSync(
    new URL(`../data/${kind}/${bank}/${paperId}.json`, import.meta.url), 'utf8',
  ));
  return { report: read('reports'), questions: read('packs').questions };
}

function matches(paper, suffix) {
  const question = paper.questions.find(({ question_id }) => question_id.endsWith(suffix));
  assert.ok(question, suffix);
  return sectionsFor(question, paper.report).matches.map(({ section }) => section);
}

test('compact Biology labels resolve to the correct original part', () => {
  const paper = openPaper('gcsebio', 'EDX_1BI0_2021_NOVEMBER_1H');
  const [corrected] = matches(paper, '_Q08_U05');
  assert.equal(corrected.heading, 'Question 8(a)(v)');
  assert.equal(corrected.source_heading, '8vi');
  assert.deepEqual(corrected.pages, [7, 8]);
  assert.deepEqual(matches(paper, '_Q08_U01'), []);
  assert.deepEqual(matches(paper, '_Q01_U01'), []);
});

test('continuous Combined Science prose only links discussed parts', () => {
  const higher = openPaper('gcsechem', 'EDX_1SC0_2020_NOVEMBER_2CH');
  const foundation = openPaper('gcsechem', 'EDX_1SC0_2021_NOVEMBER_1CF');
  assert.deepEqual(matches(higher, '_Q01_U05')[0].pages, [3]);
  assert.deepEqual(matches(higher, '_Q01_U02'), []);
  assert.deepEqual(matches(foundation, '_Q02_U08')[0].pages, [3, 4]);
  assert.deepEqual(matches(foundation, '_Q06_U06')[0].pages, [5]);
  assert.deepEqual(matches(foundation, '_Q04_U03'), []);
  assert.deepEqual(sectionsFor(foundation.questions[0], higher.report).matches, []);
});

test('Chemistry script pages follow their shared heading', () => {
  const paper = openPaper('gcsechem', 'EDX_1CH0_2022_JUNE_1F');
  const [group] = matches(paper, '_Q07_U02');
  assert.equal(group.heading, 'Questions 7(b)(i) and 7(b)(ii)');
  assert.deepEqual(group.pages, [36, 37, 38, 39, 40]);
  assert.deepEqual(group.figures.map(({ page }) => page), [37, 38, 39, 40]);
  assert.deepEqual(matches(paper, '_Q06_U07')[0].pages, [34, 35]);
});

test('Maths run-in prose and Physics grouped prose retain their printed scope', () => {
  const maths = openPaper('gcsemaths', 'EDX_1MA1_2024_NOVEMBER_3F');
  const [i] = matches(maths, '_Q10_U02');
  const [ii] = matches(maths, '_Q10_U03');
  assert.equal(i.heading, 'Question 10(b)(i)');
  assert.equal(ii.heading, 'Question 10(b)(ii)');
  assert.deepEqual(ii.pages, [5]);
  const physics = openPaper('gcsephys', 'EDX_1PH0_2022_JUNE_1F');
  const [group] = matches(physics, '_Q04_U04');
  assert.equal(group.heading, 'Questions 4(c)(i) and 4(c)(ii)');
  assert.deepEqual(group.pages, [12]);
  assert.deepEqual(matches(physics, '_Q04_U05')[0].pages, [13]);
});

test('verified omissions and duplicated publisher labels retain separate evidence', () => {
  const combined = openPaper('gcsechem', 'EDX_1SC0_2020_NOVEMBER_1CF');
  const isotopes = combined.questions.find(({ part_label, question_number }) =>
    part_label === '(b)(iii)' && question_number === '2');
  const [corrected] = matches(combined, isotopes.question_id);
  assert.equal(corrected.source_heading, 'Question 2(b)(ii)');
  assert.equal(corrected.heading, 'Question 2(b)(iii)');
  assert.deepEqual(corrected.pages, [3]);
  assert.ok(combined.report.verified_undiscussed_question_ids.includes(
    'EDX_1SC0_2020_NOVEMBER_1CF_Q01_U01',
  ));
  assert.equal(combined.report.verified_undiscussed_question_ids.includes(isotopes.question_id), false);
});

test('Maths run-in groups and later subparts link to their source pages', () => {
  const maths = openPaper('gcsemaths', 'EDX_1MA1_2023_NOVEMBER_1F');
  const [ii] = matches(maths, '_Q09_U02');
  assert.equal(ii.source_heading, 'Question 9');
  assert.deepEqual(ii.targets, [{ q: '9', part: '(i)' }, { q: '9', part: '(ii)' }]);
  assert.deepEqual(ii.pages, [5]);
  assert.deepEqual(matches(maths, '_Q09_U03')[0].targets, [{ q: '9', part: '(iii)' }]);

  const higher = openPaper('gcsemaths', 'EDX_1MA1_2024_JUNE_3H');
  assert.deepEqual(matches(higher, '_Q15_U02')[0].pages, [8, 9]);
  assert.deepEqual(matches(higher, '_Q15_U03')[0].pages, [9]);
});

test('Combined Science compact labels and shared candidate scripts keep their original scope', () => {
  const chemistry = openPaper('gcsechem', 'EDX_1SC0_2020_NOVEMBER_1CH');
  assert.deepEqual(matches(chemistry, '_Q03_U03')[0].pages, [3]);
  assert.deepEqual(matches(chemistry, '_Q03_U04')[0].pages, [4]);
  assert.deepEqual(matches(chemistry, '_Q03_U05'), []);

  const biology = openPaper('gcsebio', 'EDX_1SC0_2025_JUNE_2BF');
  const [group] = matches(biology, '_Q04_U02');
  assert.equal(group.source_heading, 'Question 4(a)i-aii');
  assert.deepEqual(group.pages, [41, 42, 43, 44, 45, 46, 47]);
  assert.deepEqual(group.figures.map(({ page }) => page), [42, 44, 46]);
  assert.deepEqual(matches(biology, '_Q04_U03'), []);
});

test('Combined Science prose introductions do not broaden candidate script scope', () => {
  const paper = openPaper('gcsechem', 'EDX_1SC0_2025_JUNE_1CF');
  const [condenser] = matches(paper, '_Q02_U03');
  assert.deepEqual(condenser.pages, [18, 19, 20]);
  assert.deepEqual(condenser.figures.map(({ page }) => page), [18, 19]);
  assert.deepEqual(matches(paper, '_Q02_U04')[0].pages, [21, 22, 23, 24]);

  assert.deepEqual(matches(paper, '_Q04_U01'), []);
  const [electrolysis] = matches(paper, '_Q04_U02');
  assert.deepEqual(electrolysis.pages, [45, 46, 47]);
  assert.deepEqual(electrolysis.figures.map(({ page }) => page), [45, 46]);
  assert.ok(paper.report.verified_undiscussed_question_ids.includes(
    'EDX_1SC0_2025_JUNE_1CF_Q04_U01',
  ));
});
