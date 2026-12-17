// The app frame: a top bar (the main sections, and an account menu
// when signed in; Log in / Sign up when signed out) and the outlet that views render into.
// Layouts: 'app' | 'public' | 'focus' (distraction-free runner: no top bar).

import { isEnabled, navGroups } from '../config/phases.js?v=ai-marking-pilot-1';
import { $, $$, focusSection, html, on, setHtml } from '../core/dom.js';
import * as api from '../data/api.js';
import { examkiAccess } from '../data/examki.js';
import { icon } from './icons.js';
import { pppMark } from './logo.js';
import { SUBJECT_SWATCHES } from './subject-colours.js';
import { activeTheme, toggleTheme } from './theme.js';
import { links } from '../core/links.js';
import { installBellHandlers, mountBell, refreshBell } from './notifications.js?v=bell-1';
import { adminView, announce, canSwitchView, rememberAdmin, rememberStaff, setAdminView, teacherMode } from './view-mode.js?v=teacher-view-1';

let root = null;

export const brand = () =>
  html`<a class="brand" href="${links.home()}" aria-label="Pure Past Papers home"><span class="brand__mark" aria-hidden="true">${pppMark()}</span><span class="brand__name">Pure Past Papers</span></a>`;

const navLink = (item, className) =>
  html`<a class="${className}" href="#${item.path}" aria-label="${item.label}" data-nav="${item.path}" data-match="${(item.match || []).join(' ')}">${item.label}${item.feature && !item.pilot && !isEnabled(item.feature) ? html`<span class="badge badge--soon">Soon</span>` : ''}</a>`;

// Which version of the site shows (pupil, teacher, or an administrator's choice) lives in
// view-mode.js. The staff and owner checks are network calls, so their last answers are
// remembered per account to draw the right top bar without a flicker.
const TEACHER_TAB = { path: '/teacher', label: 'Classes' };
// The teacher version's whole top bar: their classes, and the two places homework is set from.
const TEACHER_NAV = [
  TEACHER_TAB,
  { path: '/papers', label: 'Past papers', match: ['/paper'] },
  { path: '/practice', label: 'Build a test' },
];
// Pupils in a class get a Homework tab (after Data Hub, before the staff tab). Remembered like the staff check.
const memberKey = () => `ppp.member.${api.cloudAccountId()}`;
function rememberedMember() {
  try {
    return Boolean(api.cloudAccountId()) && localStorage.getItem(memberKey()) === '1';
  } catch {
    return false;
  }
}
function rememberMember(member) {
  try {
    if (member) localStorage.setItem(memberKey(), '1');
    else localStorage.removeItem(memberKey());
  } catch { /* the tab then appears once the check returns */ }
}
// The 100% page tab sits straight after Data Hub. It shows for everyone once the
// 'completion' feature is on, and before that only for accounts on the early-access list
// (api.previewFeature). That check is a network call, so the answer is remembered per
// account, like the staff check, to draw the tab without a flicker.
const completionKey = () => `ppp.preview.completion.${api.cloudAccountId()}`;
function rememberedCompletion() {
  if (isEnabled('completion')) return true;
  try {
    return Boolean(api.cloudAccountId()) && localStorage.getItem(completionKey()) === '1';
  } catch {
    return false;
  }
}
function rememberCompletion(allowed) {
  try {
    if (allowed) localStorage.setItem(completionKey(), '1');
    else localStorage.removeItem(completionKey());
  } catch { /* the tab then appears once the check returns */ }
}
const completionTab = (className) =>
  html`<a class="${className}" href="${links.complete()}" data-nav="/complete" data-completion-tab
    aria-label="100%: every past paper question">100%</a>`;

const EXAMKI_TAB = { path: '/complete/examki', label: 'Examki' };

const homeworkTab = (className) =>
  html`<a class="${className}" href="#/homework" data-nav="/homework" data-homework-tab>Homework</a>`;

// Every pupil account gets a Classes tab (their classes, homework per class, join a class).
// HOMEWORK_TAB: true keeps the separate Homework tab beside it (option A); false folds
// homework into the Classes tab (option B), which then also lights up on homework pages.
const HOMEWORK_TAB = false;
const classesTab = (className) =>
  html`<a class="${className}" href="#/classes" data-nav="/classes" data-match="/join${HOMEWORK_TAB ? '' : ' /homework'}" data-classes-tab>Classes</a>`;
// Pupil tabs after Data Hub (and 100%): Classes for any pupil account, Homework only for class members in option A.
const pupilTabs = (className, { pupil, member }) =>
  html`${pupil ? classesTab(className) : ''}${member && HOMEWORK_TAB ? homeworkTab(className) : ''}`;

// Administrators only: Student view shows exactly what a pupil sees, Teacher view exactly what a teacher sees.
const viewSwitch = (where) =>
  html`<div class="seg view-switch view-switch--${where}" role="radiogroup" aria-label="Which version of the site you see">
    <span class="view-switch__label" aria-hidden="true">View as</span>
    ${[['student', 'Student'], ['teacher', 'Teacher']].map(([value, label]) =>
      html`<button type="button" class="seg__opt" role="radio" aria-checked="${adminView() === value}" data-view-switch="${value}">${label}</button>`)}
  </div>`;

const themeLabel = () => (activeTheme() === 'dark' ? 'Light mode' : 'Dark mode');

function avatarHex() {
  try {
    const id = api.getProgress().preferences.avatarColour || 'yellow';
    return SUBJECT_SWATCHES.find((swatch) => swatch.id === id)?.hex || SUBJECT_SWATCHES[4].hex;
  } catch {
    return SUBJECT_SWATCHES[4].hex;
  }
}

function frame() {
  const user = api.currentUser();
  const initials = user ? user.display_name.trim().slice(0, 1).toUpperCase() : '';
  const { main, more } = navGroups();
  // Teacher version: teachers always, administrators in Teacher view (view-mode.js).
  const teacher = Boolean(user) && teacherMode();
  const switcher = Boolean(user) && canSwitchView();
  const member = Boolean(user) && rememberedMember();
  // Student version: every cloud account is a pupil here, administrators in Student view included.
  const pupil = Boolean(user) && Boolean(api.cloudAccountId()) && !user.is_demo;
  const completion = Boolean(user) && rememberedCompletion();
  const tabs = (className) => teacher
    ? TEACHER_NAV.map((item) => item === TEACHER_TAB
      ? html`<a class="${className}" href="#${item.path}" data-nav="${item.path}" data-staff-tab>${item.label}</a>`
      : navLink(item, className))
    : html`${main.map((item) => navLink(item, className))}${completion ? completionTab(className) : ''}${pupilTabs(className, { pupil, member })}`;
  return html`<div class="app" data-layout="${user ? 'app' : 'public'}" ${teacher ? 'data-teacher-view' : ''}>
    <header class="topnav">
      ${brand()}
      ${user
        ? html`<nav class="topnav__tabs" aria-label="Main navigation">${tabs('topnav__tab')}</nav>
            <div class="topnav__right">
              ${switcher ? viewSwitch('bar') : ''}
              ${user.is_demo ? html`<button type="button" class="btn btn--sm topnav__leave" data-logout>${icon('logout', { size: 15 })} Sign out of demo</button>` : ''}
              ${api.cloudAccountId() ? html`<span class="bell-slot" data-bell-slot></span>` : ''}
              <details class="menu" data-menu>
                <summary class="avatar" style="--sc:${avatarHex()}" aria-label="Account menu for ${user.display_name}">${initials}</summary>
                <div class="menu__panel card">
                  <p class="menu__who"><strong>${user.display_name}</strong><span class="small muted">${user.is_demo ? 'Demo account' : user.email || 'Your account'}</span></p>
                  ${switcher ? viewSwitch('menu') : ''}
                  <nav class="menu__links" aria-label="More">
                    <span class="menu__tabs">${tabs('menu__item')}</span>
                    ${teacher ? '' : html`${more.map((item) => navLink(item, 'menu__item'))}
                    ${isEnabled('teacherTerminal') ? html`<a class="menu__item" href="#/classes">My classes</a>` : ''}
                    ${api.cloudAccountId() ? html`<a class="menu__item" href="#/join" data-nav="/join">Join a class</a>` : ''}`}
                    <a class="menu__item" href="${links.account()}" data-nav="/account">Account and settings</a>
                  </nav>
                  <div class="menu__foot">
                    <button type="button" class="btn btn--sm" data-theme-toggle>${icon(activeTheme() === 'dark' ? 'sun' : 'moon')}<span>${themeLabel()}</span></button>
                    <button type="button" class="btn btn--sm btn--ghost" data-logout>Log out</button>
                  </div>
                </div>
              </details>
            </div>`
        : html`<nav class="topnav__tabs" aria-label="Main navigation">${main.map((item) => navLink(item, 'topnav__tab'))}</nav>
            <div class="topnav__right">
              <a class="btn btn--sm" href="${links.login()}" data-guest-login>Log in</a>
              <a class="btn btn--sm btn--primary" href="${links.signup()}" data-guest-signup>Sign up</a>
              <details class="menu guest-menu" data-menu>
                <summary class="iconbtn" aria-label="Navigation and appearance">${icon('menu')}</summary>
                <div class="menu__panel card">
                  <nav class="menu__links" aria-label="Guest navigation">
                    ${main.map((item) => navLink(item, 'menu__item'))}
                    <a class="menu__item" href="${links.subjects()}" data-nav="/subjects" data-match="/subject">Subjects</a>
                  </nav>
                  <div class="menu__foot">
                    <button type="button" class="btn btn--sm" data-theme-toggle>${icon(activeTheme() === 'dark' ? 'sun' : 'moon')}<span>${themeLabel()}</span></button>
                  </div>
                </div>
              </details>
            </div>`}
    </header>
    ${!user ? html`<nav class="landing-sections" aria-label="On this page">
      <a href="${links.home('features')}" data-jump="features">Features</a>
      <a href="${links.home('subjects')}" data-jump="subjects">Subjects</a>
      <a href="${links.home('how')}" data-jump="how">How it works</a>
    </nav>` : ''}
    <main id="outlet"></main>
    <footer class="site-foot">
      <p class="site-foot__sign" data-foot-sign>good luck with your revision ✎</p>
      <p>
        Pure Past Papers is an independent revision project. It is not affiliated with AQA, Pearson Edexcel, OCR or WJEC Eduqas. Past papers and mark
        schemes remain the copyright of their exam boards.
      </p>
      <p><a href="/privacy/">Privacy policy</a></p>
    </footer>
  </div>`;
}

export function mountShell(container) {
  root = container;
  render();
  on(root, 'click', '[data-theme-toggle]', () => {
    toggleTheme();
    for (const button of $$('[data-theme-toggle]', root)) {
      const withLabel = Boolean(button.querySelector('span'));
      setHtml(button, html`${icon(activeTheme() === 'dark' ? 'sun' : 'moon')}${withLabel ? html`<span>${themeLabel()}</span>` : ''}`);
      if (!withLabel) button.setAttribute('aria-label', themeLabel());
    }
  });
  on(root, 'click', '[data-logout]', () => api.signOut());
  // Administrators switch between the student and teacher versions; main.js redraws on 'ppp:view-mode'.
  on(root, 'click', '[data-view-switch]', (event, button) => {
    $('[data-menu]', root)?.removeAttribute('open');
    setAdminView(button.dataset.viewSwitch);
  });
  installBellHandlers(root);
  on(root, 'click', '[data-jump]', (event, link) => {
    const target = document.getElementById(link.dataset.jump);
    if (!target) return; // not on the landing page: the link goes home and scrolls there
    event.preventDefault();
    target.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    focusSection(target);
  });
  on(root, 'click', '.menu__item', () => $('[data-menu]', root)?.removeAttribute('open'));
  document.addEventListener('click', (event) => {
    const menu = $('[data-menu]', root);
    if (menu?.open && !menu.contains(event.target)) menu.removeAttribute('open');
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') $('[data-menu]', root)?.removeAttribute('open');
  });
  addEventListener('resize', queueFit);
  document.fonts?.ready.then(queueFit);
}

/** Redraws the frame (call when the signed-in user changes). */
export function render() {
  setHtml(root, frame());
  mountBell(root);
  watchTabs();
  if (!api.cloudAccountId()) return;
  const accountId = api.cloudAccountId();
  const current = () => root.isConnected && api.cloudAccountId() === accountId;
  const drawnTeacher = teacherMode(), drawnSwitch = canSwitchView();
  const drawnMember = rememberedMember(), drawnCompletion = rememberedCompletion();
  const here = () => location.hash.replace(/^#/, '').split('?')[0] || '/';

  // Which version to show: the staff and owner checks together, so an administrator's first
  // visit on a device is not drawn as a teacher and then flipped back to Student view.
  const hidden = api.currentUser().hide_teacher_terminal;
  Promise.all([
    // Accounts that hide the teacher terminal never run the staff check (and are not asked to sign up).
    hidden ? null : api.isTeacher().catch(() => null),
    Promise.resolve(api.isSiteOwner?.() ?? false).catch(() => null),
  ]).then(([staff, owner]) => {
    if (!current()) return;
    if (staff !== null) rememberStaff(staff);
    if (owner !== null) rememberAdmin(owner);
    // The version changed since this frame was drawn: main.js redraws the frame and the page.
    if (teacherMode() !== drawnTeacher || canSwitchView() !== drawnSwitch) return announce();
    const menu = $('.menu__links', root);
    // Accounts that are not staff can ask to become a teacher from the account menu.
    $('[data-teacher-signup]', root)?.remove();
    if (staff === false && !teacherMode()) menu?.insertAdjacentHTML('beforeend', '<a class="menu__item" href="#/teacher-signup" data-teacher-signup>I’m a teacher</a>');
    // Administrators answer teacher requests: from Teacher view when they have the switch
    // (Student view shows exactly what a pupil sees), otherwise always.
    if (owner && (teacherMode() || !canSwitchView())) {
      api.ownerTeacherRequests().then(list => {
        if (!current() || !menu?.isConnected || $('[data-owner-requests]', root)) return;
        // Requests from schools with senior leaders are theirs to answer, so they are not counted here.
        const waiting = list.filter(r => r.status === 'pending' && !r.school_has_slt).length;
        const link = document.createElement('a');
        link.className = 'menu__item';
        link.href = '#/teacher-requests';
        link.dataset.ownerRequests = '';
        link.innerHTML = `Teacher requests${waiting ? ` <span class="count">${waiting}</span>` : ''}`;
        menu.append(link);
      }).catch(() => {});
    }
  }).catch(() => {}); // Role lookups must never interrupt the shell.

  // Redraws only the student version's pupil tabs (Classes, Homework) once the class check is in.
  const redrawPupilTabs = () => {
    if (!current() || teacherMode()) return;
    const member = rememberedMember(), pupil = !api.currentUser().is_demo;
    for (const tab of $$('[data-homework-tab], [data-classes-tab]', root)) tab.remove();
    for (const [selector, className] of [['.topnav__tabs', 'topnav__tab'], ['.menu__tabs', 'menu__item']]) {
      $(selector, root)?.insertAdjacentHTML('beforeend', String(pupilTabs(className, { pupil, member })));
    }
    setActive(here());
  };
  // Pupils in a class: remembered for the student version's tabs and the bell.
  api.myClasses().then(classes => {
    const member = Array.isArray(classes) && classes.length > 0;
    rememberMember(member);
    if (member === drawnMember || !current()) return;
    redrawPupilTabs();
    if (member) refreshBell({ force: true });
  }).catch(() => {}); // Class lookups must never interrupt the shell.

  // Everything below adds student-version tabs only.
  if (drawnTeacher) return;
  if (!isEnabled('completion')) {
    Promise.resolve(api.previewFeature?.('completion') ?? false).then((allowed) => {
      if (!current() || teacherMode()) return;
      rememberCompletion(allowed);
      if (allowed === drawnCompletion) return;
      for (const tab of $$('[data-completion-tab]', root)) tab.remove();
      if (allowed) {
        for (const selector of ['.topnav__tabs', '.menu__tabs']) {
          const hub = $(selector, root)?.querySelector('[data-nav="/hub"]');
          hub?.insertAdjacentHTML('afterend', String(completionTab(selector === '.topnav__tabs' ? 'topnav__tab' : 'menu__item')));
        }
        setActive(here());
      }
    }).catch(() => {}); // An early-access lookup must never interrupt the shell.
  }
  examkiAccess().then(allowed => {
    if (!allowed || !current() || teacherMode()) return;
    for (const [selector, className] of [['.topnav__tabs', 'topnav__tab'], ['.menu__tabs', 'menu__item']]) {
      const anchor = $(selector + ' [data-nav="/flashcards"]', root);
      if (anchor && !anchor.nextElementSibling?.matches('[data-nav="/complete/examki"]')) {
        anchor.insertAdjacentHTML('afterend', String(navLink(EXAMKI_TAB, className)));
      }
    }
    setActive(here());
  }).catch(() => {});
}

export const outlet = () => $('#outlet', root);

// Wide screens: keep the main tabs in the top bar whenever they fit. The number of tabs
// depends on the account (100%, Examki, Classes, Homework, Teacher), so fixed breakpoints
// kept folding the whole row into the account menu on ordinary laptop widths. Instead,
// try each size in turn (full, compact, then compact with an administrator's view switch
// moved into the account menu) and fold into the menu only when none fits. All in one task,
// so no in-between state is painted.
const WIDE = '(min-width: 1081px)';
const FIT_STEPS = ['full', 'compact', 'noswitch'];
function tabsFit(bar, tabs, right) {
  if (tabs.scrollWidth > tabs.clientWidth + 1 || bar.scrollWidth > bar.clientWidth + 1) return false;
  return !right || tabs.getBoundingClientRect().right <= right.getBoundingClientRect().left - 8;
}
function fitTabs() {
  const app = root && $('.app', root);
  const bar = app && $('.topnav', app);
  const tabs = bar && $('.topnav__tabs', bar);
  if (!tabs || !$('.menu__tabs', bar)) { app?.removeAttribute('data-nav-fit'); return; }
  if (!matchMedia(WIDE).matches || bar.offsetParent === null) { app.removeAttribute('data-nav-fit'); return; }
  const right = $('.topnav__right', bar);
  for (const step of FIT_STEPS) {
    app.dataset.navFit = step;
    if (tabsFit(bar, tabs, right)) return;
  }
  app.dataset.navFit = 'fold';
}
let fitQueued = false;
function queueFit() {
  if (fitQueued) return;
  fitQueued = true;
  requestAnimationFrame(() => { fitQueued = false; fitTabs(); });
}
let fitWatcher = null, widthWatcher = null;
function watchTabs() {
  fitWatcher?.disconnect();
  widthWatcher?.disconnect();
  const bar = $('.topnav', root);
  if (!bar) return;
  // Tabs, the bell and the view switch arrive after the first draw.
  fitWatcher = new MutationObserver(queueFit);
  fitWatcher.observe(bar, { childList: true, subtree: true, characterData: true });
  // The bar's width also changes without a resize event: a page's scroll bar coming or
  // going, or the bar coming back after a full-screen page. Only a width change re-measures,
  // so the bar's own height change while fitting cannot loop.
  let lastWidth = -1;
  widthWatcher = typeof ResizeObserver === 'function' ? new ResizeObserver(([entry]) => {
    const width = Math.round(entry.contentRect.width);
    if (width === lastWidth) return;
    lastWidth = width;
    queueFit();
  }) : null;
  widthWatcher?.observe(bar);
  fitTabs();
}

function setActive(path) {
  for (const link of $$('[data-nav]', root)) {
    const target = link.dataset.nav;
    const prefixes = [target, ...(link.dataset.match?.split(' ').filter(Boolean) ?? [])];
    const belongsToExamki = path === EXAMKI_TAB.path || path.startsWith(EXAMKI_TAB.path + '/');
    const active = target === '/complete' && belongsToExamki ? false : target === '/' ? path === '/' : prefixes.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));
    link.classList.toggle('is-active', active);
    if (active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
}

/** Marks the active nav item, refreshes the answered count and applies the route's layout. */
export function setRoute(path, layout = null, full = path) {
  // Keep public browsing context when the student chooses to make an account.
  // Auth and in-progress session URLs are not useful destinations after signing in.
  const returnTo = path === '/' || /^\/(?:login|signup|forgot-password|reset-password|session)(?:\/|$)/.test(path) ? null : full;
  const login = $('[data-guest-login]', root);
  const signup = $('[data-guest-signup]', root);
  if (login) login.setAttribute('href', links.login(returnTo));
  if (signup) signup.setAttribute('href', links.signup(returnTo));
  const app = $('.app', root);
  app.dataset.layout = layout || (api.isSignedIn() ? 'app' : 'public');
  app.dataset.page = path === '/' && !api.isSignedIn() ? 'landing' : 'inner';
  $('[data-menu]', root)?.removeAttribute('open');
  // The sign-off wishes pupils luck; on teacher pages (and Practice in teacher mode) it speaks to teachers.
  const sign = $('[data-foot-sign]', root);
  const teacherPage = teacherMode() || /^\/teacher(?:\/|$)/.test(path) || (path === '/practice' && /[?&]homework=/.test(full));
  if (sign) sign.textContent = teacherPage ? 'happy teaching ✎' : 'good luck with your revision ✎';
  setActive(path);
  refreshBell();
  // Leaving a full-screen layout (sitting a paper) shows the bar again: measure it now.
  fitTabs();
}

