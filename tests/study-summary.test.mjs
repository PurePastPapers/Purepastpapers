import assert from 'node:assert/strict';
import test from 'node:test';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { activitySummary, studyRange, topicScores } from '../js/engine/study-summary.js';

test('retakes, saved work and late marks use the same question identities and latest-mark rules as the Data Hub', () => {
  const timestamp = '2026-04-13T18:00:00Z';
  const rows = [
    { question_id: '1a', timestamp, in_activity_period: true, in_mark_period: true, marks_awarded: 1, max_marks: 4 },
    { question_id: '1a', timestamp, in_activity_period: true, in_mark_period: true, marks_awarded: 3, max_marks: 4 },
    { question_id: '1b', timestamp, in_activity_period: true, in_mark_period: false, waiting: true },
    { question_id: '2', timestamp, in_activity_period: false, in_mark_period: true, marks_awarded: 0, max_marks: 2 },
  ];
  const activity = activitySummary(rows);
  assert.equal(activity.distinct, 2);
  assert.equal(activity.answered.length, 3);
  assert.equal(activity.marked, 2);
  assert.equal(activity.waiting, 1);
  assert.deepEqual(activity.latestScore, { count: 2, awarded: 3, max: 6, percentage: 50 });
  assert.deepEqual(activity.allScore, { count: 3, awarded: 4, max: 10, percentage: 40 });
});

test('cross-topic marks give each primary topic one contribution per question', () => {
  const index = createSpecIndex();
  index.add({ subject_id: 'example', sections: [{ id: 's', topics: [
    { id: 'a', points: [{ id: 'p1' }, { id: 'p2' }] },
    { id: 'b', points: [{ id: 'p3' }] },
    { id: 'c', points: [{ id: 'p4' }] },
  ] }] });
  const latest = activitySummary([{
    question_id: 'q', timestamp: '2026-04-13T18:00:00Z', in_mark_period: true, marks_awarded: 1, max_marks: 4,
  }]).latest;
  const scores = topicScores([{
    subject: { subject_id: 'example' },
    questionsById: new Map([['q', { primary_spec_points: ['p1', 'p2', 'p3'], crossover_spec_points: ['p4'] }]]),
  }], latest, index);
  assert.deepEqual(scores.map(score => [score.topic.id, score.count, score.dropped]), [['a', 1, 3], ['b', 1, 3]]);
});

test('date shortcuts use London calendar days across daylight saving', () => {
  const midnightInLondon = new Date('2026-06-30T23:00:00Z');
  assert.deepEqual(studyRange(7, midnightInLondon), { from: '2026-06-25', to: '2026-07-01' });
  assert.deepEqual(studyRange('month', midnightInLondon), { from: '2026-07-01', to: '2026-07-01' });
});

test('spec points, lost marks and last-practised dates follow the latest-mark rules', async () => {
  const { lastPractised, lostMarks, questionLookup, specPointScores } = await import('../js/engine/study-summary.js');
  const index = createSpecIndex();
  index.add({ subject_id: 'S', sections: [{ id: 'sec', title: 'Algebra and number', topics: [
    { id: 'T', code: '2', title: 'Algebra', points: [{ id: 'P1', code: '2.1', title: 'Indices' }, { id: 'P2', code: '2.2', title: 'Surds' }] },
  ] }] });
  const questions = questionLookup([{ questionsById: new Map([
    ['q1', { primary_spec_points: ['P1'] }],
    ['q2', { primary_spec_points: ['P1', 'P2'] }],
    ['q3', { primary_spec_points: ['P2'] }],
  ]) }]);
  const row = (question_id, awarded, max, at) => ({
    question_id, subject_id: 'S', timestamp: at, activity_at: at, in_activity_period: true, in_mark_period: true,
    marks_awarded: awarded, max_marks: max,
  });
  const latest = activitySummary([
    row('q1', 0, 4, '2026-11-01T10:00:00Z'), row('q1', 4, 4, '2026-11-20T10:00:00Z'),
    row('q2', 1, 3, '2026-11-10T10:00:00Z'), row('q3', 0, 2, '2026-11-15T10:00:00Z'),
  ]).latest;

  assert.deepEqual(specPointScores(latest, questions, index).map(p => [p.id, p.count, p.awarded, p.max, p.dropped, p.subject_id]),
    [['P2', 2, 1, 5, 4, 'S'], ['P1', 2, 5, 7, 2, 'S']]);
  // q1 was retaken to full marks, so only q2 and q3 remain; equal drops list the newer mark first.
  assert.deepEqual(lostMarks(latest).map(r => [r.question_id, r.dropped]), [['q3', 2], ['q2', 2]]);

  const last = lastPractised([
    row('q1', 4, 4, '2026-11-20T10:00:00Z'), row('q3', 0, 2, '2026-11-15T10:00:00Z'),
    { question_id: 'q2', activity_at: '2026-11-25T09:00:00Z', waiting: true },
    { question_id: 'unknown', activity_at: '2026-11-28T09:00:00Z' },
  ], questions, index);
  assert.equal(last.get('P1'), '2026-11-25T09:00:00.000Z');
  assert.equal(last.get('P2'), '2026-11-25T09:00:00.000Z');
  assert.equal(last.get('T'), '2026-11-25T09:00:00.000Z');
  assert.equal(last.get('sec'), '2026-11-25T09:00:00.000Z');
  assert.equal(last.size, 4);
});

test('summary text includes every row, keeps one line per row and says when a table is empty', async () => {
  const { summaryText } = await import('../js/engine/study-summary.js');
  const rows = Array.from({ length: 45 }, (_, i) => [`Q${i + 1}`, 'Maths | GCSE', `${i}/4`]);
  const text = summaryText({
    lines: ['# Summary'],
    tables: [
      { title: 'Attempts', headers: ['Question', 'Subject', 'Marks'], rows, empty: 'None.' },
      { title: 'Papers', headers: ['Paper'], rows: [], empty: 'No papers in this period.' },
      { title: 'One', headers: ['A'], rows: [['line\nbreak', null]], empty: '' },
    ],
    footer: ['## Flashcards', 'Due: 3.'],
  });
  assert.match(text, /## Attempts \(45 rows\)\nQuestion \| Subject \| Marks\nQ1 \| Maths \/ GCSE \| 0\/4\n/);
  assert.match(text, /\nQ45 \| Maths \/ GCSE \| 44\/4\n/);
  assert.match(text, /## Papers \(0 rows\)\nNo papers in this period\.\n/);
  assert.match(text, /## One \(1 row\)\nA\nline break \| —\n/);
  assert.ok(text.endsWith('## Flashcards\nDue: 3.\n'));
});

test('"All time" asks for the longest range the summary RPC accepts', () => {
  // public.private_study_summary refuses p_to - p_from > 365 days.
  for (const now of [new Date('2026-11-30T12:00:00Z'), new Date('2028-02-29T23:30:00Z'), new Date('2027-03-28T00:30:00Z')]) {
    const { from, to } = studyRange(366, now);
    assert.equal((Date.parse(to) - Date.parse(from)) / 86_400_000, 365);
  }
});
