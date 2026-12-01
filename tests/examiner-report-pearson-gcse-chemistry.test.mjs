import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

const read = (path) => JSON.parse(readFileSync(new URL(`../data/${path}.json`, import.meta.url), 'utf8'));

function openPaper(paperId) {
  const report = read(`reports/gcsechem/${paperId}`);
  const { questions } = read(`packs/gcsechem/${paperId}`);
  function question(suffix) {
    const match = questions.find(({ question_id }) => question_id.endsWith(suffix));
    assert.ok(match, suffix);
    return match;
  }
  return { report, questions, question };
}

test('Chemistry 2020 Paper 1H links unlabelled prose to its printed part', () => {
  const { report, question } = openPaper('EDX_1CH0_2020_NOVEMBER_1H');
  for (const [suffix, heading, pages] of [
    ['Q04_U05', 'Question 4(b)(iii)', [4]],
    ['Q06_U03', 'Question 6(b)(ii)', [4]],
    ['Q06_U04', 'Question 6(c)', [4, 5]],
    ['Q08_U05', 'Question 8(c)', [5]],
    ['Q09_U01', 'Question 9(a)(i)', [5, 6]],
    ['Q10_U05', 'Question 10(b)(ii)', [6]],
  ]) {
    const { scope, matches } = sectionsFor(question(suffix), report);
    assert.equal(scope, 'part');
    assert.equal(matches.length, 1);
    assert.equal(matches[0].section.heading, heading);
    assert.deepEqual(matches[0].section.pages, pages);
  }
  assert.equal(sectionsFor(question('Q02_U02'), report).scope, 'none');
  assert.ok(reportScopeReviewedFor(question('Q02_U02'), report));
});

test('Chemistry 2021 Paper 2H limits links to its own feedback', () => {
  const { report, question } = openPaper('EDX_1CH0_2021_NOVEMBER_2H');
  assert.equal(report.source_pages, 11);
  assert.ok(report.sections.every(({ pages }) => pages.every((page) => page <= 8)));
  assert.equal(sectionsFor(question('Q08_U01'), report).scope, 'none');
  assert.ok(reportScopeReviewedFor(question('Q08_U01'), report));
  const sucrose = sectionsFor(question('Q10_U06'), report);
  assert.equal(sucrose.scope, 'part');
  assert.deepEqual(sucrose.matches[0].section.pages, [8]);
});

test('reviewed Chemistry omissions match the PDF evidence and have no scoped links', () => {
  const { papers } = read('imports/reports/pearson-gcse-stem-page-review');
  for (const [paperId, evidence] of Object.entries(papers)) {
    if (!paperId.startsWith('EDX_1CH0_') || !evidence.verified_undiscussed_question_ids) continue;
    const { report, questions } = openPaper(paperId);
    assert.equal(report.source_sha256, evidence.source_sha256);
    assert.equal(report.source_pages, evidence.source_pages);
    assert.deepEqual(report.verified_undiscussed_question_ids, evidence.verified_undiscussed_question_ids);
    assert.deepEqual(
      questions.filter((question) => sectionsFor(question, report).scope === 'none').map(({ question_id }) => question_id),
      report.verified_undiscussed_question_ids,
      paperId,
    );
  }
});
