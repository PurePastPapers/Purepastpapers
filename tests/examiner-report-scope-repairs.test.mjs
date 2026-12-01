import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { groupSections, pageLink, sectionsFor } from '../js/engine/examiner-report.js';

const read = (path) => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url), 'utf8'));

function paper(bank, id) {
  const report = read(`reports/${bank}/${id}.json`);
  const { questions } = read(`packs/${bank}/${id}.json`);
  const unit = (suffix) => {
    const question = questions.find((candidate) => candidate.question_id === `${id}_${suffix}`);
    assert.ok(question, `${id}_${suffix}`);
    return question;
  };
  const matches = (suffix) => sectionsFor(unit(suffix), report).matches.map(({ section }) => section);
  return { report, unit, matches };
}

test('OCR Chemistry uses physical pages and verifies misprinted parts against the booklet', () => {
  const alevel = paper('chem', 'OCR_H432_2022_JUNE_03');
  assert.deepEqual(alevel.matches('Q06_c_ii').flatMap((entry) => entry.pages), [32]);
  const [corrected] = alevel.matches('Q06_d');
  assert.deepEqual(corrected.pages, [33]);
  assert.equal(corrected.heading, 'Question 6(d)');
  assert.equal(corrected.source_heading, 'Question 6 (c) (ii)');
  assert.deepEqual(corrected.paras, []);
  assert.match(pageLink(alevel.report.source_url, corrected.pages[0]), /#page=33$/);

  const as = paper('chem', 'OCR_H032_2024_JUNE_01');
  assert.deepEqual(as.matches('Q01_W').map(({ pages }) => pages[0]), [6, 6]);
  assert.equal(sectionsFor(as.unit('Q01_W'), alevel.report).scope, 'none');
  assert.equal(as.matches('Q21_a').some(({ heading }) => heading === 'Section A overview'), false);
});

test('Pearson Physics compact part ranges exclude neighboring questions', () => {
  const source = paper('physics', 'EDX_9PH0_2022_JUNE_02');
  const [left] = source.matches('Q18_U01');
  const [right] = source.matches('Q18_U02');
  assert.equal(left, right);
  assert.equal(left.pages[0], 36);
  assert.ok(left.paras.some(({ t }) => t.includes('transverse wave')));
  assert.ok(left.figures.some(({ page }) => page === 37));
  assert.equal(source.matches('Q17_U04').some(({ pages }) => pages.includes(36)), false);
  assert.equal(source.matches('Q18_U03').includes(left), false);

  const range = paper('physics', 'EDX_9PH0_2024_JUNE_02');
  assert.equal(range.matches('Q14_U02')[0].heading, 'Question 14 (a)-(d)');
  assert.equal(range.matches('Q14_U03')[0].heading, 'Question 14 (a)-(d)');
});

test('AQA Geography links the published assessment objective alongside exact feedback', () => {
  const source = paper('geography', 'AQA_7037_2024_JUNE_02');
  const feedback = source.matches('Q04_P01');
  assert.ok(feedback.some(({ paras }) => paras.some(({ t }) => t.includes('ecological footprint'))));
  const shared = feedback.find(({ feedback_scope }) => feedback_scope === 'question_type');
  assert.equal(shared.heading, '4-mark AO1 questions');
  assert.deepEqual(shared.pages, [6]);
  assert.equal(source.matches('Q04_P02').includes(shared), false);
});

test('OCR Computer Science presents the board correction with its exact part', () => {
  const source = paper('cs', 'OCR_H446_2021_NOVEMBER_01');
  assert.equal(source.matches('Q07_c_i').length, 0);
  const [entry] = source.matches('Q07_c_ii');
  assert.equal(entry.pages[0], 4);
  assert.match(entry.heading, /correction notice/);
});

test('Pearson specimen reasoning stays on the correct Maths component and group', () => {
  const specimen = paper('maths', 'EDX_9MA0_SAMPLE_02');
  const units = ['Q06_U01', 'Q06_U02', 'Q06_U03'].map(specimen.unit);
  const grouped = groupSections(units, specimen.report);
  assert.equal(specimen.report.source_kind, 'sample_commentary');
  assert.equal(grouped.whole.length, 1);
  assert.equal(grouped.whole[0].pages[0], 203);
  const other = paper('maths', 'EDX_9MA0_SAMPLE_01');
  assert.equal(sectionsFor(units[0], other.report).scope, 'none');
});
