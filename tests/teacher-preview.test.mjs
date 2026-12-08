import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import {
  CLASS_ID, HOMEWORK_ID, OWN_ACCOUNT, PREVIEW_SAVE_MESSAGE, PREVIEW_UNAVAILABLE_MESSAGE, SUBJECT, WRITES, createPreviewRpc,
} from '../js/teacher/preview-data.js';

const part = (id, maxMarks, label) => ({ id, maxMarks, topics: [{ id: `t-${label}`, label }], specPoints: [{ id: `sp-${label}`, label }] });
const example = () => ({
  snapshot: { title: 'x', groups: [{ parts: [part('Q1', 2, 'Memory'), part('Q2', 4, 'Memory'), part('Q3', 16, 'Attachment')] }] },
  practice: [1, 2, 3, 4, 5, 6].map(n => ({ question_id: `P${n}`, marks: n + 1, difficulty: 'medium', spec_points: [`sp-${n}`] })),
  paper: { paper_id: 'PAPER_1', title: 'Paper 1', paper_type: 'paper_1', max_marks: 96 },
});
const NOW = Date.parse('2026-12-08T12:00:00Z');
const preview = () => createPreviewRpc(example, () => NOW);

test('every terminal call in api.js is answered, refused as a save, or left to the server', async () => {
  const source = await readFile(new URL('../js/data/api.js', import.meta.url), 'utf8');
  const names = [...new Set([...source.matchAll(/terminalRpc\('([a-z_]+)'/g)].map(m => m[1]))];
  assert.ok(names.length > 50, 'found the terminal calls');
  const rpc = preview();
  for (const name of names) {
    const homes = [rpc.reads.has(name), WRITES.has(name), OWN_ACCOUNT.has(name)].filter(Boolean).length;
    assert.equal(homes, 1, `${name} must be in exactly one of the preview's reads, WRITES or OWN_ACCOUNT`);
  }
  for (const name of OWN_ACCOUNT) assert.equal(rpc.handles(name), false, `${name} goes to the server`);
  for (const name of [...WRITES, ...rpc.reads]) assert.equal(rpc.handles(name), true, `${name} stays in the preview`);
});

test('saves are refused and unknown calls fail loudly instead of returning a wrong shape', async () => {
  const rpc = preview();
  for (const name of WRITES) await assert.rejects(rpc(name, {}), { message: PREVIEW_SAVE_MESSAGE });
  await assert.rejects(rpc('teacher_something_new', {}), { message: PREVIEW_UNAVAILABLE_MESSAGE });
  await assert.rejects(rpc('toString', {}), { message: PREVIEW_UNAVAILABLE_MESSAGE });
});

test('the example class has a subject, settings and pupils', async () => {
  const rpc = preview();
  const [listed] = await rpc('teacher_classes');
  const klass = await rpc('teacher_class', { p_class_id: CLASS_ID });
  assert.equal(listed.subject_id, SUBJECT);
  assert.equal(klass.subject_id, SUBJECT);
  assert.equal(klass.members.length, 4);
  assert.equal(klass.default_scheme_visibility, 'each');
  assert.deepEqual(await rpc('teacher_my_subjects'), { subjects: [SUBJECT], applied: [] });
  const overview = await rpc('teacher_class_overview', { p_class_id: CLASS_ID });
  assert.equal(overview.homework.length, 1);
  assert.deepEqual([overview.homework[0].recipients, overview.homework[0].submitted, overview.homework[0].started], [4, 2, 1]);
  await assert.rejects(rpc('teacher_class', { p_class_id: 'other' }), /Class unavailable/);
});

test('homework results, management info and reviews agree with each other', async () => {
  const rpc = preview();
  const info = await rpc('teacher_homework_manage_info', { p_homework_id: HOMEWORK_ID, p_personalised: false });
  assert.equal(info.whole_class, true);
  assert.equal(info.recipients.length, 4);
  assert.equal(info.recipients.filter(r => r.submitted_at).length, 2);

  const results = await rpc('teacher_homework_results', { p_homework_id: HOMEWORK_ID });
  assert.equal(results.class_id, CLASS_ID);
  assert.deepEqual(results.students.map(s => s.status), ['submitted', 'submitted', 'started', 'not_started']);
  const [amelia, ben] = results.students;
  assert.deepEqual(amelia.answers.map(a => a.mark), [2, 3, 11]);
  assert.deepEqual(ben.answers.map(a => a.mark), [1, 2, 6]);
  for (const a of amelia.answers) assert.equal(a.lost_marks, a.max_marks - a.mark);

  const reviewBen = await rpc('teacher_review_homework', { p_homework_id: HOMEWORK_ID, p_student_id: 'p2' });
  assert.deepEqual(reviewBen.answers.map(a => a.mark), [1, 2, 6], 'each pupil is reviewed with their own marks');
  await assert.rejects(rpc('teacher_review_homework', { p_homework_id: HOMEWORK_ID, p_student_id: 'p3' }), /Submission unavailable/);

  const chase = await rpc('teacher_homework_chase', { p_homework_id: HOMEWORK_ID });
  assert.deepEqual(chase.map(r => r.student_id), ['p3', 'p4']);
});

test('the class data hub only shows revision for pupils who share it', async () => {
  const rpc = preview();
  const hub = await rpc('teacher_class_hub', { p_class_id: CLASS_ID });
  assert.equal(hub.subject_id, SUBJECT);
  const practiceBy = new Set(hub.records.filter(r => r.source === 'practice').map(r => r.student_id));
  assert.deepEqual([...practiceBy].sort(), ['p1', 'p3']);
  const homeworkBy = new Set(hub.records.filter(r => r.source === 'homework').map(r => r.student_id));
  assert.deepEqual([...homeworkBy].sort(), ['p1', 'p2']);
  for (const r of hub.records) assert.ok(r.marks_awarded >= 0 && r.marks_awarded <= r.max_marks, `${r.question_id} mark in range`);

  const summary = await rpc('teacher_class_hub_summary', { p_class_id: CLASS_ID });
  assert.equal(typeof summary.average_pct, 'number');
  assert.equal(summary.weakest, 'Attachment', 'Q3 (Attachment) is the weaker homework point for both pupils');
});

test('pupil progress hides shared revision for pupils who do not share', async () => {
  const rpc = preview();
  const amelia = await rpc('teacher_pupil_progress', { p_class_id: CLASS_ID, p_student_id: 'p1' });
  assert.equal(amelia.display_name, 'Amelia Hart');
  assert.equal(amelia.subject_id, SUBJECT);
  assert.equal(amelia.question_attempts.length, 6);
  assert.equal(amelia.paper_attempts.length, 1);
  assert.equal(amelia.homework[0].marks, 16);
  const ben = await rpc('teacher_pupil_progress', { p_class_id: CLASS_ID, p_student_id: 'p2' });
  assert.equal(ben.sharing, false);
  assert.equal(ben.question_attempts, undefined);
  assert.equal(ben.homework.length, 1);
  await assert.rejects(rpc('teacher_pupil_progress', { p_class_id: CLASS_ID, p_student_id: 'nobody' }), /Pupil unavailable/);
});

test('a failed example load is retried on the next call', async () => {
  let calls = 0;
  const rpc = createPreviewRpc(() => { calls += 1; if (calls === 1) throw new Error('offline'); return example(); });
  await assert.rejects(rpc('teacher_class_hub', { p_class_id: CLASS_ID }), /offline/);
  assert.equal((await rpc('teacher_class_hub', { p_class_id: CLASS_ID })).pupils.length, 4);
});
