// "Not handed in" list on a homework's results page: who is missing, and a one-click
// reminder that rings each pupil's notification bell (no email). Once a day per pupil.

import { html, on, setHtml } from '../core/dom.js';
import * as api from '../data/api.js';
import { toast } from './ui.js';

function shortDate(iso) {
  const at = new Date(iso);
  const today = new Date();
  if (at.toDateString() === today.toDateString()) return `today ${at.toLocaleTimeString('en-GB', { hour: 'numeric', minute: '2-digit' })}`;
  return at.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
}

/**
 * @param {HTMLElement} element  placeholder on the results page
 * @param {{homeworkId: string, personalised: boolean, names: Map<string,string>, dueAt: string}} options
 */
export async function mountChaseList(element, { homeworkId, personalised, names, dueAt }) {
  if (!element || !api.cloudAccountId()) return;
  let rows = [];
  let justSent = new Set();
  let busy = false;

  function draw() {
    if (!rows.length) {
      setHtml(element, '');
      return;
    }
    const remindable = rows.filter((row) => row.can_remind);
    const overdue = dueAt && Date.parse(dueAt) < Date.now();
    setHtml(element, html`<section class="card ruled chase" aria-labelledby="chase-title">
      <div class="chase__head"><h2 class="card__title" id="chase-title">Not handed in <span class="hwcount${overdue ? ' late' : ''}">${rows.length}</span></h2>
        ${remindable.length > 1 ? html`<button type="button" class="btn btn--primary btn--sm" data-remind-all ${busy ? 'disabled' : ''}>Remind all ${remindable.length}</button>`
          : justSent.size > 1 ? html`<span class="chase__sent">Reminder sent to ${justSent.size} pupils just now</span>` : ''}</div>
      ${rows.map((row) => {
        const name = names.get(row.student_id) || 'Pupil';
        const state = row.started_at ? `Started ${shortDate(row.started_at)}, not handed in` : 'Not opened yet';
        const last = row.last_reminded_at && !justSent.has(row.student_id) ? ` · last reminded ${shortDate(row.last_reminded_at)}` : '';
        return html`<div class="chase__row">
          <div><div class="chase__who">${name}</div><div class="small muted">${state}${last}</div></div>
          <span class="pill ${row.started_at ? 'warn' : 'crit'}">${row.started_at ? 'Started' : 'Not started'}</span>
          ${justSent.has(row.student_id) ? html`<span class="chase__sent">Reminded just now</span>`
            : row.can_remind ? html`<button type="button" class="btn btn--sm" data-remind="${row.student_id}" aria-label="Remind ${name}" ${busy ? 'disabled' : ''}>Remind</button>`
            : html`<span class="small muted">Reminded today</span>`}
        </div>`;
      })}
      <p class="small muted chase__note">A reminder rings the pupil's notification bell on the site (no email). You can remind each pupil once a day.</p>
    </section>`);
  }

  async function load() {
    rows = await api.homeworkChase(homeworkId, personalised);
  }

  async function remind(ids) {
    busy = true;
    draw();
    try {
      const result = await api.remindHomework(homeworkId, personalised, ids);
      for (const id of result.reminded || []) justSent.add(id);
      await load();
      const count = (result.reminded || []).length;
      toast(count ? `Reminder sent to ${count} ${count === 1 ? 'pupil' : 'pupils'}.` : 'They have already been reminded today.');
    } catch (error) {
      toast(error.message || 'The reminder could not be sent.');
    }
    busy = false;
    draw();
  }

  try {
    await load();
  } catch {
    return; // Older database or no access: the results page still works without this list.
  }
  draw();
  on(element, 'click', '[data-remind]', (event, button) => remind([button.dataset.remind]));
  on(element, 'click', '[data-remind-all]', () => remind(rows.filter((row) => row.can_remind).map((row) => row.student_id)));
}
