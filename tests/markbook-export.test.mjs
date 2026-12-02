import test from 'node:test';
import assert from 'node:assert/strict';
import { homeworkTable, classMarkbook, toCsv, toXlsx, safeText, fileName } from '../js/engine/markbook-export.js';

const snapshot = { groups: [{ parts: [{ id: 'q1', reference: 'Q3.2', maxMarks: 2 }, { id: 'q2', reference: 'Q4', maxMarks: 16 }] }] };
const names = new Map([['s2', 'Ben Okafor'], ['s1', 'Amelia Hart'], ['s3', 'Chloe Singh']]);
const result = { title: 'Memory check', due_at: '2026-12-04T16:00:00Z', snapshot, students: [
  { student_id: 's2', started_at: '2026-12-03T10:00:00Z', submitted_at: '2026-12-03T10:30:00Z', answers: [
    { question_id: 'q1', mark: 1, max_marks: 2, source: 'self_marked' }, { question_id: 'q2', mark: 9, max_marks: 16, source: 'teacher_marked' }] },
  { student_id: 's1', started_at: '2026-12-03T09:00:00Z' },
] };

test('one homework: pupils sorted by name, a column per question, blanks for not handed in', () => {
  const t = homeworkTable(result, names, { now: Date.parse('2026-12-05T00:00:00Z') });
  assert.deepEqual(t.headers, ['Pupil', 'Status', 'Handed in', 'Minutes taken', 'Q1 Q3.2 (/2)', 'Q2 Q4 (/16)', 'Total', 'Out of', 'Percentage', 'Marked by']);
  assert.deepEqual(t.rows[0], ['Amelia Hart', 'In progress · Overdue', '', '', null, null, null, null, null, '']);
  assert.deepEqual(t.rows[1], ['Ben Okafor', 'Submitted', '2026-12-03', 30, 1, 9, 10, 18, 55.6, 'Teacher and self']);
});

test('class mark book: marks or percentages per homework and an average', () => {
  const t = classMarkbook([{ title: 'Memory check', due_at: result.due_at, outOf: 18, result }], names);
  assert.deepEqual(t.headers, ['Pupil', 'Memory check (2026-12-04) /18', 'Average %']);
  assert.deepEqual(t.rows.map(r => r[0]), ['Amelia Hart', 'Ben Okafor', 'Chloe Singh']);
  assert.deepEqual(t.rows[1], ['Ben Okafor', 10, 55.6]);
  assert.deepEqual(classMarkbook([{ title: 'M', due_at: result.due_at, result }], names, { as: 'percent' }).rows[1], ['Ben Okafor', 55.6, 55.6]);
});

test('CSV quotes commas and blocks formulas', () => {
  assert.equal(safeText('=HYPERLINK("x")'), `'=HYPERLINK("x")`);
  const csv = toCsv({ headers: ['Pupil', 'Mark'], rows: [['Hart, Amelia', 3], ['=1+1', null]] });
  assert.equal(csv, '﻿Pupil,Mark\r\n"Hart, Amelia",3\r\n\'=1+1,\r\n');
});

test('xlsx is a zip holding the sheet', () => {
  const bytes = toXlsx({ name: 'Memory check', headers: ['Pupil', 'Mark'], rows: [['Amelia <Hart>', 3]] });
  assert.equal(String.fromCharCode(bytes[0], bytes[1]), 'PK');
  const text = new TextDecoder().decode(bytes);
  assert.match(text, /Amelia &lt;Hart&gt;/);
  assert.match(text, /<v>3<\/v>/);
  assert.equal(fileName('Memory: check!', 'xlsx'), 'Memory-check.xlsx');
});

test('answers still waiting for a teacher or AI mark are blank and left out of totals', () => {
  const pending = { ...result, students: [{ student_id: 's2', started_at: '2026-12-03T10:00:00Z', submitted_at: '2026-12-03T10:30:00Z', answers: [
    { question_id: 'q1', mark: 2, max_marks: 2, source: 'teacher_marked' }, { question_id: 'q2', mark: null, max_marks: 16, source: 'unmarked' }] }] };
  const row = homeworkTable(pending, names, { now: Date.parse('2026-12-05T00:00:00Z') }).rows[0];
  assert.deepEqual(row.slice(4), [2, null, 2, 2, 100, 'Waiting for marking']);
});
