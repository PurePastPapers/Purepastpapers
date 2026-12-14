// The mistake log in the browser: finds new low marks after every save, asks the student
// (in a box they cannot close) what went wrong, and shows their open mistakes on later
// attempts. Rules live in js/engine/mistakes.js. Only accounts on the 'mistakes' preview list
// (ppp_preview_private.member) see any of it; everyone else gets nothing, not even a request.
//
// Views only render mistakeSlot(question) next to a question. The slot fills itself.

import { $$, html, on, setHtml } from '../core/dom.js';
import * as api from '../data/api.js';
import { getBundle } from '../data/content-repository.js';
import { NOTE_MAX, attemptRecord, mistakeChanges, mistakesForQuestion, noteProblem } from '../engine/mistakes.js';
import { questionRef, questionSnippet } from './question-view.js';
import { openModal, toast } from './ui.js';

const FEATURE = 'mistakes';
const PER_BOX = 5;

let enabled = null; // { owner, promise }
let queue = Promise.resolve();
let prompting = false;
let started = false;

const progressOrNull = () => { try { return api.getProgress(); } catch { return null; } };

/** True only for a signed-in cloud account on the preview list. Cached per account. */
export function mistakesEnabled() {
  const owner = api.cloudAccountId();
  if (!owner) return Promise.resolve(false);
  if (enabled?.owner !== owner) enabled = { owner, promise: api.previewFeature(FEATURE).catch(() => false) };
  return enabled.promise;
}

async function specPointsOf(entry) {
  try {
    const question = (await getBundle(entry.subject_id)).questionsById.get(entry.question_id);
    return [...new Set([...(question?.primary_spec_points || []), ...(question?.crossover_spec_points || [])])];
  } catch { return []; }
}

async function capture(records) {
  if (!await mistakesEnabled()) return;
  const progress = progressOrNull();
  if (!progress) return;
  const since = progress.preferences?.mistakesSince;
  if (!since) {
    // Start the log now: earlier marks are history, not mistakes to write up.
    await api.setPreference('mistakesSince', new Date().toISOString());
    return;
  }
  const { add, drop } = mistakeChanges(records, progress.mistakes || [], since);
  if (add.length || drop.length) {
    for (const entry of add) entry.spec_points = await specPointsOf(entry);
    await api.updateMistakes(list => [
      ...list.filter(entry => !drop.includes(entry.mistake_id)),
      ...add.filter(entry => !list.some(existing => existing.source_id === entry.source_id)),
    ]);
  }
  void promptPending();
}

/**
 * Check marked records for new mistakes. Progress attempts are checked after every save on
 * their own; Examki reviews and homework marks live elsewhere, so their views call this.
 */
export function captureMistakes(records) {
  queue = queue.then(() => capture(records)).catch(error => console.warn(error));
  return queue;
}

const progressRecords = () => (progressOrNull()?.question_attempts || []).map(attemptRecord);

let homeworkCheckedAt = 0;
/** Marked homework answers (the pupil's own or the teacher's) as mistake records. */
export async function captureHomeworkMistakes({ force = true } = {}) {
  if (!force && Date.now() - homeworkCheckedAt < 30_000) return;
  if (!await mistakesEnabled() || typeof api.studentHomeworkRecords !== 'function') return;
  homeworkCheckedAt = Date.now();
  const records = await api.studentHomeworkRecords();
  await captureMistakes((records || []).map(record => ({
    source_id: `homework:${record.homework_id}:${record.question_id}`, source: 'homework',
    question_id: record.question_id, subject_id: record.subject_id, marks_awarded: record.marks_awarded,
    max_marks: record.max_marks, timestamp: record.timestamp,
  })));
}

async function describe(entry) {
  try {
    const bundle = await getBundle(entry.subject_id);
    const question = bundle.questionsById.get(entry.question_id);
    if (question) return { ref: questionRef(question, bundle.papersById), snippet: questionSnippet(question, 140), question, bundle };
  } catch { /* shown without its reference */ }
  return { ref: 'A question', snippet: '', question: null, bundle: null };
}

const SOURCE_LABEL = { practice: 'Practice', test: 'Test', homework: 'Homework', examki: 'Examki' };

/** AI "Next time" lines from the attempt, when there were any, as prompts. */
function hintsFor(entry) {
  const attempt = (progressOrNull()?.question_attempts || []).find(item => item.attempt_id === entry.source_id);
  return attempt?.ai_feedback?.missing?.slice(0, 3) || [];
}

/** Ask for every unwritten mistake, a few per box, until none are left. Cannot be skipped. */
export async function promptPending() {
  if (prompting || !await mistakesEnabled()) return;
  prompting = true;
  try {
    for (;;) {
      const pending = (progressOrNull()?.mistakes || []).filter(entry => entry.status === 'pending');
      if (!pending.length) return;
      const batch = pending.slice(0, PER_BOX);
      const described = await Promise.all(batch.map(describe));
      const answers = await openModal({
        title: batch.length === 1 ? 'What went wrong?' : `What went wrong? (${pending.length} to write)`,
        required: true,
        wide: true,
        body: html`<p class="small muted">You scored under 75% on ${batch.length === 1 ? 'this question' : 'these questions'}. Write what you did wrong, so it shows up next time you try ${batch.length === 1 ? 'it' : 'them'}. You can see all of these in your Data Hub under Mistakes.</p>
          <ol class="mistake-form">${batch.map((entry, index) => {
            const info = described[index];
            const hints = hintsFor(entry);
            return html`<li class="mistake-form__item">
              <p class="mistake-form__head"><b>${info.ref}</b> <span class="small muted">· ${entry.marks_awarded}/${entry.max_marks} · ${SOURCE_LABEL[entry.source] || ''}</span></p>
              ${info.snippet ? html`<p class="small muted mistake-form__snippet">${info.snippet}</p>` : ''}
              ${hints.length ? html`<div class="ai-fb ai-fb--next mistake-form__hints"><h4 class="ai-fb__title">AI said next time:</h4><ul>${hints.map(line => html`<li>${line}</li>`)}</ul></div>` : ''}
              <label class="mistake-form__label" for="mistake-note-${index}">What did you do wrong?</label>
              <textarea id="mistake-note-${index}" class="input mistake-form__note" rows="3" maxlength="${NOTE_MAX}" data-mistake-note="${entry.mistake_id}" placeholder="e.g. Forgot the constant of integration"></textarea>
              <label class="mistake-form__wider small"><input type="checkbox" data-mistake-wider="${entry.mistake_id}"> This could happen on other questions with the same spec point</label>
            </li>`;
          })}</ol>`,
        onOpen: dialog => dialog.querySelector('textarea')?.focus(),
        actions: [{
          label: 'Save',
          variant: 'primary',
          validate: dialog => {
            for (const area of dialog.querySelectorAll('[data-mistake-note]')) {
              const problem = noteProblem(area.value);
              if (problem) { area.focus(); return problem; }
            }
            return null;
          },
          collect: dialog => Object.fromEntries([...dialog.querySelectorAll('[data-mistake-note]')].map(area => [area.dataset.mistakeNote, {
            note: area.value.trim(),
            wider: dialog.querySelector(`[data-mistake-wider="${CSS.escape(area.dataset.mistakeNote)}"]`)?.checked === true,
          }])),
        }],
      });
      if (!answers) return; // the account changed or the dialog was torn down; asked again on the next save
      const now = new Date().toISOString();
      try {
        await api.updateMistakes(list => {
          for (const entry of list) {
            const answer = answers[entry.mistake_id];
            if (!answer || entry.status !== 'pending') continue;
            Object.assign(entry, { note: answer.note, wider: answer.wider, status: 'open', written_at: now });
          }
        });
      } catch (error) {
        toast(error?.message || 'Could not save. It will be asked again.', { type: 'error' });
        return;
      }
      toast(batch.length === 1 ? 'Mistake saved.' : `${batch.length} mistakes saved.`, { type: 'success' });
      refreshSlots();
    }
  } finally {
    prompting = false;
  }
}

// ── on the question: open mistakes for this question and related ones ──

/** Place where a view wants the student's open mistakes for a question. Empty unless enabled. */
export function mistakeSlot(question) {
  if (!question?.question_id) return '';
  const points = [...(question.primary_spec_points || []), ...(question.crossover_spec_points || [])];
  return html`<div class="mistake-slot" data-mistakes-for="${question.question_id}" data-mistakes-spec="${points.join(' ')}" hidden></div>`;
}

const recentAgain = entry => entry.again_at && Date.now() - Date.parse(entry.again_at) < 30 * 60 * 1000;

function slotHtml(same, related, questionId) {
  return html`<section class="mistake-panel" aria-label="Your mistakes">
    ${same.length ? html`<h4 class="mistake-panel__title">Last time on this question</h4>
      <ul class="mistake-panel__list">${same.map(entry => html`<li class="mistake-panel__item">
        <p class="mistake-panel__note">${entry.note}</p>
        <p class="small muted">${entry.marks_awarded}/${entry.max_marks}${entry.repeats ? ` · made again ${entry.repeats} time${entry.repeats === 1 ? '' : 's'}` : ''}</p>
        <div class="row row--tight">
          <button type="button" class="btn btn--sm btn--primary" data-mistake-fixed="${entry.mistake_id}" data-question="${questionId}">I fixed this</button>
          ${recentAgain(entry) ? html`<span class="small muted">Logged as made again</span>` : html`<button type="button" class="btn btn--sm" data-mistake-again="${entry.mistake_id}">Made it again</button>`}
        </div>
      </li>`)}</ul>` : ''}
    ${related.length ? html`<h4 class="mistake-panel__title">From a similar question (same spec point)</h4>
      <ul class="mistake-panel__list">${related.map(entry => html`<li class="mistake-panel__item mistake-panel__item--related">
        <p class="mistake-panel__note">${entry.note}</p>
        <button type="button" class="btn btn--sm btn--ghost" data-mistake-irrelevant="${entry.mistake_id}" data-question="${questionId}">Not relevant here</button>
      </li>`)}</ul>` : ''}
  </section>`;
}

async function fillSlot(slot) {
  if (!await mistakesEnabled()) return;
  const log = progressOrNull()?.mistakes || [];
  const questionId = slot.dataset.mistakesFor;
  const { same, related } = mistakesForQuestion(log, questionId, (slot.dataset.mistakesSpec || '').split(' ').filter(Boolean));
  slot.dataset.filled = '1';
  if (!same.length && !related.length) { slot.hidden = true; setHtml(slot, ''); return; }
  setHtml(slot, slotHtml(same, related, questionId));
  slot.hidden = false;
}

export function refreshSlots(root = document) {
  for (const slot of $$('[data-mistakes-for]', root)) void fillSlot(slot);
}

async function act(id, change, message) {
  try {
    await api.updateMistakes(list => {
      const entry = list.find(item => item.mistake_id === id);
      if (entry && entry.status === 'open') change(entry);
    });
    if (message) toast(message, { type: 'success' });
  } catch (error) {
    toast(error?.message || 'Could not save that. Try again.', { type: 'error' });
  }
  refreshSlots();
}

/** Start once after the app loads: watch saves, fill slots, handle the panel buttons. */
export function startMistakeLog() {
  if (started || typeof document === 'undefined') return;
  started = true;
  api.events.on('saved', () => captureMistakes(progressRecords()));
  api.events.on('auth', () => { enabled = null; captureMistakes(progressRecords()); void captureHomeworkMistakes(); });
  // A teacher can mark homework later, so look again when the pupil opens homework or the Data Hub.
  window.addEventListener('hashchange', () => {
    if (/^#\/(homework|hub)(\/|\?|$)/.test(location.hash)) void captureHomeworkMistakes({ force: false });
  });
  api.events.on('mistakes', () => refreshSlots());
  new MutationObserver(() => {
    for (const slot of $$('[data-mistakes-for]:not([data-filled])')) void fillSlot(slot);
  }).observe(document.body, { childList: true, subtree: true });
  on(document.body, 'click', '[data-mistake-fixed]', (event, button) => act(button.dataset.mistakeFixed, entry => {
    Object.assign(entry, { status: 'fixed', fixed_at: new Date().toISOString(), fixed_on: button.dataset.question });
  }, 'Nice. Moved to Fixed.'));
  on(document.body, 'click', '[data-mistake-again]', (event, button) => act(button.dataset.mistakeAgain, entry => {
    entry.repeats = (entry.repeats || 0) + 1;
    entry.again_at = new Date().toISOString();
  }, 'Logged. It stays until you fix it.'));
  on(document.body, 'click', '[data-mistake-irrelevant]', (event, button) => act(button.dataset.mistakeIrrelevant, entry => {
    entry.not_relevant = [...new Set([...(entry.not_relevant || []), button.dataset.question])];
  }, 'Hidden for this question.'));
  on(document.body, 'click', '[data-mistakes-write]', () => promptPending());
  // Anything left unwritten from last time is asked for straight away.
  void mistakesEnabled().then(allowed => {
    if (!allowed) return;
    captureMistakes(progressRecords());
    void captureHomeworkMistakes();
  });
}
