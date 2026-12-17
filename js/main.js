// Entry point: restores the session, draws the frame and runs the hash router.
// Each view module exports `mount(element, context)` and may return a cleanup function.
// Views are loaded on demand, so a problem in one view never stops the others loading.

import { observeSourceImages } from './data/source-images.js';
import { observeExaminerReports } from './data/examiner-reports.js';
import { APP } from './config/app.config.js';
import { isEnabled } from './config/phases.js?v=ai-marking-pilot-1';
import { $, html, setHtml } from './core/dom.js';
import * as api from './data/api.js';
import * as shell from './ui/shell.js?v=teacher-view-1-nav-fit-2';
import { teacherMode } from './ui/view-mode.js?v=teacher-view-1';
import { tintPage } from './ui/subject-colours.js';
import { revealOnScroll } from './ui/motion.js';
import { installZoom } from './ui/zoom.js';
import { installAssessmentAudioBounds } from './ui/assessment-resources.js';
import { installModuleScopeHandlers } from './ui/module-scope.js';
import { installSetTextHandlers } from './ui/set-text-scope.js';
import { getBundle, getSubjects } from './data/content-repository.js';
import { closeWelcome } from './ui/welcome.js';
import { openPrivacyGate } from './ui/privacy-gate.js';
import { startMistakeLog } from './ui/mistakes.js';
import { banner, loadingBlock, toast } from './ui/ui.js';
import { links } from './core/links.js';

// Keep the Practice routes on the same release as their PDF modules.
const exportedTestsView = () => import('./ui/views/exported-tests.js?v=exported-tests-2');
const terminalView = () => import('./ui/views/teacher-terminal.js?v=marks-retry-1');
const pupilClassesView = () => import('./ui/views/pupil-classes.js?v=school-onboarding-1');
const joinView = () => import('./ui/views/join-class.js?v=school-progress-1');
const homeworkView = name => async () => ({ mount: (await import('./ui/views/homework.js?v=mistakes-1-paper-ink-1'))[name] });
const personalisedView = name => async () => ({ mount: (await import('./ui/views/personalised-homework.js?v=mistakes-1'))[name] });
const papersView = () => import('./ui/views/papers.js?v=set-from-1-teacher-view-1-practice-audit-1');
const comingSoonView = () => import('./ui/views/coming-soon.js?v=ai-marking-pilot-1');
let flashcardsStyles;
function flashcardsView() {
  flashcardsStyles ??= new Promise((resolve, reject) => {
    const stylesheet = document.createElement('link');
    stylesheet.rel = 'stylesheet';
    stylesheet.href = new URL('../css/flashcards.css?v=cram-1', import.meta.url);
    stylesheet.addEventListener('load', resolve, { once: true });
    stylesheet.addEventListener('error', () => {
      stylesheet.remove();
      flashcardsStyles = undefined;
      reject(new Error('Flashcards styles could not load.'));
    }, { once: true });
    document.head.append(stylesheet);
  });
  return Promise.all([import('./ui/views/flashcards.js?v=daily-new-1'), flashcardsStyles]).then(([view]) => view);
}

/**
 * auth: true       → signed-in users only (others are sent to log in, then returned)
 * guestOnly: true  → signed-out users only
 * feature          → shows the coming-soon page until that feature flag is enabled
 * layout: 'focus'  → hides the navigation (used while sitting a paper or test)
 */
const ROUTES = [
  { path: '/', load: () => (api.isSignedIn() ? import('./ui/views/dashboard.js?v=examki-nav-2-teacher-view-1') : import('./ui/views/landing.js?v=school-onboarding-1')) },
  { path: '/login', load: () => import('./ui/views/auth.js?v=audit-fixes-1'), guestOnly: true, options: { mode: 'login' } },
  { path: '/signup', load: () => import('./ui/views/auth.js?v=audit-fixes-1'), guestOnly: true, options: { mode: 'signup' } },
  { path: '/forgot-password', load: () => import('./ui/views/recovery.js'), guestOnly: true, options: { mode: 'forgot' } },
  { path: '/reset-password', load: () => import('./ui/views/recovery.js'), options: { mode: 'reset' } },
  { path: '/subjects', load: () => import('./ui/views/subjects.js?v=schools-4') },
  { path: '/subject/:subjectId', load: () => import('./ui/views/subject.js') },
  { path: '/papers', load: papersView, options: { paperType: 'real_past_paper' } },
  { path: '/paper/:subjectId/:paperId', load: () => import('./ui/views/paper.js?v=paper-scripts-2-practice-audit-1') },
  { path: '/practice', load: () => import('./ui/views/practice.js?v=mistakes-1-paper-ink-1-teacher-view-1-answer-editor-2-practice-audit-1') },
  { path: '/practice/exported', load: exportedTestsView },
  { path: '/practice/exported/:paperId', load: exportedTestsView },
  { path: '/session/:sessionId', load: () => import('./ui/views/session.js?v=mistakes-1-paper-ink-1-answer-editor-1-whole-test-5'), layout: 'focus' },
  { path: '/flashcards', load: flashcardsView, auth: true },
  { path: '/hub', load: () => import('./ui/views/hub.js?v=ai-filter-1'), auth: true },
  { path: '/hub/preset', load: () => import('./ui/views/hub-preset.js?v=hub-builder-5'), auth: true },
  { path: '/hub/study-summary', load: async () => ({ mount: () => location.replace(links.studySummary()) }), auth: true },
  // Early access only until FEATURES.completion is on; the view checks access itself.
  { path: '/complete', load: () => import('./ui/views/complete.js?v=examki-nav-2'), auth: true },
  { path: '/complete/examki', load: () => import('./ui/views/examki.js?v=examki-quota-2-memory-5-league-1-mistakes-1-copy-1-grades-1-paper-ink-1-answer-editor-1-ai-2'), auth: true },
  { path: '/complete/examki/study', load: () => import('./ui/views/examki.js?v=examki-quota-2-memory-5-league-1-mistakes-1-copy-1-grades-1-paper-ink-1-answer-editor-1-ai-2'), auth: true, layout: 'focus', options: { mode: 'study' } },
  { path: '/ai-papers', load: papersView, feature: 'aiPastPapers', options: { paperType: 'ai_past_paper' } },
  { path: '/predicted', load: papersView, feature: 'predictedPapers', options: { paperType: 'predicted_paper' } },
  { path: '/ai-marking', load: comingSoonView, feature: 'aiMarking', always: true },
  { path: '/notifications', load: () => import('./ui/views/notifications.js?v=bell-1'), auth: true },
  { path: '/account', load: () => import('./ui/views/account.js?v=teacher-view-1'), auth: true },
  { path: '/teacher', load: terminalView, auth: true, staff: true },
  { path: '/teacher/class/:classId', load: terminalView, auth: true, staff: true },
  { path: '/teacher/class/:classId/hub', load: () => import('./ui/views/class-hub.js?v=class-hub-2'), auth: true, staff: true },
  { path: '/teacher/class/:classId/pupil/:studentId', load: () => import('./ui/views/teacher-pupil.js?v=pupil-progress-1'), auth: true, staff: true },
  { path: '/teacher/class/:classId/settings', load: terminalView, auth: true, staff: true },
  { path: '/teacher/school', load: () => import('./ui/views/school-boards.js?v=schools-5'), auth: true, staff: true },
  { path: '/teacher/school/progress', load: () => import('./ui/views/school-progress.js?v=school-onboarding-1'), auth: true, staff: true },
  { path: '/teacher/school/pupil/:studentId', load: () => import('./ui/views/school-pupil.js?v=slt-tools-1'), auth: true, staff: true },
  { path: '/teacher/set-homework', load: () => import('./ui/views/set-homework-from.js?v=set-from-1'), auth: true, staff: true },
  { path: '/teacher/class/:classId/homework', load: () => import('./ui/views/set-homework.js?v=homework-manage-1'), auth: true, staff: true },
  { path: '/teacher/results/:homeworkId', load: homeworkView('mountHomeworkResults'), auth: true, staff: true },
  { path: '/homework', load: homeworkView('mountStudentHomework'), auth: true, member: true },
  { path: '/homework/personalised/:homeworkId', load: homeworkView('mountHomeworkStart'), auth: true, member: true },
  { path: '/homework/personalised/:homeworkId/do', load: personalisedView('mountStudentPersonalisedSession'), auth: true, member: true },
  { path: '/homework/:homeworkId', load: homeworkView('mountHomeworkStart'), auth: true, member: true },
  { path: '/homework/:homeworkId/do', load: homeworkView('mountHomeworkSession'), auth: true, member: true },
  { path: '/teacher/class/:classId/personalised', load: () => import('./ui/views/set-homework.js?v=homework-manage-1'), auth: true, staff: true },
  { path: '/teacher/personalised/:homeworkId', load: personalisedView('mountTeacherPersonalisedResults'), auth: true, staff: true },
  { path: '/teacher/mark/:homeworkId/:question', load: () => import('./ui/views/mark-by-question.js'), auth: true, staff: true },
  { path: '/teacher/review/:homeworkId/:studentId', load: () => import('./ui/views/homework-review.js?v=marking-1'), auth: true, staff: true },
  { path: '/classes', load: pupilClassesView, auth: true },
  { path: '/classes/:classId', load: pupilClassesView, auth: true },
  { path: '/join', load: joinView },
  { path: '/join/:code', load: joinView },
  { path: '/teacher-signup', load: () => import('./ui/views/teacher-apply.js?v=school-onboarding-1'), auth: true },
  { path: '/teacher-preview', load: () => import('./teacher/preview.js?v=teacher-signup-1'), auth: true },
  { path: '/teacher-requests', load: () => import('./ui/views/teacher-requests.js?v=school-onboarding-1'), auth: true },
  { path: '/studio', load: () => import('./ui/views/studio.js'), auth: true },
].map((route) => {
  const keys = [];
  const pattern = route.path.replace(/:([A-Za-z]+)/g, (_, key) => {
    keys.push(key);
    return '([^/]+)';
  });
  return { ...route, keys, regex: new RegExp(`^${pattern}/?$`) };
});

function parseLocation() {
  const [rawPath, queryString = ''] = (location.hash.slice(1) || '/').split('?');
  const path = rawPath.startsWith('/') ? rawPath : `/${rawPath}`;
  const query = Object.fromEntries(new URLSearchParams(queryString));
  for (const route of ROUTES) {
    const match = path.match(route.regex);
    if (!match) continue;
    const params = Object.fromEntries(route.keys.map((key, index) => [key, decodeURIComponent(match[index + 1])]));
    return { route, path, query, params, full: queryString ? `${path}?${queryString}` : path };
  }
  return { route: null, path, query, params: {}, full: path };
}

export function navigate(target, { replace = false } = {}) {
  const hash = `#${target}`;
  if (location.hash === hash) return void handleRoute();
  replacing = replace;
  if (replace) location.replace(hash);
  else location.hash = hash;
}

// ── this tab's history, so "Back" buttons can return to the page a student came from ──
// Each history entry is stamped with its position; `trail[position]` is the route shown there.
const trail = [];
let position = -1;
let replacing = false;

function recordHistory(full) {
  let index = history.state?.pppIndex;
  if (!Number.isInteger(index)) {
    index = replacing ? Math.max(position, 0) : position + 1;
    trail.length = index; // a new entry drops any forward history
    try {
      history.replaceState({ ...(history.state || {}), pppIndex: index }, '');
    } catch {}
  }
  replacing = false;
  trail[index] = full;
  position = index;
}

/** Routes that make no sense to return to with a Back button. */
const notReturnable = (route) => !route || route.startsWith('/session/') || route.startsWith('/login') || route.startsWith('/signup');

/** Where `back(fallback)` will go: the previous page in this tab if there is a sensible one, else `fallback`. */
export function backTarget(fallback) {
  const previous = trail[position - 1];
  return notReturnable(previous) ? fallback : previous;
}

/**
 * Leaves the current page: steps back through browser history when the previous page is a
 * sensible place to return to, otherwise replaces this entry with `fallback`. Either way the
 * page being left does not stay in the way of the browser's own Back button.
 */
export function back(fallback) {
  if (!notReturnable(trail[position - 1])) history.back();
  else navigate(fallback, { replace: true });
}

let cleanup = null;
let navigation = 0;
let afterAuth = null; // where to go once a log-in or sign-up succeeds

async function handleRoute() {
  const ticket = ++navigation;
  const { route, path, query, params, full } = parseLocation();
  recordHistory(full);
  const signedIn = api.isSignedIn();

  let load = route?.load;
  let options = { ...(route?.options || {}) };
  let needsAuth = Boolean(route?.auth);
  if (route?.feature) {
    if (route.always || !isEnabled(route.feature)) load = comingSoonView;
    else needsAuth = true;
    options.feature = route.feature;
  }
  if (route && needsAuth && !signedIn) return navigate(links.login(full).slice(1), { replace: true });
  if (route?.guestOnly && signedIn) {
    const target = afterAuth || (query.next?.startsWith('/') ? query.next : '/');
    afterAuth = null;
    return navigate(target, { replace: true });
  }
  // The teacher version has no student home page: Home is the teacher's classes.
  if (path === '/' && signedIn && teacherMode()) return navigate('/teacher', { replace: true });

  try {
    cleanup?.();
  } catch (error) {
    console.error(error);
  }
  cleanup = null;

  if (api.inTeacherPreview?.() && !path.startsWith('/teacher')) {
    (await import('./teacher/preview.js?v=teacher-signup-1')).endPreview(); // leaving the terminal ends the preview
  }
  shell.setRoute(path, route?.layout || null, full);
  tintPage(null); // subject pages set their own tint once they know the subject
  // Each navigation renders into its own element, so a slow view can never paint over a newer one.
  const view = document.createElement('div');
  view.className = 'view';
  setHtml(view, loadingBlock());
  shell.outlet().replaceChildren(view);
  window.scrollTo(0, 0);

  const context = {
    path,
    query,
    params,
    options,
    navigate,
    back,
    backTarget,
    refresh: handleRoute,
    /** Call before signing in or up to choose where the student lands afterwards. */
    afterAuth: (target) => {
      afterAuth = target;
    },
    setTitle: (title) => {
      document.title = title ? `${title} · ${APP.name}` : APP.name;
    },
  };

  try {
    let permitted = Boolean(route);
    if (route?.staff) permitted = await api.isTeacher();
    if (route?.member && !isEnabled('teacherTerminal')) {
      permitted = Boolean(api.cloudAccountId() && (await api.myClasses()).length);
    }
    if (ticket !== navigation) return;
    if (!permitted) {
      context.setTitle('Page not found');
      setHtml(
        view,
        html`<div class="empty">
          <h1 class="empty__title">That page does not exist</h1>
          <p class="empty__text">The link may be out of date.</p>
          <a class="btn btn--primary" href="${links.home()}">Go to the home page</a>
        </div>`,
      );
      return;
    }
    const module = await load();
    if (ticket !== navigation) return;
    let viewContext = context;
    if (path.startsWith('/teacher/results/') || path.startsWith('/teacher/personalised/') || path.startsWith('/homework/')) {
      const { withReview } = await import('./teacher/review-adapter.js?v=teacher-4');
      if (ticket !== navigation) return;
      if (path.includes('/personalised/')) viewContext = { ...context, decorateHomeworkContext: withReview };
      else viewContext = withReview(context, path.startsWith('/teacher/results/') ? api.teacherHomeworkResults : undefined);
    }
    const dispose = await module.mount(view, viewContext);
    if (ticket !== navigation) {
      if (typeof dispose === 'function') dispose();
      return;
    }
    const stopReveals = revealOnScroll(view);
    cleanup = () => {
      try {
        if (typeof dispose === 'function') dispose();
      } finally {
        stopReveals();
      }
    };
    if (!view.contains(document.activeElement)) $('h1', view)?.focus({ preventScroll: true });
  } catch (error) {
    console.error(error);
    if (ticket !== navigation) return;
    if (isStaleCodeError(error) && reloadForNewCode()) return;
    setHtml(
      view,
      html`${banner(html`<strong>Something went wrong loading this page.</strong><br /><span class="small">${error.message}</span>`, { type: 'error' })}
        <p style="margin-top:16px"><button type="button" class="btn" data-retry>Try again</button></p>`,
    );
    $('[data-retry]', view)?.addEventListener('click', isStaleCodeError(error) ? () => location.reload() : handleRoute);
  }
}

/**
 * After a new version of the site goes live, a tab that was already open still holds the
 * old copies of shared modules, so a page loaded afterwards can ask them for something
 * they do not have ("does not provide an export named …"), or its file can fail to load.
 * Only a full reload fixes that, so do it once (not again within a minute, to avoid loops).
 */
const STALE_CODE = /does not provide an export named|doesn't provide an export named|Importing binding name|dynamically imported module|Importing a module script failed|error loading dynamically imported module/i;
function isStaleCodeError(error) {
  return STALE_CODE.test(String(error?.message || error));
}
function reloadForNewCode() {
  const key = 'ppp:reloaded-for-new-code';
  try {
    const last = Number(sessionStorage.getItem(key)) || 0;
    if (Date.now() - last < 60_000) return false;
    sessionStorage.setItem(key, String(Date.now()));
  } catch {
    return false;
  }
  location.reload();
  return true;
}

async function start() {
  observeSourceImages();
  observeExaminerReports();
  installZoom();
  installAssessmentAudioBounds();
  installModuleScopeHandlers({
    getSubject: async (id) => (await getSubjects()).find((subject) => subject.subject_id === id) || null,
    getSpec: async (id) => (await getBundle(id)).spec,
  });
  installSetTextHandlers({
    getSubject: async (id) => (await getSubjects()).find((subject) => subject.subject_id === id) || null,
    getQuestions: async (id) => (await getBundle(id)).questions,
  });
  await api.init();
  shell.mountShell(document.getElementById('app'));
  document.dispatchEvent(new Event('ppp:app-ready'));
  api.events.on('auth', (user) => {
    if (user) closeWelcome();
    shell.render();
    if (user) handleRoute(); // guest-only pages redirect onwards from here
    else navigate('/'); // signed out or account deleted
  });
  // The version of the site changed (a role check came back different, or an administrator used
  // the view switch): redraw the frame, then the page. A switch opens that version's home page.
  document.addEventListener('ppp:view-mode', (event) => {
    shell.render();
    if (event.detail?.chosen) navigate(event.detail.teacher ? '/teacher' : '/');
    else handleRoute();
  });
  // An account that hasn't agreed to the current privacy policy stays in guest mode until it answers.
  api.events.on('privacy', () => openPrivacyGate());
  window.addEventListener('hashchange', handleRoute);
  window.addEventListener('unhandledrejection', (event) => {
    console.error(event.reason);
    toast(event.reason?.message || 'Something went wrong.', { type: 'error' });
  });
  handleRoute();
  if (api.privacyQuestion()) openPrivacyGate();
  startMistakeLog();
}

start().catch((error) => {
  console.error(error);
  document.dispatchEvent(new Event('ppp:app-startup-failed'));
});
