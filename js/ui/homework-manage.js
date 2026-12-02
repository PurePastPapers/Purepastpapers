// Managing homework after it is set: edit, extend deadlines, delete. Used on the teacher
// results page for fixed and personalised homework. The data comes from
// teacher_homework_manage_info, which is separate from the results functions.
import { html, on } from '../core/dom.js';
import * as api from '../data/api.js';
import { openModal, toast } from './ui.js';

const list = value => Array.isArray(value) ? value : [];
const pad = n => String(n).padStart(2, '0');
const dateValue = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const timeValue = d => `${pad(d.getHours())}:${pad(d.getMinutes())}`;

/** "Fri 5 Dec, 17:00" in the teacher's own time zone. */
export function whenText(iso) {
  const d = new Date(iso);
  if (!Number.isFinite(d.valueOf())) return '';
  return `${d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' })}, ${d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}`;
}

/** A pupil's own deadline, or null when they have the class deadline. */
export function extensionOf(info, studentId) {
  return list(info?.recipients).find(r => r.student_id === studentId)?.due_at || null;
}

const scheduled = info => Boolean(info?.visible_at) && Date.parse(info.visible_at) > Date.now();

/** Meta line and buttons for the top of the results page. */
export function manageHead(info, memberCount) {
  if (!info) return '';
  const count = list(info.recipients).length;
  return html`<div class="hm-head stack stack--sm">
    <div class="hm-meta">
      ${scheduled(info) ? html`<span class="tag hm-tag hm-tag--sched">Scheduled</span><span>Appears ${whenText(info.visible_at)}</span>` : html`<span>Set ${whenText(info.created_at)}</span>`}
      <span>${info.whole_class ? `Whole class (${count} ${count === 1 ? 'pupil' : 'pupils'})` : `${count} of ${memberCount} pupils`}</span>
      <span>${info.late_joiners ? 'Pupils who join later get it too' : "Pupils who join later don't get it"}</span>
    </div>
    <div class="row row--tight">
      <button type="button" class="btn btn--primary btn--sm" data-hm-extend>Extend deadline</button>
      <button type="button" class="btn btn--sm" data-hm-edit>Edit homework</button>
      <button type="button" class="btn btn--sm btn--ghost" data-hm-delete>Delete</button>
    </div></div>`;
}

/** The deadline tag and extend button shown on one pupil's card. */
export function pupilExtras(info, row) {
  if (!info) return '';
  const own = extensionOf(info, row.student_id);
  const first = (row.name || 'pupil').split(' ')[0];
  return html`${own ? html`<p><span class="tag hm-tag hm-tag--ext">Extended to ${whenText(own)}</span></p>` : ''}
    ${row.submitted_at ? '' : html`<div class="row row--tight"><button type="button" class="btn btn--sm" data-hm-extend="${row.student_id}">${own ? 'Change extension' : `Extend for ${first}`}</button></div>`}`;
}

function pupilTiles(members, info, { checked, locked = () => false, note = () => '' }) {
  return html`<div class="hw-pupils hm-pupils">${members.map(m => html`<label class="check checkpoint hw-pupil ${checked(m) ? 'is-on' : ''}">
    <input type="checkbox" data-hm-pupil="${m.student_id}" ${checked(m) ? 'checked' : ''} ${locked(m) ? 'disabled' : ''}>
    <span>${m.display_name || 'Pupil'}${note(m) ? html`<span class="small muted hm-note">${note(m)}</span>` : ''}</span></label>`)}</div>`;
}

function syncTiles(dialog) {
  const boxes = [...dialog.querySelectorAll('[data-hm-pupil]')];
  for (const input of boxes) input.closest('label').classList.toggle('is-on', input.checked);
  const count = dialog.querySelector('[data-hm-count]');
  if (count) count.textContent = `${boxes.filter(b => b.checked).length} of ${boxes.length} chosen`;
  return boxes;
}

function wireTiles(dialog) {
  on(dialog, 'change', '[data-hm-pupil]', () => syncTiles(dialog));
  on(dialog, 'click', '[data-hm-all]', (_event, button) => {
    const value = button.dataset.hmAll === 'on';
    for (const input of dialog.querySelectorAll('[data-hm-pupil]:not(:disabled)')) input.checked = value;
    syncTiles(dialog);
  });
  syncTiles(dialog);
}

const readWhen = (dialog, prefix) => {
  const date = dialog.querySelector(`[name="${prefix}-date"]`)?.value, time = dialog.querySelector(`[name="${prefix}-time"]`)?.value || '09:00';
  const when = new Date(`${date}T${time}`);
  return date && Number.isFinite(when.valueOf()) ? when : null;
};

const whenFields = (prefix, label, value) => html`<div class="hw-due">
  <label class="field"><span class="field__label">${label}</span><input class="input" type="date" name="${prefix}-date" value="${dateValue(value)}"></label>
  <label class="field"><span class="field__label">Time</span><input class="input" type="time" name="${prefix}-time" value="${timeValue(value)}"></label></div>`;

/** Extend the deadline for one pupil, a few or everyone who hasn't handed in. */
export async function extendDialog({ info, members, studentId = null, personalised }) {
  const open = members.filter(m => { const r = list(info.recipients).find(x => x.student_id === m.student_id); return r && !r.submitted_at; });
  if (!open.length) { toast('Everyone has handed this in.'); return false; }
  const own = studentId ? extensionOf(info, studentId) : null;
  const start = new Date(Math.max(Date.parse(own || info.due_at), Date.now()) + (own ? 0 : 86400000));
  const statusNote = m => {
    const r = list(info.recipients).find(x => x.student_id === m.student_id);
    const ext = r?.due_at ? `extended to ${whenText(r.due_at)}` : '';
    return [r?.started ? 'Started' : 'Not started', ext].filter(Boolean).join(' · ');
  };
  const result = await openModal({
    title: 'Extend deadline', wide: true,
    body: html`<div class="stack">
      <p>Pick who gets more time. Everyone else keeps the class deadline (${whenText(info.due_at)}). Pupils who have handed in aren't listed.</p>
      <div class="hw-assign__head"><span class="field__label">Extend for</span><span class="small" data-hm-count></span></div>
      ${pupilTiles(open, info, { checked: m => studentId ? m.student_id === studentId : false, note: statusNote })}
      <div class="row row--tight"><button type="button" class="btn btn--sm" data-hm-all="on">Everyone listed</button><button type="button" class="btn btn--sm btn--ghost" data-hm-all="off">Clear</button></div>
      ${whenFields('hm-due', 'New due date', start)}
      <div class="row row--tight">${[1, 3, 7].map(days => html`<button type="button" class="chip chip--sm" data-hm-plus="${days}">+${days === 7 ? '1 week' : `${days} day${days === 1 ? '' : 's'}`}</button>`)}</div>
      ${own ? html`<label class="check"><input type="checkbox" name="hm-clear"><span>Remove the extension and go back to the class deadline</span></label>` : ''}
    </div>`,
    onOpen: dialog => {
      wireTiles(dialog);
      on(dialog, 'click', '[data-hm-plus]', (_event, button) => {
        const base = new Date(Date.parse(info.due_at));
        const next = new Date(Math.max(base.valueOf(), Date.now()) + Number(button.dataset.hmPlus) * 86400000);
        next.setHours(base.getHours(), base.getMinutes(), 0, 0);
        dialog.querySelector('[name="hm-due-date"]').value = dateValue(next);
        dialog.querySelector('[name="hm-due-time"]').value = timeValue(next);
      });
    },
    actions: [
      { label: 'Cancel', cancel: true },
      { label: 'Extend deadline', variant: 'primary',
        validate: dialog => {
          if (!dialog.querySelectorAll('[data-hm-pupil]:checked').length) return 'Choose at least one pupil.';
          if (dialog.querySelector('[name="hm-clear"]')?.checked) return null;
          const when = readWhen(dialog, 'hm-due');
          if (!when) return 'Choose a new due date.';
          if (when.valueOf() <= Date.now()) return 'Choose a due date in the future.';
          return null;
        },
        collect: dialog => ({ students: [...dialog.querySelectorAll('[data-hm-pupil]:checked')].map(input => input.dataset.hmPupil),
          due: dialog.querySelector('[name="hm-clear"]')?.checked ? null : readWhen(dialog, 'hm-due').toISOString() }) },
    ],
  });
  if (!result) return false;
  await api.teacherExtendHomework(info.homework_id, personalised, result.students, result.due);
  toast(result.due ? `Deadline extended for ${result.students.length} ${result.students.length === 1 ? 'pupil' : 'pupils'}.` : 'Extension removed.');
  return true;
}

/** Edit title, instructions, class deadline, appear date and who gets it. */
export async function editDialog({ info, members, personalised }) {
  const recipients = new Map(list(info.recipients).map(r => [r.student_id, r]));
  const anyStarted = list(info.recipients).some(r => r.started);
  const later = scheduled(info);
  const extended = list(info.recipients).filter(r => r.due_at && !r.submitted_at).length;
  const note = m => { const r = recipients.get(m.student_id); return !r ? '' : r.submitted_at ? "Handed in, can't be removed" : r.started ? "Started, can't be removed" : 'Not started'; };
  const result = await openModal({
    title: 'Edit homework', wide: true,
    body: html`<div class="stack">
      <label class="field"><span class="field__label">Title</span><input class="input" name="hm-title" maxlength="120" value="${info.title}"></label>
      <label class="field"><span class="field__label">Instructions for pupils <span class="muted">(optional)</span></span><textarea class="textarea" name="hm-instructions" rows="2" maxlength="2000">${info.instructions || ''}</textarea></label>
      ${anyStarted ? '' : html`<div class="field"><span class="field__label" id="hm-when-label">When pupils see it</span>
        <div class="seg" role="radiogroup" aria-labelledby="hm-when-label">
          <button type="button" class="seg__opt" role="radio" aria-checked="${!later}" data-hm-when="now">Straight away</button>
          <button type="button" class="seg__opt" role="radio" aria-checked="${later}" data-hm-when="later">On a later date</button></div></div>
        <div data-hm-appear ${later ? '' : 'hidden'}>${whenFields('hm-appear', 'Appears on', later ? new Date(info.visible_at) : new Date(Date.now() + 86400000))}</div>`}
      ${whenFields('hm-due', 'Due date for the class', new Date(info.due_at))}
      ${extended ? html`<p class="small muted">Pupils with their own extension (${extended}) keep it. Change it with Extend deadline.</p>` : ''}
      <div class="hw-assign__head"><span class="field__label" id="hm-who-label">Who gets it</span><span class="small" data-hm-count></span></div>
      <div class="seg" role="radiogroup" aria-labelledby="hm-who-label">
        <button type="button" class="seg__opt" role="radio" aria-checked="${Boolean(info.whole_class)}" data-hm-who="class">Whole class (${members.length})</button>
        <button type="button" class="seg__opt" role="radio" aria-checked="${!info.whole_class}" data-hm-who="some">Choose pupils</button></div>
      <div data-hm-some ${info.whole_class ? 'hidden' : ''}>
        ${pupilTiles(members, info, { checked: m => recipients.has(m.student_id), locked: m => Boolean(recipients.get(m.student_id)?.started || recipients.get(m.student_id)?.submitted_at), note })}</div>
      <label class="check"><input type="checkbox" name="hm-late" ${info.late_joiners ? 'checked' : ''}><span>Pupils who join the class later get it too <span class="small muted">(only while it isn't past the deadline)</span></span></label>
      <p class="small muted">The questions can't be changed. To use different questions, delete this and set new homework.</p>
    </div>`,
    onOpen: dialog => {
      wireTiles(dialog);
      on(dialog, 'click', '[data-hm-when]', (_event, button) => {
        for (const b of dialog.querySelectorAll('[data-hm-when]')) b.setAttribute('aria-checked', String(b === button));
        dialog.querySelector('[data-hm-appear]').hidden = button.dataset.hmWhen !== 'later';
      });
      on(dialog, 'click', '[data-hm-who]', (_event, button) => {
        for (const b of dialog.querySelectorAll('[data-hm-who]')) b.setAttribute('aria-checked', String(b === button));
        dialog.querySelector('[data-hm-some]').hidden = button.dataset.hmWho !== 'some';
      });
    },
    actions: [
      { label: 'Cancel', cancel: true },
      { label: 'Save changes', variant: 'primary',
        validate: dialog => { try { readEdit(dialog); return null; } catch (error) { return error.message; } },
        collect: dialog => readEdit(dialog) },
    ],
  });
  if (!result) return false;
  await api.teacherUpdateHomework({ p_homework_id: info.homework_id, p_personalised: Boolean(personalised), p_title: result.title, p_instructions: result.instructions,
    p_due_at: result.due.toISOString(), p_visible_at: result.visibleAt ? result.visibleAt.toISOString() : null, p_late_joiners: result.lateJoiners,
    p_whole_class: result.wholeClass, p_students: result.students });
  toast('Homework updated.');
  return true;
}

function readEdit(dialog) {
  const title = dialog.querySelector('[name="hm-title"]').value.trim();
  if (!title) throw new Error('Enter a title.');
  const due = readWhen(dialog, 'hm-due');
  if (!due) throw new Error('Choose a due date.');
  let visibleAt = null;
  if (dialog.querySelector('[data-hm-when="later"]')?.getAttribute('aria-checked') === 'true') {
    visibleAt = readWhen(dialog, 'hm-appear');
    if (!visibleAt) throw new Error('Choose the date it appears.');
    if (visibleAt.valueOf() <= Date.now()) throw new Error('Choose an appear date in the future, or pick Straight away.');
    if (visibleAt.valueOf() >= due.valueOf()) throw new Error('The homework must appear before it is due.');
  }
  const wholeClass = dialog.querySelector('[data-hm-who="class"]').getAttribute('aria-checked') === 'true';
  const students = wholeClass ? null : [...dialog.querySelectorAll('[data-hm-pupil]:checked')].map(input => input.dataset.hmPupil);
  if (!wholeClass && !students.length) throw new Error('Choose at least one pupil.');
  return { title, instructions: dialog.querySelector('[name="hm-instructions"]').value.trim() || null, due, visibleAt, wholeClass, students,
    lateJoiners: dialog.querySelector('[name="hm-late"]').checked };
}

/** Delete, with a stronger check when pupils' work would be lost. */
export async function deleteDialog({ info, personalised }) {
  const all = list(info.recipients), handedIn = all.filter(r => r.submitted_at).length, started = all.filter(r => r.started && !r.submitted_at).length;
  const lost = handedIn + started;
  const ok = await openModal({
    title: 'Delete this homework?',
    body: html`<div class="stack"><p><b>${info.title}</b> will disappear for ${all.length === 1 ? 'the 1 pupil' : `all ${all.length} pupils`}.</p>
      ${lost ? html`<p class="hm-warn">${[handedIn ? `${handedIn} handed in` : '', started ? `${started} started` : ''].filter(Boolean).join(' and ')}. Their answers, marks and your feedback will be deleted too. This can't be undone.</p>
        <label class="field"><span class="field__label">Type DELETE to confirm</span><input class="input" name="hm-confirm" autocomplete="off"></label>` : html`<p>Nobody has started it yet.</p>`}</div>`,
    actions: [
      { label: 'Keep it', cancel: true },
      { label: 'Delete homework', variant: 'danger', validate: dialog => !lost || dialog.querySelector('[name="hm-confirm"]').value.trim().toUpperCase() === 'DELETE' ? null : 'Type DELETE to confirm.', value: true },
    ],
  });
  if (!ok) return false;
  await api.teacherDeleteHomework(info.homework_id, personalised);
  toast('Homework deleted.');
  return true;
}

/** Wire the results page buttons. after(kind) runs once a change is saved. */
export function wireManage(element, { info, members, personalised, after }) {
  let busy = false;
  const run = async (kind, task) => {
    if (busy) return;
    busy = true;
    try { if (await task()) await after(kind); }
    catch (error) { toast(error?.message || 'Please try again.', { type: 'error' }); }
    finally { busy = false; }
  };
  return [
    on(element, 'click', '[data-hm-extend]', (_event, button) => run('extend', () => extendDialog({ info, members, personalised, studentId: button.dataset.hmExtend || null }))),
    on(element, 'click', '[data-hm-edit]', () => run('edit', () => editDialog({ info, members, personalised }))),
    on(element, 'click', '[data-hm-delete]', () => run('delete', () => deleteDialog({ info, personalised }))),
  ];
}
