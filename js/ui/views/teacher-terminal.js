// Class management is reachable by approved staff or through a pupil's class invitation.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { pageHead, confirmDialog, toast, fmtPercent } from '../ui.js';
import { icon } from '../icons.js';
import { getSubjects } from '../../data/content-repository.js';

const classUrl = id => '#/teacher/class/' + encodeURIComponent(id);
const dateLabel = value => value ? new Date(value).toLocaleDateString('en-GB') : 'No activity recorded';
const card = (title, body) => html`<section class="card ruled stack"><h2 class="card__title">${title}</h2>${body}</section>`;
const nameForm = (action, label, button) => html`<form class="stack" data-action="${action}">
  <label class="field"><span class="field__label">${label}</span>
  <input class="input" name="name" required maxlength="100" pattern=".*[^ ].*" /></label>
  <div><button class="btn btn--primary">${button}</button></div></form>`;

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

function newClassForm(subjects, classes) {
  const taken = new Set(classes.map(c => c.subject_id).filter(Boolean));
  return html`<form class="stack" data-action="create-class">
    <p class="small muted">Each class is for one subject. Its homework, Data Hub and progress pages all use that subject's spec.</p>
    ${subjectSelect(subjects, taken)}
    <label class="field"><span class="field__label">Class name</span>
    <input class="input" name="name" required maxlength="100" pattern=".*[^ ].*" placeholder="For example 13B Psychology" /></label>
    <div><button class="btn btn--primary">Create class</button></div></form>`;
}

function teacherHome(classes, subjects) {
  const byId = new Map(subjects.map(s => [s.subject_id, s]));
  return html`<div class="account-grid">
    ${card('Your classes', classes.length ? html`<ul class="tt-classlist">${classes.map(c => html`<li><a href="${classUrl(c.id)}"><strong>${c.name}</strong>
      <span class="small muted">${c.subject_id ? subjectLabel(byId.get(c.subject_id)) : 'No subject yet: choose one in Settings'}</span>
      ${(c.teachers || []).length > 1 ? html`<span class="small tt-shared">${icon('user')} Shared with ${teacherNames(c.teachers.filter(t => !t.is_me))}</span>` : ''}</a></li>`)}</ul>`
      : html`<p>Create your first class to get its join code.</p>`)}
    ${card('New class', newClassForm(subjects, classes))}
  </div>`;
}

function roster(c) {
  return card('Class members', c.members.length ? c.members.map(m => html`<div class="stack stack--sm">
    <div class="row"><strong>${m.display_name}</strong><span class="small muted">${m.sharing ? 'Data Hub shared' : 'Data Hub private'}</span></div>
    <div class="row">
      ${m.sharing ? html`<button type="button" class="btn btn--sm" data-summary="${m.student_id}">View shared activity</button>` : ''}
      <button type="button" class="btn btn--sm btn--ghost" data-remove="${m.student_id}" aria-label="Remove ${m.display_name} from this class">Remove from class</button>
    </div></div>`) : html`<p>Students appear here after they join with your code.</p>`);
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
        <span class="small muted">${kindLabel(h.kind)} · ${dueLabel(h.due_at)}${h.set_by ? html` · set by ${h.set_by}` : ''}</span>
        ${handedIn(h)}</li>`)}</ul>` : html`<p>No homework is due. Set some with the button below.</p>`)}
      ${card('Recently finished', finished.length ? html`<ul class="tt-hwlist">${finished.map(h => html`<li>
        <a href="${homeworkHref(h)}"><strong>${h.title}</strong></a>
        <span class="small muted">${kindLabel(h.kind)} · ${dueLabel(h.due_at)}${h.average_pct != null ? html` · class average ${fmtPercent(h.average_pct)}` : ''}</span>
        ${handedIn(h, true)}</li>`)}</ul>` : html`<p class="muted">Homework moves here a day after it is due.</p>`)}
    </div>
  </section>`;
}

function classDetails(c, homework) {
  const invitation = new URL('#/join/' + encodeURIComponent(c.join_code), location.href).href;
  return html`<div class="account-grid"><div class="account-col">
    ${card('Invite students', html`<i class="tape tape--l" aria-hidden="true"></i><p>Class join code <strong data-join-code>${c.join_code}</strong></p>
      <label class="field"><span class="field__label">Join link</span><input class="input" readonly value="${invitation}" /></label>
      <div><button type="button" class="btn btn--sm" data-copy="${invitation}">Copy join link</button></div>`)}
    ${roster(c)}
    <div data-summary-panel aria-live="polite"></div>
  </div><div class="account-col">
    ${card('Homework', html`<div class="row"><a class="btn btn--primary" href="${classUrl(c.id)}/homework">Set homework</a><a class="btn" href="${classUrl(c.id)}/personalised">Set personalised homework</a></div>
      ${homework.map(h => html`<a href="#/teacher/${['topic', 'mistakes'].includes(h.kind) ? 'personalised' : 'results'}/${encodeURIComponent(h.homework_id)}">${h.title}</a>`)}`)}
    ${card('Groups', html`${c.groups.map(g => html`<fieldset class="stack">
      <legend>${g.name}</legend>
      ${c.members.map(m => html`<label><input type="checkbox" data-group="${g.id}" data-student="${m.student_id}" ${g.student_ids.includes(m.student_id) ? 'checked' : ''} /> ${m.display_name}</label>`)}
      <div><button type="button" class="btn btn--sm btn--ghost" data-delete-group="${g.id}">Delete group</button></div>
    </fieldset>`)}${nameForm('create-group', 'Group name', 'Create group')}`)}
  </div></div>`;
}

// Shared classes: names list like "you and Mr Patel".
const teacherNames = (teachers = []) => {
  const names = [...teachers].sort((a, b) => b.is_me - a.is_me).map(t => t.is_me ? 'you' : t.display_name);
  return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names.at(-1);
};
const initials = name => (name || '?').replace(/^(Mr|Mrs|Ms|Miss|Dr)\.? /, '').split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();

// Teachers of one class: everyone listed can see pupils, set and mark homework and change settings.
export function classTeachers(c) {
  const owner = c.my_role === 'owner';
  const teachers = c.teachers || [], invites = c.teacher_invites || [];
  return card('Teachers', html`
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
    </form>`);
}

// Invitations to teach someone else's class, shown at the top of the Teacher terminal.
export function teacherInvitesCard(invites) {
  if (!invites?.length) return '';
  return html`<section class="card ruled stack tt-invites"><i class="tape tape--l" aria-hidden="true"></i>
    <h2 class="card__title">${invites.length === 1 ? 'You have been invited to a class' : `You have been invited to ${invites.length} classes`}</h2>
    ${invites.map(i => html`<div class="setting">
      <div><p><strong>${i.invited_by}</strong> invited you to teach <strong>${i.class_name}</strong></p>
        <p class="small muted">${i.subject_label} · ${i.pupils} pupils · ${i.homework} homework set. You will see every pupil and can set and mark homework.</p></div>
      <span class="row"><button type="button" class="btn btn--primary btn--sm" data-accept-invite="${i.class_id}">Accept</button>
      <button type="button" class="btn btn--sm btn--ghost" data-decline-invite="${i.class_id}">Decline</button></span></div>`)}
  </section>`;
}

const toggle = (name, label, hint, on) => html`<div class="setting">
  <div><p>${label}</p><p class="small muted">${hint}</p></div>
  <label class="switch"><input type="checkbox" role="switch" data-setting="${name}" ${on ? 'checked' : ''} /><span aria-hidden="true"></span><span class="sr-only">${label}</span></label></div>`;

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
    ${classTeachers(c)}
  </div><div class="account-col">
    ${card('Marking and homework', html`
      ${toggle('ai_enabled', 'AI marking for homework', 'AI suggests a mark for each written answer. You can change any mark.', c.ai_enabled)}
      ${toggle('mark_by_question', 'Mark one question across the class', 'See every pupil\'s answer to one question, one after another.', !!c.mark_by_question)}
      ${toggle('accept_late', 'Accept late hand-ins', 'Late work is still handed in and labelled late. Turn off to close homework at its due time.', c.accept_late !== false)}
      ${toggle('show_class_average', 'Show pupils the class average', 'After the due date, pupils see the class average next to their own score.', !!c.show_class_average)}`)}
    ${card('Archive or delete', html`
      <div class="setting"><div><p>Archive class</p><p class="small muted">Hides it from your list and stops new homework. Pupils keep their past homework and marks. You can bring it back.</p></div>
        <button type="button" class="btn btn--sm" data-archive>Archive</button></div>
      ${c.my_role && c.my_role !== 'owner' ? html`<div class="setting"><div><p>Leave this class</p><p class="small muted">You stop teaching it. The pupils, homework and marks stay with the other teachers. Only the class owner, ${(c.teachers || []).find(t => t.role === 'owner')?.display_name || 'who made it'}, can delete the class.</p></div>
        <button type="button" class="btn btn--sm" data-leave-teaching>Leave</button></div>`
      : html`<div class="setting"><div><p>Delete class</p><p class="small muted">Removes every pupil, all homework and all marks for this class${(c.teachers || []).length > 1 ? ', for every teacher' : ''}. This cannot be undone.</p></div>
        <button type="button" class="btn btn--sm btn--danger" data-delete-class>Delete</button></div>`}`)}
  </div></div>`;
}

function pupilClasses(classes) {
  return html`<div class="stack">
    ${classes.map(c => card(c.name, html`${c.teachers?.length ? html`<p class="small muted">${c.teachers.length > 1 ? 'Teachers' : 'Teacher'}: ${c.teachers.join(c.teachers.length > 2 ? ', ' : ' and ')}</p>` : ''}<label><input type="checkbox" data-sharing="${c.id}" ${c.sharing ? 'checked' : ''} />
      Share my Data Hub with my ${c.teachers?.length > 1 ? 'teachers' : 'teacher'}</label>
      <p class="small muted">Your teacher can see your revision activity and marks while this is on. You can turn it off at any time. Your submitted homework results are shared separately.</p>
      <div><button type="button" class="btn btn--sm btn--ghost" data-leave="${c.id}">Leave class</button></div>`))}
    <div class="row"><a class="btn" href="#/homework">My homework</a><a class="btn" href="#/join">Join a class</a></div></div>`;
}

function joinForm(code) {
  return card('Class invitation', html`<form class="stack" data-action="join">
    <label class="field"><span class="field__label">Class join code</span><input class="input" name="code" value="${code || ''}" maxlength="10" pattern="[a-fA-F0-9]{10}" autocapitalize="characters" spellcheck="false" required /></label>
    <p>Your teacher will see your name and submitted homework. Your wider revision activity stays private unless you switch on sharing.</p>
    <div><button class="btn btn--primary">Join class</button></div></form>`);
}

function summaryPanel(summary) {
  return card('Shared revision activity', html`<p>${summary.question_attempts} question attempts · ${summary.paper_attempts} paper attempts · ${summary.flashcard_reviews} flashcard reviews</p>
    <p>${summary.activity_last_7_days} activities in the last seven days. Last practised ${dateLabel(summary.last_practised)}.</p>
    ${summary.subjects.map(s => html`<div><strong>${s.subject_id}</strong><p>${s.activity_count} activities · Last practised ${dateLabel(s.last_practised)}</p>
      ${s.scores.map(score => html`<p>${score.provenance} · ${score.marks_awarded}/${score.max_marks} marks · ${score.marks_lost} lost</p>`)}</div>`)}
    <div><button type="button" class="btn btn--sm" data-close-summary>Close activity</button></div>`);
}

export async function mount(element, context) {
  const { classId, code } = context.params;
  const joining = context.path.startsWith('/join');
  const pupil = context.path === '/classes';
  const settings = Boolean(classId) && context.path.endsWith('/settings');
  const detail = classId ? await api.teacherClass({ class_id: classId }) : null;
  const subjects = joining || pupil ? [] : await getSubjects();
  const subject = detail?.subject_id ? subjects.find(s => s.subject_id === detail.subject_id) : null;
  const title = settings ? 'Classroom settings' : detail?.name || (joining ? 'Join a class' : pupil ? 'My classes' : 'Teacher terminal');
  context.setTitle(settings ? `${detail.name} settings` : title);
  let content;
  let overview = null;
  if (joining) content = joinForm(code);
  else if (pupil) content = pupilClasses(await api.myClasses());
  else if (settings) content = classSettings(detail, subject, subjects, (await api.teacherClassOverview(classId)).homework.length);
  else if (detail) {
    const [o, hub] = await Promise.all([api.teacherClassOverview(classId), api.teacherClassHubSummary(classId).catch(() => null)]);
    overview = classOverview(detail, o.homework, hub);
    content = classDetails(detail, await api.teacherListHomework({ p_class_id: classId }));
  } else {
    const [classes, invites] = await Promise.all([api.teacherClasses(), typeof api.teacherInvites === 'function' ? api.teacherInvites().catch(() => []) : []]);
    content = html`${teacherInvitesCard(invites)}${teacherHome(classes, subjects)}`;
  }
  const crumbs = settings ? [{ label: 'Teacher terminal', href: '#/teacher' }, { label: detail.name, href: classUrl(classId) }, { label: 'Settings' }]
    : detail ? [{ label: 'Teacher terminal', href: '#/teacher' }, { label: title }] : [];
  const actions = detail && !settings ? html`<a class="btn" href="${classUrl(classId)}/settings">${icon('sliders')} Classroom settings</a>` : '';
  const taught = (detail?.teachers || []).length > 1 ? html` · Taught by ${teacherNames(detail.teachers)}` : '';
  const sub = detail && !settings ? (subject ? html`${subjectLabel(subject)}${taught}` : html`No subject yet. <a href="${classUrl(classId)}/settings">Choose one in Classroom settings</a>.`) : settings ? detail.name : '';
  setHtml(element, html`${pageHead({ title, crumbs, actions, sub })}
    <p role="alert" data-error></p>${overview || ''}${overview ? html`<h2 class="tt-section">Manage the class</h2>` : ''}${content}`);

  const errorBox = element.querySelector('[data-error]');
  const panel = element.querySelector('[data-summary-panel]');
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
    } else if (form.dataset.action === 'join') {
      act(submit, async () => {
        await api.joinClass(values.get('code').trim());
        if (element.isConnected) context.navigate('/classes');
      }, { refresh:false });
    } else if (form.dataset.action === 'rename') {
      act(submit, async () => {
        await api.teacherUpdateClass(classId, { p_name: values.get('name'), p_subject_id: values.get('subject') || null });
        toast('Saved');
      });
    } else if (form.dataset.action === 'add-teacher') {
      act(submit, async () => { await api.teacherAddTeacher(classId, values.get('email').trim()); toast('Invite sent'); });
    } else if (form.dataset.action === 'create-group') {
      act(submit, () => api.createClassGroup(classId, values.get('name')));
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
    if (el.dataset.setting) {
      const enabled = el.checked;
      act(el, () => el.dataset.setting === 'ai_enabled' ? api.teacherSetAi(classId, enabled)
        : api.teacherUpdateClass(classId, { ['p_' + el.dataset.setting]: enabled }), { refresh:false, undo:() => { el.checked = !enabled; } });
      return;
    }
    const { sharing, group, student } = el.dataset;
    if (!sharing && !group) return;
    const enabled = el.checked;
    act(el, () => sharing ? api.setClassSharing(sharing, enabled) : api.setGroupMember(group, student, enabled),
      { refresh:false, undo:() => { el.checked = !enabled; } });
  });
  element.addEventListener('click', event => {
    const el = event.target.closest('button');
    if (!el) return;
    const { remove, leave, deleteGroup, summary } = el.dataset;
    if (remove && confirm('Remove this student from the class?')) act(el, () => api.removeClassMember(classId, remove));
    if (deleteGroup && confirm('Delete this group?')) act(el, () => api.deleteClassGroup(deleteGroup));
    if (leave && confirm('Leave this class and revoke access to shared activity?')) act(el, async () => {
      await api.leaveClass(leave);
      if (element.isConnected) context.navigate('/join');
    }, { refresh:false });
    if (summary) act(el, async () => {
      panel.replaceChildren();
      const result = await api.sharedStudySummary(classId, summary);
      setHtml(panel, summaryPanel(result));
    }, { refresh:false });
    if (el.hasAttribute('data-close-summary')) panel.replaceChildren();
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
      .then(ok => ok && act(el, async () => { await api.teacherLeaveClass(classId); context.navigate('/teacher'); }, { refresh:false }));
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
