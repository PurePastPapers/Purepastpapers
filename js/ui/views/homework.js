// Pupil homework (list, start page and the page where they do it) and the teacher results page.
// How homework is marked (self, AI with teacher checks, teacher) and when pupils may see the
// mark scheme (after each answer, after handing in, never) are chosen by the teacher.
import { html, setHtml, on } from '../../core/dom.js';
import { fmtClock, fmtMinutes, plural } from '../../core/utils.js';
import { withExtraTime } from '../../engine/extra-time.js';
import * as api from '../../data/api.js';
import { loadStudentHomework, homeworkUnavailable } from '../student-homework-list.js';
import * as accountDrafts from '../../data/account-drafts.js';
import { getBundle, getSubjects } from '../../data/content-repository.js';
import { resolveTestSnapshot } from '../../engine/test-snapshot.js?v=20261127-pdf3';
import { homeworkElapsedSeconds, homeworkStatus } from '../../engine/homework-status.js';
import { questionBody, markSchemeBody } from '../question-view.js';
import { captureHomeworkMistakes, mistakeSlot } from '../mistakes.js';
import { createInkEditor } from '../ink-editor.js?v=paper-ink-1';
import { MAX_PAGES, filesToPages, homeworkKey, loadPaperAnswers, savePaperAnswer } from '../../data/paper-answers.js?v=paper-answers-1';
import { attachButton, attachHint, createFilePicker, hydrateRecordImages, openPaperViewer, paperPanel } from '../paper-answer.js?v=paper-answers-1';
import { openModal, pageHead, toast } from '../ui.js';
import { scStyle } from '../subject-colours.js';
import { icon } from '../icons.js';
import { AI_HOMEWORK_MARKING, homeworkSnapshot, markingLabel } from '../homework-setup.js?v=homework-manage-1';
import { manageHead, pupilExtras, extensionOf, wireManage } from '../homework-manage.js?v=homework-manage-1';
import { mountChaseList } from '../chase-list.js?v=bell-1';

export { homeworkSnapshot };

const href = (path) => `#${path}`;
const errorText = (error) => error?.message || 'Please try again.';
const partsOf = (snapshot) => (snapshot?.groups || []).flatMap(group => group.parts || []);
const listOf = (value) => Array.isArray(value) ? value : [];
const isPersonalised = row => row.kind === 'topic' || row.kind === 'mistakes';
const KIND = { paper: 'Past paper', test: 'Test', questions: 'Question set', topic: 'Personalised', mistakes: 'Personalised' };
const SCHEME_LABEL = { each: 'after each answer', after_submit: 'after handing in', never: 'not shown' };

/** "Tomorrow, 09:00", "Friday, 09:00" or "12 Dec, 09:00" in the pupil's own time zone. */
export function dueText(iso, now = new Date()) {
  const date = new Date(iso);
  if (!Number.isFinite(date.valueOf())) return 'No due date';
  const time = date.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });
  const day = d => new Date(d.getFullYear(), d.getMonth(), d.getDate()).valueOf();
  const days = Math.round((day(date) - day(now)) / 86400000);
  const name = days === 0 ? 'Today' : days === 1 ? 'Tomorrow' : days === -1 ? 'Yesterday'
    : days > 1 && days < 7 ? date.toLocaleDateString(undefined, { weekday: 'long' })
      : date.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: date.getFullYear() === now.getFullYear() ? undefined : 'numeric' });
  return `${name}, ${time}`;
}

/** The homework settings, with the old self-marked defaults for rows saved before the rework. */
export function settingsOf(row) {
  const marking = ['self', 'ai', 'teacher'].includes(row?.marking) ? row.marking : 'self';
  let scheme = ['each', 'after_submit', 'never'].includes(row?.scheme_visibility) ? row.scheme_visibility : 'each';
  if (marking === 'self' && scheme === 'never') scheme = 'each';
  return { marking, scheme };
}

/** The three "how this homework works" steps for a marking method and mark scheme access. */
export function howItWorks({ marking, scheme }) {
  const steps = [html`<li><b>Answer</b> every question. Type it or write it by hand. Your answers save on this device as you go.</li>`];
  if (scheme === 'each') steps.push(html`<li><b>Open the mark scheme</b> for a question when you are ready. Opening it saves and locks that answer.</li>`);
  else if (scheme === 'after_submit' && marking === 'self') steps.push(html`<li><b>Lock your answers.</b> The mark scheme opens once your answers are locked.</li>`);
  else if (scheme === 'after_submit') steps.push(html`<li><b>Hand it in.</b> The mark scheme opens after you hand in.</li>`);
  else steps.push(html`<li><b>Hand it in.</b> You won't see the mark scheme for this homework.</li>`);
  if (marking === 'self') steps.push(html`<li><b>Mark each answer</b> against the mark scheme, then hand it in. Your teacher can change any mark.</li>`);
  else if (marking === 'ai' && AI_HOMEWORK_MARKING) steps.push(html`<li><b>AI marks it and your teacher checks it.</b> You see your marks and feedback once your teacher has checked them.</li>`);
  else steps.push(html`<li><b>Your teacher marks it.</b> You see your marks and feedback once they have marked it.</li>`);
  return html`<ol class="hw-steps">${steps}</ol>`;
}

const rowHref = (row, suffix = '') => href(`${isPersonalised(row) ? '/homework/personalised/' : '/homework/'}${encodeURIComponent(row.homework_id)}${suffix}`);

function sizeText(row, { marking = true } = {}) {
  const bits = [];
  if (row.question_count) bits.push(plural(Number(row.question_count), 'question'));
  if (row.total_marks != null && !isPersonalised(row)) bits.push(plural(Number(row.total_marks), 'mark'));
  if (row.suggested_minutes) bits.push(`about ${fmtMinutes(Number(row.suggested_minutes))}`);
  if (marking) bits.push(markingLabel(settingsOf(row).marking).replace('AI marked, you check', 'AI marked, teacher checks').toLowerCase());
  return bits.join(' · ');
}

function statusOf(row) {
  const { marking } = settingsOf(row);
  const total = Number(row.question_count) || 0, answered = Number(row.answered) || 0;
  if (row.empty) return { text: 'No matching questions. Let your teacher know.', pct: 0 };
  if (!row.submitted_at) return { text: row.started_at ? `${answered} of ${total} saved` : 'Not started', pct: total ? Math.round(answered / total * 100) : 0 };
  if (marking !== 'self' && Number(row.reviewed || 0) < total) return { text: 'Waiting for your teacher to mark', pct: 0 };
  return { text: Number(row.reviewed) ? 'Marked. See your marks and feedback' : 'Handed in', pct: 100 };
}

async function subjectMap() {
  try { return new Map((await getSubjects()).map(subject => [subject.subject_id, subject])); } catch { return new Map(); }
}

function homeworkCard(row, subjects) {
  const done = Boolean(row.submitted_at), overdue = !done && Date.parse(row.due_at) < Date.now();
  const status = statusOf(row), subject = subjects.get(row.subject_id);
  const late = done && Date.parse(row.submitted_at) > Date.parse(row.due_at);
  return html`<article class="card hw-card ${done ? 'hw-card--done' : ''}" style="${subject ? scStyle(subject) : ''}">
    <div class="hw-card__top"><span class="tag hw-tag">${KIND[row.kind] || 'Homework'}</span><span class="small muted">${row.class_name || ''}</span>${overdue ? html`<span class="tag hw-late">Overdue</span>` : ''}${row.extended && !done ? html`<span class="tag hm-tag hm-tag--ext">Deadline extended</span>` : ''}</div>
    <h3 class="hw-card__title">${row.title}</h3>
    ${isPersonalised(row) ? html`<p class="small muted">${row.kind === 'mistakes' ? 'Questions picked for you: ones you lost marks on before.' : 'Questions picked for you on the topics your teacher chose.'}</p>` : ''}
    ${row.instructions ? html`<p class="hw-instr">“${row.instructions}”</p>` : ''}
    <p class="hw-card__due">${done ? `Handed in ${dueText(row.submitted_at).replace(/^./, c => c.toLowerCase())}${late ? ', late' : ', on time'}` : `${overdue ? 'Was due' : 'Due'} ${dueText(row.due_at).replace(/^./, c => c.toLowerCase())}`}</p>
    <p class="small">${sizeText(row)}</p>
    <div class="hw-card__status"><span class="hw-bar" aria-hidden="true"><i style="width:${status.pct}%"></i></span><span class="small">${status.text}</span></div>
    <a class="btn btn--sm ${done ? '' : 'btn--primary'}" href="${rowHref(row)}">${done ? 'See your answers' : row.started_at ? 'Carry on' : 'Start'}</a>
  </article>`;
}

export async function mountStudentHomework(element, context) {
  context.setTitle('Homework');
  try {
    const [initialHomework, subjects] = await Promise.all([loadStudentHomework(), subjectMap()]);
    let state = initialHomework;
    function render() {
      const { rows, incomplete } = state;
      const todo = rows.filter(row => !row.submitted_at), done = rows.filter(row => row.submitted_at).reverse();
      const classes = [...new Set(rows.map(row => row.class_name).filter(Boolean))];
      setHtml(element, html`<div class="stack stack--lg">
        ${pageHead({ title: 'Homework', sub: classes.length ? html`<span class="hand">from ${classes.join(', ')}</span>` : '', actions: html`<a class="btn btn--sm" href="#/classes">My classes</a>` })}
        ${incomplete ? homeworkUnavailable(state) : ''}
        ${rows.length ? html`
          <section class="stack"><h2 class="hw-section">To do <span class="muted">${todo.length}</span></h2>
            ${todo.length ? html`<div class="hw-cards">${todo.map(row => homeworkCard(row, subjects))}</div>` : incomplete ? '' : html`<p class="muted">Nothing to do. Well done.</p>`}</section>
          ${done.length ? html`<section class="stack"><h2 class="hw-section">Handed in <span class="muted">${done.length}</span></h2><div class="hw-cards">${done.map(row => homeworkCard(row, subjects))}</div></section>` : ''}`
          : incomplete ? '' : html`<p class="muted">No homework yet. When your teacher sets some, it appears here.</p>`}
      </div>`);
    }
    render();
    on(element, 'click', '[data-retry-homework]', async (_, button) => {
      button.disabled = true;
      const next = await loadStudentHomework(state);
      if (!element.isConnected) return;
      state = next;
      render();
      (element.querySelector('[data-retry-homework]') || element.querySelector('h1'))?.focus();
    });
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); }
}

/** A pupil's own time limit: the homework's limit plus their extra time. Null when untimed. */
export function pupilTimeLimit(timing) {
  const base = Number(timing?.time_limit_minutes);
  if (!Number.isInteger(base) || base < 1) return null;
  const pct = Number(timing.extra_time_pct) || 0;
  return { base, pct, minutes: withExtraTime(base, pct) };
}

function timedNote(limit) {
  return html`<div class="hw-timed"><b>This homework is timed: ${fmtMinutes(limit.minutes)}.</b>
    ${limit.pct ? html` That's ${fmtMinutes(limit.base)} plus the <b>${limit.pct}% extra time</b> your teacher has given you.` : ''}
    The clock starts when you press Start and keeps running, as in an exam, even if you close the page. If you go over, you can still finish: your teacher sees how long you took.</div>`;
}

/** The pupil's list entry for one homework: the start page and the doing page read their settings from it. */
async function findRow(context) {
  const personalised = context.path?.startsWith('/homework/personalised/') || Boolean(context.homeworkAdapter?.draftPrefix);
  const rows = listOf(await (personalised ? api.studentListPersonalisedHomework() : api.studentListHomework()));
  return rows.find(row => row.homework_id === context.params.homeworkId) || null;
}

/** Separate start page: details, the teacher's instructions and how it is marked. */
export async function mountHomeworkStart(element, context) {
  context.setTitle('Homework');
  let row, subjects;
  try { [row, subjects] = await Promise.all([findRow(context), subjectMap()]); }
  catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); return; }
  if (!row) { setHtml(element, html`<p role="alert">This homework is not available. It may have been removed, or you may have left the class.</p><p><a class="btn" href="#/homework">Back to homework</a></p>`); return; }
  context.setTitle(row.title);
  const settings = settingsOf(row), subject = subjects.get(row.subject_id);
  const fact = (value, label) => html`<div><b>${value}</b><span>${label}</span></div>`;
  const done = Boolean(row.submitted_at);
  const limit = isPersonalised(row) ? null : pupilTimeLimit(await api.homeworkTiming(row.homework_id));
  setHtml(element, html`<div class="stack stack--lg hw-start">
    ${pageHead({ title: row.title, crumbs: [{ label: 'Homework', href: '#/homework' }, { label: row.title }], sub: row.class_name ? html`<span class="hand">set by ${row.class_name}</span>` : '' })}
    <div class="card hw-intro" style="${subject ? scStyle(subject) : ''}">
      <div class="hw-intro__facts">
        ${fact(dueText(row.due_at), Date.parse(row.due_at) < Date.now() && !done ? 'was due' : 'due')}
        ${fact(row.question_count ?? '?', Number(row.question_count) === 1 ? 'question' : 'questions')}
        ${isPersonalised(row) ? fact(KIND[row.kind], row.kind === 'mistakes' ? 'from your mistakes' : 'picked for you') : fact(row.total_marks ?? '?', 'marks')}
        ${limit ? fact(fmtMinutes(limit.minutes), limit.pct ? `time limit (with ${limit.pct}% extra)` : 'time limit') : row.suggested_minutes ? fact(`~${fmtMinutes(Number(row.suggested_minutes))}`, 'suggested') : fact(settings.marking === 'self' ? 'Self' : settings.marking === 'ai' && AI_HOMEWORK_MARKING ? 'AI + teacher' : 'Teacher', 'marked')}
      </div>
      ${row.instructions ? html`<div class="hw-instr"><span class="field__label">From your teacher</span><p>${row.instructions}</p></div>` : ''}
      ${limit && !done ? timedNote(limit) : ''}
      <div><span class="field__label">How this homework works</span>${howItWorks(settings)}</div>
      ${row.empty ? html`<p role="alert">There are no matching questions for you in this homework. Please let your teacher know.</p>`
        : html`<div class="row"><a class="btn btn--primary btn--lg" href="${rowHref(row, '/do')}">${done ? 'See your answers' : row.started_at ? 'Carry on' : limit ? 'Start timed homework' : 'Start homework'}</a>
          <span class="small muted">${done ? statusOf(row).text : limit ? 'The clock starts when you press Start.' : 'You can stop and come back before the due date.'}</span></div>`}
    </div></div>`);
}

export async function mountHomeworkSession(element, context) {
  context.setTitle('Homework');
  const adapter = context.homeworkAdapter || { start: api.studentStartHomework, reveal: api.studentRevealHomeworkAnswer, submit: api.studentSubmitHomework };
  const personalised = Boolean(adapter.draftPrefix);
  let state, bundle, row = null, limit = null;
  try {
    let timing;
    [state, row, timing] = await Promise.all([adapter.start({ p_homework_id: context.params.homeworkId }), findRow({ ...context, homeworkAdapter: adapter }).catch(() => null),
      personalised ? null : api.homeworkTiming(context.params.homeworkId)]);
    limit = pupilTimeLimit(timing);
    bundle = await getBundle(state.snapshot.subjectId);
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); return; }
  const { marking, scheme } = settingsOf(row);
  const startHref = href(`${personalised ? '/homework/personalised/' : '/homework/'}${encodeURIComponent(state.homework_id)}`);
  const parts = partsOf(state.snapshot);
  const resolved = resolveTestSnapshot(state.snapshot, bundle);
  if (!parts.length || parts.some(p => !resolved.has(p.id))) {
    setHtml(element, html`<p role="alert">Some homework questions have changed or are unavailable. Please ask your teacher for help.</p>`); return;
  }
  context.setTitle(state.title);
  // "Your score 7/10 (70%) · class average 64%", using the teacher's mark where there is one.
  const averageLine = () => {
    if (classAverage?.average_pct == null) return '';
    let got = 0, max = 0;
    for (const part of parts) {
      const mark = feedback.get(part.id)?.mark ?? answers.get(part.id)?.mark;
      if (Number.isFinite(mark)) { got += mark; max += part.maxMarks; }
    }
    return html`<p class="hw-average">${max ? `Your score ${got}/${max} (${Math.round(100 * got / max)}%) · ` : ''}Class average ${Math.round(classAverage.average_pct)}%</p>`;
  };
  const answers = new Map(listOf(state.answers).map(a => [a.question_id, a]));
  let feedback = new Map();
  if (state.submitted_at && adapter.reviews) {
    try { feedback = new Map(listOf(await adapter.reviews({ p_homework_id: state.homework_id })).map(r => [r.question_id, r])); } catch { /* Homework remains accessible if feedback is unavailable. */ }
  }
  // The class average shows after the due date when the teacher allows it (Classroom settings).
  let classAverage = null;
  if (state.submitted_at && !personalised && api.studentClassAverage) {
    try { classAverage = await api.studentClassAverage(state.homework_id); } catch { /* Optional extra. */ }
  }
  const owner = api.cloudAccountId();
  const storageId = `${adapter.draftPrefix || 'fixed'}:${state.homework_id}`;
  let savedDrafts = {};
  try { savedDrafts = await api.homeworkDraftLoad(storageId) || {}; } catch { /* Draft saving errors are reported when an edit is made. */ }
  // The account copy wins when another device saved more recently.
  const accountKey = `homework:${storageId}`;
  let pickedUpAt = null;
  try {
    const remote = (await accountDrafts.load(accountKey))[accountKey];
    if (remote?.payload && remote.savedAt > (savedDrafts.__saved_at || '')) {
      const differs = JSON.stringify({ ...remote.payload, __saved_at: 0 }) !== JSON.stringify({ ...savedDrafts, __saved_at: 0 });
      savedDrafts = remote.payload;
      if (differs) pickedUpAt = remote.savedAt;
    }
  } catch { /* the device copy is still used */ }
  const drafts = new Map(Object.entries(savedDrafts).filter(([id]) => parts.some(part => part.id === id)).map(([id, draft]) => [id, answers.has(id) ? { mark: draft?.mark } : draft])), editors = new Map();
  let busy = false, disposed = false, draftTimer = null, draftWrites = Promise.resolve(), saveNote = 'saved', lastTyped = null, draftStatus = { state: 'idle' };
  const allLocked = () => parts.every(part => answers.has(part.id));
  const showsScheme = id => answers.has(id) && (scheme === 'each' || (scheme === 'after_submit' && (Boolean(state.submitted_at) || (marking === 'self' && allLocked()))));
  // Paper answers (PDF or photos) for each question, saved straight to the account.
  const paperOn = Boolean(api.cloudAccountId()) && !api.inTeacherPreview?.();
  const paper = new Map(), paperBusy = new Map();
  let paperPicker = null;
  if (paperOn) {
    try {
      const found = await loadPaperAnswers(parts.map(part => homeworkKey(state.homework_id, part.id)));
      for (const part of parts) { const record = found.get(homeworkKey(state.homework_id, part.id)); if (record) paper.set(part.id, record); }
    } catch { /* pages show again when the page is reopened */ }
  }
  const hasWork = id => answers.has(id) || Boolean(drafts.get(id)?.text?.trim() || drafts.get(id)?.ink || paper.get(id)?.pages?.length);
  const draftStatusText = id => id === lastTyped ? accountDrafts.statusText(draftStatus) : '';
  function refreshDraftStatus() {
    for (const line of element.querySelectorAll('[data-draft-status]')) {
      const text = draftStatusText(line.dataset.draftStatus);
      line.textContent = text; line.hidden = !text;
      line.classList.toggle('draft-status--local', ['offline', 'error'].includes(draftStatus.state));
    }
  }
  const stopDraftStatus = accountDrafts.onStatus(next => { draftStatus = next; if (!disposed) refreshDraftStatus(); });
  function queueDraftSave() {
    clearTimeout(draftTimer);
    saveNote = 'saving…'; updateBar();
    draftTimer = setTimeout(() => { void flushDrafts(); }, 350);
  }
  function flushDrafts() {
    clearTimeout(draftTimer);
    const savedAt = new Date().toISOString();
    const snapshot = { ...Object.fromEntries(drafts), __saved_at: savedAt };
    draftWrites = draftWrites.catch(() => {}).then(async () => {
      if (api.cloudAccountId() !== owner) throw new Error('Account changed; the draft was not saved.');
      await api.homeworkDraftSave(storageId, snapshot);
      if (!state.submitted_at) accountDrafts.save(accountKey, snapshot, savedAt);
      saveNote = 'saved'; if (!disposed) updateBar();
    });
    draftWrites.catch(() => { saveNote = 'not saved'; const status = element.querySelector('[data-status]'); if (status && !disposed) status.textContent = 'Could not save this draft on this device. Keep this page open and try again.'; updateBar(); });
    return draftWrites;
  }
  // The countdown runs from the server's start time, so it keeps going while the page is closed.
  const startedAt = Date.parse(state.started_at);
  const timed = Boolean(limit) && Number.isFinite(startedAt) && !state.submitted_at;
  let overNoted = false;
  function updateClock() {
    const clock = element.querySelector('[data-hw-clock]');
    if (!clock) return;
    if (!timed || state.submitted_at) { clock.hidden = true; return; }
    const left = limit.minutes * 60 - (Date.now() - startedAt) / 1000;
    clock.querySelector('[data-hw-clock-value]').textContent = left >= 0 ? `${fmtClock(left)} left` : `${fmtClock(-left)} over`;
    clock.classList.toggle('is-warn', left > 0 && left <= 300);
    clock.classList.toggle('is-over', left <= 0);
    if (left <= 0 && !overNoted) { overNoted = true; toast('Time is up. You can still finish: your teacher will see how long you took.', { type: 'info', timeout: 7000 }); }
  }
  const clockTimer = timed ? setInterval(updateClock, 1000) : null;
  if (timed && limit.minutes * 60 - (Date.now() - startedAt) / 1000 <= 0) overNoted = true; // no toast when reopening late
  function updateBar() {
    updateClock();
    const done = parts.filter(part => hasWork(part.id)).length;
    for (const dot of element.querySelectorAll('[data-jump]')) dot.classList.toggle('is-done', hasWork(parts[Number(dot.dataset.jump)].id));
    const progress = element.querySelector('[data-progress]');
    if (progress) progress.textContent = state.submitted_at ? 'Handed in' : `${done} of ${parts.length} answered · ${saveNote}`;
  }
  function disposeEditors() { for (const editor of editors.values()) editor.destroy(); editors.clear(); }
  function handInLabel() {
    if (marking === 'self' && scheme === 'after_submit' && !allLocked()) return 'Lock answers and open mark scheme';
    return 'Hand in homework';
  }
  function footNote() {
    if (scheme === 'after_submit' && marking === 'self') return allLocked() ? 'Mark each answer, then hand in.' : 'The mark scheme opens once your answers are locked.';
    if (scheme === 'after_submit') return 'The mark scheme opens after you hand in.';
    if (scheme === 'never') return "Handing in locks your answers. You won't see the mark scheme for this homework.";
    return marking === 'self' ? 'Open each mark scheme and mark your answer, then hand in.' : 'Handing in locks any answers you have not checked yet.';
  }
  function paperBlock(id, locked) {
    const record = paper.get(id), busy = paperBusy.get(id) || '';
    if (locked || !paperOn) return record ? paperPanel(record) : '';
    if (!record?.pages?.length && !busy) return html`<div class="paper-attach__buttons">${attachButton()}</div>${attachHint()}`;
    return paperPanel(record, { editable: true, busy, status: 'Saved to your account' });
  }
  function refreshPaper(id) {
    const box = [...element.querySelectorAll('[data-hw-paper]')].find(node => node.dataset.hwPaper === id);
    if (!box) return;
    setHtml(box, paperBlock(id, answers.has(id) || Boolean(state.submitted_at)));
    hydrateRecordImages(box, paper.get(id));
    updateBar();
  }
  async function changePaper(id, makePages, busyText) {
    if (paperBusy.has(id) || answers.has(id) || state.submitted_at || busy) return;
    const previous = paper.get(id) || null;
    let pages;
    try { pages = await makePages(previous); } catch (e) { toast(e?.message || 'Could not read that file.', { type: 'error' }); return; }
    if (!pages) return;
    paperBusy.set(id, busyText); refreshPaper(id);
    try {
      const saved = await savePaperAnswer(homeworkKey(state.homework_id, id), pages, previous);
      if (saved) paper.set(id, saved); else paper.delete(id);
      toast(saved ? 'Paper answer saved.' : 'Paper answer removed.', { type: 'success' });
    } catch (e) { toast(e?.message || 'Could not save your paper answer.', { type: 'error' }); }
    finally { paperBusy.delete(id); if (!disposed) refreshPaper(id); }
  }
  function partCard(part, i) {
    const id = part.id, q = resolved.get(id).question, answer = answers.get(id), draft = drafts.get(id) || {};
    const locked = Boolean(answer) || Boolean(state.submitted_at), review = feedback.get(id);
    return html`<article class="card stack" style="min-width:0;overflow-wrap:anywhere" id="hw-q-${i}" data-part="${id}">
      <h2>Question ${i + 1} <span class="small muted">· ${plural(part.maxMarks, 'mark')}</span></h2>${questionBody(q)}${locked ? '' : mistakeSlot(q)}
      <label class="field"><span class="field__label">Your answer</span><textarea class="textarea" rows="5" data-answer="${id}" ${locked ? 'readonly' : ''}>${answer?.typed_answer ?? draft.text ?? ''}</textarea></label>${locked ? '' : html`<p class="draft-status small" data-draft-status="${id}" aria-live="polite" hidden></p>`}
      <details><summary>Handwritten answer${answer?.ink || draft.ink ? ' (saved)' : ''}</summary><div data-ink="${id}"></div></details>
      <div class="paper-attach" data-hw-paper="${id}">${paperBlock(id, locked)}</div>
      ${answer ? html`<p class="small muted">Answer saved and locked.</p>` : ''}
      ${showsScheme(id) ? html`<h3>Mark scheme</h3>${markSchemeBody(q, { wholeQuestion: false })}` : ''}
      ${answer && marking === 'self' && showsScheme(id) ? html`<label class="field"><span class="field__label">Your mark out of ${part.maxMarks}</span><input class="input" type="number" min="0" max="${part.maxMarks}" step="1" data-mark="${id}" value="${answer.mark ?? draft.mark ?? ''}" ${state.submitted_at ? 'disabled' : ''}></label>` : ''}
      ${review ? html`<div class="hw-instr"><span class="field__label">Your teacher</span><p><b>${review.mark} / ${part.maxMarks}</b>${review.feedback ? html`. ${review.feedback}` : ''}</p></div>`
        : state.submitted_at && marking !== 'self' ? html`<p class="small muted">Waiting for your teacher to mark this.</p>` : ''}
      ${!answer && !state.submitted_at && scheme === 'each' ? html`<div class="row row--tight"><button type="button" class="btn btn--sm" data-reveal="${id}">Save answer and open mark scheme</button></div>` : ''}
    </article>`;
  }
  function draw() {
    disposeEditors();
    setHtml(element, html`<div class="stack hw-doing">
      <div class="hw-doing__bar"><a class="btn btn--sm btn--ghost" href="${startHref}">‹ Details</a><b class="hw-doing__title">${state.title}</b>
        <div class="hw-qnav">${parts.map((_part, i) => html`<button type="button" class="hw-qdot" data-jump="${i}" aria-label="Go to question ${i + 1}">${i + 1}</button>`)}</div>
        ${timed ? html`<span class="hw-clock" data-hw-clock role="timer" aria-label="Time left${limit.pct ? `, including ${limit.pct}% extra time` : ''}"><span data-hw-clock-value></span>${limit.pct ? html` <span class="small">+${limit.pct}%</span>` : ''}</span>` : ''}
        <span class="small muted" data-progress></span></div>
      ${parts.map(partCard)}
      ${state.submitted_at
        ? html`<p>Handed in ${dueText(state.submitted_at).replace(/^./, c => c.toLowerCase())}.${marking !== 'self' && feedback.size < parts.length ? ' Your teacher has not finished marking it yet.' : ''}</p>${averageLine()}`
        : html`<div class="row row--between"><span class="small muted">${footNote()}</span><button type="button" class="btn btn--primary btn--lg" data-submit>${handInLabel()}</button></div>`}
      <p role="status" data-status></p></div>`);
    updateBar();
    if (pickedUpAt && !state.submitted_at) element.querySelector('.hw-doing__bar')?.insertAdjacentHTML('afterend', String(html`<p class="draft-status">Carried on from another device · saved ${new Date(pickedUpAt).toLocaleString('en-GB', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}</p>`));
    refreshDraftStatus();
    for (const box of element.querySelectorAll('[data-hw-paper]')) hydrateRecordImages(box, paper.get(box.dataset.hwPaper));
    for (const details of element.querySelectorAll('details')) {
      if (details.open && details.querySelector('[data-ink]')) mountEditor(details);
    }
  }
  function mountEditor(details) {
    const target = details.querySelector('[data-ink]');
    if (!target || !details.open || editors.has(target.dataset.ink)) return;
    const id = target.dataset.ink, answer = answers.get(id), draft = drafts.get(id) || {};
    const editor = createInkEditor(target, { value: answer?.ink ?? draft.ink, readOnly: Boolean(answer) || Boolean(state.submitted_at), controlsBelow: true,
      onChange: value => { const previous = drafts.get(id) || {}; drafts.set(id, { ...previous, ink: value }); lastTyped = id; queueDraftSave(); } });
    editors.set(id, editor);
  }
  async function lock(id) {
    editors.get(id)?.finishStroke();
    const draft = drafts.get(id) || {};
    const answer = await adapter.reveal({ p_homework_id: state.homework_id, p_question_id: id, p_typed_answer: draft.text || '', p_ink: draft.ink || null });
    if (!answer?.opened_at || answer.question_id !== id) throw new Error('The saved answer could not be confirmed. Try again.');
    answers.set(id, answer); drafts.delete(id);
  }
  function freeze() { busy = true; for (const editor of editors.values()) editor.finishStroke(); element.querySelectorAll('button, textarea, input').forEach(el => { el.disabled = true; }); }
  const status = text => { const line = element.querySelector('[data-status]'); if (line) line.textContent = text; };
  element.addEventListener('toggle', event => {
    if (event.target.matches?.('details') && !busy) mountEditor(event.target);
  }, true);
  draw();
  const paperId = button => button.closest('[data-hw-paper]')?.dataset.hwPaper;
  on(element, 'click', '[data-paper-attach], [data-paper-add], [data-paper-replace]', async (_event, button) => {
    const id = paperId(button);
    if (!id) return;
    const replace = button.matches('[data-paper-replace]');
    const files = await (paperPicker ||= createFilePicker(element)).pick();
    if (!files.length) return;
    void changePaper(id, async previous => {
      const kept = replace ? [] : previous?.pages || [];
      const added = await filesToPages(files, MAX_PAGES - kept.length);
      return added.length ? [...kept, ...added] : null;
    }, 'Preparing and uploading…');
  });
  on(element, 'click', '[data-paper-remove]', (_event, button) => {
    const id = paperId(button), index = Number(button.dataset.paperRemove);
    if (id) void changePaper(id, async previous => (previous?.pages || []).filter((_page, i) => i !== index), 'Removing the page…');
  });
  on(element, 'click', '[data-paper-clear]', async (_event, button) => {
    const id = paperId(button);
    if (!id) return;
    const ok = await openModal({ title: 'Remove your paper answer?', body: html`<p>The pages you attached for this question will be deleted.</p>`,
      actions: [{ label: 'Keep it', cancel: true }, { label: 'Remove', variant: 'primary', collect: () => true }] });
    if (ok) void changePaper(id, async () => [], 'Removing…');
  });
  on(element, 'click', '[data-paper-view]', (_event, button) => {
    const record = paper.get(paperId(button));
    if (record) void openPaperViewer(record, { start: Number(button.dataset.paperView) || 0 });
  });
  on(element, 'click', '[data-jump]', (_event, button) => {
    element.querySelector(`#hw-q-${button.dataset.jump}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  on(element, 'input', '[data-answer]', (_event, input) => {
    if (answers.has(input.dataset.answer) || busy || state.submitted_at) return;
    const draft = drafts.get(input.dataset.answer) || {};
    drafts.set(input.dataset.answer, { ...draft, text: input.value }); lastTyped = input.dataset.answer; queueDraftSave();
  });
  on(element, 'input', '[data-mark]', (_event, input) => {
    const draft = drafts.get(input.dataset.mark) || {};
    drafts.set(input.dataset.mark, { ...draft, mark: input.value }); queueDraftSave();
  });
  on(element, 'click', '[data-reveal]', async (_event, button) => {
    if (busy) return;
    if (paperBusy.size) { status('Wait for your paper answer to finish uploading.'); return; }
    // Check the pupil has really finished: opening the scheme locks the answer for good.
    const id = button.dataset.reveal;
    const n = parts.findIndex(part => part.id === id) + 1;
    const ok = await openModal({
      title: 'Are you sure you have finished?',
      body: html`<p>Opening the mark scheme saves and locks your answer to question ${n}. You won't be able to change it after this.</p>
        ${hasWork(id) ? '' : html`<p><b>You haven't written an answer to this question yet.</b></p>`}`,
      actions: [{ label: 'Keep working', cancel: true }, { label: 'Yes, open mark scheme', variant: 'primary', collect: () => true }],
    });
    if (!ok || disposed || busy || answers.has(id)) return;
    // Freeze the page while the server commits the answer. On failure, no scheme is shown.
    freeze();
    try { await lock(button.dataset.reveal); void flushDrafts(); if (!disposed) draw(); }
    catch (e) { if (!disposed) { draw(); status(errorText(e)); } }
    finally { busy = false; }
  });
  on(element, 'click', '[data-submit]', async () => {
    if (busy) return;
    if (paperBusy.size) { status('Wait for your paper answer to finish uploading.'); return; }
    const pending = parts.filter(part => !answers.has(part.id));
    if (pending.length) {
      const blank = pending.filter(part => !hasWork(part.id)).length;
      const lockOnly = marking === 'self' && scheme !== 'never';
      const ok = await openModal({
        title: lockOnly && scheme === 'after_submit' ? 'Lock your answers?' : 'Hand in homework?',
        body: html`<p>${lockOnly ? "Your answers will be locked and you can't change them. The mark scheme then opens so you can mark them." : "Your answers will be locked and you can't change them after this."}</p>
          ${blank ? html`<p><b>${plural(blank, 'question')} ${blank === 1 ? 'has' : 'have'} no answer.</b></p>` : ''}`,
        actions: [{ label: 'Keep working', cancel: true }, { label: lockOnly ? 'Lock answers' : 'Hand in', variant: 'primary', collect: () => true }],
      });
      if (!ok || disposed) return;
      freeze();
      try { for (const part of pending) await lock(part.id); void flushDrafts(); }
      catch (e) { busy = false; if (!disposed) { draw(); status(errorText(e)); } return; }
      busy = false;
    }
    const marks = {};
    if (marking === 'self') {
      for (const part of parts) {
        const raw = drafts.get(part.id)?.mark ?? answers.get(part.id)?.mark;
        if (raw === '' || raw == null || !Number.isInteger(Number(raw)) || Number(raw) < 0 || Number(raw) > part.maxMarks) {
          if (!disposed) {
            draw();
            status('Mark every answer against the mark scheme, then hand in.');
            element.querySelector(`[data-mark="${CSS.escape(part.id)}"]`)?.focus();
          }
          return;
        }
        marks[part.id] = Number(raw);
      }
    }
    freeze();
    try {
      const result = await adapter.submit({ p_homework_id: state.homework_id, p_marks: marking === 'self' ? marks : null });
      state.submitted_at = result.submitted_at;
      clearTimeout(draftTimer);
      await draftWrites.catch(() => {});
      if (api.cloudAccountId() === owner) await api.homeworkDraftClear(storageId).catch(() => {});
      accountDrafts.remove([accountKey]);
      for (const answer of listOf(result.answers)) answers.set(answer.question_id, { ...answers.get(answer.question_id), ...answer });
      if (!disposed) { draw(); toast('Homework handed in.'); }
      void captureHomeworkMistakes();
    } catch (e) { if (!disposed) { draw(); status(errorText(e)); } }
    finally { busy = false; }
  });
  return () => { paperPicker?.destroy(); clearInterval(clockTimer); disposeEditors(); stopDraftStatus(); if (!state.submitted_at) void flushDrafts().then(() => accountDrafts.flush()).catch(() => {}); disposed = true; };
}


export async function mountHomeworkResults(element, context) {
  context.setTitle('Homework results');
  try {
    const result = await (context.homeworkAdapter?.results || api.teacherHomeworkResults)({ p_homework_id: context.params.homeworkId });
    const personalised = Boolean(context.path?.startsWith('/teacher/personalised/'));
    const [klass, info, timing] = await Promise.all([api.teacherClass({ class_id: result.class_id }),
      api.teacherHomeworkManageInfo(result.homework_id || context.params.homeworkId, personalised).catch(() => null),
      api.homeworkTiming(context.params.homeworkId)]);
    const dueOf = row => extensionOf(info, row.student_id) || result.due_at;
    const baseLimit = Number(timing?.time_limit_minutes) || null;
    const limitFor = id => baseLimit ? pupilTimeLimit({ time_limit_minutes: baseLimit, extra_time_pct: timing?.extra?.[id] }) : null;
    const timeText = row => {
      const limit = limitFor(row.student_id);
      if (!limit) return '';
      const over = row.elapsed_seconds != null ? Math.ceil(row.elapsed_seconds / 60) - limit.minutes : 0;
      return ` Time limit ${fmtMinutes(limit.minutes)}${limit.pct ? ` (with ${limit.pct}% extra time)` : ''}${over > 0 ? `: ${fmtMinutes(over)} over.` : '.'}`;
    };
    const { marking, scheme } = settingsOf(result);
    const names = new Map(listOf(klass.members).map(member => [member.student_id, member.display_name]));
    const rows = listOf(result.students).map(row => ({
      ...row, elapsed_seconds: row.elapsed_seconds ?? homeworkElapsedSeconds(row),
    }));
    const lost = new Map();
    for (const row of rows.filter(row => row.submitted_at)) for (const answer of listOf(row.answers)) {
      if (!Number.isFinite(Number(answer.lost_marks)) || answer.mark == null) continue;
      for (const item of [...listOf(answer.topics).map(t => ({ ...t, kind: 'Topic' })), ...listOf(answer.spec_points).map(t => ({ ...t, kind: 'Specification point' }))]) {
        const key = `${item.kind}:${item.id}`;
        const entry = lost.get(key) || { ...item, marks: 0, teacher: 0, self: 0 };
        const amount = Number(answer.lost_marks) || 0;
        entry.marks += amount; entry[answer.source === 'teacher_marked' ? 'teacher' : 'self'] += amount; lost.set(key, entry);
      }
    }
    const losses = [...lost.values()].filter(item => item.marks > 0).sort((a, b) => b.marks - a.marks);
    const waiting = rows.filter(row => row.submitted_at && listOf(row.answers).some(a => a.mark == null)).length;
    const total = (row, key) => listOf(row.answers).reduce((sum, a) => sum + (Number(a[key]) || 0), 0);
    const byQuestion = Boolean(klass.mark_by_question) && !result.recipients && rows.some(row => row.submitted_at);
    const subject = klass.subject_id ? (await getSubjects().catch(() => [])).find(x => x.subject_id === klass.subject_id) || null : null;
    const { coverHeader } = await import('./terminal-book.js');
    const nameOf = row => names.get(row.student_id) || 'Pupil';
    const needsMark = row => row.submitted_at && listOf(row.answers).some(a => a.mark == null);
    const toMark = rows.filter(needsMark).sort((a, b) => nameOf(a).localeCompare(nameOf(b)));
    const answersLeft = toMark.reduce((n, row) => n + listOf(row.answers).filter(a => a.mark == null).length, 0);
    const reviewHref = row => context.homeworkAdapter?.reviewHref ? context.homeworkAdapter.reviewHref(row, result) : null;
    const scoreCell = row => {
      if (!row.submitted_at) return html`<span class="muted">–</span>`;
      const max = total(row, 'max_marks'), got = total(row, 'mark');
      if (needsMark(row)) return html`<span class="hr-tomark">${listOf(row.answers).filter(a => a.mark == null).length} to mark</span>${got ? html` <span class="small muted">(${got} so far)</span>` : ''}`;
      return html`<b>${got}</b><span class="small muted"> / ${max}</span>${listOf(row.answers).some(a => a.source === 'teacher_marked') ? '' : html` <span class="small muted">self-marked</span>`}`;
    };
    const statusOrder = row => needsMark(row) ? 0 : row.submitted_at ? 1 : row.started_at ? 2 : 3;
    const sorted = [...rows].sort((a, b) => statusOrder(a) - statusOrder(b) || nameOf(a).localeCompare(nameOf(b)));
    setHtml(element, html`<main class="stack stack--lg hr-page">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="#/teacher">Teacher terminal</a><span aria-hidden="true">/</span><a href="#/teacher/class/${encodeURIComponent(result.class_id)}">${klass.name}</a><span aria-hidden="true">/</span><span>${result.title}</span></nav>
      ${coverHeader(klass, subject)}
      <header class="stack hr-head"><h1>${result.title}</h1>${manageHead(info, listOf(klass.members).length)}
        <p class="small">Due ${dueText(result.due_at).replace(/^./, c => c.toLowerCase())} · ${markingLabel(marking)}${baseLimit ? ` · Time limit ${fmtMinutes(baseLimit)}, plus any extra time` : ''} · Mark scheme ${SCHEME_LABEL[scheme]}</p>
        ${result.instructions ? html`<p class="hw-instr">“${result.instructions}”</p>` : ''}</header>
      ${toMark.length ? html`<section class="card ruled hr-markcall"><i class="tape tape--c" aria-hidden="true"></i>
        <div><h2 class="card__title">${plural(toMark.length, 'pupil')} waiting for you to mark</h2>
          <p class="small">${plural(answersLeft, 'answer')} to mark: ${toMark.map(nameOf).join(', ')}.</p></div>
        <div class="row">${reviewHref(toMark[0]) ? html`<a class="btn btn--primary" href="${reviewHref(toMark[0])}">Start marking →</a>` : ''}
          ${byQuestion ? html`<a class="btn" href="#/teacher/mark/${encodeURIComponent(result.homework_id)}/1">Mark question by question</a>` : ''}</div>
      </section>` : rows.some(row => row.submitted_at) ? html`<p class="hr-done">${icon('check', { size: 16 })} Everything handed in so far is marked.</p>` : ''}
      <div data-chase></div>
      <section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Pupils</h2><button class="btn btn--sm" type="button" data-export>${icon('download', { size: 16 })}<span>Export to spreadsheet</span></button></div>
        ${sorted.length ? html`<div class="table-wrap"><table class="table table--compact hr-table">
          <thead><tr><th>Pupil</th><th>Status</th><th>Score</th><th><span class="sr-only">Action</span></th></tr></thead>
          <tbody>${sorted.map(row => html`<tr${needsMark(row) ? ' class="is-tomark"' : ''}>
            <td><b>${nameOf(row)}</b></td>
            <td>${homeworkStatus({ ...row, due_at: dueOf(row) })}${row.submitted_at ? html`<span class="small muted"> ${dueText(row.submitted_at).replace(/^./, c => c.toLowerCase())}</span>` : ''}
              ${row.submitted_at && row.elapsed_seconds != null ? html`<span class="small muted hr-time">Took ${Math.floor(row.elapsed_seconds / 60)} min ${Math.floor(row.elapsed_seconds % 60)} sec, including breaks.${timeText(row)}</span>` : ''}
              ${pupilExtras(info, { ...row, name: nameOf(row) })}</td>
            <td>${scoreCell(row)}</td>
            <td class="hr-act">${row.submitted_at && reviewHref(row) ? html`<a class="btn btn--sm ${needsMark(row) ? 'btn--primary' : ''}" href="${reviewHref(row)}">${needsMark(row) ? 'Mark' : 'Review'}</a>` : ''}</td>
          </tr>`)}</tbody></table></div>` : html`<p>No pupils assigned.</p>`}
      </section>
      <section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i><h2 class="card__title">Lost marks across marked work</h2>
        ${losses.length ? html`<ul class="hr-losses">${losses.map(item => html`<li>${item.kind}: <b>${item.label || item.id}</b>, ${plural(item.marks, 'lost mark')}${context.homeworkAdapter?.effectiveScores ? html` <span class="small muted">(${item.teacher} teacher marked, ${item.self} self-marked)</span>` : ''}</li>`)}</ul>` : html`<p class="muted">No lost marks to report yet.</p>`}</section>
    </main>`);
    void mountChaseList(element.querySelector('[data-chase]'), { homeworkId: result.homework_id || context.params.homeworkId,
      personalised: String(context.path || '').startsWith('/teacher/personalised/'), names, dueAt: result.due_at });
    const offExport = on(element, 'click', '[data-export]', async () => {
      const { exportHomework } = await import('../markbook-export.js');
      exportHomework({ result: { ...result, students: rows }, names, classId: result.class_id, homeworkKind: result.recipients ? 'personalised' : 'fixed' });
    });
    if (info) {
      const offs = wireManage(element, { info, members: listOf(klass.members), personalised,
        after: kind => kind === 'delete' ? context.navigate(`/teacher/class/${encodeURIComponent(result.class_id)}`) : context.refresh() });
      return () => { offExport(); offs.forEach(off => off()); };
    }
    return offExport;
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); }
}
