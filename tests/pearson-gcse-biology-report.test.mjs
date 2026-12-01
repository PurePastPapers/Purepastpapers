import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

function fixtures(paperSuffix, specification = '1BI0') {
  const paperId = `EDX_${specification}_${paperSuffix}`;
  const read = (kind) => JSON.parse(readFileSync(new URL(`../data/${kind}/gcsebio/${paperId}.json`, import.meta.url)));
  const report = read('reports');
  const { questions } = read('packs');
  const unit = (suffix) => {
    const question = questions.find(({ question_id }) => question_id === `${paperId}_${suffix}`);
    assert.ok(question, suffix);
    return question;
  };
  const pages = (suffix) => sectionsFor(unit(suffix), report).matches.flatMap(({ section }) => section.pages);
  return { report, unit, pages };
}

test('the Higher Biology November 2020 report distinguishes duplicate and shared labels', () => {
  const { report, unit, pages } = fixtures('2020_NOVEMBER_2H');
  assert.deepEqual(pages('Q01_U05'), [3]);
  assert.deepEqual(pages('Q02_U05'), [3]);
  assert.deepEqual(pages('Q05_U03'), [4]);
  assert.deepEqual(pages('Q05_U04'), [4]);
  assert.deepEqual(pages('Q01_U01'), []);
  assert.ok(reportScopeReviewedFor(unit('Q01_U01'), report));
});

test('the Higher Biology November 2021 report scopes the question navigation label to its discussed parts', () => {
  const { report, unit, pages } = fixtures('2021_NOVEMBER_2H');
  assert.deepEqual(pages('Q01_U02'), [3]);
  assert.deepEqual(pages('Q01_U04'), [3]);
  assert.deepEqual(pages('Q01_U01'), []);
  assert.ok(reportScopeReviewedFor(unit('Q01_U01'), report));
  assert.deepEqual(pages('Q05_U02'), [4]);
  assert.deepEqual(pages('Q05_U03'), [5]);
});

test('the Foundation Biology June 2023 report assigns the shared graph response to the correct question', () => {
  const { pages } = fixtures('2023_JUNE_2F');
  assert.deepEqual(pages('Q05_U04'), [31]);
  assert.deepEqual(pages('Q06_U02'), [32, 33]);
  assert.deepEqual(pages('Q06_U03'), [32, 33]);
});

test('the Combined Science Biology introductions link parent and exact parts at their stated scope', () => {
  const parent = fixtures('2024_JUNE_1BF', '1SC0');
  assert.equal(sectionsFor(parent.unit('Q05_U02'), parent.report).scope, 'parent_part');
  assert.deepEqual(parent.pages('Q05_U02'), [3]);

  const exact = fixtures('2025_JUNE_1BF', '1SC0');
  assert.equal(sectionsFor(exact.unit('Q04_U02'), exact.report).scope, 'part');
  assert.deepEqual(exact.pages('Q04_U02'), [3]);
  assert.deepEqual(exact.pages('Q04_U01'), []);
  assert.ok(reportScopeReviewedFor(exact.unit('Q04_U01'), exact.report));
});
