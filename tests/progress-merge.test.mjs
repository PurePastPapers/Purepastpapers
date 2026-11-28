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

test('JSONB object key reordering does not turn a sequential mark edit into a conflict', () => {
  const base = doc();
  base.question_attempts.push({attempt_id:'a', question_id:'q', marks_awarded:1, max_marks:2, timestamp:'t'});
  const local = copy(base); local.question_attempts[0].marks_awarded = 2;
  const remote = copy(base);
  remote.question_attempts[0] = {timestamp:'t', max_marks:2, marks_awarded:1, question_id:'q', attempt_id:'a'};
  assert.equal(merge(base, local, remote).question_attempts[0].marks_awarded, 2);
});

test('independent nested preference edits merge and competing edits are detected', () => {
  const base = doc(); base.preferences.subjectColours = {maths:'blue', physics:'red'};
  const local = copy(base), remote = copy(base);
  local.preferences.subjectColours.maths = 'green';
  remote.preferences.subjectColours.physics = 'yellow';
  remote.preferences.targetGrades = {maths:'A'};
  assert.deepEqual(merge(base, local, remote).preferences, {
    subjectColours: {maths:'green', physics:'yellow'}, targetGrades: {maths:'A'},
  });
  remote.preferences.subjectColours.maths = 'orange';
  assert.throws(() => merge(base, local, remote), /another device/);
});

test('legacy paper attempts have the same identity after JSONB reorders keys', () => {
  const base = doc();
  base.paper_attempts.push({paper_id:'p', timestamp:'t', marks_awarded:3, details:{b:2, a:1}});
  const local = copy(base); local.paper_attempts.push({attempt_id:'new', paper_id:'p', marks_awarded:4});
  const remote = copy(base);
  remote.paper_attempts[0] = {details:{a:1, b:2}, marks_awarded:3, timestamp:'t', paper_id:'p'};
  remote.preferences.timer = true;
  const result = merge(base, local, remote);
  assert.equal(result.paper_attempts.length, 2);
  assert.equal(result.preferences.timer, true);
});


test('legacy paper mark edit conflicts with deletion of the same paper attempt', () => {
  const base = doc();
  base.paper_attempts.push({paper_id:'p', timestamp:'t1', marks_awarded:1, max_marks:5});
  const local = copy(base), remote = copy(base);
  local.paper_attempts = [];
  remote.paper_attempts[0].marks_awarded = 2;
  assert.throws(() => merge(base, local, remote), /another device/);
  remote.paper_attempts.push({paper_id:'p', timestamp:'t2', marks_awarded:3, max_marks:5});
  const result = merge(base, base, remote);
  assert.equal(result.paper_attempts.length, 2);
  const independent = copy(base);
  independent.paper_attempts.push({paper_id:'p', timestamp:'t3', marks_awarded:4, max_marks:5});
  assert.equal(merge(base, independent, remote).paper_attempts.length, 3);
});
