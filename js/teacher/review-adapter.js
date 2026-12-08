// Apply one class-scoped, grades-only response before calculating totals and losses.
import * as api from '../data/api.js';

export function withTeacherMarks(result, grades) {
  const key = Array.isArray(result.students) ? 'students' : 'recipients';
  const byStudent = new Map();
  for (const grade of grades || []) {
    if (!byStudent.has(grade.student_id)) byStudent.set(grade.student_id, new Map());
    byStudent.get(grade.student_id).set(grade.question_id, grade.mark);
  }
  const revised = (result[key] || []).map(row => {
    if (!row.submitted_at) return row;
    const marks = byStudent.get(row.student_id) || new Map();
    const parts = new Map((row.snapshot?.groups || result.snapshot?.groups || []).flatMap(group => group.parts || []).map(part => [part.id, part]));
    const answers = (row.answers || []).map(answer => {
      const max = answer.max_marks ?? parts.get(answer.question_id)?.maxMarks;
      const reviewed = marks.has(answer.question_id);
      const mark = reviewed ? marks.get(answer.question_id) : answer.mark;
      // AI- and teacher-marked homework has no mark until the teacher saves one.
      const unmarked = mark == null;
      return { ...answer, ...(reviewed ? { self_mark: answer.mark } : {}), mark,
        source: reviewed ? 'teacher_marked' : unmarked ? 'unmarked' : 'self_marked',
        ...(Number.isFinite(max) ? { max_marks: max, lost_marks: unmarked ? null : max - mark } : {}) };
    });
    const teacherCount = answers.filter(answer => answer.source === 'teacher_marked').length;
    const unmarkedCount = answers.filter(answer => answer.source === 'unmarked').length;
    if (unmarkedCount) return { ...row, answers, marks_source: row.marks_source && row.marks_source !== 'self_marked' ? row.marks_source : 'teacher_pending' };
    return { ...row, answers, marks_source: !teacherCount ? 'self_marked' : teacherCount === answers.length ? 'teacher_marked' : 'mixed' };
  });
  return { ...result, [key]: revised };
}

// Preserve the runner's phase 2/3 methods while adding phase 4 results and feedback.
export function withReview(context, baseResultsFn) {
  return { ...context, homeworkAdapter: {
    start: api.studentStartHomework, reveal: api.studentRevealHomeworkAnswer, submit: api.studentSubmitHomework,
    ...context.homeworkAdapter,
    ...(baseResultsFn ? { results: async params => {
      const [result, grades] = await Promise.all([baseResultsFn(params), api.teacherHomeworkReviewGrades(params)]);
      return withTeacherMarks(result, grades);
    } } : {}),
    reviews: api.studentHomeworkReviews,
    reviewHref: (row, result) => `#/teacher/review/${encodeURIComponent(result.homework_id)}/${encodeURIComponent(row.student_id)}${Array.isArray(result.recipients) ? '?p=1' : ''}`,
    effectiveScores: true,
  } };
}
