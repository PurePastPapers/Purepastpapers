// Joining a class from a teacher's code or link (#/join, #/join/:code). Opens signed out too,
// so a pupil sees the class, its teacher and exactly what the teacher can see before they
// make an account or join. Pupils who sign up here are not sent a confirmation email.
import * as api from '../../data/api.js';
import { getSubject } from '../../data/content-repository.js';
import { $, html, raw, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { privacyTick } from '../privacy-gate.js';
import { LIMITS } from '../../config/app.config.js';

const CODE = /^[A-F0-9]{10}$/;
const TICK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg>';
const CROSS = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
const EYE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';

// Matches the teacher's pupil Progress page (js/ui/views/teacher-pupil.js). Keep the two in step.
const TEACHER_TABS = [
  ['Homework', 'always'],
  ['Overview', 'shared'],
  ['Spec points', 'shared'],
  ['Questions', 'shared'],
  ['Papers and tests', 'shared'],
  ['Flashcards', 'shared'],
];

const subjectName = (subject) => subject ? subject.subject : 'this subject';

/** The three lists: always, only while sharing, never. Used here and on My classes. */
export function teacherCanSee({ subject, sharing, compact = false, signingUp = false }) {
  const name = subjectName(subject);
  return html`<div class="join-see ${compact ? 'join-see--compact' : ''}">
    <div class="join-see__group join-see__group--always">
      <h3><span class="join-see__mark">${raw(EYE)}</span>Your teacher can always see</h3>
      <ul>
        <li>${signingUp ? 'Your name, as you type it here' : 'Your name'}</li>
        <li>Homework they set for this class: your answers, your marks and when you hand it in</li>
      </ul>
    </div>
    <div class="join-see__group join-see__group--shared ${sharing ? 'is-on' : ''}" data-see-shared>
      <h3><span class="join-see__mark">${raw(TICK)}</span>Only if you share your ${name} Data Hub <span class="tag" data-see-state>${sharing ? 'Sharing on' : 'Sharing off'}</span></h3>
      <ul>
        <li>Your average score and the spec points you’re strong and weak on</li>
        <li>Every ${name} question you’ve answered, with your mark and whether you or the AI marked it</li>
        <li>Your past papers and tests, flashcard progress, and the topics you’ve ticked as learned</li>
        <li>When you last practised and how much you did in the last 7 days</li>
      </ul>
    </div>
    <div class="join-see__group join-see__group--never">
      <h3><span class="join-see__mark">${raw(CROSS)}</span>Your teacher never sees</h3>
      <ul>
        <li>Your email address or password</li>
        <li>Your other subjects</li>
        <li>What you write when you practise on your own (only your marks, and only if you share)</li>
      </ul>
    </div>
    <p class="small muted join-see__school">If this class is at a school, the school’s senior leaders can see your marks in every subject, whether or not you share, but never your answers. <a href="/privacy/#your-school" target="_blank" rel="noopener">What they see</a></p>
  </div>`;
}

/** A small picture of the teacher's page about this pupil: which tabs they would have. */
function teacherViewPreview(name, sharing) {
  return html`<figure class="join-preview" data-preview aria-label="What your teacher’s page about you shows">
    <figcaption class="small muted">Your teacher’s page about you</figcaption>
    <div class="join-preview__page">
      <strong class="join-preview__name" data-preview-name>${name || 'Your name'}</strong>
      <div class="join-preview__tabs">
        ${TEACHER_TABS.map(([label, when]) => html`<span class="join-preview__tab ${when === 'always' || sharing ? 'is-on' : ''}" data-tab-when="${when}">${label}</span>`)}
      </div>
      <p class="small join-preview__note" data-preview-note>${sharing ? 'Your teacher sees all six tabs, for this subject only.' : 'Your teacher only sees your homework.'}</p>
    </div>
  </figure>`;
}

function sharingSwitch(subject, sharing) {
  return html`<label class="join-share">
    <span class="switch"><input type="checkbox" role="switch" data-join-sharing ${sharing ? 'checked' : ''} /><span aria-hidden="true"></span></span>
    <span><b>Share my ${subjectName(subject)} Data Hub with my teacher</b>
      <span class="small muted">Off unless you switch it on. You can change it any time in My classes.</span></span>
  </label>`;
}

function codeOnly(code, problem) {
  return html`<div class="join-page join-page--code">
    <div class="card ruled stack tilt-1"><i class="tape tape--c" aria-hidden="true"></i>
      <h2 class="card__title">Join your class</h2>
      <p>Type the 10-character code your teacher gave you. It’s on the board or in the link they sent.</p>
      <form class="stack" data-action="find">
        <label class="field"><span class="field__label">Class code</span>
          <input class="input input--code" name="code" value="${code || ''}" maxlength="10" autocapitalize="characters" autocomplete="off" spellcheck="false" required /></label>
        ${problem ? html`<p class="form-error" role="alert">${problem}</p>` : ''}
        <div><button class="btn btn--primary btn--lg">Find my class</button></div>
      </form>
      <p class="small muted">Before you join, we’ll show you exactly what your teacher will be able to see.</p>
    </div></div>`;
}

function invitation(preview, subject) {
  return html`<div class="card ruled stack join-invite tilt-1"><i class="tape tape--l" aria-hidden="true"></i>
    <p class="hand join-invite__lead">You’ve been invited to join</p>
    <h2 class="join-invite__class">${preview.name}</h2>
    <dl class="join-invite__facts">
      <div><dt>Teacher</dt><dd>${preview.teacher_name}</dd></div>
      <div><dt>Subject</dt><dd>${subject ? `${subject.board} ${subject.level} ${subject.subject}` : 'Not set yet'}</dd></div>
    </dl>
  </div>`;
}

function signedInAction(preview, subject, me) {
  return html`<div class="card ruled stack join-action">
    <h2 class="card__title">Join as ${me.display_name || 'you'}</h2>
    <p class="small muted">Logged in as ${me.email}. <a href="#" data-switch-account>Not you?</a></p>
    ${sharingSwitch(subject, false)}
    ${teacherViewPreview(me.display_name, false)}
    <p class="form-error" role="alert" data-error hidden></p>
    <button type="button" class="btn btn--primary btn--lg btn--block" data-join>Join ${preview.name}</button>
    <p class="small muted join-action__agree">By joining, you agree to your teacher seeing what’s listed here.</p>
  </div>`;
}

function signUpAction(preview, subject, code) {
  const next = '/join/' + code;
  return html`<div class="card ruled stack join-action">
    <h2 class="card__title">Make your account to join</h2>
    <p class="small muted">Already have one? <a href="${links.login(next)}">Log in</a> and you’ll come straight back here.</p>
    <form class="stack" data-action="signup" novalidate>
      <label class="field"><span class="field__label">Your name</span>
        <input class="input" name="displayName" autocomplete="name" maxlength="40" required data-name />
        <span class="field__hint">Use the name your teacher knows you by.</span></label>
      <label class="field"><span class="field__label">Email</span>
        <input class="input" type="email" name="email" autocomplete="email" inputmode="email" required />
        <span class="field__hint">No email to confirm, so you can start straight away. Check it’s typed right: we need it if you forget your password.</span></label>
      <label class="field"><span class="field__label">Password</span>
        <input class="input" type="password" name="password" autocomplete="new-password" minlength="${LIMITS.minPasswordLength}" required />
        <span class="field__hint">At least ${LIMITS.minPasswordLength} characters.</span></label>
      ${sharingSwitch(subject, false)}
      ${teacherViewPreview('', false)}
      ${raw(privacyTick('join-privacy'))}
      <p class="form-error" role="alert" data-error hidden></p>
      <button class="btn btn--primary btn--lg btn--block">Make account and join</button>
      <p class="small muted join-action__agree">By joining, you agree to your teacher seeing what’s listed here.</p>
    </form>
  </div>`;
}

function closed(preview) {
  return html`<div class="card ruled stack join-action"><h2 class="card__title">This class isn’t taking new pupils</h2>
    <p>${preview.teacher_name} has turned joining off for ${preview.name}. Ask them to switch it back on, or for a new code.</p>
    <div><a class="btn" href="#/join">Try another code</a></div></div>`;
}

function joined(result, preview, subject) {
  return html`<div class="join-page join-page--done">
    <div class="card ruled stack tilt-1"><i class="tape tape--c" aria-hidden="true"></i>
      <p class="hand join-invite__lead">You’re in</p>
      <h2 class="join-invite__class">${preview.name}</h2>
      <p>${result.sharing
        ? html`You’re sharing your ${subjectName(subject)} Data Hub with ${preview.teacher_name}. They can see your homework and your ${subjectName(subject)} progress.`
        : html`${preview.teacher_name} can see your name and the homework they set. Your Data Hub stays private.`}</p>
      <p class="small muted">You can change this, or leave the class, any time in My classes.</p>
      <div class="row"><a class="btn btn--primary" href="#/homework">See my homework</a><a class="btn" href="#/classes">My classes</a></div>
    </div></div>`;
}

export async function mount(element, context) {
  context.setTitle('Join a class');
  const code = String(context.params.code || '').trim().toUpperCase();
  if (!CODE.test(code)) {
    setHtml(element, codeOnly(code, code ? 'That doesn’t look like a class code. Codes are 10 letters and numbers, A to F and 0 to 9.' : ''));
    return wireFind(element, context);
  }
  let preview;
  try {
    preview = await api.classJoinPreview(code);
  } catch {
    preview = null;
  }
  if (!preview) {
    setHtml(element, codeOnly(code, 'We couldn’t find a class with that code. Check it with your teacher.'));
    return wireFind(element, context);
  }
  const subject = preview.subject_id ? await getSubject(preview.subject_id).catch(() => null) : null;
  // Already in the class: also how a new pupil lands here, since logging in after the class
  // sign-up redraws this page.
  if (preview.member_sharing != null) return void setHtml(element, joined({ sharing: preview.member_sharing }, preview, subject));
  const me = api.isSignedIn() && api.cloudAccountId() ? api.currentUser() : null;
  const action = !preview.joining_open ? closed(preview) : me ? signedInAction(preview, subject, me) : signUpAction(preview, subject, code);
  setHtml(element, html`<div class="join-page">
    <div class="join-page__intro stack">
      ${invitation(preview, subject)}
      <section class="card ruled stack"><h2 class="card__title">What your teacher can see</h2>${teacherCanSee({ subject, sharing: false, signingUp: !me })}</section>
    </div>
    ${action}
  </div>`);

  const errorLine = $('[data-error]', element);
  const fail = (message) => { if (!errorLine) return; errorLine.textContent = message; errorLine.hidden = false; };
  const sharingBox = $('[data-join-sharing]', element);
  const sharing = () => Boolean(sharingBox?.checked);
  const done = (result) => setHtml(element, joined(result, preview, subject));

  // The lists and the small teacher's-page picture follow the switch, so pupils see the effect.
  sharingBox?.addEventListener('change', () => {
    const on = sharing();
    const group = $('[data-see-shared]', element);
    group.classList.toggle('is-on', on);
    $('[data-see-state]', element).textContent = on ? 'Sharing on' : 'Sharing off';
    element.querySelectorAll('[data-tab-when="shared"]').forEach((tab) => tab.classList.toggle('is-on', on));
    $('[data-preview-note]', element).textContent = on ? 'Your teacher sees all six tabs, for this subject only.' : 'Your teacher only sees your homework.';
  });
  $('[data-name]', element)?.addEventListener('input', (event) => {
    $('[data-preview-name]', element).textContent = event.target.value.trim() || 'Your name';
  });
  $('[data-switch-account]', element)?.addEventListener('click', async (event) => {
    event.preventDefault();
    await api.signOut();
    context.refresh();
  });
  $('[data-join]', element)?.addEventListener('click', async (event) => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      done(await api.joinClassWithChoice(code, sharing()));
    } catch (error) {
      fail(error.message || 'Could not join. Try again.');
      button.disabled = false;
    }
  });
  $('form[data-action="signup"]', element)?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const values = Object.fromEntries(new FormData(form));
    if (!String(values.displayName || '').trim()) return fail('Type your name.');
    if (!/^\S+@\S+\.\S+$/.test(String(values.email || '').trim())) return fail('Type your email address.');
    if (String(values.password || '').length < LIMITS.minPasswordLength) return fail(`Your password needs at least ${LIMITS.minPasswordLength} characters.`);
    const tick = $('[data-privacy-tick]', form);
    if (tick && !tick.checked) return fail('Tick the box to agree to the privacy policy first.');
    const button = $('button.btn--primary', form);
    button.disabled = true;
    try {
      done(await api.signUpWithClassCode({ code, ...values, email: values.email.trim(), sharing: sharing() }));
    } catch (error) {
      button.disabled = false;
      if (error.code === 'account_exists') fail('You already have an account with this email. Log in instead, using the link above.');
      else fail(error.message || 'Could not make your account. Try again.');
    }
  });
}

function wireFind(element, context) {
  $('form[data-action="find"]', element)?.addEventListener('submit', (event) => {
    event.preventDefault();
    const value = new FormData(event.currentTarget).get('code').trim().toUpperCase();
    context.navigate('/join/' + encodeURIComponent(value));
  });
}
