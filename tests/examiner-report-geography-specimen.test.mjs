import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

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
