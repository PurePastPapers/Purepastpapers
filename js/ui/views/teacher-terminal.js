// Class management is reachable by approved staff or through a pupil's class invitation.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { pageHead, confirmDialog, toast } from '../ui.js';
import { icon } from '../icons.js';
import { scStyle } from '../subject-colours.js';
import { getSubject, getSubjects } from '../../data/content-repository.js';
import { teacherCanSee } from './join-class.js?v=join-1';
import { classHomework, classSubject, initMarkbook, openBook, shelf } from './terminal-book.js';
import { boardAllowed, schoolBoards } from '../../data/school-boards.js';

const classUrl = id => '#/teacher/class/' + encodeURIComponent(id);
const card = (title, body) => html`<section class="card ruled stack"><h2 class="card__title">${title}</h2>${body}</section>`;
const subjectLabel = s => s ? `${s.level} ${s.subject} (${s.board} ${s.spec_code})` : 'Subject not set';
const LEVEL_ORDER = ['A-Level', 'Level 3', 'GCSE', 'Level 1/2'];
// Subject picker for a new class, grouped by level. One class is for one subject.
// The teacher's own subjects (Account > Subjects I teach) come first.
// The school's exam boards (schools step 4), set by mount before drawing. A class's current
// subject always stays in its own list, even if the school has since chosen another board.
let boardRules = null;
function subjectSelect(subjects, taken, selected = '', mine = []) {
  subjects = subjects.filter(s => s.subject_id === selected || boardAllowed(boardRules, s));
  const levels = [...new Set(subjects.map(s => s.level))].sort((a, b) => (LEVEL_ORDER.indexOf(a) + 99) % 99 - (LEVEL_ORDER.indexOf(b) + 99) % 99);
  const option = (s, prefix = '') => html`<option value="${s.subject_id}" ${s.subject_id === selected ? 'selected' : ''} data-name="${s.level} ${s.subject}">${prefix}${s.subject} · ${s.board} ${s.spec_code}${taken.has(s.subject_id) ? ' (you have a class for this)' : ''}</option>`;
  const own = subjects.filter(s => mine.includes(s.subject_id));
  const rest = subjects.filter(s => !mine.includes(s.subject_id));
  return html`<label class="field"><span class="field__label">Subject</span>
    <select class="input" name="subject" required><option value="">Choose the subject this class is for</option>
    ${own.length ? html`<optgroup label="Your subjects">${own.map(s => option(s, s.level + ' '))}</optgroup>` : ''}
    ${levels.map(level => rest.some(s => s.level === level) ? html`<optgroup label="${own.length ? `Other ${level}` : level}">${rest.filter(s => s.level === level).map(s => option(s))}</optgroup>` : '')}
    </select></label>
    ${boardRules?.byCourse.size ? html`<p class="small muted" style="margin-top:-4px">Only the exam boards ${boardRules.school} uses are listed. <a href="#/teacher/school">See your school’s exam boards</a>.</p>` : ''}
    ${api.inTeacherPreview() ? '' : html`<p class="small muted" style="margin-top:-4px">${own.length ? 'Your subjects are at the top. ' : ''}<a href="#/account">${own.length ? 'Change the subjects you teach' : 'Choose the subjects you teach'}</a> in Account.</p>`}`;
}

// Senior leaders (and site owners) get a "Your school" strip with big buttons; other teachers
// keep a small link to look at the school's exam boards.
const schoolLink = school => {
  if (!school || !(school.school_id || school.is_admin)) return '';
  if (!(school.role === 'slt' || school.is_admin)) return html`<p class="small tt-school"><a href="#/teacher/school">See your school’s exam boards</a>${school.school ? html` · ${school.school}` : ''}</p>`;
  const go = tab => `#/teacher/school/progress${tab ? `?tab=${tab}` : ''}`;
  return html`<section class="card ruled tt-slt"><i class="tape tape--c" aria-hidden="true"></i>
    <div><h2 class="card__title">Your school</h2><p class="small muted">${school.school || 'Your school'}${school.role === 'slt' ? ' · Senior leadership' : ' · Administrator'}</p></div>
    <nav class="row tt-slt__links" aria-label="School tools">
      <a class="btn btn--sm" href="${go('pupils')}">${icon('user', { size: 16 })}<span>Every pupil</span></a>
      <a class="btn btn--sm" href="${go('')}">${icon('chart', { size: 16 })}<span>Subjects and spec points</span></a>
      <a class="btn btn--sm" href="${go('staff')}">${icon('users', { size: 16 })}<span>Staff and classes</span></a>
      <a class="btn btn--sm" href="#/teacher/school">Exam boards</a></nav>
  </section>`;
};

const EXTRA_TIME = [0, 10, 25, 50, 100];
const extraTimeSelect = m => {
  const pct = Number(m.extra_time_pct) || 0;
  const choices = EXTRA_TIME.includes(pct) ? EXTRA_TIME : [...EXTRA_TIME, pct].sort((a, b) => a - b);
  return html`<label class="row row--tight small tt-extra ${pct ? 'is-set' : ''}">Extra time
    <select class="select select--sm" data-extra-time="${m.student_id}" aria-label="Extra time for ${m.display_name}">${choices.map(p => html`<option value="${p}" ${p === pct ? 'selected' : ''}>${p ? `${p}%` : 'None'}</option>`)}</select></label>`;
};

function newClassForm(subjects, classes, mine = []) {
  const taken = new Set(classes.map(c => c.subject_id).filter(Boolean));
  return html`<form class="stack" data-action="create-class">
    <p class="small muted">Each class is for one subject. Its homework, Data Hub and progress pages all use that subject's spec.</p>
    ${subjectSelect(subjects, taken, '', mine)}
    <label class="field"><span class="field__label">Class name</span>
    <input class="input" name="name" required maxlength="100" pattern=".*[^ ].*" placeholder="For example 13B Psychology" /></label>
    <div><button class="btn btn--primary">Create class</button></div></form>`;
}

async function teacherHome(classes, subjects, mine = []) {
  const perClass = await Promise.all(classes.map(async c => {
    // The class list has no pupils, so each book fetches its own class for the pupil count.
    const [{ homework }, full] = await Promise.all([classHomework(c.id).catch(() => ({ homework: [] })),
      c.members ? null : api.teacherClass({ class_id: c.id }).catch(() => null)]);
    c = { ...c, members: c.members || full?.members || [] };
    return { c, subject: classSubject(c, subjects, homework), homework };
  }));
  return shelf(perClass, newClassForm(subjects, classes, mine));
}

const initials = name => (name || '?').replace(/^(Mr|Mrs|Ms|Miss|Dr)\.? /, '').split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();

// Teachers of one class: everyone listed can see pupils, set and mark homework and change settings.
export function classTeachers(c) {
  const owner = c.my_role === 'owner';
  const teachers = c.teachers || [], invites = c.teacher_invites || [];
  return html`<div id="teachers">${card('Teachers', html`
    <p class="small muted">Every teacher here sees all the pupils, can set and mark homework and can change these settings.</p>
    <ul class="tt-teachers">
      ${teachers.map(t => html`<li>
        <span class="tt-avatar" aria-hidden="true">${initials(t.display_name)}</span>
        <span class="tt-teachers__who"><strong>${t.is_me ? 'You' : t.display_name}</strong>
          <span class="small muted">${t.role === 'owner' ? 'Class owner' : 'Teacher'}${t.is_me ? '' : html` · ${t.email}`}</span></span>
        ${owner && !t.is_me ? html`<span class="row tt-teachers__act">
          <button type="button" class="btn btn--sm btn--ghost" data-make-owner="${t.teacher_id}" data-name="${t.display_name}">Make owner</button>
          <button type="button" class="btn btn--sm btn--ghost" data-remove-teacher="${t.teacher_id}" data-name="${t.display_name}">Remove</button></span>` : ''}
      </li>`)}
      ${invites.map(i => html`<li class="tt-teachers__invite">
        <span class="tt-avatar tt-avatar--wait" aria-hidden="true">?</span>
        <span class="tt-teachers__who"><strong>${i.email}</strong><span class="small muted">Invited ${new Date(i.invited_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })} · waiting for them to accept</span></span>
        <span class="row tt-teachers__act"><button type="button" class="btn btn--sm btn--ghost" data-cancel-invite="${i.email}">Cancel invite</button></span>
      </li>`)}
    </ul>
    <form class="stack stack--sm" data-action="add-teacher">
      <label class="field"><span class="field__label">Add a teacher</span>
        <span class="tt-addteacher"><input class="input" type="email" name="email" required placeholder="Their PurePastPapers email" value="${c.__draftEmail || ''}" />
        <button class="btn btn--primary">Send invite</button></span></label>
      <p class="small muted">They need a teacher account. The invite appears in their Teacher terminal and they choose to accept it.</p>
    </form>`)}</div>`;
}

// Invitations to teach someone else's class, shown at the top of the Teacher terminal.
export function teacherInvitesCard(invites, subjects = []) {
  if (!invites?.length) return '';
  return html`<section class="card ruled stack tt-invites"><i class="tape tape--l" aria-hidden="true"></i>
    <h2 class="card__title">${invites.length === 1 ? 'You have been invited to a class' : `You have been invited to ${invites.length} classes`}</h2>
    ${invites.map(i => html`<div class="setting">
      <div><p><strong>${i.invited_by}</strong> invited you to teach <strong>${i.class_name}</strong></p>
        <p class="small muted">${i.subject_label || subjectLabel(subjects.find(s => s.subject_id === i.subject_id))} · ${i.pupils} pupils · ${i.homework} homework set. You will see every pupil and can set and mark homework.</p></div>
      <span class="row"><button type="button" class="btn btn--primary btn--sm" data-accept-invite="${i.class_id}">Accept</button>
      <button type="button" class="btn btn--sm btn--ghost" data-decline-invite="${i.class_id}">Decline</button></span></div>`)}
  </section>`;
}

const toggle = (name, label, hint, on) => html`<div class="setting">
  <div><p>${label}</p><p class="small muted">${hint}</p></div>
  <label class="switch"><input type="checkbox" role="switch" data-setting="${name}" ${on ? 'checked' : ''} /><span aria-hidden="true"></span><span class="sr-only">${label}</span></label></div>`;

const choice = (name, label, hint, options, value) => html`<div class="setting">
  <div><p>${label}</p><p class="small muted">${hint}</p></div>
  <select class="input tt-choice" data-setting-choice="${name}" aria-label="${label}">${options.map(([v, text, off]) =>
    html`<option value="${v}" ${v === value ? 'selected' : ''} ${off ? 'disabled' : ''}>${text}</option>`)}</select></div>`;

// Classroom settings: details, joining, marking, and archive or delete.
export function classSettings(c, subject, subjects, homeworkCount, mine = []) {
  const invitation = new URL('#/join/' + encodeURIComponent(c.join_code), location.href).href;
  return html`<div class="account-grid"><div class="account-col">
    ${card('Class details', html`<form class="stack" data-action="rename">
      <label class="field"><span class="field__label">Class name</span><input class="input" name="name" value="${c.name}" required maxlength="100" pattern=".*[^ ].*" /></label>
      ${homeworkCount ? html`<div class="field"><span class="field__label">Subject</span><p><strong>${subjectLabel(subject)}</strong></p>
        <p class="small muted">The subject is fixed once homework has been set. For another subject, make a new class.</p></div>`
        : subjectSelect(subjects, new Set(), c.subject_id || '', mine)}
      <div><button class="btn btn--primary">Save</button></div></form>`)}
    ${card('Pupils joining', html`
      ${toggle('joining_open', 'Let new pupils join', 'Turn this off once everyone is in, so the code stops working.', c.joining_open !== false)}
      <p>Join code <strong class="tt-code">${c.join_code}</strong></p>
      <div class="row"><button type="button" class="btn btn--sm" data-copy="${invitation}">Copy join link</button>
      <button type="button" class="btn btn--sm btn--ghost" data-new-code>Make a new code</button></div>
      <p class="small muted">A new code stops the old code and link working. Pupils already in the class stay in it.</p>`)}
    ${classTeachers(c)}
  </div><div class="account-col">
    ${card('Marking and homework', html`
      ${toggle('ai_enabled', 'Allow AI for this class', 'Turns on the AI mistakes summary in the Class data hub. AI marking for homework is coming soon.', c.ai_enabled)}
      ${choice('default_marking', 'Default marking', 'Picked first when you set homework.', [['self', 'Self-marked'], ['ai', 'AI marked (coming soon)', true], ['teacher', 'Teacher marked']], c.default_marking === 'ai' ? 'teacher' : c.default_marking || 'self')}
      ${choice('default_scheme_visibility', 'Pupils see the mark scheme', 'The default for new homework.', [['each', 'After each answer'], ['after_submit', 'After handing in'], ['never', 'Not at all']], c.default_scheme_visibility || 'each')}
      ${toggle('mark_by_question', 'Mark one question across the class', 'See every pupil\'s answer to one question, one after another.', !!c.mark_by_question)}
      ${toggle('accept_late', 'Accept late hand-ins', 'Late work is still handed in and labelled late. Turn off to close homework at its due time.', c.accept_late !== false)}
      ${toggle('show_class_average', 'Show pupils the class average', 'After the due date, pupils see the class average next to their own score.', !!c.show_class_average)}`)}
    ${card(c.my_role && c.my_role !== 'owner' ? 'Archive or leave' : 'Archive or delete', html`
      ${c.archived ? html`<div class="setting"><div><p>This class is archived</p><p class="small muted">No new homework can be set and new pupils cannot join. Restore it to use it again.</p></div>
        <button type="button" class="btn btn--sm btn--primary" data-restore="${c.id}">Restore</button></div>`
      : html`<div class="setting"><div><p>Archive class</p><p class="small muted">Hides it from your list and stops new homework. Pupils keep their past homework and marks. You can bring it back.</p></div>
        <button type="button" class="btn btn--sm" data-archive>Archive</button></div>`}
      ${c.my_role && c.my_role !== 'owner' ? html`<div class="setting"><div><p>Leave this class</p><p class="small muted">You stop teaching it. The pupils, homework and marks stay with the other teachers. Only the class owner, ${(c.teachers || []).find(t => t.role === 'owner')?.display_name || 'who made it'}, can delete the class.</p></div>
        <button type="button" class="btn btn--sm" data-leave-teaching>Leave</button></div>`
      : html`<div class="setting"><div><p>Delete class</p><p class="small muted">Removes every pupil, all homework and all marks for this class${(c.teachers || []).length > 1 ? ', for every teacher' : ''}. This cannot be undone.</p></div>
        <button type="button" class="btn btn--sm btn--danger" data-delete-class>Delete</button></div>`}`)}
    ${card('Extra time', c.members.length ? html`<p class="small muted">For pupils with exam access arrangements. It lengthens the clock on every timed homework you set this class.</p>
      ${c.members.map(m => html`<div class="row row--between"><strong>${m.display_name}</strong>${extraTimeSelect(m)}</div>`)}` : html`<p>Pupils appear here after they join with your code.</p>`)}
  </div></div>`;
}

// Archived classes sit in a closed list under the shelf, each with Restore.
function archivedClasses(classes) {
  if (!classes.length) return '';
  return html`<details class="card ruled tt-archived"><summary><strong>Archived classes (${classes.length})</strong></summary>
    <ul class="tt-classlist">${classes.map(c => html`<li class="row"><a href="${classUrl(c.id)}/settings"><strong>${c.name}</strong></a>
      <button type="button" class="btn btn--sm" data-restore="${c.id}">Restore</button></li>`)}</ul></details>`;
}

// The pupil's Classes tab (#/classes): each class with its homework to do, sharing and leaving,
// then a code box to join another class. Pupils in no class see only the code box.
const hwHref = row => `#/homework/${row.kind === 'topic' || row.kind === 'mistakes' ? 'personalised/' : ''}${encodeURIComponent(row.homework_id)}`;

function joinBox(first) {
  return html`<form class="card cls-join ${first ? 'cls-join--first' : ''}" data-action="join-code">
    <h2 class="cls-join__title">${first ? 'You’re not in a class yet' : 'Join another class'}</h2>
    <p class="small muted">${first ? 'Ask your teacher for the class code or link. Before you join, you’ll see the class and exactly what your teacher can see.' : 'Type the code your teacher gave you.'}</p>
    <label class="field"><span class="field__label">Class code</span>
      <input class="input input--code" name="code" maxlength="10" autocapitalize="characters" autocomplete="off" spellcheck="false" required /></label>
    <div><button class="btn ${first ? 'btn--primary' : ''}">Find my class</button></div>
  </form>`;
}

function classHomeworkList(rows, dueText) {
  const todo = rows.filter(row => !row.submitted_at);
  const done = rows.length - todo.length;
  const shown = todo.slice(0, 3);
  return html`<div class="cls-hw">
    <h3 class="cls-hw__title">Homework <span class="tag ${todo.length ? 'cls-hw__count' : ''}">${todo.length ? `${todo.length} to do` : 'All done'}</span></h3>
    ${shown.length ? html`<ul class="cls-hw__list">${shown.map(row => {
      const overdue = Date.parse(row.due_at) < Date.now();
      return html`<li><a href="${hwHref(row)}">${row.title}</a><span class="small ${overdue ? 'cls-hw__late' : 'muted'}">${overdue ? 'Was due' : 'Due'} ${dueText(row.due_at).replace(/^(Today|Tomorrow|Yesterday)/, w => w.toLowerCase())}</span></li>`;
    })}</ul>` : html`<p class="small muted">${done ? 'Nothing to do. Well done.' : 'No homework yet. When your teacher sets some, it appears here.'}</p>`}
    ${todo.length > shown.length || done ? html`<a class="small cls-hw__all" href="#/homework">${todo.length > shown.length ? `See all ${todo.length} to do` : `See ${done} handed in`}</a>` : ''}
  </div>`;
}

function pupilClasses(classes, subjects, homework, dueText) {
  if (!classes.length) return html`<div class="cls-grid cls-grid--empty">${joinBox(true)}</div>`;
  return html`<div class="cls-grid">
    ${classes.map(c => {
      const subject = subjects.get(c.id);
      const teachers = c.teachers?.length ? `${c.teachers.length > 1 ? 'Teachers' : 'Teacher'}: ${c.teachers.join(c.teachers.length > 2 ? ', ' : ' and ')}` : c.teacher_name || '';
      return html`<article class="card cls-card" style="${subject ? scStyle(subject) : ''}">
        <div class="cls-card__head"><h2 class="cls-card__name">${c.name}</h2>
          <p class="small muted">${[subject?.subject, teachers].filter(Boolean).join(' · ')}</p></div>
        ${classHomeworkList(homework.filter(row => row.class_id === c.id), dueText)}
        <label class="join-share">
          <span class="switch"><input type="checkbox" role="switch" data-sharing="${c.id}" ${c.sharing ? 'checked' : ''} /><span aria-hidden="true"></span></span>
          <span><b>Share my ${subject?.subject || ''} Data Hub with my ${c.teachers?.length > 1 ? 'teachers' : 'teacher'}</b><span class="small muted">You can turn this off at any time.</span></span>
        </label>
        <details class="join-details"><summary>What your teacher can see</summary>${teacherCanSee({ subject, sharing: c.sharing, compact: true })}</details>
        <div><button type="button" class="btn btn--sm btn--ghost" data-leave="${c.id}">Leave class</button></div>
      </article>`;
    })}
    ${joinBox(false)}
  </div>`;
}

export async function mount(element, context) {
  const { classId } = context.params;
  const pupil = context.path === '/classes';
  const settings = Boolean(classId) && context.path.endsWith('/settings');
  // Who teaches each class (shared classes). Older api.js or a missing RPC just means one teacher.
  const teacherInfo = typeof api.classTeachers === 'function' ? api.classTeachers().then(rows => new Map(rows.map(r => [r.class_id, r])), () => new Map()) : Promise.resolve(new Map());
  const withTeachers = async c => c && Object.assign(c, (await teacherInfo).get(c.id) || {});
  const detail = classId ? await withTeachers(await api.teacherClass({ class_id: classId })) : null;
  const subjects = pupil ? [] : await getSubjects();
  boardRules = pupil ? null : await schoolBoards();
  // The teacher's own subjects go first in the subject picker. None if the functions are not deployed.
  const mine = pupil || typeof api.teacherMySubjects !== 'function' ? Promise.resolve([]) : api.teacherMySubjects().then(r => r?.subjects || [], () => []);
  const subject = detail?.subject_id ? subjects.find(s => s.subject_id === detail.subject_id) : null;
  const title = settings ? 'Classroom settings' : detail?.name || (pupil ? 'Classes' : 'Teacher terminal');
  context.setTitle(settings ? `${detail.name} settings` : title);
  let content;
  if (pupil) {
    const classes = await Promise.all((await api.myClasses()).map(withTeachers));
    const subjectsById = new Map(await Promise.all(classes.map(async c => [c.id, c.subject_id ? await getSubject(c.subject_id).catch(() => null) : null])));
    const [homework, { dueText }] = await Promise.all([classes.length ? api.studentListHomework().catch(() => []) : [], import('./homework.js')]);
    content = pupilClasses(classes, subjectsById, Array.isArray(homework) ? homework : [], dueText);
  }
  else if (settings) content = classSettings(detail, subject, subjects, (await api.teacherClassOverview(classId)).homework.length, await mine);
  else if (detail) {
    const [hw, hub, overview] = await Promise.all([classHomework(classId), api.teacherClassHubSummary(classId).catch(() => null),
      api.teacherHomeworkOverview(classId).catch(() => [])]);
    // Scheduled dates and extensions come from the homework management overview.
    const extra = new Map((overview || []).map(o => [o.homework_id, o]));
    hw.homework = hw.homework.map(h => ({ ...h, visible_at: extra.get(h.homework_id)?.visible_at ?? h.visible_at, extensions: extra.get(h.homework_id)?.extensions ?? h.extensions }));
    content = await openBook(detail, classSubject(detail, subjects, hw.homework), hw, hub);
  } else {
    const [all, invites, school] = await Promise.all([api.teacherClasses().then(cs => Promise.all(cs.map(withTeachers))), typeof api.teacherInvites === 'function' ? api.teacherInvites().catch(() => []) : [],
      typeof api.mySchool === 'function' ? api.mySchool().catch(() => null) : null]);
    content = html`${schoolLink(school)}${teacherInvitesCard(invites, subjects)}${await teacherHome(all.filter(c => !c.archived), subjects, await mine)}${archivedClasses(all.filter(c => c.archived))}`;
  }
  const crumbs = settings ? [{ label: 'Teacher terminal', href: '#/teacher' }, { label: detail.name, href: classUrl(classId) }, { label: 'Settings' }]
    : detail ? [{ label: 'Teacher terminal', href: '#/teacher' }, { label: title }] : [];
  const sub = settings ? detail.name : '';
  const book = Boolean(detail) && !settings;
  // The class page's open book carries its own title on the cover, so the page heading is only the crumbs.
  setHtml(element, html`<div class="tb${book ? ' tb--class' : ''}${!detail && !pupil ? ' tb--home' : ''}">
    ${book ? html`<nav class="crumbs" aria-label="Breadcrumb"><a href="#/teacher">Teacher terminal</a><span aria-hidden="true">/</span><span>${title}</span></nav><h1 class="sr-only" tabindex="-1">${title}</h1>`
      : pageHead({ title, crumbs, sub })}
    <p role="alert" data-error></p>${content}</div>`);
  initMarkbook(element);

  const errorBox = element.querySelector('[data-error]');
  let busy = false;
  const act = async (control, task, { refresh = true, undo } = {}) => {
    if (busy) { undo?.(); return; }
    busy = true;
    control.disabled = true;
    errorBox.textContent = '';
    try {
      await task();
      if (refresh && element.isConnected) await context.refresh();
    } catch (error) {
      undo?.();
      errorBox.textContent = error.message || 'Please try again.';
    } finally {
      busy = false;
      control.disabled = false;
    }
  };
  element.addEventListener('submit', event => {
    const form = event.target;
    event.preventDefault();
    const values = new FormData(form);
    const submit = event.submitter || form.querySelector('button');
    if (form.dataset.action === 'join-code') {
      // The join page shows the class and what the teacher can see before joining.
      context.navigate(`/join/${encodeURIComponent(String(values.get('code') || '').trim().toUpperCase())}`);
    } else if (form.dataset.action === 'create-class') {
      act(submit, async () => {
        const c = await api.teacherCreateClass(values.get('name'), values.get('subject'));
        if (element.isConnected) context.navigate(classUrl(c.id).slice(1));
      }, { refresh:false });
    } else if (form.dataset.action === 'rename') {
      act(submit, async () => {
        await api.teacherUpdateClass(classId, { p_name: values.get('name'), p_subject_id: values.get('subject') || null });
        toast('Saved');
      });
    } else if (form.dataset.action === 'add-teacher') {
      act(submit, async () => { await api.teacherAddTeacher(classId, values.get('email').trim()); toast('Invite sent'); });
    }
  });
  element.addEventListener('change', event => {
    const el = event.target;
    // Suggest a class name from the subject until the teacher types their own.
    if (el.name === 'subject' && el.form?.dataset.action === 'create-class') {
      const name = el.form.elements.name;
      if (!name.value || name.dataset.auto) { name.value = el.selectedOptions[0]?.dataset.name || ''; name.dataset.auto = '1'; }
      return;
    }
    if (el.dataset.settingChoice) {
      const before = [...el.options].find(o => o.defaultSelected)?.value;
      act(el, () => api.teacherUpdateClass(classId, { ['p_' + el.dataset.settingChoice]: el.value }), { refresh:false, undo:() => { el.value = before; } });
      return;
    }
    if (el.dataset.setting) {
      const enabled = el.checked;
      // AI changes which default-marking choices exist, so that one redraws the page.
      act(el, () => el.dataset.setting === 'ai_enabled' ? api.teacherSetAi(classId, enabled)
        : api.teacherUpdateClass(classId, { ['p_' + el.dataset.setting]: enabled }), { refresh: el.dataset.setting === 'ai_enabled', undo:() => { el.checked = !enabled; } });
      return;
    }
    const { extraTime } = el.dataset;
    if (extraTime) {
      const previous = [...el.options].find(option => option.defaultSelected)?.value || '0';
      const pct = Number(el.value);
      act(el, async () => {
        await api.teacherSetExtraTime(classId, extraTime, pct);
        for (const option of el.options) option.defaultSelected = option.value === el.value;
        el.closest('.tt-extra')?.classList.toggle('is-set', pct > 0);
      }, { refresh:false, undo:() => { el.value = previous; } });
      return;
    }
    const { sharing } = el.dataset;
    if (!sharing) return;
    const enabled = el.checked;
    act(el, () => api.setClassSharing(sharing, enabled),
      { refresh:false, undo:() => { el.checked = !enabled; } });
  });
  element.addEventListener('click', event => {
    const el = event.target.closest('button');
    if (!el) return;
    const { remove, leave } = el.dataset;
    if (remove && confirm('Remove this student from the class?')) act(el, () => api.removeClassMember(classId, remove));
    if (leave && confirm('Leave this class and revoke access to shared activity?')) act(el, async () => {
      await api.leaveClass(leave);
      if (element.isConnected) context.navigate('/classes');
    }, { refresh:false });
    const name = el.dataset.name;
    if (el.dataset.acceptInvite) act(el, async () => { await api.teacherAnswerInvite(el.dataset.acceptInvite, true); context.navigate(classUrl(el.dataset.acceptInvite).slice(1)); }, { refresh:false });
    if (el.dataset.declineInvite) act(el, () => api.teacherAnswerInvite(el.dataset.declineInvite, false));
    if (el.dataset.cancelInvite) act(el, () => api.teacherCancelInvite(classId, el.dataset.cancelInvite));
    if (el.dataset.removeTeacher) confirmDialog({ title: `Remove ${name} from this class?`, confirmLabel: 'Remove',
      message: `${name} will no longer see the class. Homework they set and marks they gave stay in the class.` })
      .then(ok => ok && act(el, () => api.teacherRemoveTeacher(classId, el.dataset.removeTeacher)));
    if (el.dataset.makeOwner) confirmDialog({ title: `Make ${name} the class owner?`, confirmLabel: 'Make owner',
      message: `${name} will be able to remove teachers and delete the class. You stay in the class as a teacher.` })
      .then(ok => ok && act(el, () => api.teacherMakeOwner(classId, el.dataset.makeOwner)));
    if (el.hasAttribute('data-leave-teaching')) confirmDialog({ title: 'Leave this class?', confirmLabel: 'Leave class',
      message: 'You stop teaching it. Pupils, homework and marks stay with the other teachers. The owner can invite you back.' })
      .then(ok => ok && act(el, async () => { await api.teacherStopTeaching(classId); context.navigate('/teacher'); }, { refresh:false }));
    if (el.hasAttribute('data-new-class')) {
      const form = element.querySelector('#tb-new-class');
      form.hidden = !form.hidden;
      el.setAttribute('aria-expanded', String(!form.hidden));
      if (!form.hidden) form.querySelector('select, input')?.focus();
    }
    if (el.hasAttribute('data-export')) act(el, () => import('../markbook-export.js').then(m => m.exportClassMarkbook(classId), () => { throw new Error('Export is not ready yet.'); }), { refresh:false });
    if (el.dataset.copy) navigator.clipboard?.writeText(el.dataset.copy).then(() => toast('Join link copied'), () => toast('Copy failed: select the link and copy it'));
    if (el.hasAttribute('data-new-code')) confirmDialog({ title: 'Make a new join code?', message: 'The old code and link will stop working. Pupils already in the class stay in it.', confirmLabel: 'Make a new code' })
      .then(ok => ok && act(el, () => api.teacherNewJoinCode(classId)));
    if (el.dataset.restore) act(el, () => api.teacherArchiveClass(el.dataset.restore, false));
    if (el.hasAttribute('data-archive')) confirmDialog({ title: 'Archive this class?', message: 'It leaves your class list and no new homework can be set. Pupils keep their past work. You can bring it back from Archived classes on the Teacher terminal page.', confirmLabel: 'Archive' })
      .then(ok => ok && act(el, async () => { await api.teacherArchiveClass(classId, true); context.navigate('/teacher'); }, { refresh:false }));
    if (el.hasAttribute('data-delete-class')) confirmDialog({ title: 'Delete this class for good?', danger: true, confirmLabel: 'Delete class',
      message: 'Every pupil is removed and all homework and marks for this class are deleted. This cannot be undone.' })
      .then(ok => ok && act(el, async () => { await api.teacherDeleteClass(classId); context.navigate('/teacher'); }, { refresh:false }));
  });
}
