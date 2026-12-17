import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

const load = path => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url)));
const { papers } = load('reports/index.json');

function checkPaper(bank, paperId, expectedPages) {
  const paper = load(`packs/${bank}/${paperId}.json`);
  const report = load(`reports/${papers[paperId].file}`);
  assert.equal(report.source_url, paper.papers[0].examiner_report_url);
  assert.equal(report.coverage_status, 'page_only');
  assert.equal(paper.questions.length, expectedPages.length);
  paper.questions.forEach((question, index) => {
    const { matches } = sectionsFor(question, report);
    assert.equal(matches.length, 1, question.question_id);
    // The board comments on the parent answer, with no separate SPaG heading.
    const spag = /^EDUQAS_C11[12]QS_.*_3_Q03_P24$/.test(question.question_id);
    if (spag) assert.match(question.part_label, / SPaG$/);
    assert.equal(matches[0].relation, spag ? 'parent' : question.part_label ? 'own' : 'whole', question.question_id);
    assert.deepEqual(matches[0].section.pages, expectedPages[index], question.question_id);
    assert.deepEqual(matches[0].section.paras, [], question.question_id);
  });
}

test('OCR Geography B opens the official page for each part and includes continuation feedback', () => {
  checkPaper('ocrgcsegeogb', 'OCR_J384_2022_JUNE_03',
    [[5], [5], [5], [6], [6, 7], [7], [8], [9], [10], [11], [11], [11], [12], [13]]);
});

test('Eduqas fieldwork report links stay inside their own component and part', () => {
  checkPaper('eqgeoga', 'EDUQAS_C111QS_2019_SUMMER_3',
    [[8], [8], [8], [8], [9], [9], [9], [9], [9], [9], [9], [9], [10], [10], [10], [10], [10], [10], [10, 11], [11], [11], [11], [11], [11]]);
  checkPaper('eqgeogb', 'EDUQAS_C112QS_2018_SUMMER_3',
    [[15], [15], [15], [15, 16], [16], [16], [16], [17], [17], [17], [17], [17], [17], [17], [17], [17], [18], [18], [18], [18], [18], [18], [18, 19], [18, 19]]);
});
