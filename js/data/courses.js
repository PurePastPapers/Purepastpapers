// Courses: the same qualification offered by different exam boards or specifications.
// For example A-level Physics is a course with three specs (Edexcel 9PH0, AQA 7408, OCR H556).
// A school's SLT chooses which specs of a course its pupils and classes use (schools step 3).
//
// The key comes from the subject's level and name, so every entry in subjects.json has one
// without a new field. A trailing single-letter variant ("English Literature A" and "B") is
// the same course. The database keeps its own copy of these keys
// (ppp_teacher_private.course_subjects); tools/schools/course-subjects.mjs writes the SQL
// for it and tests/school-courses.test.mjs fails if the two drift apart.

export const LEVEL_ORDER = ['A-Level', 'Level 3', 'GCSE', 'Level 1/2'];

const slug = (text) => text.toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

/** Course key for one subject record, e.g. 'a-level-physics'. */
export function courseKey(subject) {
  const name = String(subject.subject || '').replace(/\s+[A-Z]$/, '');
  return slug(`${subject.level} ${name}`);
}

/** Display name of a course, e.g. 'A-Level English Literature'. */
export const courseName = (subject) => `${subject.level} ${String(subject.subject || '').replace(/\s+[A-Z]$/, '')}`;

const levelRank = (level) => { const i = LEVEL_ORDER.indexOf(level); return i < 0 ? LEVEL_ORDER.length : i; };

/**
 * Every course, with its specs: [{ course, name, level, options: [subject, ...] }], by level
 * then name. With { choicesOnly: true }, only courses that have more than one spec.
 */
export function groupCourses(subjects, { choicesOnly = false } = {}) {
  const byCourse = new Map();
  for (const subject of subjects) {
    const course = courseKey(subject);
    if (!byCourse.has(course)) byCourse.set(course, { course, name: courseName(subject), level: subject.level, options: [] });
    byCourse.get(course).options.push(subject);
  }
  return [...byCourse.values()]
    .filter((c) => !choicesOnly || c.options.length > 1)
    .sort((a, b) => levelRank(a.level) - levelRank(b.level) || a.name.localeCompare(b.name));
}
