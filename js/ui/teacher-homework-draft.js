// "Set as homework" from ordinary Practice and Past papers, for teacher accounts.
// The chosen content is kept for the tab in sessionStorage, then the teacher lands on
// /teacher/set-homework, which skips "What should they do?" and asks only which class
// and the Who and when details. Pupils never see these buttons.
import * as api from '../data/api.js';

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
 * starting, and administrators get both, unless the account hides Teacher Terminal entry points.
 */
export async function homeworkRole() {
  if (api.currentUser()?.hide_teacher_terminal || !isStaffAccount()) return 'none';
  try { return (await api.isSiteOwner()) ? 'admin' : 'teacher'; } catch { return 'teacher'; }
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
