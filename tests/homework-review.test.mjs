import test from 'node:test';
import assert from 'node:assert/strict';
import { withTeacherMarks } from '../js/teacher/review-adapter.js';

test('batch grades update effective marks, losses and provenance without changing self marks', () => {
  const result = { homework_id: 'h', students: [
    { student_id: 's', submitted_at: 'now', answers: [
      { question_id: 'q1', mark: 1, max_marks: 4, lost_marks: 3, topics: [{ id: 't' }] },
      { question_id: 'q2', mark: 2, max_marks: 3, lost_marks: 1 },
    ] }, { student_id: 'draft', submitted_at: null, answers: [] },
  ] };
  const actual = withTeacherMarks(result, [{ student_id: 's', question_id: 'q1', mark: 3 }, { student_id: 'other', question_id: 'q2', mark: 0 }]);
  assert.deepEqual(actual.students[0].answers.map(a => [a.mark, a.lost_marks, a.source]), [[3, 1, 'teacher_marked'], [2, 1, 'self_marked']]);
  assert.equal(actual.students[0].marks_source, 'mixed');
  assert.equal(actual.students[0].answers[0].self_mark, 1);
  assert.equal(result.students[0].answers[0].mark, 1);
});

test('personalised snapshot supplies maximum and all-teacher or all-self source', () => {
  const result = { homework_id: 'h', recipients: [{ student_id: 's', submitted_at: 'now', snapshot: { groups: [{ parts: [{ id: 'q', maxMarks: 5 }] }] }, answers: [{ question_id: 'q', mark: 2 }] }] };
  const actual = withTeacherMarks(result, [{ student_id: 's', question_id: 'q', mark: 4 }]);
  assert.equal(actual.recipients[0].answers[0].lost_marks, 1);
  assert.equal(actual.recipients[0].marks_source, 'teacher_marked');
  assert.equal(withTeacherMarks(result, []).recipients[0].marks_source, 'self_marked');
});

test('teacher- and AI-marked answers stay unmarked until the teacher saves a mark', () => {
  const result = { homework_id: 'h', students: [{ student_id: 's', submitted_at: 'now', marks_source: 'teacher_pending',
    snapshot: { groups: [{ parts: [{ id: 'a', maxMarks: 3 }, { id: 'b', maxMarks: 2 }] }] },
    answers: [{ question_id: 'a', mark: null, max_marks: 3 }, { question_id: 'b', mark: null, max_marks: 2 }] }] };
  const pending = withTeacherMarks(result, []).students[0];
  assert.equal(pending.marks_source, 'teacher_pending');
  assert.deepEqual(pending.answers.map(a => [a.source, a.lost_marks]), [['unmarked', null], ['unmarked', null]]);
  const half = withTeacherMarks(result, [{ student_id: 's', question_id: 'a', mark: 2 }]).students[0];
  assert.deepEqual(half.answers.map(a => [a.source, a.mark, a.lost_marks]), [['teacher_marked', 2, 1], ['unmarked', null, null]]);
  const done = withTeacherMarks(result, [{ student_id: 's', question_id: 'a', mark: 2 }, { student_id: 's', question_id: 'b', mark: 0 }]).students[0];
  assert.equal(done.marks_source, 'teacher_marked');
});
