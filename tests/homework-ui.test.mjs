import test from 'node:test';
import assert from 'node:assert/strict';
import { homeworkSnapshot } from '../js/ui/views/homework.js';

test('homework freezes an ordered fixed selection and reporting information', () => {
  const subject = { subject_id: 'fixture' };
  const paper = { paper_id: 'paper', title: 'Example paper', board: 'Board' };
  const question = id => ({ question_id: id, subject_id: 'fixture', paper_id: 'paper', source_type: 'real_past_paper', question_number: id, marks: 2, difficulty: 'medium', content: { question_html: '<p>Question</p>' }, primary_spec_points: ['fixture-point'] });
  const questionsById = new Map(['1', '2'].map(id => [id, question(id)]));
  const bundle = { subject, questionsById, papersById: new Map([['paper', paper]]) };
  const snapshot = homeworkSnapshot(bundle, ['2', '1'], 'Homework');
  assert.equal(snapshot.subjectId, 'fixture');
  assert.deepEqual(snapshot.groups.flatMap(g => g.parts.map(p => p.id)), ['2', '1']);
  assert.equal(snapshot.totalMarks, 4);
  assert.deepEqual(snapshot.groups[0].parts[0].specPoints, [{ id: 'fixture-point', label: 'fixture-point' }]);
  assert.deepEqual(snapshot.choices, []);
  questionsById.get('2').marks = 10;
  assert.equal(snapshot.groups[0].parts[0].maxMarks, 2);
});

test('homework settings fall back to self-marked with the scheme after each answer', async () => {
  const { settingsOf, dueText } = await import('../js/ui/views/homework.js');
  assert.deepEqual(settingsOf({}), { marking: 'self', scheme: 'each' });
  assert.deepEqual(settingsOf({ marking: 'teacher', scheme_visibility: 'never' }), { marking: 'teacher', scheme: 'never' });
  // Self-marking needs the mark scheme, so "never" is not kept for it.
  assert.deepEqual(settingsOf({ marking: 'self', scheme_visibility: 'never' }), { marking: 'self', scheme: 'each' });
  const now = new Date(2026, 11, 2, 12, 0);
  assert.match(dueText(new Date(2026, 11, 3, 9, 0).toISOString(), now), /^Tomorrow, /);
  assert.match(dueText(new Date(2026, 11, 1, 9, 0).toISOString(), now), /^Yesterday, /);
  assert.equal(dueText('not a date', now), 'No due date');
});
