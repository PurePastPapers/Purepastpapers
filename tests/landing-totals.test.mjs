import assert from 'node:assert/strict';
import test from 'node:test';
import { landingTotals } from '../tools/perf/landing-totals.mjs';
import { publishedFilter } from '../tools/perf/assets-ignore.mjs';
import { testEntries, testPool } from '../js/engine/practice-modes.js';

const paper = { paper_type: 'real_past_paper', paper_id: 'ONE', year: 2024 };
const question = (id, overrides = {}) => ({
  question_id: id, paper_id: 'ONE', source_type: 'real_past_paper', marks: 2,
  content: { question_html: 'Prompt', mark_scheme_html: 'Scheme' }, ...overrides,
});
const result = entries => ({ entries, modes: ['individual'] });
const bundle = { subject: { subject: 'Mathematics' }, papers: [paper] };

test('one subject across levels and boards, distinct active leaves and accessible past sittings', () => {
  const totals = landingTotals(() => true);
  totals.add({ ...bundle, papers: [
    paper, // no questions or PDF
    { ...paper, is_official_sample: true, full_paper_pdf_url: 'https://board.test/example.pdf' },
    { ...paper, paper_type: 'predicted_paper', full_paper_pdf_url: 'https://board.test/ai.pdf' },
    { ...paper, resources_only: true, full_paper_pdf_url: 'https://board.test/two.pdf' },
    { ...paper, paper_id: 'ALT', full_paper_pdf_url: 'https://board.test/two.pdf#page=2' },
  ] }, ['a', 'b'], result([]));
  totals.add({ subject: { subject: 'Mathematics (A)', board: 'Other' }, papers: [] }, ['b', 'c'], result([]));
  assert.deepEqual(totals.read(), { subjects: 1, papers: 1, spec_points: 3, questions: 0 });
});

test('linked branches, re-imported regions and set-text variants only count a scored prompt once', () => {
  const totals = landingTotals(() => true);
  const provenance = { question_source_sha256: 'abc', source_regions: [{ page: 1, bbox: [0, 1, 2, 3] }] };
  const a = question('A', { provenance });
  const content = { question_image_url: 'assets/drama/ONE/q3.webp' };
  totals.add(bundle, [], result([
    { parts: [a, question('B')] }, { parts: [a, question('C')] },
    question('D', { content }), question('E', { content }),
  ]));
  totals.add({ ...bundle, papers: [{ ...paper, paper_id: 'REIMPORT' }] }, [],
    result([question('NEW', { paper_id: 'REIMPORT', provenance })]));
  assert.deepEqual(totals.read(), { subjects: 1, papers: 1, spec_points: 0, questions: 4 });
});

test('held images, unavailable schemes, missing stimuli and non-browseable modes stay out', () => {
  const totals = landingTotals(publishedFilter('/data/exam-assets/ONE.json'));
  const questions = [question('A', { context: { required_stimulus_unavailable: true } }),
    question('B', { marks: 0 }), question('C', { content: { question_html: 'No scheme' } }),
    question('D', { context: { stem_image_url: 'assets/exam/ONE/stem.webp' } })];
  const pool = testPool(questions, new Map([['ONE', paper]]));
  totals.add(bundle, [], result(testEntries(pool, pool, new Map(pool.map(q => [q.question_id, q])))));
  totals.add(bundle, [], { modes: [], entries: [question('E')] });
  assert.equal(totals.read().questions, 0);
  assert.equal(totals.read().papers, 0);
});
