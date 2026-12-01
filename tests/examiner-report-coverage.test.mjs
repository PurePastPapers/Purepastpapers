import assert from 'node:assert/strict';
import { test } from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { isOfficialSample, unitCoverage } from '../tools/reports/coverage.mjs';

const paper = 'PAPER';
const question = { question_id: 'Q2a', paper_id: paper, question_number: '2', part_label: '(a)', section: 'A' };
const url = 'https://publisher.example/report.pdf';
const comment = [{ t: 'Published examiner comment.' }];
const entry = (id, targets, paras = comment) => ({ id, targets, paras, pages: [4] });
const report = (sections, coverage_status = 'integrated', general = null) =>
  ({ paper_id: paper, sections, coverage_status, general, source_url: url, source_pages: 6 });
const assess = (unit, document, source = url, evidence = null, status = 'verified_published') =>
  unitCoverage(unit, document, sectionsFor(unit, document), source, evidence, status);

test('strongest inline scope ignores a more specific link-only match', () => {
  const result = assess(question, report([
    entry('page', [{ q: '2', part: '(a)' }], []),
    entry('whole', [{ q: '2' }]),
    entry('section', [{ section: 'A' }]),
  ]));
  assert.equal(result.kind, 'question_inline');
  assert.deepEqual(result.inline_scopes, ['section_inline', 'question_inline']);
  assert.deepEqual(result.pages, [4]);
});

test('whole-question feedback is exact on an unsplit card and broader on a split card', () => {
  const document = report([entry('whole', [{ q: '2' }])]);
  assert.equal(assess({ ...question, part_label: '' }, document).kind, 'exact_inline');
  assert.equal(assess(question, document).kind, 'question_inline');
  const shared = report([entry('shared', [{ q: '2', part: '(a)' }, { q: '2', part: '(b)' }])]);
  assert.equal(assess(question, shared).kind, 'shared_inline');
});

test('unmatched page-only scope remains unresolved unless source review establishes absence', () => {
  const document = report([entry('page', [{ q: '3' }], [])], 'page_only');
  assert.deepEqual(assess(question, document), { kind: 'full_pdf', unresolved_match: true });
  assert.deepEqual(assess(question, document, url, { verified_undiscussed_question_ids: ['Q2a'] }),
    { kind: 'unmentioned', no_question_comment: true });
  assert.deepEqual(assess(question, { ...document, verified_undiscussed_question_ids: ['Q2a'] }),
    { kind: 'unmentioned', no_question_comment: true });
  const matched = report([entry('page', [{ q: '2', part: '(a)' }], [])], 'page_only');
  assert.deepEqual(assess(question, matched), { kind: 'targeted_page', pages: [4] });
});

test('paper overviews and the absence of scoped commentary can coexist', () => {
  const document = report([], 'general_only', { paras: comment });
  assert.deepEqual(assess(question, document), { kind: 'paper_inline', no_question_comment: true });
});

test('secondary source pages use the secondary PDF bounds', () => {
  const secondary = 'https://publisher.example/second-report.pdf';
  const section = { ...entry('page', [{ q: '2' }], []), source_url: secondary, pages: [8] };
  const document = report([section], 'page_only');
  assert.equal(assess(question, document).kind, 'full_pdf');
  document.sources = [{ source_url: secondary, source_pages: 10 }];
  assert.deepEqual(assess(question, document), {
    kind: 'targeted_page', secondary_page_links: [{ source_url: secondary, pages: [8] }],
  });
});

test('publisher-confirmed non-publication differs from unsuccessful searches', () => {
  assert.deepEqual(assess(question, null, null, null, 'verified_unpublished'), { kind: 'verified_unpublished' });
  assert.deepEqual(assess(question, null, null, null, 'searched_not_found'), { kind: 'availability_unverified' });
  assert.deepEqual(assess(question, null, null, null, 'verified_published'), { kind: 'published_unintegrated' });
});

test('official specimens are counted separately from administered papers and hidden demos', () => {
  assert.equal(isOfficialSample({ paper_id: 'AQA_8062_SAM1_13' }), true);
  assert.equal(isOfficialSample({ paper_id: 'EDX_9MA0_2025_JUNE_03', series: 'June' }), false);
  assert.equal(isOfficialSample({ paper_id: 'DEMO_SAMPLE', is_sample: true }), false);
});
