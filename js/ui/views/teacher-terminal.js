// Class management is reachable by approved staff or through a pupil's class invitation.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { pageHead, confirmDialog, toast, fmtPercent } from '../ui.js';
import { icon } from '../icons.js';
import { getSubject, getSubjects } from '../../data/content-repository.js';
import { teacherCanSee } from './join-class.js?v=join-1';
import { classHomework, classSubject, initMarkbook, openBook, shelf } from './terminal-book.js';

const classUrl = id => '#/teacher/class/' + encodeURIComponent(id);
const card = (title, body) => html`<section class="card ruled stack"><h2 class="card__title">${title}</h2>${body}</section>`;
const subjectLabel = s => s ? `${s.level} ${s.subject} (${s.board} ${s.spec_code})` : 'Subject not set';
const LEVEL_ORDER = ['A-Level', 'Level 3', 'GCSE', 'Level 1/2'];
// Subject picker for a new class, grouped by level. One class is for one subject.
function subjectSelect(subjects, taken, selected = '') {
  const levels = [...new Set(subjects.map(s => s.level))].sort((a, b) => (LEVEL_ORDER.indexOf(a) + 99) % 99 - (LEVEL_ORDER.indexOf(b) + 99) % 99);
  return html`<label class="field"><span class="field__label">Subject</span>
    <select class="input" name="subject" required><option value="">Choose the subject this class is for</option>
    ${levels.map(level => html`<optgroup label="${level}">${subjects.filter(s => s.level === level).map(s =>
      html`<option value="${s.subject_id}" ${s.subject_id === selected ? 'selected' : ''} data-name="${s.level} ${s.subject}">${s.subject} · ${s.board} ${s.spec_code}${taken.has(s.subject_id) ? ' (you have a class for this)' : ''}</option>`)}</optgroup>`)}
    </select></label>`;
}

const EXTRA_TIME = [0, 10, 25, 50, 100];
const extraTimeSelect = m => {
  const pct = Number(m.extra_time_pct) || 0;
  const choices = EXTRA_TIME.includes(pct) ? EXTRA_TIME : [...EXTRA_TIME, pct].sort((a, b) => a - b);
  return html`<label class="row row--tight small tt-extra ${pct ? 'is-set' : ''}">Extra time
    <select class="select select--sm" data-extra-time="${m.student_id}" aria-label="Extra time for ${m.display_name}">${choices.map(p => html`<option value="${p}" ${p === pct ? 'selected' : ''}>${p ? `${p}%` : 'None'}</option>`)}</select></label>`;
};

function newClassForm(subjects, classes) {
  const taken = new Set(classes.map(c => c.subject_id).filter(Boolean));
  return html`<form class="stack" data-action="create-class">
    <p class="small muted">Each class is for one subject. Its homework, Data Hub and progress pages all use that subject's spec.</p>
    ${subjectSelect(subjects, taken)}
    <label class="field"><span class="field__label">Class name</span>
    <input class="input" name="name" required maxlength="100" pattern=".*[^ ].*" placeholder="For example 13B Psychology" /></label>
    <div><button class="btn btn--primary">Create class</button></div></form>`;
}

async function teacherHome(classes, subjects) {
  const perClass = await Promise.all(classes.map(async c => {
    const { homework } = await classHomework(c.id).catch(() => ({ homework: [] }));
    return { c, subject: classSubject(c, subjects, homework), homework };
  }));
  return shelf(perClass, newClassForm(subjects, classes));
}

const DAY = 86400000;
const dueLabel = due => {
  const d = new Date(due), days = Math.ceil((d - Date.now()) / DAY);
  const when = d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
  if (d < Date.now()) return html`<span class="tt-due tt-due--late">Was due ${when}</span>`;
  return html`<span class="tt-due${days <= 2 ? ' tt-due--soon' : ''}">Due ${days <= 1 ? 'tomorrow' : when}</span>`;
};
const kindLabel = kind => ({ paper: 'Past paper', test: 'Test', questions: 'Questions', topic: 'Personalised: new topic', mistakes: 'Personalised: mistakes' })[kind] || 'Homework';
const homeworkHref = h => '#/teacher/' + (['topic', 'mistakes'].includes(h.kind) ? 'personalised' : 'results') + '/' + encodeURIComponent(h.homework_id);

function handedIn(h, finished = false) {
  const total = h.recipients || 0, done = h.submitted || 0;
  const pct = total ? Math.round(100 * done / total) : 0;
  return html`<span class="tt-handin"><span class="meter" aria-hidden="true"><span class="meter__fill" style="width:${pct}%" data-rag="${!finished ? 'none' : pct >= 75 ? 'green' : pct >= 40 ? 'amber' : 'red'}"></span></span>
    <span class="small">${done}/${total} handed in${h.started ? html` · ${h.started} started` : ''}</span></span>`;
}

// The classroom home overview: who is here, what is set, and what needs the teacher.
export function classOverview(c, homework, hub) {
  const now = Date.now();
  const current = homework.filter(h => new Date(h.due_at) >= now - DAY).sort((a, b) => new Date(a.due_at) - new Date(b.due_at));
  const finished = homework.filter(h => new Date(h.due_at) < now - DAY).sort((a, b) => new Date(b.due_at) - new Date(a.due_at)).slice(0, 2);
  const sharing = c.members.filter(m => m.sharing).length;
  const toMark = homework.reduce((n, h) => n + (h.to_review || 0), 0);
  const next = current.find(h => new Date(h.due_at) >= now);
  return html`<section class="stack stack--lg tt-overview" aria-label="Class overview">
    <div class="grid grid--stats">
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Pupils</span><span class="stat__value">${c.members.length}</span><span class="stat__note">${sharing} share their Data Hub</span></div>
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Current homework</span><span class="stat__value">${current.length}</span><span class="stat__note">${next ? html`Next due ${new Date(next.due_at).toLocaleDateString('en-GB', { weekday: 'long' })}` : 'Nothing due'}</span></div>
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Answers to mark</span><span class="stat__value">${toMark}</span><span class="stat__note">long answers pupils self-marked</span></div>
      <a class="stat ruled tt-hubtile" href="${classUrl(c.id)}/hub"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Class data hub</span><span class="stat__value">${fmtPercent(hub?.average_pct)}</span><span class="stat__note">${hub?.weakest ? html`Weakest: ${hub.weakest}` : 'class average'} →</span></a>
    </div>
    <div class="grid grid--2">
      ${card('Current homework', current.length ? html`<ul class="tt-hwlist">${current.map(h => html`<li>
        <a href="${homeworkHref(h)}"><strong>${h.title}</strong></a>
        <span class="small muted">${kindLabel(h.kind)} · ${dueLabel(h.due_at)}</span>
        ${handedIn(h)}</li>`)}</ul>` : html`<p>No homework is due. Set some with the button below.</p>`)}
      ${card('Recently finished', finished.length ? html`<ul class="tt-hwlist">${finished.map(h => html`<li>
        <a href="${homeworkHref(h)}"><strong>${h.title}</strong></a>
        <span class="small muted">${kindLabel(h.kind)} · ${dueLabel(h.due_at)}${h.average_pct != null ? html` · class average ${fmtPercent(h.average_pct)}` : ''}</span>
        ${handedIn(h, true)}</li>`)}</ul>` : html`<p class="muted">Homework moves here a day after it is due.</p>`)}
    </div>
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
export function classSettings(c, subject, subjects, homeworkCount) {
  const invitation = new URL('#/join/' + encodeURIComponent(c.join_code), location.href).href;
  return html`<div class="account-grid"><div class="account-col">
    ${card('Class details', html`<form class="stack" data-action="rename">
      <label class="field"><span class="field__label">Class name</span><input class="input" name="name" value="${c.name}" required maxlength="100" pattern=".*[^ ].*" /></label>
      ${homeworkCount ? html`<div class="field"><span class="field__label">Subject</span><p><strong>${subjectLabel(subject)}</strong></p>
        <p class="small muted">The subject is fixed once homework has been set. For another subject, make a new class.</p></div>`
        : subjectSelect(subjects, new Set(), c.subject_id || '')}
      <div><button class="btn btn--primary">Save</button></div></form>`)}
    ${card('Pupils joining', html`
      ${toggle('joining_open', 'Let new pupils join', 'Turn this off once everyone is in, so the code stops working.', c.joining_open !== false)}
      <p>Join code <strong class="tt-code">${c.join_code}</strong></p>
      <div class="row"><button type="button" class="btn btn--sm" data-copy="${invitation}">Copy join link</button>
      <button type="button" class="btn btn--sm btn--ghost" data-new-code>Make a new code</button></div>
      <p class="small muted">A new code stops the old code and link working. Pupils already in the class stay in it.</p>`)}
  </div><div class="account-col">
    ${card('Marking and homework', html`
      ${toggle('ai_enabled', 'Allow AI marking', 'Lets you choose "AI marked" when you set homework. You check every AI mark.', c.ai_enabled)}
      ${choice('default_marking', 'Default marking', 'Picked first when you set homework.', [['self', 'Self-marked'], ['ai', 'AI marked, teacher checks', !c.ai_enabled], ['teacher', 'Teacher marked']], c.default_marking || 'self')}
      ${choice('default_scheme_visibility', 'Pupils see the mark scheme', 'The default for new homework.', [['each', 'After each answer'], ['after_submit', 'After handing in'], ['never', 'Not at all']], c.default_scheme_visibility || 'each')}
      ${toggle('mark_by_question', 'Mark one question across the class', 'See every pupil\'s answer to one question, one after another.', !!c.mark_by_question)}
      ${toggle('accept_late', 'Accept late hand-ins', 'Late work is still handed in and labelled late. Turn off to close homework at its due time.', c.accept_late !== false)}
      ${toggle('show_class_average', 'Show pupils the class average', 'After the due date, pupils see the class average next to their own score.', !!c.show_class_average)}`)}
    ${card('Archive or delete', html`
      <div class="setting"><div><p>Archive class</p><p class="small muted">Hides it from your list and stops new homework. Pupils keep their past homework and marks. You can bring it back.</p></div>
        <button type="button" class="btn btn--sm" data-archive>Archive</button></div>
      <div class="setting"><div><p>Delete class</p><p class="small muted">Removes every pupil, all homework and all marks for this class. This cannot be undone.</p></div>
        <button type="button" class="btn btn--sm btn--danger" data-delete-class>Delete</button></div>`)}
    ${card('Extra time', c.members.length ? html`<p class="small muted">For pupils with exam access arrangements. It lengthens the clock on every timed homework you set this class.</p>
      ${c.members.map(m => html`<div class="row row--between"><strong>${m.display_name}</strong>${extraTimeSelect(m)}</div>`)}` : html`<p>Pupils appear here after they join with your code.</p>`)}
  </div></div>`;
}

function pupilClasses(classes, subjects) {
  return html`<div class="stack">
    ${classes.map(c => card(c.name, html`<p class="small muted">${c.teacher_name ? html`${c.teacher_name} · ` : ''}${subjects.get(c.id)?.subject || ''}</p>
      <label class="join-share">
        <span class="switch"><input type="checkbox" role="switch" data-sharing="${c.id}" ${c.sharing ? 'checked' : ''} /><span aria-hidden="true"></span></span>
        <span><b>Share my ${subjects.get(c.id)?.subject || ''} Data Hub with my teacher</b><span class="small muted">You can turn this off at any time.</span></span>
      </label>
      <details class="join-details"><summary>What your teacher can see</summary>${teacherCanSee({ subject: subjects.get(c.id), sharing: c.sharing, compact: true })}</details>
      <div><button type="button" class="btn btn--sm btn--ghost" data-leave="${c.id}">Leave class</button></div>`))}
    <div class="row"><a class="btn" href="#/homework">My homework</a><a class="btn" href="#/join">Join a class</a></div></div>`;
}

export async function mount(element, context) {
  const { classId } = context.params;
  const pupil = context.path === '/classes';
  const settings = Boolean(classId) && context.path.endsWith('/settings');
  const detail = classId ? await api.teacherClass({ class_id: classId }) : null;
  const subjects = pupil ? [] : await getSubjects();
  const subject = detail?.subject_id ? subjects.find(s => s.subject_id === detail.subject_id) : null;
  const title = settings ? 'Classroom settings' : detail?.name || (pupil ? 'My classes' : 'Teacher terminal');
  context.setTitle(settings ? `${detail.name} settings` : title);
  let content;
  if (pupil) {
    const classes = await api.myClasses();
    const subjectsById = new Map(await Promise.all(classes.map(async c => [c.id, c.subject_id ? await getSubject(c.subject_id).catch(() => null) : null])));
    content = pupilClasses(classes, subjectsById);
  }
  else if (settings) content = classSettings(detail, subject, subjects, (await api.teacherClassOverview(classId)).homework.length);
  else if (detail) {
    const [hw, hub, overview] = await Promise.all([classHomework(classId), api.teacherClassHubSummary(classId).catch(() => null),
      api.teacherHomeworkOverview(classId).catch(() => [])]);
    // Scheduled dates and extensions come from the homework management overview.
    const extra = new Map((overview || []).map(o => [o.homework_id, o]));
    hw.homework = hw.homework.map(h => ({ ...h, visible_at: extra.get(h.homework_id)?.visible_at ?? h.visible_at, extensions: extra.get(h.homework_id)?.extensions ?? h.extensions }));
    content = await openBook(detail, classSubject(detail, subjects, hw.homework), hw, hub);
  } else content = await teacherHome(await api.teacherClasses(), subjects);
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
    if (form.dataset.action === 'create-class') {
      act(submit, async () => {
        const c = await api.teacherCreateClass(values.get('name'), values.get('subject'));
        if (element.isConnected) context.navigate(classUrl(c.id).slice(1));
      }, { refresh:false });
    } else if (form.dataset.action === 'rename') {
      act(submit, async () => {
        await api.teacherUpdateClass(classId, { p_name: values.get('name'), p_subject_id: values.get('subject') || null });
        toast('Saved');
      });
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
      act(el, () => el.dataset.setting === 'ai_enabled' ? api.teacherSetAi(classId, enabled)
        : api.teacherUpdateClass(classId, { ['p_' + el.dataset.setting]: enabled }), { refresh:false, undo:() => { el.checked = !enabled; } });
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
      if (element.isConnected) context.navigate('/join');
    }, { refresh:false });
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
    if (el.hasAttribute('data-archive')) confirmDialog({ title: 'Archive this class?', message: 'It leaves your class list and no new homework can be set. Pupils keep their past work. You can bring it back from Archived classes.', confirmLabel: 'Archive' })
      .then(ok => ok && act(el, async () => { await api.teacherArchiveClass(classId, true); context.navigate('/teacher'); }, { refresh:false }));
    if (el.hasAttribute('data-delete-class')) confirmDialog({ title: 'Delete this class for good?', danger: true, confirmLabel: 'Delete class',
      message: 'Every pupil is removed and all homework and marks for this class are deleted. This cannot be undone.' })
      .then(ok => ok && act(el, async () => { await api.teacherDeleteClass(classId); context.navigate('/teacher'); }, { refresh:false }));
  });
}
