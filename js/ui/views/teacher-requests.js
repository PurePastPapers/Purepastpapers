// Teacher requests: where site owners (Supabase site_owners) approve or decline teacher sign-ups.
// Approving adds the account to ppp_teacher_private.staff and sends the teacher a notification.
import * as api from '../../data/api.js';
import { html, on, raw, setHtml } from '../../core/dom.js';
import { openModal, pageHead, toast } from '../ui.js';
import { links } from '../../core/links.js';
import { isSchoolEmail, teachingLabel } from './teacher-apply.js';

const TICK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
const ago = iso => {
  const hours = Math.round((Date.now() - new Date(iso)) / 3600000);
  return hours < 1 ? 'just now' : hours < 24 ? `${hours} hour${hours === 1 ? '' : 's'} ago` : `${Math.round(hours / 24)} day${hours < 36 ? '' : 's'} ago`;
};
const day = iso => new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });

function emailTags(r) {
  return html`${r.email_checked ? html`<span class="tag tag--good">${raw(TICK)} Their log-in email</span>` : html`<span class="tag tag--warn">Not their log-in email</span>`}
    ${isSchoolEmail(r.school_email) ? html`<span class="tag tag--good">${raw(TICK)} Partner school address</span>` : html`<span class="tag tag--warn">Not a partner school address</span>`}`;
}

function requestCard(r) {
  return html`<article class="card ruled treq" data-request="${r.id}">
    <header class="treq__head">
      <div><h3 class="treq__name">${r.full_name}</h3><p class="small muted">${r.account_name} · account made ${day(r.account_created_at)}</p></div>
      <span class="small muted">${ago(r.created_at)}</span>
    </header>
    <dl class="treq__facts">
      <div><dt>School</dt><dd>${r.school}</dd></div>
      <div><dt>School email</dt><dd><span class="treq__email">${r.school_email}</span> ${emailTags(r)}</dd></div>
      <div><dt>Teaches</dt><dd>${teachingLabel(r.teaching) || '—'}</dd></div>
      ${r.same_school ? html`<div><dt>Same school</dt><dd>${r.same_school}</dd></div>` : ''}
    </dl>
    <div class="row treq__actions">
      <button type="button" class="btn btn--primary" data-approve="${r.id}">${raw(TICK)} Approve</button>
      <button type="button" class="btn" data-decline="${r.id}">Decline</button>
    </div>
  </article>`;
}

function decidedRow(r) {
  return html`<li class="treq-done__row">
    <span class="tag ${r.status === 'approved' ? 'tag--good' : 'tag--warn'}">${r.status === 'approved' ? 'Approved' : 'Declined'}</span>
    <span><b>${r.full_name}</b> · ${r.school}</span>
    <span class="small muted">${r.decided_by_name} · ${day(r.decided_at)}</span>
  </li>`;
}

function view(list) {
  const pending = list.filter(r => r.status === 'pending');
  const decided = list.filter(r => r.status !== 'pending' && r.status !== 'unverified');
  return html`${pageHead({ crumbs: [{ label: 'Home', href: links.home() }, { label: 'Account', href: links.account() }, { label: 'Teacher requests' }],
      title: 'Teacher requests', sub: 'for site owners · William, Aaron and Mimanshak see the same list' })}
    <div class="treq-page">
      <section class="stack">
        <h2 class="treq-page__h">Waiting for you <span class="count">${pending.length}</span></h2>
        ${pending.length ? pending.map(requestCard) : html`<p class="card ruled muted">No requests waiting. New ones also ring the notification bell.</p>`}
      </section>
      <aside class="card ruled tilt-1 treq-help">
        <i class="tape tape--l" aria-hidden="true"></i>
        <h2 class="card__title">What to check</h2>
        <ul class="tapply__list">
          <li><b>Their log-in email</b> means they asked from an account made with that school email and confirmed it, so the inbox is theirs.</li>
          <li><b>Partner school address</b> means the email is on a partner school’s domain, such as @reachfree.co.uk. Only partner schools can ask.</li>
          <li>Approving gives them the Teacher terminal straight away.</li>
        </ul>
      </aside>
      <section class="card ruled treq-done">
        <h2 class="card__title">Recently decided</h2>
        <ul class="treq-done__list">${decided.map(decidedRow)}</ul>
      </section>
    </div>`;
}

export async function mount(element, context) {
  context.setTitle('Teacher requests');
  const isOwner = typeof api.isSiteOwner === 'function' ? await api.isSiteOwner().catch(() => false) : false;
  if (!isOwner) {
    setHtml(element, html`<div class="empty"><h1 class="empty__title" tabindex="-1">That page does not exist</h1><a class="btn btn--primary" href="${links.home()}">Go to the home page</a></div>`);
    return;
  }
  let list = await api.ownerTeacherRequests();
  const draw = () => setHtml(element, view(list));
  draw();
  on(element, 'click', '[data-approve]', async (_, button) => {
    const r = list.find(x => x.id === button.dataset.approve);
    if (await decide(r, 'approved')) toast(`${r.full_name} is now a teacher. They’ve been sent a notification.`, { type: 'success' });
  });
  on(element, 'click', '[data-decline]', (_, button) => openDecline(list.find(x => x.id === button.dataset.decline)));
  async function decide(r, decision, reason = '') {
    try {
      list = await api.ownerDecideTeacherRequest(r.id, decision, reason);
      draw();
      return true;
    } catch (error) {
      toast(error.message || 'Please try again.', { type: 'error' });
      list = await api.ownerTeacherRequests().catch(() => list); // someone else may have answered it
      draw();
      return false;
    }
  }
  async function openDecline(r) {
    const answer = await openModal({
      title: `Decline ${r.full_name}?`,
      body: html`<p>They stay a normal pupil account. They’ll get a notification and can send a new request.</p>
        <label class="field"><span class="field__label">Note to them (optional)</span>
        <textarea class="input" name="reason" rows="3" maxlength="300" placeholder="e.g. Please use your school email address so we can check you work there."></textarea></label>`,
      actions: [{ label: 'Cancel', cancel: true }, { label: 'Decline request', variant: 'danger', collect: dialog => ({ reason: dialog.querySelector('[name=reason]').value }) }],
    });
    if (!answer) return;
    await decide(r, 'declined', answer.reason);
  }
}
