// Personalised homework uses a teacher-frozen eligible pool and the pupil's own progress.
// Teachers set it from the one Set homework page (set-homework.js).
import * as api from '../../data/api.js';
import { mountHomeworkSession, mountHomeworkResults } from './homework.js?v=homework-rework-2';

const list = value => Array.isArray(value) ? value : [];

export async function mountStudentPersonalisedSession(element, context) {
  const adapter = {
    draftPrefix: 'personalised-homework',
    start: async args => {
      const state = await api.studentPinPersonalisedHomework(args);
      if (!state.snapshot) throw new Error('There are no matching questions for you in this homework. Please let your teacher know.');
      return state;
    },
    reveal: api.studentRevealPersonalisedAnswer,
    submit: api.studentSubmitPersonalisedHomework,
  };
  const configured = { ...context, homeworkAdapter: adapter };
  return mountHomeworkSession(element, context.decorateHomeworkContext ? context.decorateHomeworkContext(configured) : configured);
}

export function normalisePersonalisedResults(result) {
  return { ...result, students: list(result.recipients).map(row => {
    const parts = new Map(list(row.snapshot?.groups).flatMap(group => list(group.parts)).map(part => [part.id, part]));
    return { ...row, answers: list(row.answers).map(answer => {
      const part = parts.get(answer.question_id) || {};
      return { ...answer, max_marks: part.maxMarks, lost_marks: answer.mark == null ? null : part.maxMarks - answer.mark,
        topics: list(part.topics), spec_points: list(part.specPoints) };
    }) };
  }) };
}

export async function mountTeacherPersonalisedResults(element, context) {
  const results = async args => normalisePersonalisedResults(await api.teacherPersonalisedResults(args));
  const configured = { ...context, homeworkAdapter: { results } };
  return mountHomeworkResults(element, context.decorateHomeworkContext ? context.decorateHomeworkContext(configured, results) : configured);
}
