import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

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
