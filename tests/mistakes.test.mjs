import assert from 'node:assert/strict';
import { test } from 'node:test';
import { attemptRecord, isMistake, mistakeChanges, mistakesForQuestion, mistakeSummary, noteProblem } from '../js/engine/mistakes.js';
import { mergeProgressDocuments } from '../js/data/progress-merge.js';

test('under 75% is a mistake, relative to the marks available', () => {
  assert.equal(isMistake(0, 1), true);
  assert.equal(isMistake(1, 2), true);
  assert.equal(isMistake(2, 3), true);
  assert.equal(isMistake(2, 4), true);
  assert.equal(isMistake(3, 4), false);
  assert.equal(isMistake(1, 1), false);
  assert.equal(isMistake(null, 4), false, 'an unmarked answer is not a mistake');
  assert.equal(isMistake(0, 0), false);
});

const since = '2026-12-14T09:00:00.000Z';
const record = (id, marks, max, timestamp = '2026-12-14T10:00:00.000Z', extra = {}) =>
  ({ source_id: id, question_id: 'q-' + id, subject_id: 's', marks_awarded: marks, max_marks: max, timestamp, ...extra });

test('new low marks since the log started become pending mistakes, once each', () => {
  const { add } = mistakeChanges([
    record('a', 1, 2), record('b', 3, 4), record('old', 0, 2, '2026-12-13T10:00:00.000Z'), record('c', null, 2),
  ], [], since);
  assert.deepEqual(add.map(entry => entry.source_id), ['a']);
  assert.equal(add[0].status, 'pending');
  const again = mistakeChanges([record('a', 0, 2)], add, since);
  assert.equal(again.add.length, 0, 'the same attempt never makes a second mistake');
});

test('a re-mark counts from when it was changed, and a pending mistake re-marked high is dropped', () => {
  const edited = record('e', 0, 4, '2026-12-01T10:00:00.000Z', { edited_at: '2026-12-14T11:00:00.000Z' });
  const { add } = mistakeChanges([edited], [], since);
  assert.equal(add.length, 1);
  const raised = mistakeChanges([{ ...edited, marks_awarded: 4 }], add, since);
  assert.deepEqual(raised.drop, [add[0].mistake_id]);
  const written = [{ ...add[0], status: 'open' }];
  assert.deepEqual(mistakeChanges([{ ...edited, marks_awarded: 4 }], written, since).drop, [], 'a written mistake is kept');
});

test('nothing is captured before the log has a start time', () => {
  assert.equal(mistakeChanges([record('a', 0, 2)], [], '').add.length, 0);
});

test('open mistakes show on the same question, and related ones only when marked wider and sharing a spec point', () => {
  const log = [
    { mistake_id: 'm1', question_id: 'q1', status: 'open', wider: false, spec_points: ['P1'] },
    { mistake_id: 'm2', question_id: 'q2', status: 'open', wider: true, spec_points: ['P1'] },
    { mistake_id: 'm3', question_id: 'q3', status: 'open', wider: true, spec_points: ['P9'] },
    { mistake_id: 'm4', question_id: 'q4', status: 'open', wider: true, spec_points: ['P1'], not_relevant: ['q1'] },
    { mistake_id: 'm5', question_id: 'q1', status: 'fixed', wider: true, spec_points: ['P1'] },
    { mistake_id: 'm6', question_id: 'q1', status: 'pending', spec_points: ['P1'] },
  ];
  const { same, related } = mistakesForQuestion(log, 'q1', ['P1']);
  assert.deepEqual(same.map(entry => entry.mistake_id), ['m1']);
  assert.deepEqual(related.map(entry => entry.mistake_id), ['m2']);
  assert.deepEqual(mistakeSummary(log), { pending: 1, open: 4, fixed: 1, written: 5 });
});

test('attempt records and note checks', () => {
  const fromTest = attemptRecord({ attempt_id: 'x', question_id: 'q', subject_id: 's', marks_awarded: 1, max_marks: 3, timestamp: 't', session_id: 'ses' });
  assert.equal(fromTest.source, 'test');
  assert.equal(fromTest.source_id, 'x');
  assert.equal(attemptRecord({ attempt_id: 'y', question_id: 'q', marks_awarded: 0, max_marks: 2, origin: 'examki' }).source, 'examki');
  assert.ok(noteProblem('  '));
  assert.equal(noteProblem('Forgot units'), null);
});

test('two devices editing different mistakes both keep their changes', () => {
  const base = { mistakes: [
    { mistake_id: 'm1', status: 'open', repeats: 0 },
    { mistake_id: 'm2', status: 'open', repeats: 0 },
  ] };
  const local = { mistakes: [{ mistake_id: 'm1', status: 'fixed', repeats: 0 }, { mistake_id: 'm2', status: 'open', repeats: 0 }] };
  const remote = { mistakes: [{ mistake_id: 'm1', status: 'open', repeats: 0 }, { mistake_id: 'm2', status: 'open', repeats: 1 }, { mistake_id: 'm3', status: 'pending' }] };
  const merged = mergeProgressDocuments(base, local, remote);
  const byId = Object.fromEntries(merged.mistakes.map(entry => [entry.mistake_id, entry]));
  assert.equal(byId.m1.status, 'fixed');
  assert.equal(byId.m2.repeats, 1);
  assert.equal(byId.m3.status, 'pending');
});
