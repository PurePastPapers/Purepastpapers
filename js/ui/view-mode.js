// Which version of the site a signed-in account sees.
//
//   Pupils (every account that is not staff): the student version. Unchanged.
//   Teachers (staff who are not administrators): the teacher version, always. A short top bar
//     (Classes, Past papers, Build a test) and none of the revision extras.
//   Administrators (site owners: William, Aaron and Mimanshak): either version, chosen with the
//     view switch. Student view is exactly what a pupil sees; Teacher view is exactly what a
//     teacher sees. The choice is remembered on each device and starts on Student view.
//
// The staff and owner checks are network calls, so the shell remembers the last answers per
// account (ppp.staff.<id>, ppp.owner.<id>) and this module reads them without waiting.
// A change of version fires 'ppp:view-mode' on document; main.js redraws the frame and route.
import * as api from '../data/api.js';

const read = (key) => {
  try { return localStorage.getItem(key); } catch { return null; }
};
const write = (key, value) => {
  try {
    if (value == null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch { /* storage can be blocked: the checks then run again on the next visit */ }
};
const account = () => {
  const user = api.currentUser();
  return user && !user.is_demo ? api.cloudAccountId() : null;
};

/** True when the account was staff (a teacher or an administrator) at the last check. */
export function rememberedStaff() {
  const id = account();
  return Boolean(id) && !api.currentUser()?.hide_teacher_terminal && read(`ppp.staff.${id}`) === '1';
}
export function rememberStaff(staff) {
  const id = account();
  if (id) write(`ppp.staff.${id}`, staff ? '1' : null);
}

/** True when the account was an administrator (public.site_owners) at the last check. */
export function rememberedAdmin() {
  const id = account();
  return Boolean(id) && read(`ppp.owner.${id}`) === '1';
}
export function rememberAdmin(admin) {
  const id = account();
  if (id) write(`ppp.owner.${id}`, admin ? '1' : null);
}

/** An administrator's chosen version: 'student' (the default) or 'teacher'. */
export function adminView() {
  const id = account();
  return id && read(`ppp.view.${id}`) === 'teacher' ? 'teacher' : 'student';
}

/** Administrators only: true when the view switch should be drawn. */
export const canSwitchView = () => rememberedStaff() && rememberedAdmin();

/** True when the teacher version of the site is showing. */
export function teacherMode() {
  if (!rememberedStaff()) return false;
  return rememberedAdmin() ? adminView() === 'teacher' : true;
}

/** Administrators: choose a version. Fires 'ppp:view-mode' when it changes. */
export function setAdminView(view) {
  const id = account();
  if (!id || !canSwitchView()) return;
  const before = teacherMode();
  write(`ppp.view.${id}`, view === 'teacher' ? 'teacher' : null);
  if (teacherMode() !== before) announce({ chosen: true });
}

/** Tells main.js the version changed, so it redraws the frame and the current page. */
export function announce(detail = {}) {
  document.dispatchEvent(new CustomEvent('ppp:view-mode', { detail: { teacher: teacherMode(), ...detail } }));
}
