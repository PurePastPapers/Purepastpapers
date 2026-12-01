import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

const read = (file) => JSON.parse(readFileSync(new URL(`../data/${file}.json`, import.meta.url), 'utf8'));
const load = (bank, paperId) => ({
  report: read(`reports/${bank}/${paperId}`),
  questions: read(`packs/${bank}/${paperId}`).questions,
});
const hasPage = (matches, page, heading) => matches.some(({ section }) =>
  section.heading === heading && section.pages.includes(page));

test('OCR links use physical PDF pages when the publisher contents disagree', () => {
  const { report, questions } = load('cnatsportsci', 'OCR_J828_2024_JANUARY_R180');
  const first = questions.find((question) => question.question_number === '1');
  const { matches } = sectionsFor(first, report);
  assert.ok(hasPage(matches, 7, 'Question 1'));
  assert.equal(hasPage(matches, 8, 'Question 1'), false);

  const business = load('ctecbus', 'OCR_CTECBUS_2022_JANUARY_U1');
  const sectionC = business.questions.find((question) => question.question_number === '26');
  const sectionB = business.questions.find((question) => question.question_number === '25');
  assert.ok(hasPage(sectionsFor(sectionC, business.report).matches, 14, 'Section C overview'));
  assert.equal(hasPage(sectionsFor(sectionB, business.report).matches, 14, 'Section C overview'), false);
});

test('OCR History B routes match the appropriate official topic PDF', () => {
  const { report, questions } = load('gcsehist', 'OCR_J411_2025_JUNE_14');
  const crime = questions.find((q) => q.question_id.endsWith('Q01_P01'));
  const norman = questions.find((q) => q.question_id.endsWith('Q06_P01'));
  const crimeScope = sectionsFor(crime, report);
  const normanScope = sectionsFor(norman, report);
  assert.equal(crimeScope.scope, 'part');
  assert.equal(normanScope.scope, 'part');
  assert.ok(hasPage(crimeScope.matches, 5, 'Question 1 (a)'));
  assert.ok(hasPage(normanScope.matches, 6, 'Question 6 (a)'));
  assert.ok(crimeScope.matches.every(({ section }) => !section.source_url));
  assert.ok(normanScope.matches.every(({ section }) => section.source_url === report.sources[0].source_url));
  assert.equal(sectionsFor({ ...norman, route: 'CRIME' }, report).scope, 'none');
  assert.equal(sectionsFor({ ...norman, paper_id: 'OCR_J411_2024_JUNE_14' }, report).scope, 'none');
});

test('OCR specimen golden-age commentary follows its printed Question 8 prompt', () => {
  const { report, questions } = load('gcsehist', 'OCR_J411_SAMPLE_14');
  const eighth = questions.find((q) => q.question_number === '8');
  const ninth = questions.find((q) => q.question_number === '9');
  assert.equal(report.source_kind, 'sample_commentary');
  assert.ok(hasPage(sectionsFor(eighth, report).matches, 8, 'Question 8'));
  assert.equal(sectionsFor(ninth, report).scope, 'none');
});

test('OCR Chemistry keeps continued candidate responses with their exact part', () => {
  const { report, questions } = load('chem', 'OCR_H032_2025_JUNE_01');
  const matchesFor = (suffix) => sectionsFor(questions.find((q) => q.question_id.endsWith(suffix)), report).matches;
  const responsePages = (matches) => matches.flatMap(({ section }) =>
    (section.figures || []).map((figure) => figure.page));
  const matching = matchesFor('Q22_c');
  assert.ok(hasPage(matching, 26, 'Question 22 (c)'));
  assert.deepEqual(responsePages(matching), [27]);
  assert.ok(hasPage(matchesFor('Q23_a'), 27, 'Question 23 (a)'));
  assert.deepEqual(responsePages(matchesFor('Q23_a')), []);
  assert.deepEqual(responsePages(matchesFor('Q25_b')), []);
  assert.deepEqual(responsePages(matchesFor('Q25_c')), [37]);
});

test('OCR reviewed omissions identify active units without a scoped match', () => {
  for (const [bank, paperId, expectedCount] of [
    ['ctecbus', 'OCR_CTECBUS_2025_JANUARY_U2', 1],
    ['gcsehist', 'OCR_J411_SAMPLE_14', 1],
    ['gcsehist', 'OCR_J411_SAMPLE_33', 5],
    ['jpe', 'OCR_J587_2025_JUNE_P2', 9],
    ['chem', 'OCR_H032_2020_NOVEMBER_02', 1],
    ['chem', 'OCR_H432_2020_NOVEMBER_01', 11],
    ['chem', 'OCR_H432_2020_NOVEMBER_02', 19],
    ['chem', 'OCR_H432_2021_NOVEMBER_01', 9],
    ['chem', 'OCR_H432_2021_NOVEMBER_02', 20],
  ]) {
    const { report, questions } = load(bank, paperId);
    assert.equal(report.verified_undiscussed_question_ids.length, expectedCount);
    const scoredChildren = bank === 'jpe' ? read('packs/jpe-scored-parts').questions.filter(q => q.paper_id === paperId) : [];
    const units = [...questions, ...scoredChildren];
    for (const id of report.verified_undiscussed_question_ids) {
      const question = units.find((q) => q.question_id === id);
      assert.ok(question);
      assert.equal(sectionsFor(question, report).scope, 'none');
    }
  }
});

test('OCR Chemistry links an explicit part discussed under an adjacent heading', () => {
  const { report, questions } = load('chem', 'OCR_H032_2018_JUNE_01');
  const question = questions.find((q) => q.question_id.endsWith('Q25_a_ii'));
  const { matches, scope } = sectionsFor(question, report);
  assert.equal(scope, 'part');
  assert.ok(hasPage(matches, 31, 'Question 25(a)(ii)'));
  assert.equal(matches[0].section.source_heading, 'Question 25(a)(i)');
  assert.equal(hasPage(matches, 31, 'Question 25(a)(i)'), false);
});

test('OCR Chemistry distinguishes confirmed omissions from a contradictory reference', () => {
  const { report, questions } = load('chem', 'OCR_H432_2020_NOVEMBER_01');
  const find = (suffix) => questions.find((q) => q.question_id.endsWith(suffix));
  assert.equal(sectionsFor(find('Q16_a'), report).scope, 'none');
  assert.equal(report.verified_undiscussed_question_ids.includes(find('Q16_a').question_id), false);
  assert.equal(sectionsFor(find('Q16_b_i'), report).scope, 'none');
  assert.ok(report.verified_undiscussed_question_ids.includes(find('Q16_b_i').question_id));
  const { matches } = sectionsFor(find('Q20_b'), report);
  assert.deepEqual(matches.find(({ section }) => section.heading === 'Question 20(b)' && section.pages.includes(5)).section.pages,
    [5, 6]);
});

test('OCR PE split parts without published commentary stay separate from adjacent feedback', () => {
  const paperId = 'OCR_J587_2025_JUNE_P2';
  const { report } = load('jpe', paperId);
  const pack = read('packs/jpe-scored-parts');
  const unit = (suffix) => pack.questions.find((q) => q.question_id === `${paperId}_${suffix}`);
  for (const suffix of ['Q07_a', 'Q21_a', 'Q22_b']) {
    const question = unit(suffix);
    assert.ok(question);
    assert.equal(sectionsFor(question, report).scope, 'none');
    assert.equal(reportScopeReviewedFor(question, report), true);
  }
  assert.ok(hasPage(sectionsFor(unit('Q07_b'), report).matches, 6, 'Question 7 (b)'));
  assert.ok(hasPage(sectionsFor(unit('Q21_b'), report).matches, 10, 'Question 21 (b)'));
  assert.ok(hasPage(sectionsFor(unit('Q22_a_i'), report).matches, 12, 'Question 22 (a) (i) and (ii)'));
});
