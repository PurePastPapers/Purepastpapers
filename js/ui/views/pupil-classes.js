// The pupil's Classes tab. #/classes is a shelf of exercise books, one per class, drawn like the
// teacher's shelf (terminal-book.js). Clicking a book opens #/classes/:classId: the class cover,
// its homework, how the pupil is doing in the subject, and a closed Class settings fold (sharing, leave). Accounts outside the
// partner school (and not administrators) who are in no class yet also get "Help us get in touch with your school".
import * as api from '../../data/api.js';
import { loadStudentHomework, homeworkUnavailable } from '../student-homework-list.js';
import { html, setHtml, on } from '../../core/dom.js';
import { pageHead, confirmDialog, toast } from '../ui.js';
import { getSubject } from '../../data/content-repository.js';
import { patternMark } from '../patterns.js';
import { getBundle, specIndex } from '../../data/content-repository.js';
import { latestByQuestion, totals } from '../../engine/analytics.js';
import { specPointScores } from '../../engine/study-summary.js';
import { links } from '../../core/links.js';
import { coverStyle, subjectLine, specLine } from './terminal-book.js';
import { PARTNER_SCHOOLS, loadPartnerSchools } from './teacher-apply.js';
import { getClient } from '../../data/adapters/supabase-adapter.js';

const PERSONALISED = ['topic', 'mistakes'];
const KIND = { paper: 'Past paper', test: 'Test', questions: 'Question set', topic: 'Personalised', mistakes: 'Personalised' };
const classHref = id => '#/classes/' + encodeURIComponent(id);
const hwHref = row => `#/homework/${PERSONALISED.includes(row.kind) ? 'personalised/' : ''}${encodeURIComponent(row.homework_id)}`;
const dayLabel = d => new Date(d).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
const nameOf = t => typeof t === 'string' ? t : t?.display_name || '';
const teacherLine = c => {
  const names = (c.teachers || []).map(nameOf).filter(Boolean);
  if (!names.length) return c.teacher_name || '';
  return names.length > 2 ? names.join(', ') : names.join(' and ');
};
const listOf = value => Array.isArray(value) ? value : [];

// ── The shelf ──────────────────────────────────────────────────────────────

function book(c, subject, homework, tilt, incomplete) {
  const todo = homework.filter(h => !h.submitted_at);
  const late = todo.filter(h => Date.parse(h.due_at) < Date.now()).length;
  return html`<a class="tb-book tilt-${tilt}" href="${classHref(c.id)}" style="${coverStyle(c)}">
    ${subject ? patternMark(subject) : ''}
    <span class="tb-label"><span class="tb-label__name">${c.name}</span><span class="tb-label__line">${subjectLine(subject)}</span>${subject ? html`<span class="tb-label__line">${specLine(subject)}</span>` : ''}${teacherLine(c) ? html`<span class="tb-label__with">${teacherLine(c)}</span>` : ''}</span>
    <span class="tb-book__foot"><span>${todo.length ? `${todo.length} to do${incomplete ? ' (so far)' : ''}` : incomplete ? 'Homework unavailable' : 'All done'}</span>${late ? html`<span class="tb-flag tb-flag--late">${late} overdue</span>` : ''}</span>
  </a>`;
}

function joinForm(first) {
  return html`<form class="cls-join__form" data-action="join-code">
    <label class="field"><span class="field__label">Class code</span>
      <input class="input input--code" name="code" maxlength="10" autocapitalize="characters" autocomplete="off" spellcheck="false" required /></label>
    <div><button class="btn ${first ? 'btn--primary' : ''}">Find my class</button></div>
  </form>`;
}

function shelf(perClass, incomplete) {
  if (!perClass.length) {
    return html`<section class="card ruled cls-join cls-join--first"><i class="tape tape--c" aria-hidden="true"></i>
      <h2 class="card__title">You’re not in a class yet</h2>
      <p class="small muted">Ask your teacher for the class code or link. Before you join, you’ll see the class and exactly what your teacher can see.</p>
      ${joinForm(true)}</section>`;
  }
  return html`<p class="hand tb-hand">pick up an exercise book</p>
    <div class="tb-shelf">
      ${perClass.map(({ c, subject, homework }, i) => book(c, subject, homework, [1, 3, 2, 4][i % 4], incomplete))}
      <button type="button" class="tb-book tb-book--new" data-join-open aria-expanded="false" aria-controls="cls-join">
        <span class="tb-plus" aria-hidden="true">+</span><b>Join a class</b><span class="small">type your teacher’s code</span></button>
    </div>
    <section class="card ruled cls-join" id="cls-join" hidden><h2 class="card__title">Join a class</h2>${joinForm(false)}</section>`;
}

// ── "Help us get in touch with your school" ─────────────────────────────────

async function showSchoolCard() {
  const email = String(api.currentUser()?.email || '').toLowerCase();
  await loadPartnerSchools();
  if (PARTNER_SCHOOLS.some(s => email.endsWith('@' + s.domain))) return false;
  return !(await Promise.resolve(api.isSiteOwner?.() ?? false).catch(() => false));
}

function schoolCard() {
  return html`<section class="card ruled site-feedback cls-school" data-school-contact>
    <i class="tape tape--c" aria-hidden="true"></i>
    <h2 class="site-feedback__title">Help us get in touch with your school</h2>
    <p class="site-feedback__text">Want your teachers to set homework here? Tell us your school and we’ll get in touch with them. Your name is never shared with the school.</p>
    <form class="site-feedback__form" novalidate>
      <div class="site-feedback__who">
        <label class="field"><span class="field__label">School</span>
          <input class="input" type="text" name="school" maxlength="120" autocomplete="organization" required placeholder="e.g. Riverside Academy" /></label>
        <label class="field"><span class="field__label">Town <span class="muted">(optional)</span></span>
          <input class="input" type="text" name="town" maxlength="80" placeholder="e.g. Reading" /></label>
      </div>
      <div class="site-feedback__who">
        <label class="field"><span class="field__label">A teacher we could contact <span class="muted">(optional)</span></span>
          <input class="input" type="text" name="teacher" maxlength="160" placeholder="e.g. Ms Green, Head of Psychology" /></label>
        <label class="field"><span class="field__label">Teacher’s email <span class="muted">(optional)</span></span>
          <input class="input" type="email" name="teacher_email" maxlength="254" inputmode="email" autocomplete="off" placeholder="e.g. j.green@riverside.sch.uk" /></label>
      </div>
      <div class="site-feedback__actions">
        <button type="submit" class="btn btn--primary">Send</button>
        <p class="site-feedback__status small" role="status" aria-live="polite" data-status></p>
      </div>
    </form>
  </section>`;
}

function wireSchoolCard(root) {
  return on(root, 'submit', '[data-school-contact] form', async (event, form) => {
    event.preventDefault();
    const status = form.querySelector('[data-status]');
    const button = form.querySelector('button[type="submit"]');
    const say = (text, type = '') => { status.textContent = text; status.className = `site-feedback__status small ${type ? `is-${type}` : ''}`; };
    const school = form.school.value.trim();
    if (school.length < 3) { form.school.focus(); return say('Type your school’s name first.', 'error'); }
    const teacherEmail = form.teacher_email.value.trim();
    form.teacher_email.removeAttribute('aria-invalid');
    if (teacherEmail && (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(teacherEmail) || teacherEmail.length > 254)) {
      form.teacher_email.setAttribute('aria-invalid', 'true');
      form.teacher_email.focus();
      return say('Check the teacher’s email address, or leave it blank.', 'error');
    }
    if (button.disabled) return;
    button.disabled = true;
    say('Sending…');
    try {
      const user = api.currentUser();
      const town = form.town.value.trim(), teacher = form.teacher.value.trim();
      const client = await getClient();
      // Stored with the site feedback (page "school-contact"), so the existing email alerts pick it up.
      const { error } = await client.rpc('submit_site_feedback', {
        p_kind: 'other',
        p_message: `Please get in touch with my school: ${school}${town ? ` (${town})` : ''}.${teacher ? ` Teacher to contact: ${teacher}.` : ''}${teacherEmail ? ` Teacher’s email: ${teacherEmail}.` : ''}`,
        p_email: user?.email || '',
        p_page: 'school-contact',
        p_name: user?.display_name || '',
        p_school: school,
      });
      if (error) throw error;
      form.reset();
      say('Thanks, we’ll get in touch with your school.', 'success');
    } catch (error) {
      console.warn('School contact failed', error);
      say('That didn’t go through. Check your connection and try again.', 'error');
    } finally {
      button.disabled = false;
    }
  });
}

// ── One class: the open book ────────────────────────────────────────────────

function hwRow(row) {
  const done = Boolean(row.submitted_at), overdue = !done && Date.parse(row.due_at) < Date.now();
  const late = done && Date.parse(row.submitted_at) > Date.parse(row.due_at);
  return html`<a class="tb-hw" href="${hwHref(row)}"><span class="tb-due">${dayLabel(done ? row.submitted_at : row.due_at)}</span>
    <span class="tb-grow"><b>${row.title}</b><span class="small muted">${KIND[row.kind] || 'Homework'}${done ? (late ? ' · handed in late' : ' · handed in') : ''}</span></span>
    ${overdue ? html`<span class="tb-flag tb-flag--late">Overdue</span>` : ''}
    <span class="btn btn--sm ${done ? '' : 'btn--primary'}">${done ? 'See answers' : row.started_at ? 'Carry on' : 'Start'}</span></a>`;
}

// "Your <subject> so far": homework hand-ins for this class, then the pupil's own practice in the
// class's subject (answered, average, spec points to work on), all from data already on the device.
async function subjectGlance(subject, homework, incomplete) {
  const handed = homework.filter(h => h.submitted_at);
  const late = handed.filter(h => Date.parse(h.submitted_at) > Date.parse(h.due_at)).length;
  const fact = (value, label) => html`<p><b>${value}</b> ${label}</p>`;
  const homeworkFact = incomplete ? '' : fact(`${handed.length}/${homework.length}`, `homework handed in${late ? ` (${late} late)` : ''}`);
  if (!subject) return html`<h2 class="card__title" id="cls-you">How you’re doing</h2><div class="tb-facts">${homeworkFact}</div>`;
  const attempts = (api.getProgress()?.question_attempts || []).filter(a => a.subject_id === subject.subject_id);
  const latest = latestByQuestion(attempts);
  const score = totals(latest.values());
  let weak = [];
  try {
    const bundle = await getBundle(subject.subject_id);
    weak = specPointScores(latest, bundle.questionsById, specIndex)
      .filter(p => p.node && p.percentage != null && p.percentage < 70).sort((a, b) => a.percentage - b.percentage).slice(0, 3);
  } catch { /* the facts still show */ }
  const practise = links.practice({ subject: subject.subject_id });
  return html`<h2 class="card__title" id="cls-you">Your ${subject.subject} so far</h2>
    <div class="tb-facts">${homeworkFact}${fact(latest.size, latest.size === 1 ? 'question answered' : 'questions answered')}${fact(score.percentage == null ? '–' : `${Math.round(score.percentage)}%`, 'average mark')}</div>
    <h3 class="tb-h">Work on next</h3>
    ${weak.length ? html`<ul class="cls-weak">${weak.map(p => html`<li><span class="cls-weak__pct">${Math.round(p.percentage)}%</span><span>${p.node.code ? html`<b>${p.node.code}</b> ` : ''}${p.node.title}</span></li>`)}</ul>`
      : html`<p class="small muted">${latest.size ? 'Nothing under 70% right now. Nice work.' : `Answer some ${subject.subject} questions and your weakest spec points show up here.`}</p>`}
    <div class="row cls-glance__go"><a class="btn btn--primary btn--sm" href="${practise}">Practise ${subject.subject}</a><a class="btn btn--sm" href="${links.hub({ subject: subject.subject_id })}">Open Data Hub</a></div>`;
}

// Older hand-ins, newest first, under month headings. The box scrolls, so 50 hand-ins don't stretch the page.
function pastByMonth(rows) {
  const month = r => new Date(r.submitted_at).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
  const groups = new Map();
  for (const row of rows) groups.set(month(row), [...(groups.get(month(row)) || []), row]);
  return html`${[...groups].map(([name, list]) => html`<section class="cls-past__group"><h4 class="cls-past__month">${name} <span class="muted">${list.length}</span></h4>${list.map(hwRow)}</section>`)}`;
}

function openBook(c, subject, homework, glance, state) {
  const todo = homework.filter(h => !h.submitted_at).sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
  const done = homework.filter(h => h.submitted_at).sort((a, b) => Date.parse(b.submitted_at) - Date.parse(a.submitted_at));
  const many = (c.teachers || []).length > 1;
  return html`<header class="tb-head" style="${coverStyle(c)}">
      <div class="tb-cover">${subject ? patternMark(subject) : ''}
        <div class="tb-label"><span class="tb-label__name">${c.name}</span><span class="tb-label__line">${subject ? `${subjectLine(subject)} · ${specLine(subject)}` : 'No subject yet'}</span>
          ${teacherLine(c) ? html`<span class="tb-label__with">${many ? 'Teachers' : 'Teacher'}: ${teacherLine(c)}</span>` : ''}</div></div></header>
    <div class="tb-spread">
      <section class="tb-page ruled" aria-labelledby="cls-hw">
        <h2 class="card__title" id="cls-hw">Homework</h2>
        ${state.incomplete ? homeworkUnavailable(state) : ''}
        <h3 class="tb-h">To do</h3>
        ${todo.length ? todo.map(hwRow) : state.incomplete ? '' : html`<p class="muted">${homework.length ? 'Nothing to do. Well done.' : 'No homework yet. When your teacher sets some, it appears here.'}</p>`}
        <h3 class="tb-h">Past homework</h3>
        ${done.length ? html`${done.slice(0, 3).map(hwRow)}
          ${done.length > 3 ? html`<div class="cls-past" data-past hidden tabindex="0" aria-label="All past homework">${pastByMonth(done.slice(3))}</div>` : ''}
          <button type="button" class="btn btn--sm cls-past__all" data-show-past="${done.length}" aria-expanded="false" ${done.length > 3 ? '' : 'hidden'}>See all past homework (${done.length})</button>`
          : state.incomplete ? '' : html`<p class="small muted">Homework you hand in is kept here, with your answers and marks.</p>`}
      </section>
      <section class="tb-page tb-page--r" aria-labelledby="cls-you">
        ${glance}
        <details class="cls-settings"><summary class="small">Class settings</summary>
          <label class="cls-share small">
            <span class="switch"><input type="checkbox" role="switch" data-sharing="${c.id}" ${c.sharing ? 'checked' : ''} /><span aria-hidden="true"></span></span>
            <span>Share my ${subject?.subject || ''} Data Hub with my ${many ? 'teachers' : 'teacher'}</span>
          </label>
          <div><button type="button" class="btn btn--sm btn--ghost" data-leave="${c.id}">Leave class</button></div>
        </details>
      </section>
    </div>`;
}

// ── Mount ───────────────────────────────────────────────────────────────────

export async function mount(element, context) {
  const { classId } = context.params;
  context.setTitle('Classes');
  const teacherInfo = typeof api.classTeachers === 'function' ? api.classTeachers().then(rows => new Map(listOf(rows).map(r => [r.class_id, r])), () => new Map()) : Promise.resolve(new Map());
  const [classes, info, school] = await Promise.all([api.myClasses().then(listOf), teacherInfo, classId ? false : showSchoolCard()]);
  const askSchool = school && !classes.length;
  for (const c of classes) Object.assign(c, info.get(c.id) || {});
  const selected = classId ? classes.find(c => c.id === classId) : null;
  if (classId && !selected) {
    setHtml(element, html`<div class="tb">${pageHead({ title: 'Class not found', crumbs: [{ label: 'Classes', href: '#/classes' }, { label: 'Not found' }] })}
      <p>You’re not in this class. You may have left it, or your teacher removed you.</p><p><a class="btn" href="#/classes">Back to Classes</a></p></div>`);
    return;
  }
  const [initialHomework, classSubjects] = await Promise.all([
    classes.length ? loadStudentHomework() : { rows: [], incomplete: false },
    Promise.all(classes.map(async c => ({ c, subject: c.subject_id ? await getSubject(c.subject_id).catch(() => null) : null }))),
  ]);
  let state = initialHomework;
  if (selected) context.setTitle(selected.name);

  async function render() {
    const perClass = classSubjects.map(entry => ({ ...entry, homework: state.rows.filter(h => h.class_id === entry.c.id) }));
    let body;
    if (selected) {
      const { c, subject, homework } = perClass.find(entry => entry.c.id === classId);
      const glance = await subjectGlance(subject, homework, state.incomplete);
      body = html`<nav class="crumbs" aria-label="Breadcrumb"><a href="#/classes">Classes</a><span aria-hidden="true">/</span><span>${c.name}</span></nav>
        <h1 class="sr-only" tabindex="-1">${c.name}</h1><p role="alert" data-error></p>${openBook(c, subject, homework, glance, state)}`;
    } else {
      body = html`${pageHead({ title: 'Classes' })}<p role="alert" data-error></p>
        ${state.incomplete ? homeworkUnavailable(state) : ''}${shelf(perClass, state.incomplete)}${askSchool ? schoolCard() : ''}`;
    }
    setHtml(element, html`<div class="tb ${classId ? 'tb--class' : 'tb--home'} cls-page">${body}</div>`);
  }

  await render();
  const fail = error => { element.querySelector('[data-error]').textContent = error?.message || 'Please try again.'; };
  wireSchoolCard(element);
  element.addEventListener('submit', event => {
    const form = event.target;
    if (form.dataset.action !== 'join-code') return;
    event.preventDefault();
    // The join page shows the class and what the teacher can see before joining.
    context.navigate(`/join/${encodeURIComponent(String(new FormData(form).get('code') || '').trim().toUpperCase())}`);
  });
  element.addEventListener('change', event => {
    const el = event.target;
    if (!el.dataset.sharing) return;
    const enabled = el.checked;
    el.disabled = true;
    api.setClassSharing(el.dataset.sharing, enabled)
      .then(() => {
        toast(enabled ? 'Sharing on' : 'Sharing off');
      })
      .catch(error => { el.checked = !enabled; fail(error); })
      .finally(() => { el.disabled = false; });
  });
  element.addEventListener('click', event => {
    const el = event.target.closest('button');
    if (!el) return;
    if (el.hasAttribute('data-retry-homework')) {
      el.disabled = true;
      loadStudentHomework(state).then(async (next) => {
        if (!element.isConnected) return;
        state = next;
        await render();
        (element.querySelector('[data-retry-homework]') || element.querySelector('h1'))?.focus();
      });
      return;
    }
    if (el.hasAttribute('data-show-past')) {
      const past = element.querySelector('[data-past]');
      past.hidden = !past.hidden;
      el.setAttribute('aria-expanded', String(!past.hidden));
      el.textContent = past.hidden ? `See all past homework (${el.dataset.showPast})` : 'Show fewer';
    }
    if (el.hasAttribute('data-join-open')) {
      const form = element.querySelector('#cls-join');
      form.hidden = !form.hidden;
      el.setAttribute('aria-expanded', String(!form.hidden));
      if (!form.hidden) form.querySelector('input')?.focus();
    }
    if (el.dataset.leave) confirmDialog({ title: 'Leave this class?', confirmLabel: 'Leave class',
      message: 'Your teacher stops seeing your homework and anything you shared. You can join again with the class code.' })
      .then(ok => ok && api.leaveClass(el.dataset.leave).then(() => context.navigate('/classes'), fail));
  });
}
