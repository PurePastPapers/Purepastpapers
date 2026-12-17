// "Set as homework" from ordinary Practice and Past papers, for teacher accounts.
// The chosen content is kept for the tab in sessionStorage, then the teacher lands on
// /teacher/set-homework, which skips "What should they do?" and asks only which class
// and the Who and when details. Pupils never see these buttons.
import * as api from '../data/api.js';
import { teacherMode } from './view-mode.js?v=teacher-view-1';

const KEY = 'ppp.homework-draft';

/**
 * True for teacher accounts (administrators included). Reads the staff check the shell
 * remembers after every sign-in, so pupils pay no extra lookup.
 */
export function isStaffAccount() {
  try {
    const id = api.cloudAccountId();
    return Boolean(id) && localStorage.getItem(`ppp.staff.${id}`) === '1';
  } catch { return false; }
}

/**
 * Homework action visibility on learner pages. Teachers get Set as homework in place of
 * starting, unless the account hides Teacher Terminal entry points. Administrators see
 * whichever version they chose with the view switch (view-mode.js): Teacher view gets the
 * teacher's buttons, Student view a pupil's. ('admin', both buttons at once, is no longer
 * returned; the switch replaced it.)
 */
export async function homeworkRole() {
  if (api.currentUser()?.hide_teacher_terminal || !isStaffAccount()) return 'none';
  return teacherMode() ? 'teacher' : 'none';
}

/**
 * Teacher version only (view-mode.js): the subjects the teacher teaches (Account > Subjects I
 * teach), which Past papers and Build a test list in place of a pupil's own subjects.
 * null outside the teacher version, so pupil pages are unchanged.
 */
export async function taughtSubjects() {
  if (!teacherMode()) return null;
  try { return (await api.teacherMySubjects())?.subjects || []; } catch { return []; }
}

/**
 * Remember what to set and open the set-homework page at its second step.
 * draft: { subjectId, kind: 'paper'|'test'|'questions', questionIds?, paperId?, minutes?, title, back: { href, label } }
 */
export function setAsHomework(draft, navigate) {
  try { sessionStorage.setItem(KEY, JSON.stringify({ ...draft, at: Date.now() })); } catch { /* private mode: the page explains */ }
  navigate('/teacher/set-homework');
}

export function readDraft() {
  try { return JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch { return null; }
}

export function clearDraft() {
  try { sessionStorage.removeItem(KEY); } catch { /* nothing to clear */ }
}
