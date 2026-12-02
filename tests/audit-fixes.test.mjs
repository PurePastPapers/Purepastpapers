// Regression checks for fixes from the 28 November 2026 site audit.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildTest, minutesOf } from '../js/engine/test-builder.js';

test('a short custom test never holds more work than its clock', () => {
  // Questions of 1 to 3 minutes: before the fix a 5-minute test could take 7 minutes of work.
  const bank = Array.from({ length: 40 }, (_, index) => ({
    question_id: `Q${index}`,
    difficulty: ['easy', 'medium', 'hard'][index % 3],
    marks: 1 + (index % 3),
    estimated_minutes: 1 + (index % 3),
    primary_spec_points: [`P${index % 6}`],
  }));
  for (const minutes of [5, 10, 15]) {
    for (let seed = 1; seed <= 20; seed++) {
      const built = buildTest(bank, { minutes, difficulty: 'mixed', seed });
      const work = built.questions.reduce((sum, question) => sum + minutesOf(question), 0);
      assert.ok(work <= built.time_limit_minutes, `${minutes} min, seed ${seed}: ${work} minutes of work`);
      assert.equal(built.time_limit_minutes, minutes);
    }
  }
});

test('a question too long for the shortest setting gets a clock that fits it', () => {
  const essay = { question_id: 'ESSAY', difficulty: 'hard', marks: 25, estimated_minutes: 30, primary_spec_points: ['P1'] };
  const built = buildTest([essay], { minutes: 5, difficulty: 'mixed', seed: 1 });
  assert.deepEqual(built.question_ids, ['ESSAY']);
  assert.equal(built.time_limit_minutes, 30);
});

test('a failed examiner report catalogue is retried, not cached as "no comments"', async () => {
  const realFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => {
    calls++;
    if (calls === 1) throw new Error('offline');
    return { ok: true, json: async () => ({ papers: {} }) };
  };
  try {
    const { loadReport, loadReportIndex } = await import('../js/data/examiner-reports.js');
    const paper = { paper_id: 'X_PAPER', subject_id: 'X' };
    await assert.rejects(loadReport(paper), /could not load/, 'a failed catalogue is an error, not a verified absence');
    const index = await loadReportIndex();
    assert.equal(calls, 2, 'the catalogue is fetched again after a failure');
    assert.equal(index.failed, undefined);
    assert.equal(await loadReport(paper), null, 'once loaded, a paper with no report reads as no report');
  } finally {
    globalThis.fetch = realFetch;
  }
});

test('an archived paper overview identifies its source and only claims reproduced content when shown', async () => {
  const { reportPanel } = await import('../js/data/examiner-reports.js');
  const paper = { paper_id: 'OVERVIEW', subject_id: 'OCR_GCSE_PE_J587', board: 'OCR' };
  const report = {
    paper_id: paper.paper_id,
    source_url: 'https://archive.example/report.pdf',
    source_host: 'public_archive',
    coverage_status: 'general_only',
    sections: [],
    general: { pages: [3, 4, 5, 6], paras: [] },
  };
  const panel = {
    key: 'archived-overview',
    units: [{ question_id: 'OVERVIEW_Q1', paper_id: paper.paper_id, question_number: '1' }],
    paper,
    verifiedReport: report,
  };
  const linked = String(reportPanel(panel));
  assert.match(linked, /general feedback on the paper/);
  assert.match(linked, /From the archived OCR/);
  assert.match(linked, /https:\/\/archive\.example\/report\.pdf#page=3/);
  assert.doesNotMatch(linked, /reproduced as printed/);

  const inline = String(reportPanel({
    ...panel,
    key: 'archived-inline-overview',
    verifiedReport: { ...report, general: { ...report.general, paras: [{ k: 'p', t: 'Published overview text.' }] } },
  }));
  assert.match(inline, /Published overview text\./);
  assert.match(inline, /reproduced as printed/);
});
