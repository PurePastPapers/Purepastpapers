// Teacher requests: where site owners (Supabase site_owners) approve or decline teacher sign-ups.
// Approving adds the account to ppp_teacher_private.staff and sends the teacher a notification.
// The Teachers list lets an administrator take teacher access away again (owner_remove_teacher).
// Two pipelines: administrators add schools and approve each school's first senior leader; after
// that the school's SLT answer their own requests (#/teacher/school/progress?tab=staff). Requests
// from a school that has SLT are listed separately here so administrators can still step in.
import * as api from '../../data/api.js';
import { html, on, raw, setHtml } from '../../core/dom.js';
import { openModal, pageHead, toast } from '../ui.js';
import { links } from '../../core/links.js';
import { PARTNER_SCHOOLS, isSchoolEmail, loadPartnerSchools, teachingLabel } from './teacher-apply.js';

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
      ${!r.school_has_slt && r.user_id ? html`<button type="button" class="btn btn--primary" data-approve-slt="${r.id}"
        title="Their school has no senior leader yet. They will approve the school’s other teachers.">${raw(TICK)} Approve as senior leader</button>` : ''}
      <button type="button" class="btn${r.school_has_slt || !r.user_id ? ' btn--primary' : ''}" data-approve="${r.id}">${raw(TICK)} Approve as teacher</button>
      <button type="button" class="btn" data-decline="${r.id}">Decline</button>
    </div>
  </article>`;
}

function decidedRow(r) {
  if (r.status === 'removed') return html`<li class="treq-done__row">
    <span class="tag">Removed</span>
    <span><b>${r.name}</b>${r.note ? html` · <span class="muted">“${r.note}”</span>` : ''}</span>
    <span class="small muted">${r.removed_by_name || 'Administrator'} · ${day(r.removed_at)}</span>
  </li>`;
  return html`<li class="treq-done__row">
    <span class="tag ${r.status === 'approved' ? 'tag--good' : 'tag--warn'}">${r.status === 'approved' ? 'Approved' : 'Declined'}</span>
    <span><b>${r.full_name}</b> · ${r.school}</span>
    <span class="small muted">${r.decided_by_name} · ${day(r.decided_at)}</span>
  </li>`;
}

function teacherRow(t) {
  const classes = Number(t.classes) || 0;
  return html`<li class="tlist__row" data-teacher="${t.user_id}">
    <div class="tlist__who">
      <span><b>${t.name}</b>${t.is_me ? html` <span class="small muted">(you)</span>` : ''}</span>
      <span class="small muted tlist__meta">${t.email}${t.school ? html` · ${t.school}` : ''}${t.role === 'slt' ? ' · Senior leadership' : ''}</span>
    </div>
    ${t.school_id && 'role' in t ? html`<button type="button" class="btn btn--sm tlist__role" data-role="${t.user_id}" data-to="${t.role === 'slt' ? 'teacher' : 'slt'}"
      title="Senior leaders choose their school’s exam boards">${t.role === 'slt' ? 'Make teacher' : 'Make SLT'}</button>` : ''}
    <span class="small muted tlist__classes">${classes} ${classes === 1 ? 'class' : 'classes'}</span>
    ${t.is_admin
      ? html`<span class="tag tag--good tlist__end" title="Administrators have every teacher and pupil feature">Administrator</span>`
      : html`<button type="button" class="btn btn--sm tlist__end" data-remove="${t.user_id}">Remove access</button>`}
  </li>`;
}

function schoolsCard(teachers) {
  const slt = new Map();
  for (const t of teachers) if (t.role === 'slt' && t.school_id) slt.set(t.school_id, [...(slt.get(t.school_id) || []), t.name]);
  return html`<section class="card ruled tlist" data-schools>
    <h2 class="card__title">Schools <span class="count count--quiet">${PARTNER_SCHOOLS.length}</span></h2>
    <p class="small muted">Teachers can only ask to join a school on this list, from an account made with its staff email. Approve each school’s first senior leader yourself; they approve everyone else at their school.</p>
    <ul class="tlist__list">${PARTNER_SCHOOLS.map(s => html`<li class="tlist__row">
      <div class="tlist__who"><span><b>${s.name}</b></span><span class="small muted tlist__meta">Staff email @${s.domain}</span></div>
      <span class="small tlist__end">${slt.has(s.id) ? html`<span class="tag tag--good">SLT: ${slt.get(s.id).join(', ')}</span>` : html`<span class="tag tag--warn">No senior leader yet</span>`}</span>
    </li>`)}</ul>
    <form class="row treq-school-add" data-add-school novalidate>
      <label class="field"><span class="field__label">School name</span><input class="input" name="name" maxlength="120" required placeholder="e.g. Riverside Academy" /></label>
      <label class="field"><span class="field__label">Staff email domain</span><input class="input" name="domain" maxlength="120" required placeholder="e.g. riverside.sch.uk" /></label>
      <button type="submit" class="btn btn--primary">Add school</button>
    </form>
    <p class="form-error" role="alert" data-school-error hidden></p>
  </section>`;
}

function view(list, staff) {
  const waiting = list.filter(r => r.status === 'pending');
  // Requests the school's own senior leaders answer. Shown folded away, so administrators can still step in.
  const pending = waiting.filter(r => !r.school_has_slt);
  const schoolRun = waiting.filter(r => r.school_has_slt);
  const removed = (staff?.removed || []).map(r => ({ ...r, status: 'removed', decided_at: r.removed_at }));
  const decided = [...list.filter(r => r.status !== 'pending' && r.status !== 'unverified'), ...removed]
    .sort((a, b) => new Date(b.decided_at) - new Date(a.decided_at));
  const teachers = staff?.teachers || [];
  return html`${pageHead({ crumbs: [{ label: 'Home', href: links.home() }, { label: 'Account', href: links.account() }, { label: 'Teacher requests' }],
      title: 'Teacher requests', sub: 'for administrators · William, Aaron and Mimanshak see the same list' })}
    <div class="treq-page">
      <section class="stack">
        <h2 class="treq-page__h">Waiting for you <span class="count">${pending.length}</span></h2>
        ${pending.length ? pending.map(requestCard) : html`<p class="card ruled muted">No requests waiting. New ones from schools without a senior leader ring the notification bell.</p>`}
        ${schoolRun.length ? html`<details class="card ruled treq-schoolrun"><summary><b>Answered by the school’s senior leaders</b> <span class="count count--quiet">${schoolRun.length}</span></summary>
          <p class="small muted">These schools have SLT, who were notified and approve their own teachers. Only step in if they ask you to.</p>
          ${schoolRun.map(requestCard)}</details>` : ''}
      </section>
      <aside class="card ruled tilt-1 treq-help">
        <i class="tape tape--l" aria-hidden="true"></i>
        <h2 class="card__title">What to check</h2>
        <ul class="tapply__list">
          <li><b>Their log-in email</b> means they asked from an account made with that school email and confirmed it, so the inbox is theirs.</li>
          <li><b>Partner school address</b> means the email is on a partner school’s domain, such as @reachfree.co.uk. Only partner schools can ask. Add a new school under <b>Schools</b>.</li>
          <li><b>Approve as senior leader</b> is for a school’s first SLT member. From then on that school’s SLT approve, promote and remove their own staff, and you are no longer notified about that school.</li>
          <li>Approving gives them the Teacher terminal straight away.</li>
          <li><b>Make SLT</b> makes a teacher one of their school’s senior leaders. Senior leaders choose the school’s exam boards, see whole-school progress and manage their school’s teachers.</li>
          <li><b>Remove access</b> takes the Teacher terminal away. Their classes and homework are kept but closed, and they come back if you approve them again.</li>
        </ul>
      </aside>
      ${schoolsCard(staff?.teachers || [])}
      ${staff ? html`<section class="card ruled tlist">
        <h2 class="card__title">Teachers <span class="count count--quiet">${teachers.length}</span></h2>
        <p class="small muted">Everyone who can open the Teacher terminal. Administrators always keep access.</p>
        <ul class="tlist__list">${teachers.map(teacherRow)}</ul>
      </section>` : ''}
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
  await loadPartnerSchools({ fresh: true });
  let list = await api.ownerTeacherRequests();
  // Older api.js (open tab before a deploy) has no ownerTeachers: the page still works without the list.
  let staff = typeof api.ownerTeachers === 'function' ? await api.ownerTeachers().catch(() => null) : null;
  const draw = () => setHtml(element, view(list, staff));
  draw();
  on(element, 'click', '[data-approve]', async (_, button) => {
    const r = list.find(x => x.id === button.dataset.approve);
    if (await decide(r, 'approved')) toast(`${r.full_name} is now a teacher. They’ve been sent a notification.`, { type: 'success' });
  });
  on(element, 'click', '[data-approve-slt]', async (_, button) => {
    const r = list.find(x => x.id === button.dataset.approveSlt);
    if (!(await decide(r, 'approved'))) return;
    try {
      staff = await api.ownerSetStaffRole(r.user_id, 'slt');
      draw();
      toast(`${r.full_name} is now senior leadership at ${r.school}. They approve the school’s other teachers from now on.`, { type: 'success' });
    } catch (error) {
      toast(`${r.full_name} is a teacher, but making them SLT failed: ${error.message || 'try Make SLT below'}.`, { type: 'error' });
    }
  });
  on(element, 'submit', '[data-add-school]', async (event, form) => {
    event.preventDefault();
    const error = form.parentElement.querySelector('[data-school-error]');
    const name = form.querySelector('[name=name]').value.trim(), domain = form.querySelector('[name=domain]').value.trim();
    error.hidden = true;
    if (!name || !domain) { error.textContent = 'Add the school’s name and staff email domain.'; error.hidden = false; return; }
    const button = form.querySelector('[type=submit]');
    button.disabled = true;
    try {
      const schools = await api.ownerAddSchool(name, domain);
      if (Array.isArray(schools)) PARTNER_SCHOOLS.splice(0, PARTNER_SCHOOLS.length, ...schools);
      draw();
      toast(`${name} added. Its staff can now ask for teacher accounts.`, { type: 'success' });
    } catch (failure) {
      error.textContent = failure.message || 'Please try again.'; error.hidden = false;
      button.disabled = false;
    }
  });
  on(element, 'click', '[data-decline]', (_, button) => openDecline(list.find(x => x.id === button.dataset.decline)));
  on(element, 'click', '[data-remove]', (_, button) => openRemove(staff.teachers.find(t => t.user_id === button.dataset.remove)));
  on(element, 'click', '[data-role]', async (_, button) => {
    const t = staff.teachers.find(x => x.user_id === button.dataset.role);
    button.disabled = true;
    try {
      staff = await api.ownerSetStaffRole(t.user_id, button.dataset.to);
      toast(button.dataset.to === 'slt' ? `${t.name} is now senior leadership at ${t.school}.` : `${t.name} is now a teacher.`, { type: 'success' });
    } catch (error) {
      toast(error.message || 'Please try again.', { type: 'error' });
      staff = await api.ownerTeachers().catch(() => staff);
    }
    draw();
  });
  async function openRemove(t) {
    const classes = Number(t.classes) || 0;
    const answer = await openModal({
      title: `Remove teacher access from ${t.name}?`,
      body: html`<p>They lose the Teacher tab straight away and become a normal pupil account.
        ${classes ? html`Their ${classes === 1 ? 'class is' : `${classes} classes are`} kept with all pupils and homework, but closed: new pupils can’t join and nothing new can be set.` : ''}
        If you approve them again later, everything comes back.</p>
        <label class="field"><span class="field__label">Note to them (optional)</span>
        <textarea class="input" name="note" rows="3" maxlength="300" placeholder="e.g. You’ve left Reach Free School."></textarea></label>`,
      actions: [{ label: 'Cancel', cancel: true }, { label: 'Remove access', variant: 'danger', collect: dialog => ({ note: dialog.querySelector('[name=note]').value }) }],
    });
    if (!answer) return;
    try {
      staff = await api.ownerRemoveTeacher(t.user_id, answer.note);
      draw();
      toast(`${t.name} is no longer a teacher. They’ve been sent a notification.`, { type: 'success' });
    } catch (error) {
      toast(error.message || 'Please try again.', { type: 'error' });
      staff = await api.ownerTeachers().catch(() => staff);
      draw();
    }
  }
  async function decide(r, decision, reason = '') {
    try {
      list = await api.ownerDecideTeacherRequest(r.id, decision, reason);
      if (staff) staff = await api.ownerTeachers().catch(() => staff);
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
