// Shared "Who and when" controls for setting homework: the Set homework page and the
// "Set as homework" popup in Practice teacher mode use the same markup and checks.
import { html, on } from '../core/dom.js';
import * as api from '../data/api.js';
import { specIndex } from '../data/content-repository.js';
import { createTestSnapshot } from '../engine/test-snapshot.js?v=20261127-pdf3';
import { fmtMinutes } from '../core/utils.js';
import { withExtraTime } from '../engine/extra-time.js';
import { openModal } from './ui.js';

const list = value => Array.isArray(value) ? value : [];
export const classUrl = id => `/teacher/class/${encodeURIComponent(id)}`;

export const MARKING = [
  ['self', 'Self-marked', 'Pupils mark their own answers against the mark scheme. You can change any mark.'],
  ['ai', 'AI marked, you check', 'AI suggests a mark for each answer. Pupils see it once you confirm or change it.'],
  ['teacher', 'Teacher marked', 'You mark every answer yourself. Pupils see their marks once you have marked them.'],
];
export const SCHEME = [
  ['each', 'After each answer', 'Opening it saves and locks that answer'],
  ['after_submit', 'After handing in', 'They answer everything first'],
  ['never', 'Not at all', 'Only their marks and your feedback'],
];
// AI marking for homework is not connected to a marker yet, so the option is shown but cannot be
// picked, and older homework saved as 'ai' is described as marked by the teacher.
export const AI_HOMEWORK_MARKING = false;
export const markingLabel = id => id === 'ai' && !AI_HOMEWORK_MARKING ? 'You mark it (AI marking is not switched on yet)'
  : (MARKING.find(([key]) => key === id) || MARKING[0])[1];

/** Class defaults come from Classroom settings when that page exists. */
export function classDefaults(klass) {
  const aiAllowed = Boolean(klass?.ai_enabled);
  let marking = ['self', 'ai', 'teacher'].includes(klass?.default_marking) ? klass.default_marking : 'self';
  if (marking === 'ai' && !AI_HOMEWORK_MARKING) marking = 'teacher';
  if (marking === 'ai' && !aiAllowed) marking = 'self';
  let scheme = ['each', 'after_submit', 'never'].includes(klass?.default_scheme_visibility) ? klass.default_scheme_visibility : 'each';
  if (marking === 'self' && scheme === 'never') scheme = 'each';
  return { marking, scheme, aiAllowed };
}

const dateValue = date => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

/** Markup for title, pupils, due date, instructions, marking and mark scheme access. */
export function homeworkDetails({ klass, title = '', minutes = null, timeLimit = false, limitMinutes = null }) {
  const members = list(klass?.members);
  const { marking, scheme, aiAllowed } = classDefaults(klass);
  const due = new Date(Date.now() + 7 * 86400000);
  return html`<div class="hw-details stack" data-hw-details>
    <label class="field"><span class="field__label">Title</span><input class="input" name="hw-title" required maxlength="120" value="${title}"></label>
    <div class="field"><span class="field__label" id="hw-assign-label">Assign to</span>
      <div class="hw-assign">
        <div class="hw-assign__head">
          <div class="seg" role="radiogroup" aria-labelledby="hw-assign-label">
            <button type="button" class="seg__opt" role="radio" aria-checked="true" data-hw-who="class">Whole class (${members.length})</button>
            <button type="button" class="seg__opt" role="radio" aria-checked="false" data-hw-who="some">Choose pupils</button>
          </div>
          <span class="small" data-hw-count hidden></span>
        </div>
        <p class="small muted" data-hw-all>${members.length ? `All ${members.length} pupils get it.` : 'Nobody has joined this class yet.'}</p>
        <div data-hw-some hidden>
          <div class="hw-pupils">${members.map(m => html`<label class="check checkpoint hw-pupil"><input type="checkbox" data-hw-pupil="${m.student_id}" data-hw-extra="${Number(m.extra_time_pct) || 0}" data-hw-name="${m.display_name || 'Pupil'}" checked><span>${m.display_name || 'Pupil'}</span></label>`)}</div>
          <div class="row row--tight"><button type="button" class="btn btn--sm" data-hw-all-on>Select all</button><button type="button" class="btn btn--sm btn--ghost" data-hw-all-off>Clear</button><span class="small muted">Tip: tick everyone, then untick the pupils who are away.</span></div>
        </div>
      </div></div>
    <div class="field"><span class="field__label" id="hw-when-label">When pupils see it</span>
      <div class="seg" role="radiogroup" aria-labelledby="hw-when-label">
        <button type="button" class="seg__opt" role="radio" aria-checked="true" data-hw-when="now">Straight away</button>
        <button type="button" class="seg__opt" role="radio" aria-checked="false" data-hw-when="later">On a later date</button>
      </div></div>
    <div class="hw-due" data-hw-appear hidden>
      <label class="field"><span class="field__label">Appears on</span><input class="input" type="date" name="hw-appear-date" value="${dateValue(new Date(Date.now() + 86400000))}"></label>
      <label class="field"><span class="field__label">Time</span><input class="input" type="time" name="hw-appear-time" value="08:00"></label>
    </div>
    <div class="hw-due">
      <label class="field"><span class="field__label">Due date</span><input class="input" type="date" name="hw-date" required value="${dateValue(due)}"></label>
      <label class="field"><span class="field__label">Time</span><input class="input" type="time" name="hw-time" required value="09:00"></label>
    </div>
    <label class="check hw-late-joiners"><input type="checkbox" name="hw-late-joiners" checked><span>Pupils who join the class later get it too <span class="small muted">(only while it isn't past the deadline)</span></span></label>
    ${timeLimit ? html`<div class="field hw-limit" data-hw-limit>
      <span class="field__label" id="hw-limit-label">Time limit <span class="muted">(optional)</span></span>
      <div class="row row--tight hw-limit__row">
        <div class="seg" role="radiogroup" aria-labelledby="hw-limit-label">
          <button type="button" class="seg__opt" role="radio" aria-checked="true" data-hw-timed="off">No time limit</button>
          <button type="button" class="seg__opt" role="radio" aria-checked="false" data-hw-timed="on">Timed</button>
        </div>
        <label class="row row--tight hw-limit__minutes" data-hw-limit-minutes hidden><input class="input input--sm input--num" type="number" name="hw-limit" min="1" max="600" value="${limitMinutes || minutes || 30}" aria-label="Time limit in minutes"> minutes</label>
      </div>
      <p class="small hw-limit__note" data-hw-limit-note data-class-href="#${classUrl(klass?.id || '')}" hidden></p>
    </div>` : ''}
    ${minutes ? html`<label class="field hw-minutes"><span class="field__label">Suggested time in minutes</span><input class="input" type="number" name="hw-minutes" min="1" max="600" value="${minutes}"></label>` : ''}
    <label class="field"><span class="field__label">Instructions for pupils <span class="muted">(optional)</span></span><textarea class="textarea" name="hw-instructions" rows="2" maxlength="2000" placeholder="For example: Use your notes from Tuesday. Write the 16 marker in full."></textarea></label>
    <fieldset class="field hw-fieldset"><legend class="field__label">How is it marked?</legend>
      <div class="hw-opts">${MARKING.map(([id, name, text]) => {
        const soon = id === 'ai' && !AI_HOMEWORK_MARKING;
        const off = soon || (id === 'ai' && !aiAllowed);
        return html`<label class="hw-opt ${off ? 'is-off' : ''}"><input type="radio" name="hw-marking" value="${id}" ${marking === id ? 'checked' : ''} ${off ? 'disabled' : ''}><span><b>${name}</b>${soon ? html` <span class="tag hw-soon">Coming soon</span>` : ''}<span class="small">${soon ? 'AI marking for homework is not switched on yet. Pick Teacher marked and mark the answers yourself.' : off ? 'AI marking is off for this class. You can allow it in Classroom settings.' : text}</span></span></label>`;
      })}</div></fieldset>
    <fieldset class="field hw-fieldset"><legend class="field__label">Can pupils see the mark scheme?</legend>
      <div class="hw-opts">${SCHEME.map(([id, name, text]) => html`<label class="hw-opt"><input type="radio" name="hw-scheme" value="${id}" ${scheme === id ? 'checked' : ''}><span><b>${name}</b><span class="small" data-hw-scheme-note="${id}" data-text="${text}">${text}</span></span></label>`)}</div></fieldset>
    <p class="small muted">Marking starts with this class's defaults.</p>
  </div>`;
}

/** Wire the pupil picker and the marking rules. Returns a disposer. */
export function wireHomeworkDetails(root) {
  const box = root.querySelector('[data-hw-details]');
  const late = box.querySelector('[name="hw-late-joiners"]');
  let lateTouched = false;
  const sync = () => {
    const some = box.querySelector('[data-hw-who="some"]').getAttribute('aria-checked') === 'true';
    // Late joiners follow "Whole class" until the teacher changes the box themselves.
    if (late && !lateTouched) late.checked = !some;
    const later = box.querySelector('[data-hw-when="later"]')?.getAttribute('aria-checked') === 'true';
    const appear = box.querySelector('[data-hw-appear]');
    if (appear) appear.hidden = !later;
    box.querySelector('[data-hw-some]').hidden = !some;
    box.querySelector('[data-hw-all]').hidden = some;
    const boxes = [...box.querySelectorAll('[data-hw-pupil]')];
    const count = box.querySelector('[data-hw-count]');
    count.hidden = !some;
    count.textContent = `${boxes.filter(b => b.checked).length} of ${boxes.length} chosen`;
    for (const input of boxes) input.closest('label').classList.toggle('is-on', input.checked);
    // Self-marking needs the mark scheme, so "Not at all" is unavailable for it.
    const selfMarked = box.querySelector('[name="hw-marking"]:checked')?.value === 'self';
    const never = box.querySelector('[name="hw-scheme"][value="never"]');
    never.disabled = selfMarked;
    never.closest('label').classList.toggle('is-off', selfMarked);
    const note = box.querySelector('[data-hw-scheme-note="never"]');
    note.textContent = selfMarked ? 'Self-marking needs the mark scheme' : note.dataset.text;
    if (selfMarked && never.checked) box.querySelector('[name="hw-scheme"][value="each"]').checked = true;
    for (const input of box.querySelectorAll('.hw-opt input')) input.closest('label').classList.toggle('is-on', input.checked);
    syncLimit(some, boxes);
  };
  // Time limit: show who gets longer, from each pupil's extra time on the class page.
  const syncLimit = (some, boxes) => {
    const limit = box.querySelector('[data-hw-limit]');
    if (!limit) return;
    const timed = limit.querySelector('[data-hw-timed="on"]').getAttribute('aria-checked') === 'true';
    limit.querySelector('[data-hw-limit-minutes]').hidden = !timed;
    const note = limit.querySelector('[data-hw-limit-note]');
    note.hidden = !timed;
    const minutes = Number(limit.querySelector('[name="hw-limit"]').value);
    if (!timed || !Number.isInteger(minutes) || minutes < 1) { note.textContent = ''; return; }
    const chosen = boxes.filter(input => !some || input.checked);
    const extra = chosen.filter(input => Number(input.dataset.hwExtra) > 0);
    const link = `<a href="${note.dataset.classHref}">Set extra time on the class page</a>`;
    const esc = text => text.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    note.innerHTML = extra.length
      ? `<b>Extra time:</b> ${extra.map(input => `${esc(input.dataset.hwName)} gets ${fmtMinutes(withExtraTime(minutes, Number(input.dataset.hwExtra)))} (${Number(input.dataset.hwExtra)}%)`).join(', ')}.${extra.length < chosen.length ? ` Everyone else gets ${fmtMinutes(minutes)}.` : ''} ${link}`
      : `Everyone gets ${fmtMinutes(minutes)}. Nobody chosen has extra time. ${link}`;
  };
  const offs = [
    on(box, 'click', '[data-hw-who]', (_event, button) => {
      for (const b of box.querySelectorAll('[data-hw-who]')) b.setAttribute('aria-checked', String(b === button));
      sync();
    }),
    on(box, 'click', '[data-hw-when]', (_event, button) => {
      for (const b of box.querySelectorAll('[data-hw-when]')) b.setAttribute('aria-checked', String(b === button));
      sync();
    }),
    on(box, 'change', '[name="hw-late-joiners"]', () => { lateTouched = true; }),
    on(box, 'click', '[data-hw-all-on], [data-hw-all-off]', (_event, button) => {
      const value = button.hasAttribute('data-hw-all-on');
      for (const input of box.querySelectorAll('[data-hw-pupil]')) input.checked = value;
      sync();
    }),
    on(box, 'click', '[data-hw-timed]', (_event, button) => {
      for (const b of box.querySelectorAll('[data-hw-timed]')) b.setAttribute('aria-checked', String(b === button));
      sync();
    }),
    on(box, 'change', 'input', sync),
    on(box, 'input', '[name="hw-limit"]', sync),
  ];
  sync();
  return () => offs.forEach(off => off());
}

/** Read and check the details. Throws a readable error. */
export function readHomeworkDetails(root) {
  const box = root.querySelector('[data-hw-details]');
  const title = box.querySelector('[name="hw-title"]').value.trim();
  if (!title) throw new Error('Enter a title.');
  const wholeClass = box.querySelector('[data-hw-who="class"]').getAttribute('aria-checked') === 'true';
  const students = wholeClass ? null : [...box.querySelectorAll('[data-hw-pupil]:checked')].map(input => input.dataset.hwPupil);
  if (wholeClass && !box.querySelectorAll('[data-hw-pupil]').length) throw new Error('Nobody has joined this class yet.');
  if (!wholeClass && !students.length) throw new Error('Choose at least one pupil.');
  const date = box.querySelector('[name="hw-date"]').value, time = box.querySelector('[name="hw-time"]').value || '09:00';
  const due = new Date(`${date}T${time}`);
  if (!date || !Number.isFinite(due.valueOf())) throw new Error('Choose a due date.');
  if (due.valueOf() < Date.now()) throw new Error('Choose a due date in the future.');
  let visibleAt = null;
  if (box.querySelector('[data-hw-when="later"]')?.getAttribute('aria-checked') === 'true') {
    const appearDate = box.querySelector('[name="hw-appear-date"]').value, appearTime = box.querySelector('[name="hw-appear-time"]').value || '08:00';
    visibleAt = new Date(`${appearDate}T${appearTime}`);
    if (!appearDate || !Number.isFinite(visibleAt.valueOf())) throw new Error('Choose the date it appears.');
    if (visibleAt.valueOf() <= Date.now()) throw new Error('Choose an appear date in the future, or pick Straight away.');
    if (visibleAt.valueOf() >= due.valueOf()) throw new Error('The homework must appear before it is due.');
  }
  const lateJoiners = box.querySelector('[name="hw-late-joiners"]')?.checked ?? wholeClass;
  const marking = box.querySelector('[name="hw-marking"]:checked')?.value || 'self';
  const scheme = box.querySelector('[name="hw-scheme"]:checked')?.value || 'each';
  const minutesInput = box.querySelector('[name="hw-minutes"]');
  const minutes = minutesInput?.value ? Number(minutesInput.value) : null;
  if (minutes != null && (!Number.isInteger(minutes) || minutes < 1 || minutes > 600)) throw new Error('Choose a suggested time from 1 to 600 minutes.');
  const limitBox = box.querySelector('[data-hw-limit]');
  let timeLimit = null;
  if (limitBox?.querySelector('[data-hw-timed="on"]').getAttribute('aria-checked') === 'true') {
    timeLimit = Number(limitBox.querySelector('[name="hw-limit"]').value);
    if (!Number.isInteger(timeLimit) || timeLimit < 1 || timeLimit > 600) throw new Error('Choose a time limit from 1 to 600 minutes.');
  }
  return { title, wholeClass, students, due, visibleAt, lateJoiners, marking, scheme, minutes, timeLimit, instructions: box.querySelector('[name="hw-instructions"]').value.trim() || null };
}

/** Freeze the exact selected IDs and their reporting labels at assignment time. */
export function homeworkSnapshot(bundle, ids, title) {
  const snapshot = createTestSnapshot({ bundle, ids, title });
  // createTestSnapshot freezes its result: produce a new JSON value for reporting metadata.
  return { ...snapshot, groups: snapshot.groups.map(group => ({ ...group, parts: group.parts.map(part => {
    const q = bundle.questionsById.get(part.id);
    const specPoints = (q?.primary_spec_points || []).map(id => ({ id, label: specIndex.label(id) }));
    const topics = [...new Map((q?.primary_spec_points || []).map(id => specIndex.topicOf(id)).filter(Boolean).map(topic => [topic.id, { id: topic.id, label: topic.title }])).values()];
    return { ...part, topics, specPoints };
  }) })) };
}

/** Create fixed homework (paper, built test or question set) from a frozen snapshot. */
export async function createFixedHomework(classId, kind, snapshot, details) {
  const id = await api.teacherCreateHomeworkScheduled({
    p_class_id: classId, p_title: details.title, p_kind: kind, p_due_at: details.due.toISOString(), p_snapshot: { ...snapshot, title: details.title },
    p_whole_class: details.wholeClass, p_students: details.students, p_marking: details.marking, p_scheme_visibility: details.scheme,
    p_instructions: details.instructions, p_suggested_minutes: details.minutes,
    p_visible_at: details.visibleAt ? details.visibleAt.toISOString() : null, p_late_joiners: details.lateJoiners,
  });
  if (details.timeLimit) {
    try { await api.teacherSetHomeworkTimeLimit(id, details.timeLimit); }
    catch { throw new Error('The homework was set, but its time limit could not be saved. Pupils will see it without a time limit.'); }
  }
  return id;
}

/**
 * The "Set as homework" popup used in Practice teacher mode. build() returns the
 * snapshot; it runs when the teacher confirms so the selection is current.
 * Resolves true once the homework is saved.
 */
export function openSetHomeworkDialog({ klass, summary, title, kind, minutes = null, build }) {
  let dispose = () => {};
  return openModal({
    title: 'Set as homework', wide: true,
    body: html`<div class="stack"><p class="hw-summary">${summary}</p>${homeworkDetails({ klass, title, minutes, timeLimit: true })}</div>`,
    onOpen: dialog => { dispose = wireHomeworkDetails(dialog); },
    actions: [
      { label: 'Keep choosing', cancel: true },
      { label: 'Set homework', variant: 'primary', validate: dialog => { try { readHomeworkDetails(dialog); return null; } catch (error) { return error.message; } },
        collect: dialog => readHomeworkDetails(dialog) },
    ],
  }).then(async details => {
    dispose();
    if (!details) return false;
    await createFixedHomework(klass.id, kind, build(details.title), details);
    return true;
  });
}
