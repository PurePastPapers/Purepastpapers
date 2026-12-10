// The notification bell (top bar, every signed-in page), its dropdown and the pupil
// homework badge. Notifications are on the site only; nothing here sends email.
// Only cloud accounts have notifications: browser-only and demo accounts see no bell.

import { $, $$, html, on, setHtml } from '../core/dom.js';
import * as api from '../data/api.js';
import { icon } from './icons.js';

const POLL_MS = 120_000;
const REFRESH_GAP_MS = 30_000;

const enc = encodeURIComponent;
const homeworkHref = (d) => (d.personalised ? `#/homework/personalised/${enc(d.homework_id)}` : `#/homework/${enc(d.homework_id)}`);
const resultsHref = (d) => (d.personalised ? `#/teacher/personalised/${enc(d.homework_id)}` : `#/teacher/results/${enc(d.homework_id)}`);

function dueText(iso) {
  if (!iso) return '';
  const due = new Date(iso);
  const now = new Date();
  const time = due.toLocaleTimeString('en-GB', { hour: 'numeric', minute: '2-digit' });
  const day = (date) => new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
  const diff = Math.round((day(due) - day(now)) / 86_400_000);
  if (diff === 0) return `today at ${time}`;
  if (diff === 1) return `tomorrow at ${time}`;
  if (diff === -1) return `yesterday at ${time}`;
  return due.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
}

function lateText(seconds) {
  const s = Number(seconds) || 0;
  if (s < 60) return '';
  if (s < 3600) return ` (${Math.round(s / 60)} min late)`;
  if (s < 172_800) return ` (${Math.round(s / 3600)} hours late)`;
  return ` (${Math.round(s / 86_400)} days late)`;
}

/** What one notification says, its icon, colour and where it goes. Unknown kinds are skipped. */
export function describe(n) {
  const d = n.data || {};
  const t = html`<b>${d.title || 'Homework'}</b>`;
  switch (n.kind) {
    case 'homework_set':
      return { icon: 'file', tone: '', text: html`New homework from <b>${d.class_name || 'your class'}</b>: ${t}, due ${dueText(d.due_at)}.`, cta: 'Open homework', href: homeworkHref(d), group: 'homework' };
    case 'due_soon':
      return { icon: 'clock', tone: 'warn', text: html`${t} is due ${dueText(d.due_at)}.${d.started ? ' You have started it.' : ''}`, cta: d.started ? 'Carry on' : 'Open homework', href: homeworkHref(d), group: 'homework' };
    case 'reminder': {
      const late = d.due_at && Date.parse(d.due_at) < Date.now();
      return { icon: 'send', tone: late ? 'crit' : 'warn', text: html`<b>${d.teacher_name || 'Your teacher'}</b> sent a reminder: ${t} ${late ? 'was' : 'is'} due ${dueText(d.due_at)}.`, cta: 'Open homework', href: homeworkHref(d), group: 'homework' };
    }
    case 'marked':
      return { icon: 'check', tone: 'good', text: html`<b>${d.teacher_name || 'Your teacher'}</b> marked ${t}.`, cta: 'See your marks', href: homeworkHref(d), group: 'marking' };
    case 'ai_approved':
      return { icon: 'sparkle', tone: 'good', text: html`<b>${d.teacher_name || 'Your teacher'}</b> approved the AI marks on ${t}.${d.score ? html` You got <b>${d.score}</b>.` : ''}`, cta: 'See your marks', href: d.href || homeworkHref(d), group: 'marking' };
    case 'handed_in':
      return { icon: 'inbox', tone: 'good', text: html`<b>${d.student_name || 'A pupil'}</b> handed in ${t}${lateText(d.late_seconds)}.`, cta: d.personalised ? 'See results' : 'Review answers', href: d.personalised ? resultsHref(d) : `#/teacher/review/${enc(d.homework_id)}/${enc(d.student_id)}`, group: 'handins' };
    case 'teacher_due_soon':
      return { icon: 'clock', tone: 'warn', text: html`${t} is due ${dueText(d.due_at)}. <b>${d.handed_in ?? 0} of ${d.total ?? 0}</b> handed in so far.`, cta: 'See who', href: resultsHref(d), group: 'due' };
    case 'deadline_passed': {
      const missing = (d.total ?? 0) - (d.handed_in ?? 0);
      return { icon: 'clock', tone: 'crit', text: html`${t} was due ${dueText(d.due_at)}. <b>${missing} of ${d.total ?? 0}</b> ${missing === 1 ? 'pupil has' : 'pupils have'} not handed in.`, cta: 'See who', href: resultsHref(d), group: 'due' };
    }
    case 'ai_waiting':
      return { icon: 'sparkle', tone: 'warn', text: html`<b>${d.count ?? 'Some'} ${d.count === 1 ? 'answer' : 'answers'}</b> in ${t} ${d.count === 1 ? 'has' : 'have'} AI marks waiting for you to approve.`, cta: 'Review AI marks', href: d.href || resultsHref(d), group: 'marking' };
    case 'teacher_request':
      return { icon: 'user', tone: 'warn', text: html`New teacher request from <b>${d.applicant_name || 'someone'}</b>${d.school ? html` at ${d.school}` : ''}.`, cta: 'Review request', href: d.slt ? '#/teacher/school/progress?tab=staff' : '#/teacher-requests', group: 'other' };
    case 'teacher_approved':
      return { icon: 'checkCircle', tone: 'good', text: html`Your teacher request was approved. The Teacher terminal is ready for you.`, cta: 'Open', href: '#/teacher-signup', group: 'other' };
    case 'teacher_removed':
      return { icon: 'info', tone: '', text: html`Your teacher access was removed by the PurePastPapers team.${d.note ? html` "${d.note}"` : ''}`, cta: 'See details', href: '#/teacher-signup', group: 'other' };
    case 'teacher_declined':
      return { icon: 'info', tone: '', text: html`Your teacher request wasn't approved.${d.note ? html` "${d.note}"` : ''}`, cta: 'See details', href: '#/teacher-signup', group: 'other' };
    default:
      return null;
  }
}

export function whenText(iso) {
  const at = new Date(iso);
  const mins = Math.round((Date.now() - at.getTime()) / 60_000);
  if (mins < 1) return 'Just now';
  if (mins < 60) return `${mins} min ago`;
  const sameDay = at.toDateString() === new Date().toDateString();
  if (sameDay) return at.toLocaleTimeString('en-GB', { hour: 'numeric', minute: '2-digit' });
  if (Date.now() - at.getTime() < 6 * 86_400_000) return at.toLocaleDateString('en-GB', { weekday: 'short' });
  return at.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
}

/** One row, used by the dropdown and the See all page. */
export function itemHtml(n) {
  const view = describe(n);
  if (!view) return '';
  const unread = !n.read_at;
  const teacherDestination = /^#\/teacher(?:-signup)?(?:[/?]|$)/.test(view.href);
  const showAction = !teacherDestination || !api.currentUser()?.hide_teacher_terminal;
  return html`<li class="nitem${unread ? ' is-unread' : ''}">
    <span class="nitem__ic ${view.tone}" aria-hidden="true">${icon(view.icon, { size: 18 })}</span>
    <div><p class="nitem__t">${view.text}</p><p class="nitem__meta"><span>${whenText(n.created_at)}</span>${showAction ? html`<a href="${view.href}" data-open-notification="${n.id}">${view.cta}</a>` : ''}</p></div>
    ${unread ? html`<span class="nitem__dot"><span class="sr-only">Unread</span></span>` : html`<span></span>`}
  </li>`;
}

// ── the bell ────────────────────────────────────────────────────────────
let root = null;
let summary = null;
let lastRefresh = 0;
let timer = null;
let owner = null;

const bellSlot = () => (root ? $('[data-bell-slot]', root) : null);

function bellButton() {
  const unread = summary?.unread || 0;
  return html`<details class="bellmenu" data-bell>
    <summary class="bell" aria-label="${unread ? `Notifications, ${unread} new` : 'Notifications'}">${icon('bell', { size: 20 })}${unread ? html`<span class="bell__count" aria-hidden="true">${unread > 99 ? '99+' : unread}</span>` : ''}</summary>
    <div class="bellmenu__panel card">
      <div class="bellmenu__head"><h2>Notifications</h2>${unread ? html`<button type="button" class="nlink" data-read-all>Mark all as read</button>` : ''}</div>
      <ul class="nlist" data-bell-list><li class="nitem nitem--empty muted small">Loading…</li></ul>
      <div class="bellmenu__foot"><a class="btn btn--sm" href="#/notifications" data-bell-all>See all notifications</a></div>
    </div>
  </details>`;
}

function drawBell() {
  const slot = bellSlot();
  if (!slot) return;
  const wasOpen = $('[data-bell]', slot)?.open;
  setHtml(slot, bellButton());
  if (wasOpen) openBell();
  applyBadge();
}

/** The number on the pupil Homework tab (and its menu copy). Red when any homework is late. */
function applyBadge() {
  if (!root) return;
  const todo = summary?.homework_todo || 0;
  const late = summary?.homework_late || 0;
  for (const link of $$('[data-nav="/homework"]', root)) {
    link.querySelector('.hwcount')?.remove();
    if (!todo) continue;
    const badge = document.createElement('span');
    badge.className = `hwcount${late ? ' late' : ''}`;
    badge.textContent = todo > 99 ? '99+' : String(todo);
    const title = late ? `${todo} to hand in, ${late} late` : `${todo} to hand in`;
    badge.title = title;
    badge.setAttribute('aria-label', title);
    link.append(badge);
  }
  $('[data-menu] > .avatar', root)?.classList.toggle('has-dot', todo > 0 && $$('[data-nav="/homework"]', root).length > 0);
}

async function openBell() {
  const list = $('[data-bell-list]', root);
  if (!list) return;
  try {
    const items = (await api.notificationsList(6)).filter((n) => describe(n)).slice(0, 4);
    if (!list.isConnected) return;
    setHtml(list, items.length ? items.map(itemHtml) : html`<li class="nitem nitem--empty muted small">Nothing yet. Homework and marks from your classes will show up here.</li>`);
  } catch {
    setHtml(list, html`<li class="nitem nitem--empty muted small">Notifications could not load. Try again in a moment.</li>`);
  }
}

/** Fetches the bell number and homework badge. Quiet on failure: the bell must never break the page. */
export async function refreshBell({ force = false } = {}) {
  if (!root || !api.cloudAccountId()) return;
  if (!force && Date.now() - lastRefresh < REFRESH_GAP_MS) return;
  lastRefresh = Date.now();
  const account = api.cloudAccountId();
  try {
    const next = await api.notificationsSummary();
    if (account !== api.cloudAccountId()) return;
    summary = next;
    drawBell();
  } catch {
    /* RPC missing or offline: keep whatever is showing. */
  }
}

/** Called by the shell after it draws the top bar. */
export function mountBell(container) {
  root = container;
  const account = api.cloudAccountId();
  if (!account) {
    summary = null;
    owner = null;
    return;
  }
  if (owner !== account) {
    summary = null;
    owner = account;
  }
  drawBell();
  refreshBell({ force: true });
  if (!timer) {
    timer = setInterval(() => { if (document.visibilityState === 'visible') refreshBell({ force: true }); }, POLL_MS);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') refreshBell(); });
  }
}

/** One set of listeners on the shell root (the bell is redrawn, the root is not). */
export function installBellHandlers(container) {
  // <details> toggle events do not bubble, so listen while capturing.
  container.addEventListener('toggle', (event) => {
    const target = event.target;
    if (!target.open) return;
    if (target.matches?.('[data-bell]')) {
      $('[data-menu]', container)?.removeAttribute('open');
      openBell();
    } else if (target.matches?.('[data-menu]')) {
      $('[data-bell]', container)?.removeAttribute('open');
    }
  }, true);
  on(container, 'click', '[data-read-all]', async () => {
    try {
      await api.markNotificationsRead(null);
      if (summary) summary.unread = 0;
      drawBell();
    } catch { /* stays unread */ }
  });
  on(container, 'click', '[data-open-notification]', (event, link) => {
    const id = Number(link.dataset.openNotification);
    $('[data-bell]', container)?.removeAttribute('open');
    api.markNotificationsRead([id]).then(() => refreshBell({ force: true })).catch(() => {});
  });
  on(container, 'click', '[data-bell-all]', () => $('[data-bell]', container)?.removeAttribute('open'));
  document.addEventListener('click', (event) => {
    const bell = $('[data-bell]', container);
    if (bell?.open && !bell.contains(event.target)) bell.removeAttribute('open');
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') $('[data-bell]', container)?.removeAttribute('open');
  });
}
