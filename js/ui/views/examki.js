// Examki reviews the pupil’s own past-paper mistakes.
import { isEnabled } from '../../config/phases.js';
import { $, $$, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { plural, startOfDay, uid } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { specIndex } from '../../data/content-repository.js';
import * as examki from '../../data/examki.js';
import { loadReportIndex, reportFold } from '../../data/examiner-reports.js';
import { evidenceHolds } from '../../data/ai-marking-evidence.js?v=synergy-review-1';
import { partRange } from '../../engine/linked-parts.js';
import { orderExamkiQueue, selectExamkiQuestion } from '../../examki/queue.js?v=examki-2';
import { QUOTA, QUOTA_CHOICES, normaliseDailyQuestions, quotaState, withinQuota } from '../../examki/quota.js?v=examki-quota-1';
import { bindExamkiAi } from '../examki-ai.js?v=examki-reviews';
import { bindMemoryTabs, defaultMemorySubject, drawMemoryCharts, memoryModel, memorySection } from '../examki-memory.js?v=memory-3';
import { bindInkPreviews, inkPreview } from '../ink-preview.js';
import { createSessionInk } from '../session-ink.js?v=ipad-panel-2';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { linkedIntro, linkedPartBody, linkedPartLabel, linkedRef, markSchemeBody, marksPill, questionBody, questionRef } from '../question-view.js';
import { loadStudent } from '../student.js';
import { scStyle, tintPage } from '../subject-colours.js';
import { banner, emptyState, loadingBlock, openModal, pageHead, subjectName } from '../ui.js';
import { zoomButton } from '../zoom.js';

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

function dueMessage(value) {
  const when = value == null ? null : new Date(value);
  return when && Number.isFinite(+when) ? html`<time datetime="${when.toISOString()}">${dateFormat.format(when)}</time>` : '';
}

export async function mount(element, context) {
  const owner = api.cloudAccountId();
  let viewActive = true;
  const current = () => viewActive && element.isConnected && Boolean(owner) && api.cloudAccountId() === owner;
  const [allowed, completionAllowed] = await Promise.all([
    examki.examkiAccess(),
    isEnabled('completion') || api.previewFeature('completion'),
  ]);
  if (!allowed) {
    if (!element.isConnected) return;
    context.setTitle('Page not found');
    setHtml(element, html`${pageHead({ title: 'Page not found' })}
      <p><a class="btn" href="${links.complete()}">Back to 100%</a></p>`);
    return;
  }
  if (!current()) return;

  const study = context.options?.mode === 'study';
  const askedSubject = typeof context.query?.subject === 'string' && context.query.subject ? context.query.subject : null;
  let focusId = null;
  context.setTitle(study ? 'Examki study' : 'Examki');
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = new URL('../../../css/examki.css?v=examki-quota-2-memory-1', import.meta.url).href;
  document.head.append(stylesheet);

  let model;
  let question;
  let result;
  let submission;
  let reviewTimer;
  let stage = 'loading';
  let settingBusy = false;
  const session = [];
  let draft;
  let ink;
  let stopAi;
  let helpDialog;
  let stopMemory = null;
  // The subject shown in "How well you remember it", and a question id for its own curve (null: subject average).
  let memorySubject = null;
  let memoryView = null;
  const reviewsKey = 'ppp:examki-reviews:' + owner;
  const moreKey = 'ppp:examki-more:' + owner;
  const today = () => new Date(startOfDay(Date.now())).toDateString();

  // Today's reviews from this device, used only when the server sends no review history.
  function localReviews() {
    try {
      const saved = JSON.parse(localStorage.getItem(reviewsKey));
      return saved?.day === today() && Array.isArray(saved.reviews) ? saved.reviews : [];
    } catch { return []; }
  }
  function noteReview(review) {
    try { localStorage.setItem(reviewsKey, JSON.stringify({ day: today(), reviews: [...localReviews(), review] })); } catch {}
  }
  function moreToday() {
    try {
      const saved = JSON.parse(localStorage.getItem(moreKey));
      return saved?.day === today() && Number.isInteger(saved.more) ? saved.more : 0;
    } catch { return 0; }
  }

  async function loadModel() {
    const queue = await examki.getQueue(owner);
    if (!current()) return null;
    const cards = Array.isArray(queue?.cards) ? queue.cards : [];
    const progress = api.getProgress();
    const subjectIds = [...new Set([...(progress.enrolled_subjects || []), ...cards.map(card => card.subject_id).filter(Boolean)])];
    const { bundles } = await loadStudent(subjectIds);
    const asOf = Date.parse(queue?.as_of);
    const now = Number.isFinite(asOf) ? asOf : Date.now();
    focusId = askedSubject && subjectIds.includes(askedSubject) ? askedSubject : null;
    const inScope = card => !focusId || card.subject_id === focusId;
    const latest = new Map();
    for (const card of cards.filter(inScope)) {
      if (card.question_id && (!latest.has(card.question_id) || latest.get(card.question_id).revision <= card.revision)) {
        latest.set(card.question_id, card);
      }
    }
    const due = [];
    const unavailableCards = [];
    for (const card of orderExamkiQueue([...latest.values()], { now })) {
      const selection = selectExamkiQuestion(card.question_id, bundles.get(card.subject_id), { holds: evidenceHolds, maxMarks: card.max_marks });
      if (selection) due.push({ ...card, card, selection });
      else unavailableCards.push(card);
    }
    // The daily goal counts every subject, so a subject session spends the same goal.
    const serverReviews = Array.isArray(queue?.reviews);
    const dailyQuestions = normaliseDailyQuestions(progress.preferences?.examki?.dailyQuestions);
    const quota = quotaState({ reviews: serverReviews ? queue.reviews : localReviews(), since: startOfDay(Date.now()),
      now: Date.now(), dailyQuestions, more: moreToday() });
    const items = withinQuota(due, quota);
    const subjects = [...bundles].filter(([, bundle]) => bundle?.subject)
      .sort(([, a], [, b]) => subjectName(a.subject).localeCompare(subjectName(b.subject)));
    const nextDue = [...latest.values()].map(card => Date.parse(card.due_at))
      .filter(due => due > now).sort((a, b) => a - b)[0];
    const hasMarked = progress.question_attempts.some(attempt => !focusId || attempt.subject_id === focusId)
      || progress.paper_attempts.some(attempt => !focusId || attempt.subject_id === focusId);
    return { queue, bundles, subjects, items, due, quota, dailyQuestions, serverReviews, unavailableCards, nextDue, now, hasMarked };
  }

  function presentItem(next) {
    const { selection } = next;
    const bundle = model.bundles.get(next.subject_id);
    const { target, parts } = selection;
    const linked = parts.length > 1
      ? { ...target, parts, part_label: partRange(parts, false), linked_group: { contiguous: false } }
      : null;
    return {
      item: next, target, parts, linked, bundle, paper: selection.paper,
      reference: linked ? linkedRef(linked, bundle.papersById) : questionRef(target, bundle.papersById),
      tags: [...new Set([...(target.primary_spec_points || []), ...(target.crossover_spec_points || [])])]
        .map((id) => specIndex.get(id)).filter(Boolean)
        .map(({ code, title }) => [code, title].filter(Boolean).join(' ')),
    };
  }

  function dailyGoal() {
    if (!model) return '';
    const choices = [...new Set([...QUOTA_CHOICES, model.dailyQuestions])].sort((a, b) => a - b);
    return html`<details class="examki__settings card" data-goal-settings>
      <summary><strong>Daily goal</strong><span class="muted">${plural(model.dailyQuestions, 'question')} a day</span></summary>
      <form data-goal-form class="stack stack--sm">
        <label class="field"><span class="field__label">Questions a day</span>
          <select class="select" name="questions">${choices.map(value => html`<option value="${value}" ${value === model.dailyQuestions ? 'selected' : ''}>${value}</option>`)}</select>
        </label>
        <p class="small muted">Each question counts once a day, however many times you retry it.</p>
        <div class="row"><button type="submit" class="btn btn--sm">Save goal</button><span class="small" role="status" data-goal-status></span></div>
      </form>
    </details>`;
  }

  function retention() {
    if (!model) return '';
    const percent = model.queue.retention;
    return html`<details class="examki__settings card">
      <summary><strong>Review settings</strong><span class="muted" data-retention-label>${percent}% target retention</span></summary>
      <form data-retention-form class="stack stack--sm">
        <label class="field" for="examki-retention">
          <span class="field__label">Target retention <output for="examki-retention" data-retention-output>${percent}%</output></span>
          <input id="examki-retention" data-retention type="range" min="60" max="90" step="1" value="${percent}" aria-describedby="examki-retention-help" />
        </label>
        <p id="examki-retention-help" class="small muted">A higher target brings questions back sooner. This setting is for Examki.</p>
        <div class="examki__range-labels small muted" aria-hidden="true"><span>60%</span><span>90%</span></div>
        <div class="row"><button type="submit" class="btn btn--sm" disabled>Save setting</button><span class="small" role="status" data-retention-status></span></div>
      </form>
    </details>`;
  }


  const helpKey = 'ppp:examki-help:' + owner;

  function seenHelp() {
    if (api.getProgress().preferences?.examkiWalkthroughSeen === true) return true;
    try { return localStorage.getItem(helpKey) === '1'; } catch { return false; }
  }

  async function showHelp() {
    if (!current() || helpDialog) return;
    const trigger = document.activeElement;
    const closed = openModal({
      title: 'How Examki works',
      body: html`<ol class="stack stack--sm">
        <li>Do and mark a question in Practice or Build a Test.</li>
        <li>If you drop marks, Examki adds that question to your reviews.</li>
        <li>Retry missed answers when they return in a few minutes. Once you earn full marks unaided, review the question again on its next due date.</li>
        <li>Each day, work through your goal of questions. A retried question counts once. Change the goal under Daily goal.</li>
      </ol>`,
      actions: [{ label: 'Got it', value: true, variant: 'primary' }],
      onOpen(dialog) {
        helpDialog = dialog;
        $('.modal__foot button', dialog)?.setAttribute('autofocus', '');
      },
    });
    const dialog = helpDialog;
    $('.modal__foot button', dialog)?.focus({ preventScroll: true });
    requestAnimationFrame(() => {
      if (dialog.open && !dialog.contains(document.activeElement)) {
        $('.modal__foot button', dialog)?.focus({ preventScroll: true });
      }
    });
    await closed;
    helpDialog = null;
    if (!current()) return;
    if (trigger && trigger !== document.body && element.contains(trigger)) trigger.focus();
    if (seenHelp()) return;
    try { localStorage.setItem(helpKey, '1'); } catch {}
    await api.setPreference('examkiWalkthroughSeen', true).catch(() => {});
  }

  function noReviews() {
    if (model.nextDue) return nextDue();
    if (model.unavailableCards.length) return '';
    return html`<p>${model.hasMarked
      ? 'You have no missed questions to review. Examki will add a question when you next drop marks.'
      : 'Mark your first eligible past-paper question in Practice. Questions you miss will appear here.'}</p>
      <p><a class="btn btn--sm" href="${links.practice()}">Go to Practice</a></p>`;
  }

  function nextDue() {
    return model.nextDue ? html`<p class="small muted">Next review ${dueMessage(model.nextDue)}.</p>` : '';
  }

  function subjectTabs() {
    if (model.subjects.length < 2) return '';
    return html`<nav class="examki-tabs" aria-label="Examki by subject"><ul>
      <li><a href="${links.examki()}" aria-current="${focusId ? 'false' : 'page'}">All subjects</a></li>
      ${model.subjects.map(([id, { subject }]) => html`<li style="${scStyle(subject)}"><a href="${links.examki(id)}"
        aria-current="${focusId === id ? 'page' : 'false'}"><span class="examki-tabs__dot" aria-hidden="true"></span>${subjectName(subject)}</a></li>`)}
    </ul></nav>`;
  }

  function goalLine() {
    const { goal, done } = model.quota;
    return html`<div class="examki-goal">
      <p class="small"><strong>${Math.min(done, goal)} of ${plural(goal, 'question')}</strong> today</p>
      <progress class="examki-goal__bar" max="${goal}" value="${Math.min(done, goal)}" aria-label="Questions reviewed today"></progress>
    </div>`;
  }

  function goalMet() {
    const waiting = model.due.length - model.items.length;
    return html`<p>Daily goal done.${waiting ? ` ${plural(waiting, 'more review is', 'more reviews are')} due, and will wait for tomorrow.` : ''}</p>
      ${waiting ? html`<p><button type="button" class="btn btn--sm" data-more>Do ${QUOTA.more} more</button></p>` : ''}`;
  }

  function home() {
    const met = model.quota.met && !model.items.length;
    return html`${subjectTabs()}<section class="card examki-today" aria-labelledby="examki-today-title">
      <div class="examki-today__body">
        <h2 id="examki-today-title">Due reviews</h2>
        ${model.due.length || model.quota.done ? goalLine() : ''}
        ${met ? goalMet() : html`<p>${model.items.length ? `${plural(model.items.length, 'review')} ready.` : 'No reviews due.'}</p>
        ${model.items.length ? html`<a class="btn btn--primary" href="${links.examkiStudy(focusId)}" data-start>Start reviews</a>` : noReviews()}`}
      </div>
    </section>
    ${memoryCard()}`;
  }

  function memoryCard() {
    if (!model) return '';
    model.memory ??= memoryModel({
      subjects: model.subjects.map(([subjectId, bundle]) => ({ subjectId, bundle })),
      cards: Array.isArray(model.queue?.cards) ? model.queue.cards : [],
      reviews: Array.isArray(model.queue?.reviews) ? model.queue.reviews : [],
      now: model.now,
    });
    // A subject tab shows only that subject, with no picker of its own.
    memorySubject = defaultMemorySubject(model.memory, focusId || memorySubject);
    return memorySection(model.memory, memorySubject, model.queue.retention, { fixed: Boolean(focusId), view: memoryView, labelOf: memoryLabel });
  }

  // A question's paper reference, never its topic, so the picker cues nothing.
  function memoryLabel(questionId) {
    for (const bundle of model.bundles.values()) {
      const entry = bundle.questionsById.get(questionId);
      if (entry) return questionRef(entry, bundle.papersById);
    }
    return 'A question';
  }

  // Charts and pickers for the memory section. Switching redraws only that section.
  function drawMemory() {
    const section = $('[data-memory]', element);
    if (!section) return;
    stopMemory = drawMemoryCharts(section, model.memory, memorySubject, model.queue.retention, memoryView);
    const redraw = (selector) => {
      stopMemory?.();
      const holder = document.createElement('div');
      holder.innerHTML = String(memoryCard());
      const replacement = holder.firstElementChild;
      section.replaceWith(replacement);
      drawMemory();
      $(selector, replacement)?.focus();
    };
    bindMemoryTabs(section, (subjectId) => {
      memorySubject = subjectId;
      memoryView = null;
      redraw(`[data-memory-subject="${CSS.escape(subjectId)}"]`);
    }, (questionId) => {
      memoryView = questionId;
      redraw('[data-memory-question]');
    });
  }

  function studyBar() {
    const focus = focusId ? model?.bundles.get(focusId)?.subject : null;
    const dots = session.length ? html`<ol class="examki-dots" aria-label="This session: ${session.filter(Boolean).length} with full marks out of ${session.length} reviews">
      ${session.slice(-12).map(full => html`<li data-full="${String(full)}"></li>`)}</ol>` : '';
    return html`<header class="examki-studybar">
      <a class="btn btn--sm btn--ghost" href="${links.examki(focusId)}" data-exit>Exit</a>
      ${focus ? html`<span class="examki-focus small" style="${scStyle(focus)}">${subjectName(focus)} only</span>` : ''}
      ${model ? html`<span class="small examki-studybar__progress">${plural(Math.max(0, model.items.length - (stage === 'result' ? 1 : 0)), 'review')} due</span>` : ''}
      ${dots}
    </header>`;
  }

  function emptyContent() {
    const focus = focusId ? model.bundles.get(focusId)?.subject : null;
    const met = model.quota.met && model.due.length > 0;
    return html`<section class="card examki__empty" tabindex="-1" data-empty>${emptyState({
      iconName: 'check', title: met ? 'Done for today' : 'No reviews due',
      text: html`${session.length ? html`<p>${session.filter(Boolean).length} of ${plural(session.length, 'review')} earned full marks unaided.</p>` : ''}
        ${met ? goalMet() : noReviews()}
        ${focus ? html`<p><a href="${links.examkiStudy()}">Study all subjects</a></p>` : ''}`,
      action: html`<div class="row row--wrap examki__empty-actions"><button type="button" class="btn" data-next>Check for reviews</button>
        <a class="btn btn--ghost" href="${links.examki(focusId)}">Back to Examki</a></div>`,
    })}</section>`;
  }

  function draw(focus = false) {
    if (!current()) return;
    stopMemory?.();
    stopMemory = null;
    ink?.beforeRender();
    const content = stage === 'loading' ? loadingBlock('Loading reviews…')
      : stage === 'error' ? banner(html`Examki could not load your reviews. <button type="button" class="btn btn--sm" data-next>Try again</button>`, { type: 'error' })
        : study ? (question ? questionCard() : emptyContent()) : home();
    const held = model?.unavailableCards.length;
    const notice = held ? banner(`${plural(held, 'question')} could not be opened. Your review history is kept.`, { type: 'warn' })
      : model && askedSubject && !focusId ? banner('That subject is unavailable. Showing all subjects.', { type: 'info' }) : '';
    if (study) {
      tintPage(focusId ? model?.bundles.get(focusId)?.subject : null);
      setHtml(element, html`<div class="examki examki--study stack">${studyBar()}${notice}${content}</div>`);
      if (stage === 'answer') ink.afterRender();
      else if (question) {
        bindInkPreviews(element);
        void renderReports();
      }
      if (focus) ($('#examki-step, [data-empty]', element) || $('[data-exit]', element))?.focus();
    } else {
      const subject = focusId ? model?.bundles.get(focusId)?.subject : null;
      tintPage(subject || null);
      setHtml(element, html`${pageHead({
        title: subject ? 'Examki · ' + subjectName(subject) : 'Examki',
        sub: 'Review past-paper questions where you dropped marks.',
        crumbs: [{ label: 'Home', href: links.home() }, { label: '100%', href: completionAllowed ? links.complete() : undefined }, { label: 'Examki' }],
      })}<div class="examki stack">${notice}${content}${stage === 'home' ? dailyGoal() : ''}${retention()}
        <p><button type="button" class="linkbtn" data-examki-help>How it works</button></p></div>`);
      if (stage === 'home') drawMemory();
      if (focus) $('h1', element)?.focus();
    }
  }

  async function next(focus = true) {
    if (!current() || settingBusy || stage === 'loading' && model !== undefined) return;
    clearTimeout(reviewTimer);
    question = result = submission = null;
    stopAi?.();
    ink?.destroy();
    stopAi = ink = draft = null;
    stage = 'loading';
    model = null;
    draw();
    try {
      model = await loadModel();
      if (!model || !current()) return;
      const item = study && model.items[0];
      question = item ? presentItem(item) : null;
      if (question) restoreDraft();
      stage = study ? (question ? 'answer' : 'empty') : 'home';
      const delay = model.nextDue - model.now;
      if (stage === 'empty' && delay < 2_147_000_000) reviewTimer = setTimeout(() => next(false), delay + 500);
    } catch (error) {
      console.warn(error);
      stage = 'error';
    }
    draw(focus);
  }

  function persistDraft(value) {
    try { localStorage.setItem(value.key, JSON.stringify(value)); } catch {
      // The standard handwriting repository still retains the ink if localStorage is unavailable.
    }
  }

  function restoreDraft() {
    const { question_id: id, revision } = question.item.card;
    const key = 'ppp:examki-draft:' + owner + ':' + id + ':' + revision;
    let saved;
    try { saved = JSON.parse(localStorage.getItem(key)); } catch {}
    const question_ids = question.parts.map(part => part.question_id);
    const allowedParts = new Set(question_ids);
    const currentParts = data => Object.fromEntries(Object.entries(data || {}).filter(([part]) => allowedParts.has(part)));
    const state = {
      key, question_ids,
      session_id: saved?.session_id || uid('examki'),
      attempt_ids: Object.fromEntries(question_ids.map(part => [part, saved?.attempt_ids?.[part] || uid('examki')])),
      answers: currentParts(saved?.answers),
      ink_answers: currentParts(saved?.ink_answers),
      ink_open: currentParts(saved?.ink_open),
    };
    draft = state;
    persistDraft(state);
    ink = createSessionInk(element, state, { onChange: () => persistDraft(state) });
  }

  async function renderReports() {
    const showing = question;
    if (!showing) return;
    const index = await loadReportIndex();
    if (!current() || question !== showing || !['mark', 'result'].includes(stage)) return;
    for (const target of $$('[data-examki-report]', element)) {
      const part = showing.parts.find(entry => entry.question_id === target.dataset.examkiReport);
      const report = part && reportFold({ key: draft.session_id + ':' + part.question_id, units: [part], paper: showing.paper });
      if (report && target.firstElementChild?.matches('details')) continue;
      setHtml(target, report || (index.failed
        ? html`<button type="button" class="btn btn--sm" data-examki-report-retry>Retry loading examiner’s report</button>`
        : html`<p class="small muted">Examiner’s report unavailable for this paper.</p>`));
    }
  }

  function partBlock(part, index) {
    const id = part.question_id;
    const answer = draft.answers[id];
    const label = question.linked ? `Part ${linkedPartLabel(part, question.linked)}` : 'Question';
    const answerLabel = question.linked ? `Your answer for ${label.toLowerCase()} (optional)` : 'Your answer (optional)';
    return html`<section class="examki__part qsplit" aria-label="${label}">
      <div class="qsplit__main stack stack--sm">
        <div data-zoom-src="${label}" class="stack stack--sm">
          <div class="row row--between"><h3 class="card__title">${label}</h3>${zoomButton(label)}</div>
          <div data-zoom-body>${question.linked ? linkedPartBody(part, question.linked) : questionBody(part)}</div>
        </div>
        ${stage === 'answer' ? '' : html`<div class="examki__scheme stack stack--sm" data-zoom-src="Mark scheme">
          <div class="row row--between"><h3 class="card__title">Official mark scheme</h3>${zoomButton('mark scheme')}</div>
          <div data-zoom-body>${markSchemeBody(part, { wholeQuestion: false })}</div>
          <div data-examki-report="${id}"></div>
        </div>`}
      </div>
      <div class="qsplit__side stack stack--sm">
        ${stage === 'answer' ? html`${ink.controls(id)}<label class="field">
          <span class="field__label">${answerLabel}</span>
          <textarea class="textarea" rows="5" data-answer="${id}" spellcheck="false" placeholder="Type here or work on paper">${answer}</textarea>
        </label>` : html`${answer?.trim() ? html`<div><span class="field__label">${answerLabel}</span><p class="examki__answer">${answer}</p></div>` : ''}
          ${inkPreview(draft.ink_answers?.[id], id)}
          ${stage === 'mark' ? html`<div data-examki-ai="${id}"></div>` : ''}
          ${stage === 'result' ? html`<p><strong>${submission.marks[index]}/${part.marks}</strong> marks awarded</p>` : markPicker({
            id: `examki-mark-${index}`, attr: 'examki-mark', max: part.marks, value: submission?.marks[index],
          })}`}
      </div>
    </section>`;
  }

  function questionCard() {
    const subject = question.bundle?.subject;
    return html`<section class="card examki__review" aria-labelledby="examki-step">
      <header class="examki__question-head" ${stage === 'result' ? html`data-tone="${result.rating.toLowerCase()}"` : ''}>
        <div>
          <p class="examki__meta small"><span class="badge examki__kind" data-kind="review">Review</span>
            <span class="muted">${subject ? subjectName(subject) : ''} · ${question.reference}</span></p>
          <h2 id="examki-step" tabindex="-1">${stage === 'result' ? result.rating : stage === 'mark' ? 'Mark your answer' : 'Answer the question'}</h2>
        </div>
        ${stage === 'result' ? html`<div class="examki__next-due" role="status"><strong>Next review</strong>${dueMessage(result.due_at)}</div>` : marksPill(question.parts.reduce((total, part) => total + part.marks, 0))}
      </header>
      <form data-review-form class="examki__review-main stack">
        ${stage === 'answer' ? html`<p class="muted">Work through each step, even if the question looks familiar. Finish before opening the mark scheme.</p>` : ''}
        ${stage === 'mark' ? html`<p class="muted">Use the official scheme to award each mark. Full marks earned without help count as Good. Anything else counts as Again.</p>` : ''}
        ${question.linked ? html`<div class="stack stack--sm"><p class="small muted">Answer the linked parts in order. Later parts use your earlier work.</p>${linkedIntro(question.linked)}</div>` : ''}
        ${question.parts.map(partBlock)}
        ${stage === 'result' && question.tags.length ? html`<details class="question-context">
          <summary>Specification points</summary><ul>${question.tags.map((tag) => html`<li>${tag}</li>`)}</ul>
        </details>` : ''}
        ${stage === 'mark' ? html`<label class="examki__check">
          <input type="checkbox" data-unaided ${submission?.unaided ? 'checked' : ''} />
          <span>I worked out my answer without help and can explain the steps that earn the marks.</span>
        </label>` : ''}
        <div role="alert" data-mark-error></div>
        <div class="examki__actions row row--wrap">
          ${stage === 'result' ? html`<button type="button" class="btn btn--primary" data-next>Next question</button>`
            : html`<button type="submit" class="btn btn--primary">${stage === 'answer' ? 'Show mark scheme' : 'Save review'}</button>`}
        </div>
      </form>
    </section>`;
  }

  async function saveReview(form, marks) {
    const targetIndex = question.parts.indexOf(question.target);
    const unaided = $('[data-unaided]', form)?.checked === true && question.parts.every((part, index) => marks[index] === part.marks);
    if (!submission || submission.unaided !== unaided || submission.marks.some((mark, index) => mark !== marks[index])) {
      submission = { marks, unaided, requestId: crypto.randomUUID() };
    }
    const saved = await examki.review(question.item.card, { marksAwarded: marks[targetIndex], unaided, requestId: submission.requestId }, owner);
    if (['conflict', 'not_due'].includes(saved?.status)) return saved;
    if (saved?.status !== 'saved') throw new Error('Review did not save.');
    result = saved;
    if (!model.serverReviews) noteReview({ question_id: question.item.question_id, reviewed_at: new Date().toISOString() });
    return saved;
  }

  const off = [
    bindMarkPickers(element),
    on(element, 'click', '[data-next]', () => next()),
    on(element, 'click', '[data-examki-help]', showHelp),
    on(element, 'click', '[data-more]', () => {
      try { localStorage.setItem(moreKey, JSON.stringify({ day: today(), more: moreToday() + QUOTA.more })); } catch {}
      next();
    }),
    on(element, 'submit', '[data-goal-form]', async (event, form) => {
      event.preventDefault();
      if (settingBusy || !current() || !model) return;
      const status = $('[data-goal-status]', form);
      const dailyQuestions = normaliseDailyQuestions(Number(new FormData(form).get('questions')));
      settingBusy = true;
      try {
        await api.setPreference('examki', { ...(api.getProgress().preferences?.examki || {}), dailyQuestions });
        if (!current()) return;
        settingBusy = false;
        await next(false);
        const reopened = $('[data-goal-settings]', element);
        if (reopened) {
          reopened.open = true;
          $('[data-goal-status]', reopened).textContent = 'Saved';
        }
      } catch {
        if (current() && form.isConnected) status.textContent = 'Could not save. Try again.';
      } finally {
        settingBusy = false;
      }
    }),
    on(element, 'input', '[data-answer]', (_, input) => {
      if (!draft || !current() || stage !== 'answer') return;
      draft.answers[input.dataset.answer] = input.value;
      persistDraft(draft);
    }),
    on(element, 'click', '[data-examki-report-retry]', renderReports),
    on(element, 'input', '[data-retention]', (_, input) => {
      $('[data-retention-output]', element).textContent = `${input.value}%`;
      $('[data-retention-form] button', element).disabled = Number(input.value) === model.queue.retention;
    }),
    on(element, 'submit', '[data-retention-form]', async (event, form) => {
      event.preventDefault();
      if (settingBusy || !current()) return;
      const input = $('[data-retention]', form);
      const percent = Number(input.value);
      if (!Number.isInteger(percent) || percent < 60 || percent > 90) return;
      const button = $('button', form);
      settingBusy = button.disabled = input.disabled = true;
      try {
        await examki.setRetention(percent, owner);
        if (!current()) return;
        model.queue.retention = percent;
        $('[data-retention-label]', element).textContent = `${percent}% target retention`;
        if (form.isConnected) {
          $('[data-retention-status]', form).textContent = 'Saved';
          input.focus({ preventScroll: true });
        }
      } catch {
        if (current() && form.isConnected) {
          $('[data-retention-status]', form).textContent = 'Could not save. Try again.';
          button.disabled = false;
        }
      } finally {
        settingBusy = input.disabled = false;
      }
    }),
    on(element, 'submit', '[data-review-form]', async (event, form) => {
      event.preventDefault();
      if (!question || !current() || stage === 'result') return;
      const button = $('button[type="submit"]', form);
      if (button.disabled) return;
      if (stage === 'answer') {
        button.disabled = true;
        const saved = await ink.flush();
        if (!current() || !form.isConnected) return;
        if (!saved) {
          $('[data-mark-error]', form).textContent = 'Handwriting could not be saved. Try opening the scheme again.';
          button.disabled = false;
          return;
        }
        stage = 'mark';
        draw(true);
        const markingForm = $('[data-review-form]', element);
        stopAi = bindExamkiAi(element, {
          parts: question.parts, draft, ink, owner,
          active: () => current() && stage === 'mark' && markingForm.isConnected,
        });
        return;
      }
      const picks = $$('[data-examki-mark]', form);
      const error = $('[data-mark-error]', form);
      const missing = picks.find(input => input.value === '');
      if (missing) {
        error.textContent = 'Award marks for every part, including zero if needed.';
        $('button, input[type="range"]', missing.closest('[data-markpick]'))?.focus();
        return;
      }
      button.disabled = true;
      button.textContent = 'Saving…';
      error.textContent = '';
      try {
        const saved = await saveReview(form, picks.map(input => Number(input.value)));
        if (!current()) return;
        if (['conflict', 'not_due'].includes(saved?.status)) {
          setHtml(error, html`This question’s schedule changed. <button type="button" class="btn btn--sm" data-next>Reload reviews</button>`);
          $('[data-next]', error)?.focus();
          return;
        }
        stopAi?.();
        stopAi = null;
        try { localStorage.removeItem(draft.key); } catch {}
        session.push(saved.rating === 'Good');
        stage = 'result';
        draw(true);
      } catch {
        if (!current() || !button.isConnected) return;
        error.textContent = 'Could not save this review. Try again.';
        button.disabled = false;
        button.textContent = 'Save review';
        button.focus({ preventScroll: true });
      }
    }),
  ];
  await next(false);
  // Let the router apply its initial heading focus before opening the first-visit dialog.
  setTimeout(() => {
    if (current() && model && !seenHelp()) void showHelp();
  }, 0);
  return () => {
    viewActive = false;
    stopMemory?.();
    helpDialog?.close();
    stopAi?.();
    ink?.destroy();
    clearTimeout(reviewTimer);
    tintPage(null);
    stylesheet.remove();
    off.forEach(remove => remove());
  };
}
