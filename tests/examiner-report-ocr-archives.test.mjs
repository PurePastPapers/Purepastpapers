import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

const data = (path) => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url), 'utf8'));
const index = data('reports/index.json');
const publisherSummary = 'https://www.ocr.org.uk/Images/514637-examiner-comment-summary.pdf';

function fixture(qualification, component, year = 2017) {
  const paperId = `OCR_${qualification}_${year}_JUNE_${component}`;
  const entry = index.papers[paperId];
  const report = data(`reports/${entry.file}`);
  const pack = data(`packs/chem/${paperId}.json`);
  return { paperId, entry, report, unit: (label) => pack.questions.find(q => q.question_id === `${paperId}_${label}`) };
}

test('OCR June 2017 archive sources reconcile each of the five component identities and preserve the publisher summary', () => {
  for (const [qualification, component, page, part, expected] of [
    ['H032', '01', 6, 'Q22_b', [8, 9]],
    ['H032', '02', 12, 'Q02_W', [13]],
    ['H432', '01', 6, 'Q20_a', [6, 9]],
    ['H432', '02', 11, 'Q17_c_ii', [15, 16]],
    ['H432', '03', 19, 'Q05_a_ii', [23, 24]],
  ]) {
    const { paperId, entry, report, unit } = fixture(qualification, component);
    assert.equal(entry.source_url, report.source_url, paperId);
    assert.equal(report.source_host, 'public_archive');
    assert.equal(entry.source_host, report.source_host);
    assert.equal(report.source_kind, 'examiner_report');
    assert.equal(report.publisher_summary_url, qualification === 'H432' ? publisherSummary : undefined);
    assert.equal(entry.publisher_summary_url, report.publisher_summary_url);
    assert.deepEqual(report.general.pages, [page]);
    assert.ok(report.sections.every(section => !section.paras.length && !section.figures.length));
    const matches = sectionsFor(unit(part), report).matches;
    assert.deepEqual(matches.flatMap(({ section }) => section.pages), expected, paperId);
  }
});

test('OCR archive corrections use the booklet part and only mark verified omissions as undiscussed', () => {
  const paper2 = fixture('H432', '02');
  for (const [part, heading, page] of [
    ['Q16_d_ii', 'Question 16(d)(ii)', 14],
    ['Q16_d_iii', 'Question 16(d)(iii)', 14],
    ['Q16_d_iv', 'Question 16(d)(iv)', 14],
    ['Q18_a_iv', 'Question 18(a)(iv)', 16],
  ]) {
    const { matches } = sectionsFor(paper2.unit(part), paper2.report);
    assert.equal(matches.length, 1);
    assert.equal(matches[0].relation, 'own');
    assert.equal(matches[0].section.heading, heading);
    assert.deepEqual(matches[0].section.pages, [page]);
  }
  const paper1 = fixture('H432', '01');
  assert.equal(reportScopeReviewedFor(paper1.unit('Q01_W'), paper1.report), true);
  assert.equal(sectionsFor(paper1.unit('Q01_W'), paper1.report).scope, 'none');
  const [shared] = sectionsFor(paper1.unit('Q02_W'), paper1.report).matches;
  assert.deepEqual(shared.section.targets.map(target => target.q), ['2', '3', '5']);
});


test('OCR June 2016 AS archive preserves grouped MCQ feedback and source-verified part labels', () => {
  const breadth = fixture('H032', '01', 2016);
  const depth = fixture('H032', '02', 2016);
  assert.equal(breadth.report.source_url, depth.report.source_url);
  assert.deepEqual(breadth.report.general.pages, [4]);
  assert.deepEqual(depth.report.general.pages, [8]);
  const grouped = sectionsFor(breadth.unit('Q03_W'), breadth.report).matches;
  assert.equal(grouped.length, 2);
  assert.equal(grouped[0].section.targets.length, 6);
  assert.equal(grouped[1].section.targets.length, 1);
  assert.deepEqual(sectionsFor(breadth.unit('Q22_d'), breadth.report).matches[0].section.pages, [5, 6]);
  for (const [id, heading, page] of [['Q01_b_i', 'Question 1(b)(i)', 8], ['Q03_a_i', 'Question 3(a)(i)', 9]]) {
    const { matches } = sectionsFor(depth.unit(id), depth.report);
    assert.equal(matches.length, 1);
    assert.equal(matches[0].relation, 'own');
    assert.equal(matches[0].section.heading, heading);
    assert.deepEqual(matches[0].section.pages, [page]);
  }
});
