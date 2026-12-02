// The app frame: a top bar (the main sections, the answered count and an account menu
// when signed in; Log in / Sign up when signed out) and the outlet that views render into.
// Layouts: 'app' | 'public' | 'focus' (distraction-free runner: no top bar).

import { isEnabled, navGroups } from '../config/phases.js?v=ai-marking-pilot-1';
import { $, $$, focusSection, html, on, setHtml } from '../core/dom.js';
import * as api from '../data/api.js';
import { icon } from './icons.js';
import { pppMark } from './logo.js';
import { SUBJECT_SWATCHES } from './subject-colours.js';
import { activeTheme, toggleTheme } from './theme.js';
import { links } from '../core/links.js';
import { installBellHandlers, mountBell, refreshBell } from './notifications.js?v=bell-1';

let root = null;

export const brand = () =>
  html`<a class="brand" href="${links.home()}" aria-label="Pure Past Papers home"><span class="brand__mark" aria-hidden="true">${pppMark()}</span><span class="brand__name">Pure Past Papers</span></a>`;

const navLink = (item, className) =>
  html`<a class="${className}" href="#${item.path}" aria-label="${item.label}" data-nav="${item.path}" data-match="${(item.match || []).join(' ')}">${item.label}${item.feature && !item.pilot && !isEnabled(item.feature) ? html`<span class="badge badge--soon">Soon</span>` : ''}</a>`;

// Staff accounts get a "Teacher terminal" tab after the student tabs. The staff check is a
// network call, so the last answer is remembered per account to draw the tab without a flicker.
const TEACHER_TAB = { path: '/teacher', label: 'Teacher terminal', staff: true };
const staffKey = () => `ppp.staff.${api.cloudAccountId()}`;
function rememberedStaff() {
  try {
    return Boolean(api.cloudAccountId()) && localStorage.getItem(staffKey()) === '1';
  } catch {
    return false;
  }
}
function rememberStaff(staff) {
  try {
    if (staff) localStorage.setItem(staffKey(), '1');
    else localStorage.removeItem(staffKey());
  } catch { /* storage can be blocked; the tab then appears once the check returns */ }
}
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
const homeworkTab = (className) =>
  html`<a class="${className}" href="#/homework" data-nav="/homework" data-homework-tab>Homework</a>`;

const teacherTab = (className) =>
  html`<a class="${className} ${className}--staff" href="#${TEACHER_TAB.path}" data-nav="${TEACHER_TAB.path}" data-staff-tab>${icon('cap', { size: 16 })}<span>Teacher<span class="staff-tab__more"> terminal</span></span></a>`;

const themeLabel = () => (activeTheme() === 'dark' ? 'Light mode' : 'Dark mode');

function answeredCount() {
  try {
    return new Set(api.getProgress().question_attempts.map((attempt) => attempt.question_id)).size;
  } catch {
    return 0;
  }
}

function avatarHex() {
  try {
    const id = api.getProgress().preferences.avatarColour || 'yellow';
    return SUBJECT_SWATCHES.find((swatch) => swatch.id === id)?.hex || SUBJECT_SWATCHES[4].hex;
  } catch {
    return SUBJECT_SWATCHES[4].hex;
  }
}

// "Join a class" in the account menu: opens a code box in place; Join goes to the normal
// join page (#/join/<code>), which shows the class and what the teacher can see first.
const JOIN_CODE = /^[A-F0-9]{10}$/;
const joinClassItem = () => html`<details class="menu__join" data-join-menu>
    <summary class="menu__item">Join a class</summary>
    <form class="menu__join-form" data-join-menu-form novalidate>
      <label class="field"><span class="field__label">Class code</span>
        <input class="input input--code" name="code" maxlength="10" autocapitalize="characters" autocomplete="off" spellcheck="false" placeholder="3F9A0C71B2" /></label>
      <p class="form-error small" role="alert" data-join-menu-error hidden></p>
      <button class="btn btn--sm btn--primary">Join</button>
    </form>
  </details>`;

function frame() {
  const user = api.currentUser();
  const initials = user ? user.display_name.trim().slice(0, 1).toUpperCase() : '';
  const { main, more } = navGroups();
  const staff = Boolean(user) && rememberedStaff();
  const member = Boolean(user) && rememberedMember();
  return html`<div class="app" data-layout="${user ? 'app' : 'public'}">
    <header class="topnav">
      ${brand()}
      ${user
        ? html`<nav class="topnav__tabs" aria-label="Main navigation">${main.map((item) => navLink(item, 'topnav__tab'))}${member ? homeworkTab('topnav__tab') : ''}${staff ? teacherTab('topnav__tab') : ''}</nav>
            <div class="topnav__right">
              ${user.is_demo ? html`<button type="button" class="btn btn--sm topnav__leave" data-logout>${icon('logout', { size: 15 })} Sign out of demo</button>` : ''}
              <a class="tag topnav__count" href="${links.hub()}" data-answered>${answeredCount()} answered</a>
              ${api.cloudAccountId() ? html`<span class="bell-slot" data-bell-slot></span>` : ''}
              <details class="menu" data-menu>
                <summary class="avatar" style="--sc:${avatarHex()}" aria-label="Account menu for ${user.display_name}">${initials}</summary>
                <div class="menu__panel card">
                  <p class="menu__who"><strong>${user.display_name}</strong><span class="small muted">${user.is_demo ? 'Demo account' : user.email || 'Your account'}</span></p>
                  <nav class="menu__links" aria-label="More">
                    <span class="menu__tabs">${main.map((item) => navLink(item, 'menu__item'))}${member ? homeworkTab('menu__item') : ''}${staff ? teacherTab('menu__item') : ''}</span>
                    ${more.map((item) => navLink(item, 'menu__item'))}
                    ${isEnabled('teacherTerminal') ? html`<a class="menu__item" href="#/classes">My classes</a>` : ''}
                    ${api.cloudAccountId() ? joinClassItem() : ''}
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
      <p class="site-foot__sign">good luck with your revision ✎</p>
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
  installBellHandlers(root);
  on(root, 'click', '[data-jump]', (event, link) => {
    const target = document.getElementById(link.dataset.jump);
    if (!target) return; // not on the landing page: the link goes home and scrolls there
    event.preventDefault();
    target.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    focusSection(target);
  });
  on(root, 'click', '.menu__item', (event, item) => {
    if (item.closest('[data-join-menu]')) {
      setTimeout(() => $('[data-join-menu]', root)?.open && $('[data-join-menu] input', root)?.focus());
      return;
    }
    $('[data-menu]', root)?.removeAttribute('open');
  });
  on(root, 'submit', '[data-join-menu-form]', (event, form) => {
    event.preventDefault();
    const code = String(new FormData(form).get('code') || '').replace(/\s+/g, '').toUpperCase();
    const error = $('[data-join-menu-error]', form);
    if (!JOIN_CODE.test(code)) {
      error.textContent = code ? 'Codes are 10 letters and numbers, A to F and 0 to 9.' : 'Type the code your teacher gave you.';
      error.hidden = false;
      return;
    }
    error.hidden = true;
    form.reset();
    $('[data-join-menu]', root)?.removeAttribute('open');
    $('[data-menu]', root)?.removeAttribute('open');
    location.hash = '#/join/' + code;
  });
  document.addEventListener('click', (event) => {
    const menu = $('[data-menu]', root);
    if (menu?.open && !menu.contains(event.target)) menu.removeAttribute('open');
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') $('[data-menu]', root)?.removeAttribute('open');
  });
}

/** Redraws the frame (call when the signed-in user changes). */
export function render() {
  setHtml(root, frame());
  mountBell(root);
  if (!api.cloudAccountId()) return;
  const drawn = rememberedStaff(), drawnMember = rememberedMember();
  api.myClasses().then(classes => {
    const member = Array.isArray(classes) && classes.length > 0;
    rememberMember(member);
    if (member === drawnMember || !root.isConnected) return;
    for (const tab of $$('[data-homework-tab]', root)) tab.remove();
    if (member) {
      for (const [selector, className] of [['.topnav__tabs', 'topnav__tab'], ['.menu__tabs', 'menu__item']]) {
        const bar = $(selector, root), staffTab = bar?.querySelector('[data-staff-tab]');
        if (staffTab) staffTab.insertAdjacentHTML('beforebegin', String(homeworkTab(className)));
        else bar?.insertAdjacentHTML('beforeend', String(homeworkTab(className)));
      }
      setActive(location.hash.replace(/^#/, '').split('?')[0] || '/');
      refreshBell({ force: true });
    }
  }).catch(() => {}); // Class lookups must never interrupt the shell.
  api.isTeacher().then(staff => {
    rememberStaff(staff);
    if (!root.isConnected) return;
    // Accounts that are not staff can ask to become a teacher from the account menu.
    $('[data-teacher-signup]', root)?.remove();
    if (!staff) $('.menu__links', root)?.insertAdjacentHTML('beforeend', '<a class="menu__item" href="#/teacher-signup" data-teacher-signup>I\u2019m a teacher</a>');
    if (staff === drawn) return;
    // Add or take away only the tab, so the page below is left alone.
    for (const tab of $$('[data-staff-tab]', root)) tab.remove();
    if (staff) {
      for (const [selector, className] of [['.topnav__tabs', 'topnav__tab'], ['.menu__tabs', 'menu__item']]) {
        $(selector, root)?.insertAdjacentHTML('beforeend', String(teacherTab(className)));
      }
      setActive(location.hash.replace(/^#/, '').split('?')[0] || '/');
    }
  }).catch(() => {}); // A staff lookup must never interrupt the student shell.
  // Site owners approve teacher requests.
  api.isSiteOwner?.().then(owner => {
    const menu = $('.menu__links', root);
    if (!owner || !menu?.isConnected) return;
    api.ownerTeacherRequests().then(list => {
      if (!menu.isConnected) return;
      const waiting = list.filter(r => r.status === 'pending').length;
      const link = document.createElement('a');
      link.className = 'menu__item';
      link.href = '#/teacher-requests';
      link.innerHTML = `Teacher requests${waiting ? ` <span class="count">${waiting}</span>` : ''}`;
      menu.append(link);
    }).catch(() => {});
  }).catch(() => {});
}

export const outlet = () => $('#outlet', root);

function setActive(path) {
  for (const link of $$('[data-nav]', root)) {
    const target = link.dataset.nav;
    const prefixes = [target, ...(link.dataset.match?.split(' ').filter(Boolean) ?? [])];
    const active = target === '/' ? path === '/' : prefixes.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));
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
  const count = $('[data-answered]', root);
  if (count) count.textContent = `${answeredCount()} answered`;
  setActive(path);
  refreshBell();
}

