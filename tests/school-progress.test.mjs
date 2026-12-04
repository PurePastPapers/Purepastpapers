import { test } from 'node:test';
import assert from 'node:assert/strict';
import { classStats, departments, expandSubjectRecords, pupilStats, ragCounts, sortPupils, subjectStats } from '../js/engine/school-progress.js';

const row = (student_id, subject_id, marks, max, extra = {}) => ({ student_id, subject_id, questions: 2, marks, max, answers: 3, homework: 1, week: 0, last_at: '2026-12-01T10:00:00Z', ...extra });
const rows = [
  row('a', 'GCSE_MATHS', 9, 10, { week: 4 }),
  row('b', 'GCSE_MATHS', 1, 10),
  row('a', 'AQA_ALEVEL_PHYS_7408', 5, 10, { last_at: '2026-12-03T10:00:00Z' }),
  row('b', 'UNKNOWN_SUBJECT', 3, 10),
  row('c', 'GCSE_MATHS', 0, 0), // no valid max: ignored
];
const pupils = [
  { student_id: 'a', display_name: 'ann', classes: ['k1'] },
  { student_id: 'b', display_name: 'Bob', classes: ['k1', 'k2'] },
  { student_id: 'c', display_name: 'Cat', classes: [] },
];
const subjectsById = new Map([
  ['GCSE_MATHS', { subject_id: 'GCSE_MATHS', category_group: 'stem' }],
  ['AQA_ALEVEL_PHYS_7408', { subject_id: 'AQA_ALEVEL_PHYS_7408', category_group: 'stem' }],
]);

test('subject averages are the mean of pupils, not of answers', () => {
  const stats = subjectStats(rows);
  const maths = stats.get('GCSE_MATHS');
  assert.equal(maths.pupils, 2);
  assert.equal(maths.average, 50); // (90 + 10) / 2
  assert.equal(maths.rag, 'amber');
  assert.equal(maths.below, 1);
  assert.equal(maths.week, 4);
  assert.equal(maths.activeWeek, 1);
  assert.equal(maths.answers, 6);
  assert.ok(!maths.scores.has('c'));
});

test('departments group subjects and put unknown subjects under Other', () => {
  const depts = departments(subjectStats(rows), subjectsById);
  assert.deepEqual(depts.map((d) => d.id), ['stem', 'other']);
  const stem = depts[0];
  assert.equal(stem.label, 'STEM');
  assert.equal(stem.pupils, 2);
  assert.equal(stem.average, (90 + 10 + 50) / 3);
  assert.deepEqual(stem.subjects.map((s) => s.subject_id), ['GCSE_MATHS', 'AQA_ALEVEL_PHYS_7408']);
  assert.equal(depts[1].label, 'Other');
});

test('pupil overall is the mean of their subjects; pupils with no marks are kept', () => {
  const list = pupilStats(rows, pupils);
  const ann = list.find((p) => p.student_id === 'a');
  assert.equal(ann.overall, 70); // (90 + 50) / 2
  assert.equal(ann.last_at, '2026-12-03T10:00:00Z');
  assert.deepEqual(ann.subjects.map((s) => s.subject_id), ['AQA_ALEVEL_PHYS_7408', 'GCSE_MATHS'], 'weakest first');
  const cat = list.find((p) => p.student_id === 'c');
  assert.equal(cat.overall, null);
  assert.deepEqual(cat.subjects, []);
  // Rows for pupils not in the included list are ignored.
  assert.equal(pupilStats([row('zzz', 'GCSE_MATHS', 1, 2)], pupils).every((p) => p.subjects.length === 0), true);
});

test('sorting pupils', () => {
  const list = pupilStats(rows, pupils);
  assert.deepEqual(sortPupils(list, 'name').map((p) => p.display_name), ['ann', 'Bob', 'Cat']);
  assert.deepEqual(sortPupils(list, 'low').map((p) => p.display_name), ['Bob', 'ann', 'Cat']);
  assert.deepEqual(sortPupils(list, 'active').map((p) => p.display_name), ['ann', 'Bob', 'Cat']);
});

test('class breakdown uses each member’s subject score', () => {
  const classes = [
    { class_id: 'k1', name: '10A', subject_id: 'GCSE_MATHS', teachers: ['Ms T'] },
    { class_id: 'k2', name: '10B', subject_id: 'GCSE_MATHS', teachers: [] },
    { class_id: 'k3', name: 'Physics', subject_id: 'AQA_ALEVEL_PHYS_7408', teachers: [] },
  ];
  const result = classStats(classes, pupils, subjectStats(rows), 'GCSE_MATHS');
  assert.deepEqual(result.map((c) => c.name), ['10A', '10B']);
  assert.equal(result[0].average, 50);
  assert.equal(result[0].withMarks, 2);
  assert.equal(result[1].average, 10);
  assert.deepEqual(result[1].members, ['b']);
  assert.equal(classStats([], pupils, subjectStats(rows), 'GCSE_MATHS').length, 0);
});

test('compact subject records expand for the class hub engine', () => {
  const payload = { pupils: ['a', 'b'], records: [[0, 'q1', 2, 4, 'h'], [1, 'q1', 0, 4, 'p'], [5, 'q2', 1, 1, 'h'], ['bad']] };
  const all = expandSubjectRecords(payload);
  assert.equal(all.length, 2, 'unknown pupil index and malformed rows dropped');
  assert.deepEqual(all[0], { student_id: 'a', question_id: 'q1', marks_awarded: 2, max_marks: 4, timestamp: '', source: 'homework', marked_by: 'self' });
  assert.equal(all[1].source, 'practice');
  assert.deepEqual(expandSubjectRecords(payload, ['b']).map((r) => r.student_id), ['b']);
  assert.deepEqual(expandSubjectRecords(null), []);
});

test('rag counts', () => {
  assert.deepEqual(ragCounts(new Map([['a', 10], ['b', 50], ['c', 80], ['d', 70]])), { red: 1, amber: 1, green: 2, total: 4 });
});
