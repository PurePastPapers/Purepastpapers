import test from 'node:test';
import assert from 'node:assert/strict';
import { extraTimeOf, normaliseExtraTime, withExtraTime } from '../js/engine/extra-time.js';

test('extra time rounds up to whole minutes', () => {
  assert.equal(withExtraTime(90, 25), 113);
  assert.equal(withExtraTime(60, 25), 75);
  assert.equal(withExtraTime(50, 10), 55);
  assert.equal(withExtraTime(90, 0), 90);
  assert.equal(withExtraTime(null, 25), null);
});

test('bad or missing settings mean no extra time', () => {
  assert.equal(normaliseExtraTime('x'), 0);
  assert.equal(normaliseExtraTime(-5), 0);
  assert.equal(normaliseExtraTime(400), 100);
  assert.equal(extraTimeOf({}), 0);
  assert.equal(extraTimeOf({ extraTimePct: 25 }), 25);
});

test('a countdown session runs for the longer time and keeps the exam length', async () => {
  const { createSession, retrySession, remainingSeconds } = await import('../js/data/sessions.js');
  const session = createSession({ kind: 'full_paper', subject_id: 'S', title: 'P', time_limit_minutes: 120, timer: 'countdown', extra_time_pct: 25 });
  assert.equal(session.time_limit_minutes, 150);
  assert.equal(session.base_minutes, 120);
  assert.equal(session.extra_time_pct, 25);
  assert.equal(remainingSeconds(session), 150 * 60);
  const retry = retrySession(session);
  assert.equal(retry.time_limit_minutes, 150);
  assert.equal(retry.base_minutes, 120);
  const untimed = createSession({ kind: 'full_paper', subject_id: 'S', title: 'P', timer: 'off', extra_time_pct: 25 });
  assert.equal(untimed.extra_time_pct, 0);
  assert.equal(untimed.time_limit_minutes, null);
});
