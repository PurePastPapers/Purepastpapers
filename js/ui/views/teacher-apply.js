// Teacher sign-up. Anyone with a cloud account can ask to become a teacher from the account menu.
// Steps: their details → a code sent to their school email → a site owner approves the request.
// Site owners (Supabase site_owners) answer requests on #/teacher-requests.
import * as api from '../../data/api.js';
import { $, $$, html, on, raw, setHtml } from '../../core/dom.js';
import { pageHead, toast } from '../ui.js';
import { links } from '../../core/links.js';

export const TEACHER_CODE_LENGTH = 6;

/** True when the address is on a partner school's staff domain. */
export function isSchoolEmail(email = '') {
  const domain = String(email).trim().toLowerCase().split('@')[1] || '';
  return PARTNER_SCHOOLS.some(s => s.domain === domain);
}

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

/** Partner schools. Only teachers at these schools can get the Teacher terminal; everyone else gets the preview. */
export const PARTNER_SCHOOLS = [{ id: 'reach', name: 'Reach Free School', domain: 'reachfree.co.uk' }];
const LEVELS = ['GCSE', 'A-level', 'Level 3 vocational'];
export const teachingLabel = teaching => (teaching || []).map(t => t.subjects ? `${t.level}: ${t.subjects}` : t.level).join(' · ');

function formView(user, draft = {}) {
  const school = PARTNER_SCHOOLS.find(s => s.id === draft.school);
  const other = draft.school === 'other';
  const accountSchool = school && user.email?.toLowerCase().endsWith('@' + school.domain);
  const taught = new Map((draft.teaching || []).map(t => [t.level, t.subjects]));
  return html`${head('ask for a teacher account · we check every request')}
    <div class="tapply">
      <section class="card ruled tilt-2 tapply__card">
        <i class="tape tape--c" aria-hidden="true"></i>
        ${steps(1)}
        <h2 class="auth__title">Tell us about you</h2>
        <form class="stack" data-apply novalidate>
          <fieldset class="field tapply__schools"><legend class="field__label">Your school</legend>
            ${PARTNER_SCHOOLS.map(s => html`<label class="tapply__school${draft.school === s.id ? ' is-on' : ''}"><input type="radio" name="school" value="${s.id}" ${draft.school === s.id ? 'checked' : ''} />
              <span><b>${s.name}</b><span class="small muted">Partner school · staff email ends @${s.domain}</span></span></label>`)}
            <label class="tapply__school${other ? ' is-on' : ''}"><input type="radio" name="school" value="other" ${other ? 'checked' : ''} />
              <span><b>My school isn’t listed</b></span></label>
            ${other ? html`<div class="auth-notice tapply__preview" role="status"><span>${raw(INFO)}</span><div><b>Your school doesn’t have access to teacher features yet</b>
              Only our partner schools can make classes and set homework. You can still look around a preview of the Teacher terminal, with an example class and pretend pupils.
              <div class="auth-notice__actions"><a class="btn btn--primary" href="#/teacher-preview">Open the preview</a></div></div></div>` : ''}
          </fieldset>
          ${other ? '' : html`
          <label class="field"><span class="field__label">Your name, as pupils know you</span>
            <input class="input" name="name" required maxlength="80" placeholder="e.g. Ms Patel" value="${draft.name || ''}" />
            <span class="field__hint">Pupils see this on their classes and homework.</span></label>
          <label class="field"><span class="field__label">School email</span>
            <input class="input" type="email" name="email" required inputmode="email" value="${draft.email ?? (accountSchool ? user.email : '')}" placeholder="name@${school?.domain || 'yourschool.sch.uk'}" />
            ${accountSchool
              ? html`<span class="tapply__ok">${raw(TICK)} This is the email you log in with, so you won’t need a code.</span>`
              : html`<span class="field__hint">We send a ${TEACHER_CODE_LENGTH}-digit code here. Your log-in email stays the same.</span>`}</label>
          <fieldset class="field tapply__teach"><legend class="field__label">What do you teach? <span class="tapply__any">Tick every level you teach</span></legend>
            ${LEVELS.map(level => html`<div class="tapply__level${taught.has(level) ? ' is-on' : ''}">
              <label class="chip chip--sm${taught.has(level) ? ' is-on' : ''}"><input type="checkbox" name="level" value="${level}" ${taught.has(level) ? 'checked' : ''} hidden />${taught.has(level) ? '✓ ' : ''}${level}</label>
              <input class="input" name="subjects:${level}" maxlength="200" placeholder="${level} subjects, e.g. ${level === 'GCSE' ? 'History' : level === 'A-level' ? 'Psychology, Sociology' : 'Business'}" value="${taught.get(level) || ''}" ${taught.has(level) ? '' : 'disabled'} />
            </div>`)}
          </fieldset>
          <p class="form-error" role="alert" data-error hidden></p>
          <button type="submit" class="btn btn--primary btn--lg btn--block" ${school ? '' : 'disabled'}>${accountSchool ? 'Send request' : 'Send me a code'}</button>`}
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
    <div><dt>Teaches</dt><dd>${teachingLabel(app.teaching)}</dd></div>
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

  // Redraw the form when the school or a level changes, keeping what has been typed.
  const readForm = form => {
    const data = new FormData(form);
    return { school: data.get('school'), name: data.get('name') ?? '', email: data.get('email') ?? undefined,
      teaching: data.getAll('level').map(level => ({ level, subjects: String(data.get('subjects:' + level) ?? '').trim() })) };
  };
  on(element, 'change', '[data-apply] input[type=radio], [data-apply] input[type=checkbox]', (_, input) => {
    draw(readForm(input.form));
    if (input.type === 'checkbox' && input.checked) $(`[name="subjects:${input.value}"]`, element)?.focus();
  });
  on(element, 'submit', '[data-apply]', async (event, form) => {
    event.preventDefault();
    const draft = readForm(form);
    const school = PARTNER_SCHOOLS.find(s => s.id === draft.school);
    const error = $('[data-error]', form);
    const email = String(draft.email || '').trim().toLowerCase();
    const missing = !school ? 'Choose your school.' : !draft.name.trim() ? 'Add your name.'
      : !email.endsWith('@' + school.domain) ? `Use your ${school.name} email, ending @${school.domain}.`
      : !draft.teaching.length ? 'Tick at least one level you teach.' : '';
    error.hidden = !missing; error.textContent = missing;
    if (missing) return;
    app = await api.teacherApply({ full_name: draft.name.trim(), school_id: school.id, school: school.name, school_email: email, teaching: draft.teaching });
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
  on(element, 'click', '[data-change]', () => draw({ school: app.school_id, name: app.full_name, email: app.school_email, teaching: app.teaching }));
  on(element, 'click', '[data-again]', () => draw({}));
  on(element, 'click', '[data-withdraw]', async () => { await api.teacherWithdrawApplication(); app = null; draw(); toast('Request cancelled.'); });
}
