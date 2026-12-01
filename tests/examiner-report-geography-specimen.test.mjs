import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

const read = (path) => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url), 'utf8'));

function getPart(paperId, suffix) {
  const { questions } = read(`packs/geography/${paperId}.json`);
  const question = questions.find(({ question_id }) => question_id === `${paperId}_${suffix}`);
  assert.ok(question);
  return question;
}

const cases = [
  ['AQA_7036_SAMPLE_02', 'Q03_P04', 'Q02_P04', 'Question 03.4', [20, 21]],
  ['AQA_7037_SAMPLE_01', 'Q05_P05', 'Q05_P04', 'Question 05.5', [4, 5, 6, 7, 8, 9]],
  ['AQA_7037_SAMPLE_02', 'Q01_P04', 'Q01_P02', 'Question 01.4', [8, 10]],
];

for (const [paperId, target, neighbor, heading, pages] of cases) {
  test(`${paperId} specimen commentary preserves the published question scope`, () => {
    const report = read(`reports/geography/${paperId}.json`);
    assert.equal(report.source_kind, 'sample_commentary');
    const [{ section }] = sectionsFor(getPart(paperId, target), report).matches;
    assert.equal(section.heading, heading);
    assert.deepEqual(section.pages, pages);
    assert.deepEqual(section.paras, []);
    assert.deepEqual(sectionsFor(getPart(paperId, neighbor), report).matches, []);
    const otherPaper = paperId === 'AQA_7037_SAMPLE_02' ? 'AQA_7036_SAMPLE_02' : 'AQA_7037_SAMPLE_02';
    assert.deepEqual(sectionsFor(getPart(otherPaper, 'Q01_P04'), report).matches, []);
  });
}

test('Specimen reports distinguish scoped commentary, verified omissions and a missing source', () => {
  const { papers } = read('imports/reports/geography-specimen-source-audit.json');
  const expected = [
    ['AQA_7036_SAMPLE_02', 6, 13],
    ['AQA_7037_SAMPLE_01', 1, 24],
    ['AQA_7037_SAMPLE_02', 4, 17],
  ];
  for (const [paperId, mapped, omitted] of expected) {
    const { questions } = read(`packs/geography/${paperId}.json`);
    const report = read(`reports/geography/${paperId}.json`);
    const linked = questions.filter((question) => sectionsFor(question, report).matches.length);
    const unlinked = questions.filter((question) => !sectionsFor(question, report).matches.length);
    assert.equal(linked.length, mapped);
    assert.equal(unlinked.length, omitted);
    assert.deepEqual(report.verified_undiscussed_question_ids,
      unlinked.map(({ question_id }) => question_id));
    assert.deepEqual(papers[paperId].verified_undiscussed_question_ids,
      report.verified_undiscussed_question_ids);
    assert.ok(unlinked.every((question) => reportScopeReviewedFor(question, report)));
  }

  const missing = papers.AQA_7036_SAMPLE_01;
  assert.equal(missing.status, 'not_found');
  assert.equal(missing.active_scored_units, 30);
  assert.equal(missing.verified_undiscussed_question_ids, undefined);
});
