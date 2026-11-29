import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { buildReport } from '../tools/study-summary/report.mjs';

const row = (question_id, awarded, max, at = '2026-11-28T16:00:00Z', subject_id = 'S') => ({
  question_id, subject_id, timestamp: at, activity_at: at, in_activity_period: true, in_mark_period: true,
  marks_awarded: awarded, max_marks: max,
});
const summary = (activity, extra = {}) => ({
  asOf: '2026-11-29T15:00:00Z', progressUpdatedAt: '2026-11-28T16:05:00Z', enrolled: ['S', 'QUIET'],
  activity, results: [], flashcards: { reviews: 4, due: 12 }, ...extra,
});

test('ranks topics by marks dropped on the latest mark and links to Practice', () => {
  const index = createSpecIndex();
  index.add({ subject_id: 'S', sections: [{ id: 'sec', title: 'Section', topics: [
    { id: 'T_ALG', code: '2', title: 'Algebra', points: [{ id: 'P1' }] },
    { id: 'T_GEO', code: '4', title: 'Geometry', points: [{ id: 'P2' }] },
    { id: 'T_NUM', code: '1', title: 'Number', points: [{ id: 'P3' }] },
  ] }] });
  const bundles = new Map([['S', {
    subject: { subject_id: 'S', level: 'GCSE', subject: 'Maths' },
    questionsById: new Map([
      ['q1', { primary_spec_points: ['P1'] }], ['q2', { primary_spec_points: ['P2'] }], ['q3', { primary_spec_points: ['P3'] }],
    ]),
  }]]);
  // q1 retaken: only the latest mark (4/5) counts. q3 has full marks, so it is not listed.
  const month = summary([row('q1', 0, 5, '2026-11-20T10:00:00Z'), row('q1', 4, 5), row('q2', 1, 6), row('q3', 3, 3)]);
  const week = summary([row('q1', 4, 5), row('q2', 1, 6)]);
  const report = buildReport({ week, month, bundles, specIndex: index });

  assert.deepEqual(report.topics.map((topic) => [topic.topic, topic.dropped]), [['4 Geometry', 5], ['2 Algebra', 1]]);
  assert.equal(report.topics[0].url, 'https://purepastpapers.com/#/practice?subject=S&topic=T_GEO&mode=individual');
  assert.match(report.text, /Last 7 days: 2 answers to 2 questions/);
  assert.match(report.text, /Flashcards: 12 due now, 4 reviewed/);
  assert.match(report.text, /no practice in 30 days: QUIET/);
});

test('says so plainly when there are no marks yet', () => {
  const report = buildReport({ week: summary([]), month: summary([]), bundles: new Map(), specIndex: createSpecIndex() });
  assert.deepEqual(report.topics, []);
  assert.match(report.text, /None yet/);
});

test('the daily script reads saved summaries against the real GCSE Maths bank', () => {
  const subject = 'EDX_GCSE_MATH_1MA1';
  const index = JSON.parse(readFileSync('data/packs/index.json', 'utf8')).packs.find((pack) => pack.subject_id === subject);
  const question = JSON.parse(readFileSync(join('data/packs', index.file), 'utf8')).questions
    .find((item) => item.primary_spec_points?.length && item.marks >= 2);
  const dir = mkdtempSync(join(tmpdir(), 'ppp-daily-'));
  const file = join(dir, 'summary.json');
  writeFileSync(file, JSON.stringify(summary([row(question.question_id, 0, question.marks, undefined, subject)], { enrolled: [subject] })));
  const output = execFileSync(process.execPath, ['tools/study-summary/daily.mjs', '--week', file, '--month', file, '--json'], { encoding: 'utf8' });
  assert.match(output, /GCSE Mathematics/);
  assert.match(output, new RegExp(`Dropped ${question.marks} marks over 1 questions`));
  assert.match(output, /#\/practice\?subject=EDX_GCSE_MATH_1MA1&topic=/);
});
