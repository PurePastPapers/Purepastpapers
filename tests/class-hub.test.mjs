import assert from 'node:assert/strict';
import { test } from 'node:test';
import { classMastery, classSummary, filterRecords, gaps, latestPerPupil, questionStats, spread } from '../js/engine/class-hub.js';
import { createMistakesHandler, validatePoints } from '../supabase/functions/class-mistakes/handler.ts';

// Tiny spec: section S > topic T > points P1, P2.
const nodes = new Map([
  ['S', { id: 'S', type: 'section' }],
  ['T', { id: 'T', type: 'topic', parent: 'S' }],
  ['P1', { id: 'P1', type: 'point', parent: 'T' }],
  ['P2', { id: 'P2', type: 'point', parent: 'T' }],
]);
const specIndex = {
  get: (id) => nodes.get(id) || null,
  lineage: (id) => { const out = []; for (let n = nodes.get(id); n; n = n.parent ? nodes.get(n.parent) : null) out.push(n); return out; },
};
const questionsById = new Map([
  ['q1', { question_id: 'q1', primary_spec_points: ['P1'] }],
  ['q2', { question_id: 'q2', primary_spec_points: ['P2'] }],
]);
const r = (student_id, question_id, marks_awarded, max_marks, extra = {}) => ({
  student_id, question_id, marks_awarded, max_marks, timestamp: '2026-11-30T10:00:00Z', source: 'homework', marked_by: 'self', ...extra,
});

test('class mastery averages pupils, not answers, and uses each pupil\'s latest attempt', () => {
  const records = [
    r('a', 'q1', 0, 4, { timestamp: '2026-11-01T00:00:00Z' }), r('a', 'q1', 4, 4), // a improved: 100%
    r('b', 'q1', 1, 4), r('b', 'q2', 4, 4),
  ];
  const mastery = classMastery(latestPerPupil(records), questionsById, specIndex);
  assert.equal(mastery.get('P1').average, 62.5); // (100 + 25) / 2
  assert.equal(mastery.get('P1').pupils, 2);
  assert.equal(mastery.get('P2').pupils, 1);
  // Topic: a 100%, b (1+4)/8 = 62.5% -> 81.25
  assert.equal(mastery.get('T').average, 81.25);
});

test('spread separates whole-class gaps from a few pupils', () => {
  assert.equal(spread([10, 20, 30]).kind, 'whole_class');
  assert.equal(spread([10, 80, 90]).kind, 'some_pupils');
  assert.equal(spread([10]).kind, 'some_pupils'); // one pupil is never "the whole class"
  assert.equal(spread([80, 90]).kind, 'secure');
});

test('gaps list leaf spec points only and name struggling pupils', () => {
  const records = ['a', 'b', 'c'].flatMap((s, i) => [r(s, 'q1', 0, 4), r(s, 'q2', i === 0 ? 0 : 4, 4)]);
  const found = gaps(classMastery(latestPerPupil(records), questionsById, specIndex), specIndex);
  assert.deepEqual(found.wholeClass.map((g) => g.id), ['P1']);
  assert.deepEqual(found.somePupils.map((g) => [g.id, g.struggling]), [['P2', ['a']]]);
});

test('question stats, filters and summary', () => {
  const records = [r('a', 'q1', 4, 4, { feedback: 'Good' }), r('b', 'q1', 0, 4), r('a', 'q2', 1, 4, { source: 'practice', marked_by: 'ai' })];
  const stats = questionStats(latestPerPupil(records), records);
  assert.equal(stats[0].question_id, 'q2'); // lowest average first
  const q1 = stats.find((q) => q.question_id === 'q1');
  assert.deepEqual([q1.average, q1.full, q1.zero, q1.feedback.length], [50, 1, 1, 1]);
  assert.equal(filterRecords(records, { includePractice: false }).length, 2);
  assert.equal(filterRecords([...records, r('c', 'q1', 5, 4)]).length, 3); // invalid marks dropped
  assert.equal(filterRecords(records, { since: '2026-12-01T00:00:00Z' }).length, 0);
  const summary = classSummary(latestPerPupil(records), records, [{ student_id: 'a', sharing: true }, { student_id: 'b' }, { student_id: 'c' }]);
  assert.deepEqual([summary.pupilsWithData, summary.pupils, summary.sharing, summary.markedBy.ai], [2, 3, 1, 1]);
  assert.equal(summary.average, (62.5 + 0) / 2);
});

test('AI points must name shown questions and at least two pupils', () => {
  const shown = new Set(['q1']);
  const points = validatePoints({ points: [
    { title: ' Mixed up ', detail: 'Detail', pupils: 9, question_ids: ['q1', 'q9'] },
    { title: 'Unknown question', detail: 'Detail', pupils: 3, question_ids: ['q9'] },
    { title: 'One pupil', detail: 'Detail', pupils: 1, question_ids: ['q1'] },
  ] }, shown, 4);
  assert.deepEqual(points, [{ title: 'Mixed up', detail: 'Detail', pupils: 4, question_ids: ['q1'] }]);
  assert.equal(validatePoints({}, shown, 4), null);
});

const env = { PPP_AI_MARKING_OPENAI_API_KEY: 'k', SUPABASE_URL: 'https://db.example.test', SUPABASE_ANON_KEY: 'anon' };
const classId = '00000000-0000-4000-8000-000000000511';
const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });
function edge({ answers = [], answerStatus = 200, model }) {
  const calls = [];
  const handler = createMistakesHandler((n) => env[n], async (url, init) => {
    const name = String(url).split('/').at(-1);
    calls.push({ name, headers: init.headers, body: JSON.parse(init.body) });
    if (name === 'teacher_class_mistake_answers') return json(answers, answerStatus);
    if (name === 'responses') return json({ status: 'completed', output: [{ type: 'message', content: [{ type: 'output_text', text: JSON.stringify(model) }] }] });
    if (name === 'teacher_save_class_mistakes') return json({ saved: true });
    throw new Error('unexpected ' + url);
  });
  const call = (body) => handler(new Request('https://fn.example.test', { method: 'POST', headers: { authorization: 'Bearer teacher-token', origin: 'https://purepastpapers.com' }, body: JSON.stringify(body) }));
  return { call, calls };
}

test('the mistakes function uses the teacher token, sends no names and saves a checked summary', async () => {
  const answers = [
    { question_id: 'q1', pupil: 'P1', mark: 0, max_marks: 4, answer: 'consistency only' },
    { question_id: 'q1', pupil: 'P2', mark: 1, max_marks: 4, answer: 'also consistency' },
  ];
  const { call, calls } = edge({ answers, model: { points: [{ title: 'T', detail: 'D', pupils: 2, question_ids: ['q1'] }] } });
  const response = await call({ classId, questions: { q1: { label: 'Q1', about: 'Minority influence', spec: '4.1.1' }, other: { label: 'x' } } });
  assert.equal(response.status, 200);
  assert.deepEqual((await response.json()).points.map((p) => p.title), ['T']);
  const db = calls.filter((c) => c.name !== 'responses');
  assert.ok(db.every((c) => c.headers.authorization === 'Bearer teacher-token'));
  const sent = JSON.stringify(calls.find((c) => c.name === 'responses').body);
  assert.match(sent, /Minority influence/);
  assert.doesNotMatch(sent, /"other"/);
  assert.equal(calls.at(-1).name, 'teacher_save_class_mistakes');
});

test('the mistakes function reports the database refusals and rejects bad input', async () => {
  assert.equal((await (await edge({ answers: { code: 'PT429' }, answerStatus: 400 }).call({ classId })).json()).status, 'too_soon');
  assert.equal((await (await edge({ answers: { code: 'PT403' }, answerStatus: 400 }).call({ classId })).json()).status, 'ai_off');
  assert.equal((await edge({}).call({ classId: 'nope' })).status, 400);
  const few = edge({ answers: [{ question_id: 'q1', pupil: 'P1', mark: 0, max_marks: 4, answer: 'x' }] });
  assert.equal((await (await few.call({ classId })).json()).status, 'not_enough');
  assert.ok(!few.calls.some((c) => c.name === 'responses'));
});
