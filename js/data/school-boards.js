// The exam boards the signed-in account's school allows (schools step 4). SLT choose them on
// #/teacher/school; public.school_courses returns them to anyone at that school.
//
// Rules: a course the school has not set is open; a subject in a set course is allowed only if
// ticked. Guests, demo accounts and accounts with no school have no rules (everything open).
// The database enforces the same rule for class subjects (class_subject_follows_school_boards).
import * as api from './api.js';
import { courseKey } from './courses.js';

const FRESH_MS = 60_000;
let cached = null; // { account, at, promise }

/** { schoolId, school, byCourse: Map<course, Set<subject_id>> } or null when nothing applies. */
export function schoolBoards() {
  const account = typeof api.cloudAccountId === 'function' ? api.cloudAccountId() : null;
  if (!account || typeof api.schoolCourses !== 'function') return Promise.resolve(null);
  if (cached && cached.account === account && Date.now() - cached.at < FRESH_MS) return cached.promise;
  const promise = api.schoolCourses().then((info) => {
    if (!info?.school_id) return null;
    const byCourse = new Map();
    for (const choice of info.choices || []) {
      if (!byCourse.has(choice.course)) byCourse.set(choice.course, new Set());
      byCourse.get(choice.course).add(choice.subject_id);
    }
    return { schoolId: info.school_id, school: info.school, byCourse };
  }, () => null); // functions not deployed yet, or offline: behave as before
  cached = { account, at: Date.now(), promise };
  return promise;
}

/** Forget the cached choices, e.g. after SLT change them. */
export const forgetSchoolBoards = () => { cached = null; };

/** The specs the school allows for this subject's course, or null when the course is open. */
export function allowedSpecs(rules, subject) {
  return rules?.byCourse.get(courseKey(subject)) || null;
}

/** Whether the school lets its pupils and classes use this subject. */
export function boardAllowed(rules, subject) {
  const allowed = allowedSpecs(rules, subject);
  return !allowed || allowed.has(subject.subject_id);
}
