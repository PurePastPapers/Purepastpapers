import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { groupSections, reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';

const read = (file) => JSON.parse(readFileSync(new URL(`../data/${file}`, import.meta.url), 'utf8'));
const index = read('reports/index.json');
const audit = read('imports/reports/ocr-source-audit.json');
const overlay = read('packs/jpe-scored-parts.json');

function fixture(paperId) {
  const entry = index.papers[paperId];
  const report = read(`reports/${entry.file}`);
  const numbered = read(`packs/jpe/${paperId}.json`);
  const units = new Map([...numbered.questions, ...overlay.questions.filter(unit => unit.paper_id === paperId)]
    .map(unit => [unit.question_id, unit]));
  return { entry, report, unit: (label) => units.get(`${paperId}_Q${label}`) };
}

test('June archive references reconcile with the index, exact printed parts and PDF continuation pages', () => {
  const counts = [26, 20, 29, 34];
  const pairs = [[2018, 1], [2018, 2], [2019, 1], [2019, 2]];
  for (const [i, [year, component]] of pairs.entries()) {
    const paperId = `OCR_J587_${year}_JUNE_P${component}`;
    const { entry, report } = fixture(paperId);
    const evidence = audit.papers[paperId];
    assert.equal(entry.source_host, 'public_archive');
    assert.equal(report.source_host, entry.source_host);
    assert.equal(report.source_url, entry.source_url);
    assert.equal(report.source_sha256, evidence.source_sha256);
    assert.equal(report.source_pages, evidence.source_pages);
    assert.equal(report.coverage_status, 'page_only');
    assert.deepEqual(report.general.pages, [4]);
    assert.equal(report.sections.length, counts[i]);
  }
  const paper = fixture('OCR_J587_2018_JUNE_P1');
  const [q22b] = sectionsFor(paper.unit('22_b'), paper.report).matches.filter(match => match.relation === 'own');
  assert.equal(q22b.section.heading, 'Question 22(b)');
  assert.deepEqual(q22b.section.pages, [18, 19, 20, 21]);
  assert.deepEqual(q22b.section.figures, [{ kind: 'candidate_response', pages: [19, 20, 21] }]);
  const [q22a] = sectionsFor(paper.unit('22_a'), paper.report).matches.filter(match => match.relation === 'own');
  assert.deepEqual(q22a.section.pages, [16, 17]);
});

test('shared report headings reach both scored children without borrowing a sibling comment', () => {
  const { report, unit } = fixture('OCR_J587_2019_JUNE_P1');
  const first = unit('10_i');
  const second = unit('10_ii');
  const group = groupSections([first, second], report);
  const [one] = group.perPart.get(first.question_id).matches;
  const [two] = group.perPart.get(second.question_id).matches;
  assert.equal(one.section, two.section);
  assert.equal(two.firstShownWith, first.question_id);
  assert.equal(one.section.heading, 'Question 10 (i) and (ii)');
  assert.deepEqual(one.section.targets.map(target => target.part), ['(i)', '(ii)']);
  assert.deepEqual(one.section.pages, [8]);
  assert.equal(sectionsFor(unit('18_a'), report).scope, 'part');
  assert.equal(sectionsFor(unit('18_b'), report).scope, 'section');
  assert.equal(reportScopeReviewedFor(unit('18_b'), report), true);
});

test('Autumn 2020 preserves two component-specific overviews and November 2021 remains unverified', () => {
  for (const component of [1, 2]) {
    const paperId = `OCR_J587_2020_AUTUMN_P${component}`;
    const { entry, report, unit } = fixture(paperId);
    assert.equal(entry.source_host, 'public_archive');
    assert.match(entry.source_url, new RegExp(`/65090${component}-examiners-report-`));
    assert.equal(report.coverage_status, 'general_only');
    assert.equal(entry.sections, 0);
    assert.deepEqual(report.sections, []);
    assert.deepEqual(report.general.pages, [3, 4, 5, 6]);
    assert.equal(sectionsFor(unit('03'), report).scope, 'none');
    const unavailableId = `OCR_J587_2021_AUTUMN_P${component}`;
    assert.equal(index.papers[unavailableId], undefined);
    assert.equal(audit.papers[unavailableId].status, 'not_found');
  }
});
