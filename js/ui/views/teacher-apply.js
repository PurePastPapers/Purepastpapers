// Teacher sign-up. Anyone with a cloud account can ask to become a teacher from the account menu.
// Steps: their details → a code sent to their school email → a site owner approves the request.
// Site owners (Supabase site_owners) answer requests on #/teacher-requests.
import * as api from '../../data/api.js';
import { $, $$, html, on, raw, setHtml } from '../../core/dom.js';
import { pageHead, toast } from '../ui.js';
import { links } from '../../core/links.js';

export const TEACHER_CODE_LENGTH = 6;

/** Addresses we recognise as school email (UK state schools use .sch.uk; trusts are added as they apply). */
export function isSchoolEmail(email = '') {
  const domain = String(email).trim().toLowerCase().split('@')[1] || '';
  return /(^|\.)sch\.uk$/.test(domain) || KNOWN_SCHOOL_DOMAINS.has(domain);
}
const KNOWN_SCHOOL_DOMAINS = new Set(['reachfreeschool.org']);
const PERSONAL = /^(gmail|googlemail|outlook|hotmail|live|yahoo|icloud|me|aol|proton|protonmail)\./;

const TICK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
const INFO = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>';

function steps(current) {
  const names = ['Your details', 'Check school email', 'Approval'];
  return raw(`<ol class="signup-steps" aria-label="Teacher sign-up steps">${names.map((name, index) => {
    const step = index + 1;
    const state = step < current ? 'done' : step === current ? 'on' : '';
    return `<li class="${state}"${state === 'on' ? ' aria-current="step"' : ''}><b aria-hidden="true">${state === 'done' ? '✓' : step}</b><span>${name}</span></li>`;
  }).join('')}</ol>`);
}

const head = sub => pageHead({ crumbs: [{ label: 'Home', href: links.home() }, { label: 'Teacher sign-up' }], title: 'I’m a teacher', sub });

function whyCard() {
  return html`<aside class="card ruled tilt-1 tapply__why">
    <i class="tape tape--l" aria-hidden="true"></i>
    <h2 class="card__title">What you get</h2>
    <ul class="tapply__list">
      <li><b>Classes with a join code.</b> Pupils join in one step and you see their names.</li>
      <li><b>Homework from real past papers.</b> Set a paper, a built test or personalised work, then see results by question.</li>
      <li><b>Review and feedback.</b> Check pupils’ marks and leave a comment on each answer.</li>
    </ul>
    <h3 class="tapply__sub">Why we check</h3>
    <p class="small">Teachers can see pupils’ names and homework, so a person from PurePastPapers looks at every request. We check your school email so we know you work there. It usually takes a day.</p>
  </aside>`;
}

function formView(user, draft = {}) {
  const accountSchool = isSchoolEmail(user.email);
  return html`${head('ask for a teacher account · we check every request')}
    <div class="tapply">
      <section class="card ruled tilt-2 tapply__card">
        <i class="tape tape--c" aria-hidden="true"></i>
        ${steps(1)}
        <h2 class="auth__title">Tell us about you</h2>
        <form class="stack" data-apply novalidate>
          <label class="field"><span class="field__label">Your name, as pupils know you</span>
            <input class="input" name="name" required maxlength="80" placeholder="e.g. Ms Patel" value="${draft.name || ''}" />
            <span class="field__hint">Pupils see this on their classes and homework.</span></label>
          <label class="field"><span class="field__label">School</span>
            <input class="input" name="school" required maxlength="120" placeholder="Start typing your school’s name" value="${draft.school || ''}" /></label>
          <label class="field"><span class="field__label">School email</span>
            <input class="input" type="email" name="email" required inputmode="email" value="${draft.email ?? (accountSchool ? user.email : '')}" placeholder="name@yourschool.sch.uk" />
            ${accountSchool
              ? html`<span class="tapply__ok">${raw(TICK)} This is the email you log in with, so you won’t need a code.</span>`
              : html`<span class="field__hint">We send a ${TEACHER_CODE_LENGTH}-digit code here. Your log-in email stays the same.</span>`}
            ${draft.personal ? html`<span class="tapply__warn">${raw(INFO)} That looks like a personal email. Use your school address if you have one, or we may need to ask you for more.</span>` : ''}</label>
          <fieldset class="field tapply__subjects"><legend class="field__label">What do you teach?</legend>
            <div class="chips">${['GCSE', 'A-level', 'Level 3 vocational'].map(level => html`<label class="chip chip--sm${draft.levels?.includes(level) ? ' is-on' : ''}"><input type="checkbox" name="level" value="${level}" ${draft.levels?.includes(level) ? 'checked' : ''} hidden />${level}</label>`)}</div>
            <input class="input" name="subjects" maxlength="200" placeholder="Subjects, e.g. Psychology, Sociology" value="${draft.subjects || ''}" /></fieldset>
          <p class="form-error" role="alert" data-error hidden></p>
          <button type="submit" class="btn btn--primary btn--lg btn--block">${accountSchool ? 'Send request' : 'Send me a code'}</button>
        </form>
        <p class="hand auth__note">Pupil accounts stay exactly as they are.</p>
      </section>
      ${whyCard()}
    </div>`;
}

function codeView(app) {
  return html`${head('ask for a teacher account · we check every request')}
    <div class="tapply">
      <section class="card ruled tilt-2 tapply__card">
        <i class="tape tape--c" aria-hidden="true"></i>
        ${steps(2)}
        <h2 class="auth__title">Check your school email</h2>
        <p class="verify__lead">We’ve sent a ${TEACHER_CODE_LENGTH}-digit code to</p><span class="verify__email">${app.school_email}</span>
        <div class="otp" role="group" aria-label="${TEACHER_CODE_LENGTH}-digit code" data-otp>
          ${Array.from({ length: TEACHER_CODE_LENGTH }, (_, i) => html`${i === TEACHER_CODE_LENGTH / 2 ? raw('<i aria-hidden="true"></i>') : ''}<input class="otp__box" inputmode="numeric" maxlength="1" aria-label="Digit ${i + 1}" value="${app.typed?.[i] || ''}" />`)}
        </div>
        <p class="verify__text verify__text--tight">The email comes from PurePastPapers. You can open it on your phone, the code still works here.</p>
        <p class="verify__hint">${raw(INFO)}<span><b>Can’t see it?</b> School email filters can hold messages for a few minutes. Check your junk or quarantine folder, or ask IT to allow purepastpapers.com.</span></p>
        <div class="row tapply__foot"><button type="button" class="btn btn--ghost" data-change>Wrong email? Change it</button><button type="button" class="btn" data-resend>Resend code</button></div>
      </section>
      ${whyCard()}
    </div>`;
}

function statusCard(app) {
  const sent = new Date(app.created_at).toLocaleString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' });
  return html`<dl class="tapply__summary">
    <div><dt>Name</dt><dd>${app.full_name}</dd></div>
    <div><dt>School</dt><dd>${app.school}</dd></div>
    <div><dt>School email</dt><dd>${app.school_email} ${app.email_checked ? html`<span class="tag tag--good">${raw(TICK)} checked</span>` : ''}</dd></div>
    <div><dt>Teaches</dt><dd>${[...(app.levels || []), app.subjects].filter(Boolean).join(' · ')}</dd></div>
    <div><dt>Sent</dt><dd>${sent}</dd></div>
  </dl>`;
}

function waitingView(app) {
  return html`${head('ask for a teacher account · we check every request')}
    <div class="tapply">
      <section class="card ruled tilt-2 tapply__card">
        <i class="tape tape--c" aria-hidden="true"></i>
        ${steps(3)}
        <div class="tapply__state"><span class="tapply__stamp tapply__stamp--wait" aria-hidden="true">⧗</span>
          <div><h2 class="auth__title">Request sent</h2>
          <p>We’ll look at it soon, usually within a day. You’ll get a notification on the bell when it’s done. Keep using the site as normal in the meantime.</p></div></div>
        ${statusCard(app)}
        <div class="row tapply__foot"><a class="btn btn--primary" href="${links.home()}">Back to home</a><button type="button" class="btn btn--ghost" data-withdraw>Cancel my request</button></div>
      </section>
      ${whyCard()}
    </div>`;
}

function approvedView(app) {
  return html`${head('you’re a teacher on PurePastPapers')}
    <div class="tapply tapply--single">
      <section class="card ruled tilt-2 tapply__card tapply__card--done">
        <i class="tape tape--l" aria-hidden="true"></i><i class="tape tape--r" aria-hidden="true"></i>
        ${steps(4)}
        <div class="tapply__state"><span class="tapply__stamp tapply__stamp--good" aria-hidden="true">${raw(TICK)}</span>
          <div><h2 class="auth__title">You’re approved</h2>
          <p>${app.decided_by_name || 'The PurePastPapers team'} approved your request on ${new Date(app.decided_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'long' })}. The <b>Teacher terminal</b> tab is now at the top of every page.</p></div></div>
        <ol class="steps tapply__next">
          <li><i>1</i><div><h3>Make a class</h3><p>Give it a name and you get a join code.</p></div></li>
          <li><i>2</i><div><h3>Share the code</h3><p>Pupils type it in, or open the join link.</p></div></li>
          <li><i>3</i><div><h3>Set homework</h3><p>Pick a past paper, build a test, or set personalised work.</p></div></li>
        </ol>
        <div class="row tapply__foot"><a class="btn btn--primary btn--lg" href="#/teacher">Open the Teacher terminal</a></div>
      </section>
    </div>`;
}

function declinedView(app) {
  return html`${head('ask for a teacher account · we check every request')}
    <div class="tapply">
      <section class="card ruled tilt-2 tapply__card">
        <i class="tape tape--c" aria-hidden="true"></i>
        <div class="tapply__state"><span class="tapply__stamp tapply__stamp--no" aria-hidden="true">!</span>
          <div><h2 class="auth__title">We couldn’t approve this request</h2>
          <p>Your account is still a normal pupil account and nothing else has changed.</p></div></div>
        ${app.decline_reason ? html`<p class="auth-notice"><span>${raw(INFO)}</span><span><b>Note from the team</b>${app.decline_reason}</span></p>` : ''}
        ${statusCard(app)}
        <div class="row tapply__foot"><button type="button" class="btn btn--primary" data-again>Send a new request</button><a class="btn btn--ghost" href="${links.home()}">Back to home</a></div>
      </section>
      ${whyCard()}
    </div>`;
}

export async function mount(element, context) {
  context.setTitle('Teacher sign-up');
  const user = api.currentUser();
  let app = await api.teacherApplicationStatus().catch(() => null);
  if (!app && await api.isTeacher().catch(() => false)) app = { status: 'approved', decided_at: new Date().toISOString() };
  const draw = (draft) => {
    const status = draft ? 'new' : app?.status || 'new';
    if (status === 'approved') setHtml(element, approvedView(app));
    else if (status === 'declined') setHtml(element, declinedView(app));
    else if (status === 'pending') setHtml(element, waitingView(app));
    else if (status === 'unverified') setHtml(element, codeView(app));
    else setHtml(element, formView(user, draft || {}));
  };
  draw(context.query.again ? {} : null);

  on(element, 'change', '.chip input', (_, input) => input.closest('.chip').classList.toggle('is-on', input.checked));
  on(element, 'submit', '[data-apply]', async (event, form) => {
    event.preventDefault();
    const data = new FormData(form);
    const error = $('[data-error]', form);
    const details = { full_name: String(data.get('name')).trim(), school: String(data.get('school')).trim(), school_email: String(data.get('email')).trim(),
      levels: data.getAll('level'), subjects: String(data.get('subjects')).trim() };
    const missing = !details.full_name ? 'Add your name.' : !details.school ? 'Add your school.' : !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(details.school_email) ? 'Check your school email.' : '';
    error.hidden = !missing; error.textContent = missing;
    if (missing) return;
    app = await api.teacherApply(details);
    draw();
  });
  on(element, 'input', '[data-otp] .otp__box', async (_, box) => {
    const boxes = $$('.otp__box', element);
    box.value = box.value.replace(/\D/g, '').slice(-1);
    if (box.value) boxes[boxes.indexOf(box) + 1]?.focus();
    const code = boxes.map(b => b.value).join('');
    if (code.length === TEACHER_CODE_LENGTH) { app = await api.teacherVerifyApplication(code); draw(); }
  });
  on(element, 'click', '[data-resend]', async () => { await api.teacherResendApplicationCode(); toast('We’ve sent a new code.', { type: 'success' }); });
  on(element, 'click', '[data-change]', () => draw({ ...app, name: app.full_name, email: app.school_email }));
  on(element, 'click', '[data-again]', () => draw({}));
  on(element, 'click', '[data-withdraw]', async () => { await api.teacherWithdrawApplication(); app = null; draw(); toast('Request cancelled.'); });
}
