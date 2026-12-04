import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as api from '../js/data/api.js';
import { createSession, finishSession } from '../js/data/sessions.js';

const makeStorage = () => {
  const map = new Map();
  return { getItem: (k) => map.get(k) ?? null, setItem: (k, v) => map.set(k, String(v)), removeItem: (k) => map.delete(k) };
};
const q = { question_id: 'q1', subject_id: 's', marks: 4, source_type: 'real_past_paper', difficulty: 'easy' };
const suggestion = { marks: 3, maxMarks: 4, band: null, earned: ['Names the process', 'Applies it'], missing: ['Give the unit'] };

test('an accepted AI mark keeps its feedback on the attempt, and it survives a reload', async () => {
  globalThis.localStorage = makeStorage();
  await api.init();
  await api.signUp({ email: 'ai@example.test', password: 'password123', displayName: 'AI' });
  const saved = await api.saveQuestionMark(q, 3, { answer: 'An answer', markedBy: 'ai-suggested', aiFeedback: suggestion });
  assert.deepEqual(saved.ai_feedback.earned, suggestion.earned);
  assert.deepEqual(saved.ai_feedback.missing, suggestion.missing);
  assert.equal(saved.ai_feedback.marks, 3);
  assert.equal(saved.ai_feedback.max_marks, 4);
  await api.init();
  assert.deepEqual(api.getProgress().question_attempts[0].ai_feedback.missing, ['Give the unit']);
});

test('self marks never store AI feedback, and a changed answer drops old feedback', async () => {
  globalThis.localStorage = makeStorage();
  await api.init();
  await api.signUp({ email: 'ai2@example.test', password: 'password123', displayName: 'AI' });
  const self = await api.saveQuestionMark(q, 2, { reattempt: true, answer: 'x', aiFeedback: suggestion });
  assert.equal(self.ai_feedback, undefined);
  const ai = await api.saveQuestionMark(q, 3, { reattempt: true, answer: 'first', markedBy: 'ai-suggested', aiFeedback: suggestion });
  await api.saveQuestionMark(q, 3, { attemptId: ai.attempt_id, answer: 'a different answer' });
  assert.equal(api.getProgress().question_attempts.find((a) => a.attempt_id === ai.attempt_id).ai_feedback, undefined);
});

test('a timed test carries accepted AI feedback into its question attempts', async () => {
  globalThis.localStorage = makeStorage();
  await api.init();
  const s = createSession({ kind: 'custom_test', subject_id: 's', title: 'Test', question_ids: ['q1'] });
  s.marks.q1 = 3;
  s.mark_provenance = { q1: 'ai-suggested' };
  s.ai_feedback = { q1: api.cleanAiFeedback(suggestion, 3, 4) };
  await finishSession(s, { questions: [q], subject: {} });
  assert.deepEqual(api.getProgress().question_attempts[0].ai_feedback.earned, suggestion.earned);
});
