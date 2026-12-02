// "See all notifications": every notification from the last 60 days, filters, and the
// switches that choose what rings the bell. On-site only: nothing is emailed.

import { html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { describe, itemHtml, refreshBell } from '../notifications.js?v=bell-1';
import { toast } from '../ui.js';

const PUPIL_PREFS = [
  ['homework_set', 'New homework set'],
  ['due_soon', 'Homework due tomorrow'],
  ['reminder', 'Reminders from my teacher'],
  ['marked', 'Homework marked or AI marks approved'],
];
const TEACHER_PREFS = [
  ['handed_in', 'A pupil hands in homework'],
  ['teacher_due_soon', 'Homework due tomorrow (how many have handed in)'],
  ['deadline_passed', 'Deadline passed with missing work'],
  ['ai_waiting', 'AI marks waiting for my approval'],
];
const FILTERS = {
  all: { label: 'All', test: () => true },
  homework: { label: 'Homework', test: (v) => v.group === 'homework' },
  handins: { label: 'Hand-ins', test: (v) => v.group === 'handins' },
  due: { label: 'Due dates', test: (v) => v.group === 'due' },
  marking: { label: 'Marking', test: (v) => v.group === 'marking' },
};

function dayLabel(iso) {
  const at = new Date(iso);
  const start = (date) => new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
  const days = Math.round((start(new Date()) - start(at)) / 86_400_000);
  if (days <= 0) return 'Today';
  if (days === 1) return 'Yesterday';
  if (days < 7) return 'Earlier this week';
  return 'Older';
}

export async function mount(element, context) {
  context.setTitle('Notifications');
  if (!api.cloudAccountId()) {
    setHtml(element, html`<div class="npage"><h1>Notifications</h1><p class="muted">Notifications come with an online account, so your teacher can reach you. This account is saved in this browser only.</p></div>`);
    return;
  }
  const state = { items: [], more: false, filter: 'all', unreadOnly: false, prefs: {}, teacher: false };
  setHtml(element, html`<div class="npage"><h1>Notifications</h1><p class="muted">Loading…</p></div>`);
  try {
    const [items, prefs, teacher] = await Promise.all([api.notificationsList(50), api.notificationPrefs(), api.isTeacher().catch(() => false)]);
    Object.assign(state, { items: items.filter((n) => describe(n)), more: items.length === 50, prefs: prefs || {}, teacher });
  } catch (error) {
    setHtml(element, html`<div class="npage"><h1>Notifications</h1><p role="alert">Notifications could not load. ${error.message || ''}</p></div>`);
    return;
  }

  const groupsHere = () => new Set(state.items.map((n) => describe(n).group));
  function draw() {
    const shown = state.items.filter((n) => FILTERS[state.filter].test(describe(n)) && (!state.unreadOnly || !n.read_at));
    const days = [...new Set(shown.map((n) => dayLabel(n.created_at)))];
    const present = groupsHere();
    const chips = Object.entries(FILTERS).filter(([key]) => key === 'all' || present.has(key));
    const prefs = [...PUPIL_PREFS, ...(state.teacher ? TEACHER_PREFS : []),
      ...(state.items.some((n) => n.kind === 'teacher_request') ? [['teacher_request', 'New teacher requests']] : [])];
    const anyUnread = state.items.some((n) => !n.read_at);
    setHtml(element, html`<div class="npage">
      <div class="nhead"><div><h1>Notifications</h1><p class="muted">${state.teacher ? 'Hand-ins, due dates and marks across your classes.' : 'Homework from your classes and marks from your teachers.'}</p></div>
        ${anyUnread ? html`<button class="btn btn--sm" type="button" data-read-all-page>Mark all as read</button>` : ''}</div>
      ${state.items.length ? html`<div class="nfilters" role="group" aria-label="Show">
        ${chips.map(([key, f]) => html`<button type="button" class="chip${state.filter === key ? ' is-on' : ''}" aria-pressed="${state.filter === key}" data-filter="${key}">${f.label}</button>`)}
        <button type="button" class="chip${state.unreadOnly ? ' is-on' : ''}" aria-pressed="${state.unreadOnly}" data-unread-only>Unread only</button></div>` : ''}
      ${shown.length
        ? days.map((day) => html`<p class="nday">${day}</p><ul class="nlist nlist--page">${shown.filter((n) => dayLabel(n.created_at) === day).map(itemHtml)}</ul>`)
        : html`<p class="nempty muted">${state.items.length ? 'Nothing matches this filter.' : 'Nothing yet. When homework is set, due or marked, it shows up here.'}</p>`}
      ${state.more ? html`<p><button type="button" class="btn btn--sm" data-more>Show older</button></p>` : ''}
      <p class="small muted">Notifications are kept for 60 days.</p>
      <section class="card ruled nprefs"><h2 class="card__title">Ring the bell when</h2>
        ${prefs.map(([kind, label]) => html`<label class="nprefs__row"><span>${label}</span>
          <span class="switch"><input type="checkbox" role="switch" data-pref="${kind}" ${state.prefs[kind] === false ? '' : 'checked'} /><span aria-hidden="true"></span></span></label>`)}
        <p class="small muted">These are on the site only. We never email you about them.</p>
      </section></div>`);
  }
  draw();

  on(element, 'click', '[data-filter]', (event, button) => { state.filter = button.dataset.filter; draw(); });
  on(element, 'click', '[data-unread-only]', () => { state.unreadOnly = !state.unreadOnly; draw(); });
  on(element, 'click', '[data-read-all-page]', async () => {
    try {
      await api.markNotificationsRead(null);
      const now = new Date().toISOString();
      state.items = state.items.map((n) => ({ ...n, read_at: n.read_at || now }));
      draw();
      refreshBell({ force: true });
    } catch (error) { toast(error.message || 'Could not mark them as read.'); }
  });
  on(element, 'click', '[data-more]', async (event, button) => {
    button.disabled = true;
    try {
      const older = await api.notificationsList(50, state.items.at(-1)?.id ?? null);
      state.items.push(...older.filter((n) => describe(n)));
      state.more = older.length === 50;
    } catch (error) { toast(error.message || 'Could not load older notifications.'); }
    draw();
  });
  on(element, 'change', '[data-pref]', async (event, input) => {
    const kind = input.dataset.pref;
    try {
      await api.setNotificationPref(kind, input.checked);
      state.prefs[kind] = input.checked;
    } catch (error) {
      input.checked = !input.checked;
      toast(error.message || 'Could not save that setting.');
    }
  });
  // Opening one marks it read: the shell's bell handlers catch [data-open-notification] clicks here too.
}
