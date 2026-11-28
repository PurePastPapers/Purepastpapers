import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mergeProgressDocuments as merge } from '../js/data/progress-merge.js';

const doc = () => ({ user_id: 'u', question_attempts: [], saved_answers: [], paper_attempts: [], sessions: [], custom_tests: [], learned_spec_points: [], preferences: {} });
const copy = x => structuredClone(x);
test('independent device edits survive stale writes and replay', () => {
  const base = doc(), a = copy(base), b = copy(base);
  a.question_attempts.push({ attempt_id: 'a', marks_awarded: 1 });
  b.question_attempts.push({ attempt_id: 'b', marks_awarded: 2 });
  a.preferences.theme = 'dark'; b.preferences.timer = true;
  const remote = merge(base, a, base);
  const combined = merge(base, b, remote);
  assert.deepEqual(combined.question_attempts.map(x => x.attempt_id).sort(), ['a', 'b']);
  assert.deepEqual(combined.preferences, { theme: 'dark', timer: true });
  assert.deepEqual(merge(base, b, combined), combined);
});
test('deletion is not undone by an unrelated stale change', () => {
  const base = doc(); base.question_attempts.push({attempt_id:'a', marks_awarded:1});
  const deleted = copy(base), stale = copy(base); deleted.question_attempts = []; stale.preferences.timer = true;
  assert.deepEqual(merge(base, stale, deleted).question_attempts, []);
});
test('competing changes to one attempt are reported', () => {
  const base = doc(); base.question_attempts.push({attempt_id:'a', marks_awarded:1});
  const a = copy(base), b = copy(base); a.question_attempts[0].marks_awarded = 2; b.question_attempts[0].marks_awarded = 3;
  assert.throws(() => merge(base, a, b), /another device/);
  b.question_attempts = [];
  assert.throws(() => merge(base, a, b), /another device/);
});
test('legacy attempts are matched consistently', () => {
  const base = doc(); base.question_attempts.push({question_id:'q', timestamp:'yesterday', marks_awarded:1});
  const a = copy(base), b = copy(base); a.question_attempts[0].marks_awarded = 2; b.preferences.timer = true;
  assert.equal(merge(base, b, a).question_attempts[0].marks_awarded, 2);
});

test('conflicting legacy IDs are rejected before any entries can be discarded', () => {
  const base = doc();
  base.question_attempts.push(
    { question_id:'q', timestamp:'t', marks_awarded:1 },
    { question_id:'q', timestamp:'t', marks_awarded:2 },
  );
  const local = copy(base); local.preferences.theme = 'dark';
  assert.throws(() => merge(base, local, base), /duplicate IDs/);
  const missing = doc(); missing.sessions.push({ status:'started' });
  assert.throws(() => merge(missing, missing, missing), /no stable ID/);
});
