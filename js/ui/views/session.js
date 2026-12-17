// The session runner: sit a paper, a timed test or a set of questions, mark it against the
// mark scheme, and review the result. One view, three stages:
//   in_progress → answering          marking → self-marking (papers and tests)
//   completed   → results and review
// Marking goes through the provider in engine/marking.js, so AI marking (Phase 4) slots in
// without changing this view.

import { $, $$, html, isSafeUrl, on, setHtml } from '../../core/dom.js';
import { backLabel, links, routeOf } from '../../core/links.js';
import { clamp, debounce, fmtClock, fmtDate, fmtDuration, fmtMinutes, percent, plural, sum } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { batteryEnergyQuestionId, batteryPrerequisite } from '../../data/ai-marking-follow-through.js';
import { aiMarkingAnswerLimit, aiMarkingCandidate, aiMarkingCoverage, aiMarkingUnavailableReason, requestAiMarking, requestAiMarkingCatalogue } from '../../data/ai-marking.js?v=synergy-review-1';
import { getBundle, specIndex } from '../../data/content-repository.js';
import { eligibleQualificationCodes, isMultiLevel, levelOf, paperCode } from '../../engine/paper-identity.js';
import { assessmentResourceLinks, practiceFormulaeLinks, practiceReferencePanel } from '../assessment-resources.js';
import { optionPracticeNote } from '../../engine/paper-choice.js';
import { loadReportIndex, reportFold, reportLabel, reportSourceUrl } from '../../data/examiner-reports.js';
import { zoomButton } from '../zoom.js';
import { choiceOnlyAnswer, isChoiceOnly, isChoiceQuestion as isChoice, writtenAnswer } from '../answer-editor.js?v=1';
import { observeQuestionLayouts, tidyQuestionImages } from '../question-fit.js?v=paper-ink-1';
import { inkStrokeCount, whenInkIdle } from '../ink-editor.js?v=paper-ink-1-answer-editor-1';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { elapsedMs, finishSession, isRunning, pauseTimer, remainingSeconds, retrySession, startTimer } from '../../data/sessions.js';
import { byDifficulty, paperHistory, ragFor, TARGET_BANDS, targetBand } from '../../engine/analytics.js';
import { targetGrade, tintPage } from '../subject-colours.js';
import { icon } from '../icons.js';
import { aiFeedbackRecord, aiMarkingHeading, aiMarkingIntro, aiMarkingLookupError, aiSuggestionBlock } from '../ai-feedback.js?v=ai-marking-saved-3-whole-test-1';
import { linkedIntro, linkedNote, linkedPartBody, linkedReferences, linkedPartLabel, linkedRef, linkedSpagSource, linkedUses, markSchemeBody, marksPill, questionBody, questionRef } from '../question-view.js';
import { mistakeSlot } from '../mistakes.js';
import { bindInkPreviews, inkPreview } from '../ink-preview.js?v=marking-ink-2';
import { createSessionInk } from '../session-ink.js?v=paper-ink-1-answer-editor-1';
import { groupEntry, runnerItems } from '../../engine/linked-parts.js';
import { banner, confirmDialog, openModal, difficultyBadge, emptyState, fmtPercent, meter, toast } from '../ui.js';
import { MAX_SCRIPT_PAGES, filesToPages, loadPaperAnswer, paperMarkingImage, savePaperAnswer, scriptKey, scriptPagesFor } from '../../data/paper-answers.js?v=paper-scripts-1';
import { createFilePicker, hydrateRecordImages } from '../paper-answer.js?v=paper-answers-1';
import { openScriptTagger, scriptCard, scriptPagesBlock, viewScript } from '../paper-script.js?v=paper-scripts-2';

const KIND_LABELS = { full_paper: 'Past paper', custom_test: 'Timed test', question_set: 'Question set', single: 'Single question' };
const AI_BATCH_CONCURRENCY = 6;

/**
 * Qualification shown in a session header. Paper sessions keep their paper's identity;
 * sessions made from individual questions use the identity of those questions' papers.
 */
export function sessionQualification({ sessionPaper, questions = [], papersById, papers = [], subject }) {
  const multiLevel = isMultiLevel(subject, papers);
  if (sessionPaper) {
    return {
      level: levelOf(sessionPaper, subject) || subject.level,
      code: multiLevel ? eligibleQualificationCodes(sessionPaper, subject).join('/') : '',
    };
  }
  if (!questions.length) return { level: subject.level, code: '' };

  const qualifications = questions.map((question) => {
    const item = papersById?.get(question.paper_id) || question;
    const level = levelOf(item, subject) || subject.level;
    const identityCodes = Array.isArray(item.eligible_qualification_codes)
      ? [...item.eligible_qualification_codes]
      : [item.qualification_code || item.spec_code].filter(Boolean);
    const code = multiLevel && identityCodes.length
      ? eligibleQualificationCodes(item, subject).join('/')
      : '';
    return { level, code, identity: JSON.stringify([level, [...identityCodes].sort()]) };
  });

  if (qualifications.some(({ identity }) => identity !== qualifications[0].identity)) {
    // A mixed question set has no single qualification label or code to show.
    return { level: '', code: '' };
  }
  return { level: qualifications[0].level, code: qualifications[0].code };
}

export async function mount(element, context) {
  const session = api.getSession(context.params.sessionId);
  if (!session) {
    setHtml(
      element,
      emptyState({
        iconName: 'clock',
        title: 'This session is no longer available',
        text: 'It may have been discarded, or it belongs to a different account.',
        action: html`<a class="btn btn--primary" href="${links.home()}">Go to the home page</a>`,
      }),
    );
    return undefined;
  }

  const [bundle] = await Promise.all([getBundle(session.subject_id), loadReportIndex()]);
  const { subject } = bundle;
  const paper = bundle.papersById.get(session.paper_id) || api.getCustomTest(session.paper_id) || null;
  const questions = session.question_ids.map((id) => bundle.questionsById.get(id)).filter(Boolean);
  const wholePaper = questions.length === 0; // sat from the PDF and scored as one total
  const fullPaper = session.kind === 'full_paper';
  const each = session.mark_mode === 'each';
  session.revealed ||= {};
  context.setTitle(session.title);
  element.classList.add('view--runner');
  tintPage(subject); // the page takes a soft tint of the subject's colour
  // Papers and timed tests marked at the end show every question in one scrolling list.
  const scrollMode = !each && questions.length > 0;

  // Leaving returns to the page the student came from (the paper, practice, the dashboard…),
  // falling back to the paper or practice when the runner was opened directly.
  const fallbackRoute = routeOf(
    session.kind === 'full_paper' && bundle.papersById.has(session.paper_id)
      ? links.paper(subject.subject_id, session.paper_id)
      : bundle.papersById.has(session.source_paper_id)
        ? links.paper(subject.subject_id, session.source_paper_id)
        : links.practice({ subject: subject.subject_id }),
  );
  const exitRoute = context.backTarget(fallbackRoute);
  const exitHref = `#${exitRoute}`;
  const leave = () => context.back(fallbackRoute);
  let removed = false; // set once the session has been deleted, so a late save cannot bring it back
  let resultSaveFailed = false;
  const persist = debounce(() => {
    if (!removed) api.saveSession(session, { silent: true });
  }, 400);
  // Handwritten answers (Apple Pencil or any stylus) beside each typed answer box.
  const ink = createSessionInk(element, session, {
    lazy: () => scrollMode,
    onChange: (id) => {
      persist();
      clearAiOnlySessionMark(id);
      invalidateAi(id, 'Your handwriting changed. Request a new suggestion.');
      if (scrollMode) paletteFor(id)?.classList.toggle('is-answered', answered(id));
    },
  });
  const topicOf = (question) => specIndex.topicOf(question.primary_spec_points[0])?.title || 'Other';
  const markedCount = () => questions.filter((question) => session.marks[question.question_id] != null).length;
  // Linked parts that follow each other are one question in the runner (engine/linked-parts.js):
  // one item, numbered once, with an answer box and marks for each part.
  const items = runnerItems(questions);
  const itemIndexOf = new Map();
  items.forEach((item, position) => {
    if (item.group) item.entry = groupEntry(item.group.id, bundle.questionsById);
    if (item.group && !item.entry) item.group = null;
    item.questions.forEach((question) => itemIndexOf.set(question.question_id, position));
  });
  const answerQuestion = (question) => {
    const item = items[itemIndexOf.get(question?.question_id)];
    return item?.group ? linkedSpagSource(question, item.entry) || question : question;
  };
  const answered = (id) => {
    const source = answerQuestion(bundle.questionsById.get(id))?.question_id || id;
    return Boolean(session.answers[source] || session.ink_answers?.[source]);
  };
  const itemAt = (questionIndex) => itemIndexOf.get(questions[questionIndex]?.question_id) ?? 0;
  const partOf = (question) => {
    const item = items[itemIndexOf.get(question.question_id)];
    return item?.group ? linkedPartLabel(question, item.entry) : '';
  };
  /** "Question 3", or "Question 3 (b)" for a part of a linked question. */
  const numberOf = (question) => {
    if (fullPaper) return questionRef(question).replace(/^Q/, 'Question ');
    const part = partOf(question);
    return `Question ${(itemIndexOf.get(question.question_id) ?? 0) + 1}${part ? ` ${part}` : ''}`;
  };

  // Multiple-choice questions, as the question bank records them. Their choices are printed in
  // the question itself; the student types the letter, and any handwriting is working space.
  // A question is never treated as multiple choice from its wording or its marks alone.
  /** The answer box for a multiple-choice question: the choice, then working space below it. */
  const choiceAnswer = (question, { label, title = false } = {}) => {
    const id = question.question_id;
    if (isChoiceOnly(question)) return choiceOnlyAnswer(question, session.answers[id], label);
    return html`<label class="field answer-choice">
        <span class="${title ? 'card__title row row--between' : 'field__label'}">Your choice and working ${title ? zoomButton('answer box') : ''}</span>
        ${title && !api.isSignedIn() ? html`<span class="hand">guest answers are temporary</span>` : ''}
        <textarea class="textarea answer-choice__box" data-answer="${id}" rows="3" aria-label="Your choice for ${label}" placeholder="The letter you chose, then any working">${session.answers[id] || ''}</textarea>
      </label>
      ${ink.controls(id, { working: true, auto: true, marks: question.marks })}`;
  };

  const paperPdf = isSafeUrl(paper?.full_paper_pdf_url) ? paper.full_paper_pdf_url : null;
  const paperResources = assessmentResourceLinks(paper);
  const optionPractice = optionPracticeNote(paper);
  const paperReport = reportSourceUrl(paper);
  const paperInstructions = () => fullPaper && (paper?.choice_note || paperPdf || paperResources.length)
    ? html`<details class="card fold runner__paper-instructions" open>
        <summary>Paper instructions and resources</summary>
        ${optionPractice ? html`<p>${optionPractice}</p>` : ''}
        ${paper?.choice_note ? html`<p>${paper.choice_note}</p>` : ''}
        <div class="row row--tight">
          ${paperPdf ? html`<a class="btn btn--sm" href="${paperPdf}" target="_blank" rel="noopener">Original question paper (PDF)</a>` : ''}
          ${paperResources}
        </div>
      </details>` : '';
  const paperReportLink = () => paperReport ? html`<a class="btn" href="${paperReport}" target="_blank" rel="noopener">${icon('book')} Official ${reportLabel(paper).toLowerCase()} (PDF)</a>` : '';

  function markingReport(question) {
    const item = items[itemIndexOf.get(question.question_id)];
    if (!item || item.questions.at(-1) !== question) return '';
    return reportFold({
      key: question.question_id,
      units: item.questions,
      paper: bundle.papersById.get(question.paper_id),
      group: item.questions.length > 1,
    });
  }

  // ───────────────────────────────── timer ─────────────────────────────────

  function timerText() {
    const remaining = remainingSeconds(session);
    if (remaining !== null) return remaining >= 0 ? fmtClock(remaining) : `+${fmtClock(-remaining)}`;
    return fmtClock(elapsedMs(session) / 1000);
  }

  function tick() {
    const display = $('[data-timer]', element);
    if (!display) return;
    display.textContent = timerText();
    const remaining = remainingSeconds(session);
    const wrap = display.closest('.timer');
    wrap.classList.toggle('is-warn', remaining !== null && remaining > 0 && remaining <= 300);
    wrap.classList.toggle('is-over', remaining !== null && remaining <= 0);
    if (session.time_limit_minutes) {
      const used = clamp(elapsedMs(session) / (session.time_limit_minutes * 60000), 0, 1);
      wrap.closest('.runner')?.style.setProperty('--elapsed', used.toFixed(4));
    }
    if (remaining !== null && remaining <= 0 && !session.time_up_noted) {
      session.time_up_noted = true;
      persist();
      toast('Time is up. Finish when you are ready: any time over is recorded.', { type: 'info', timeout: 7000 });
    }
  }

  if (session.status === 'in_progress' && session.timer.mode !== 'off' && !isRunning(session) && session.timer.elapsed_ms === 0) {
    startTimer(session);
    persist();
  }
  const interval = setInterval(tick, 500);

  // ───────────────────────────────── pieces ─────────────────────────────────

  // A paper session names the paper's own qualification (AS 8BN0, A-Level 9BN0), not the subject's.
  const sessionPaper = session.paper_id ? bundle.papersById.get(session.paper_id) : null;
  const { level: sessionLevel, code: sessionCode } = sessionQualification({
    sessionPaper,
    questions,
    papersById: bundle.papersById,
    papers: bundle.papers,
    subject,
  });
  const aiMarking = new Map();
  // Whole-paper script (past papers only): pages of the pupil's written answers, each tagged
  // with the questions on it. Loaded in the background; see js/ui/paper-script.js.
  let script = null;
  let scriptBusy = '';
  const scriptPages = (question) => (fullPaper ? scriptPagesFor(script, question.question_id) : []);
  let aiCatalogue;
  let aiBatch;
  let aiApplyingMark = null;
  const aiPart = (question) => question.question_id;
  const aiAttempt = (question) => session.attempt_ids?.[question.question_id] || `${session.session_id}:${question.question_id}`;
  const sessionPrerequisite = (question) => session.question_ids?.includes(batteryEnergyQuestionId)
    ? batteryPrerequisite(question, session.answers[batteryEnergyQuestionId])
    : null;
  const aiEligible = (question) => {
    if (!api.cloudAccountId()) return false;
    return aiMarkingCandidate(question);
  };
  function bar({ stage, question = null, position = 0 }) {
    const running = isRunning(session);
    const timed = session.timer.mode !== 'off';
    return html`<header class="card runner__bar">
      <a class="btn btn--sm" href="${exitHref}" data-exit>${icon('chevronLeft', { size: 16 })} <span class="runner__exit-text">${stage === 'result' ? backLabel(exitRoute) : 'Save and exit'}</span></a>
      ${stage === 'run' && question && !timed
        ? html`<div class="runner__title">
            <p class="h3">${items.length > 1 ? html`Question ${position + 1}<span class="muted"> of ${items.length}</span>` : html`Question ${question.question_number}`}</p>
            <p class="small muted row row--tight">${topicOf(question)} ${difficultyBadge(question.difficulty)}</p>
          </div>`
        : html`<div class="runner__title">
            <p class="h3">${session.title}</p>
            <p class="small muted">${[sessionLevel, subject.subject, sessionCode ? `· ${sessionCode}` : null, `· ${KIND_LABELS[session.kind]}`].filter(Boolean).join(' ')}</p>
          </div>`}
      <span class="spacer"></span>
      ${stage === 'run' && timed
        ? html`<div class="timer ${running ? '' : 'is-paused'}">
            ${icon(session.timer.mode === 'countdown' ? 'clock' : 'stopwatch')}
            <span class="timer__value" data-timer aria-label="${session.timer.mode === 'countdown' ? 'Time remaining' : 'Time elapsed'}">${timerText()}</span>
            ${session.timer.mode === 'countdown' || !running ? html`<span class="timer__left">${running ? 'left' : 'paused'}</span>` : ''}
            ${session.extra_time_pct ? html`<span class="timer__extra" title="Includes ${session.extra_time_pct}% extra time">+${session.extra_time_pct}%</span>` : ''}
            <button type="button" class="btn btn--icon btn--sm btn--ghost" data-pause aria-label="${running ? 'Pause the clock' : 'Resume the clock'}">
              ${icon(running ? 'pause' : 'play', { size: 16 })}
            </button>
          </div>`
        : ''}
      ${stage !== 'result'
        ? html`<details class="runner__more">
            <summary class="btn btn--sm btn--ghost" aria-label="More options">⋯</summary>
            <div class="runner__more-menu" role="group" aria-label="This attempt">
              ${stage === 'run' && !timed && !wholePaper ? html`<button type="button" class="btn btn--sm btn--ghost" data-stopwatch>${icon('stopwatch', { size: 15 })} Start stopwatch</button>` : ''}
              <button type="button" class="btn btn--sm btn--ghost" data-restart title="Clear everything and start this attempt again">${icon('refresh', { size: 15 })} Restart attempt</button>
            </div>
          </details>
          <button type="button" class="btn btn--sm runner__abandon" data-abandon title="Leave without saving anything from this attempt">Abandon</button>`
        : ''}
      ${stage === 'run' && !wholePaper
        ? html`<button type="button" class="btn btn--sm btn--primary" data-finish>${each ? 'Finish' : html`<span class="runner__finish-long">Finish and mark</span><span class="runner__finish-short">Finish</span>`}</button>`
        : ''}
    </header>`;
  }

  function marksInput(question, label) {
    const value = session.marks[question.question_id];
    return html`<div class="markbox" data-markbox="${question.question_id}">
      ${markPicker({ id: question.question_id, automaticCredit: question.response_type === 'automatic_credit', max: question.marks, value, attr: 'marks', label })}
    </div>`;
  }

  const answerPresent = (question) => Boolean(String(session.answers[question.question_id] || '').trim());
  const inkPresent = (question) => Boolean(session.ink_answers?.[question.question_id]);
  const paperPresent = (question) => scriptPages(question).length > 0;
  /** The answers a question has: typed, handwriting and/or pages of the script. */
  const answerSources = (question) => [answerPresent(question) && 'typed', inkPresent(question) && 'ink', paperPresent(question) && 'paper'].filter(Boolean);
  const answerSource = (question) => {
    const sources = answerSources(question);
    if (sources.length > 1) {
      const chosen = aiMarking.get(question.question_id)?.source;
      return sources.includes(chosen) ? chosen : '';
    }
    return sources[0] || '';
  };
  const SOURCE_LABELS = { typed: 'Typed answer', ink: 'Handwriting', paper: 'Your script pages' };
  const hashRevision = async (value) => {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(value));
    return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, '0')).join('');
  };
  const aiState = (question) => {
    let state = aiMarking.get(question.question_id);
    if (!state) {
      const sources = answerSources(question);
      state = { source: sources.length === 1 ? sources[0] : '', phase: 'ready', token: 0 };
      aiMarking.set(question.question_id, state);
    }
    state.capability = !aiCatalogue?.result ? 'checking'
      : aiMarkingCoverage(aiCatalogue.result, question) ? 'available' : 'unavailable';
    return state;
  };
  function aiControls(question) {
    if (!api.cloudAccountId()) return '';
    const candidate = aiEligible(question);
    if (!candidate && (question.source_type !== 'real_past_paper' || !(question.marks > 0))) return '';
    const state = aiState(question);
    const id = question.question_id;
    if (state.capability === 'unavailable' || !candidate && !aiCatalogue?.failed) {
      if (!aiCatalogue?.result) return html`<div data-ai-panel="${id}" hidden></div>`;
      return aiCatalogue.result.entitled
        ? html`<p class="small muted" data-ai-panel="${id}">${aiMarkingUnavailableReason(question)}</p>` : '';
    }
    if (aiCatalogue?.failed) {
      return html`<section class="ai-marking" data-ai-panel="${id}" aria-label="Suggested AI mark">
        ${aiMarkingHeading()}${aiMarkingLookupError()}
      </section>`;
    }
    const available = state.capability === 'available';
    const sources = answerSources(question);
    const hasAnswer = sources.length > 0;
    const paperChosen = answerSource(question) === 'paper';
    const busy = state.pending || ['requesting', 'scoring'].includes(state.phase);
    const buttonLabel = busy ? 'Marking…'
      : state.phase === 'error' ? 'Retry AI marking' : state.capability === 'checking' ? 'Checking availability…' : 'Mark with AI';
    const status = state.phase === 'error' || state.saveRetry ? state.message || 'AI marking is unavailable right now.'
      : state.capability === 'unavailable' ? 'AI marking is not available for this question or account.'
        : !hasAnswer ? 'Add a typed or handwritten answer before requesting a suggestion.'
          : state.phase === 'confirm-image' ? (paperChosen ? 'Check these are the pages you want to send for marking.' : 'Check this is the handwriting you want to send for marking.')
            : ['accepted', 'result'].includes(state.phase) ? ''
              : state.capability === 'checking' ? 'Checking availability…'
                : '';
    const showButton = state.phase !== 'confirm-image' && (!['result', 'accepted'].includes(state.phase) || !state.suggestion);
    return html`<section class="ai-marking" data-ai-panel="${id}" aria-label="Suggested AI mark">
      ${aiMarkingHeading()}
      ${state.capability === 'available' && (showButton || state.phase === 'confirm-image') ? aiMarkingIntro(aiCatalogue.result.privacyUrl) : ''}
      ${showButton ? html`<div class="row row--tight ai-marking__action">
        <button type="button" class="btn btn--primary" data-ai-mark="${id}" ${!available || !hasAnswer || sources.length > 1 && !sources.includes(state.source) || busy || ['confirm-image', 'result', 'accepted'].includes(state.phase) ? 'disabled' : ''}>${icon('sparkle', { size: 15 })} ${buttonLabel}</button>
      </div>` : ''}
      ${sources.length > 1 ? html`<fieldset class="ai-marking__sources">
        <legend class="small muted">Choose the answer to mark</legend>
        ${sources.map((source) => html`<label><input type="radio" name="ai-source-${id}" value="${source}" data-ai-source="${id}" ${state.source === source ? 'checked' : ''}> ${SOURCE_LABELS[source]}</label>`)}
      </fieldset>` : ''}
      ${status ? html`<p class="small muted ai-marking__status" data-ai-status role="status" aria-live="polite" tabindex="-1">${status}</p>` : ''}
      ${state.phase === 'confirm-image' ? html`<div class="ai-marking__image-review">
        <img class="ai-marking__preview" src="${state.snapshot.image.dataUrl}" alt="Preview of the ${paperChosen ? 'pages' : 'handwriting'} selected for marking">
        <button type="button" class="btn btn--sm btn--primary" data-ai-score="${id}">${paperChosen ? 'Mark these pages' : 'Mark handwriting'}</button>
      </div>` : ''}
      ${['result', 'accepted'].includes(state.phase) && state.suggestion ? aiSuggestionBlock({ suggestion: state.suggestion, phase: state.phase, key: id, attrs: { accept: 'data-ai-accept', dismiss: 'data-ai-dismiss' }, pending: state.pending, saveRetry: state.saveRetry }) : ''}
    </section>`;
  }

  function invalidateAi(questionId, message = '') {
    const state = aiMarking.get(questionId);
    if (!state) return;
    state.token++;
    state.pending = false;
    state.suggestion = null;
    state.saveRetry = false;
    state.capture = null;
    state.snapshot = null;
    state.phase = message ? 'error' : 'ready';
    delete state.outcome;
    if (message) state.message = message;
    else delete state.message;
    refreshAiPanel(questionId);
  }

  function refreshAiPanel(questionId, { follow = true } = {}) {
    const panel = element.querySelector(`[data-ai-panel="${CSS.escape(questionId)}"]`);
    const question = bundle.questionsById.get(questionId);
    if (!panel || !question) return;
    const temporary = document.createElement('div');
    setHtml(temporary, aiControls(question));
    const replacement = temporary.firstElementChild;
    if (!replacement) { panel.remove(); return; }
    const active = document.activeElement;
    const shouldFocusNext = follow && (panel.contains(active) || active === document.body);
    const focusAction = active?.closest('[data-ai-panel]') === panel
      ? ['aiMark', 'aiScore', 'aiAccept'].find((key) => active.dataset?.[key] !== undefined)
      : null;
    const focusValue = focusAction ? active.dataset[focusAction] : null;
    panel.replaceWith(replacement);
    const nextAction = {
      accepted: '[data-ai-result]',
      result: '[data-ai-accept]',
      error: '[data-ai-mark]',
      'confirm-image': '[data-ai-score]',
    }[aiMarking.get(questionId)?.phase];
    const nextTarget = shouldFocusNext && nextAction ? replacement.querySelector(nextAction) : null;
    if (nextTarget) { nextTarget.focus(); nextTarget.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    else if (focusAction) {
      const attr = focusAction.replace(/[A-Z]/g, letter => `-${letter.toLowerCase()}`);
      replacement.querySelector(`[data-${attr}="${CSS.escape(focusValue)}"]`)?.focus({ preventScroll: true });
    }
  }

  async function startCapabilityChecks(retry = false, { beforeReview = false } = {}) {
    if (!beforeReview && session.status !== 'marking' && !(session.status === 'in_progress' && each && session.timer.mode === 'off')) return;
    const accountId = api.cloudAccountId();
    if (!accountId || (aiCatalogue && !(retry && aiCatalogue.failed)) ||
        (!beforeReview && !element.querySelector('[data-ai-panel], [data-ai-batch]'))) return;
    const catalogue = {};
    aiCatalogue = catalogue;
    if (retry) for (const panel of element.querySelectorAll('[data-ai-panel]')) refreshAiPanel(panel.dataset.aiPanel, { follow: false });
    try {
      catalogue.result = await requestAiMarkingCatalogue({ owner: accountId });
    } catch {
      catalogue.failed = true;
    }
    if (!element.isConnected || aiCatalogue !== catalogue || api.cloudAccountId() !== accountId) return;
    for (const panel of element.querySelectorAll('[data-ai-panel]')) refreshAiPanel(panel.dataset.aiPanel, { follow: false });
    refreshAiBatch();
  }

  const aiSuggestion = (result) => ({
    marks: result.marks,
    maxMarks: result.maxMarks ?? result.max_marks,
    band: result.band,
    earned: (result.points || []).filter((point) => Number(point.awarded) > 0 && point.feedback).map((point) => point.feedback),
    missing: (result.points || []).filter((point) => Number(point.awarded) === 0 && point.feedback).map((point) => point.feedback),
  });

  function aiFailureMessage(status) {
    return ({
      abstained: 'The answer or mark scheme needs review. Use the mark scheme to self-mark.',
      unavailable: 'AI marking is not available for this question or account. Use the mark scheme to self-mark.',
      quota: 'The daily AI marking limit has been reached. Try again tomorrow or use the mark scheme.',
      busy: 'A request is already running. Try again in a moment.',
      failed: 'Could not create a suggestion. Your saved mark is unchanged. You can retry or self-mark.',
    })[status] || 'AI marking is unavailable right now. Your saved mark is unchanged. You can retry or self-mark.';
  }

  function applyMarkingResult(question, state, result) {
    if (result?.status !== 'marked') {
      state.phase = 'error';
      state.message = aiFailureMessage(result?.status);
      return false;
    }
    const maxMarks = result.maxMarks ?? result.max_marks;
    if (!Number.isInteger(result.marks) || result.marks < 0 || result.marks > question.marks || maxMarks !== question.marks || !Array.isArray(result.points)) {
      state.phase = 'error';
      state.message = 'The suggestion could not be checked. Your saved mark is unchanged.';
      return false;
    }
    state.suggestion = aiSuggestion({ ...result, maxMarks });
    state.saveRetry = false;
    state.phase = 'result';
    delete state.message;
    return true;
  }

  const sameAiState = (questionId, state) => element.isConnected && aiMarking.get(questionId) === state;

  async function aiStateIsCurrent(question, state, capture) {
    if (!sameAiState(question.question_id, state) || state.token !== capture.token || state.source !== capture.source || session.session_id !== capture.sessionId
      || api.cloudAccountId() !== capture.accountId || aiAttempt(question) !== capture.attemptId) return false;
    if ((sessionPrerequisite(question)?.joules ?? null) !== (capture.prerequisite?.joules ?? null)) return false;
    if (capture.source === 'typed') {
      const answer = session.answers[question.question_id] || '';
      return answer === capture.answerText;
    }
    if (capture.source === 'paper') return Boolean(capture.snapshot) && script?.revision === capture.snapshot.revision && paperPresent(question);
    return Boolean(capture.snapshot) && await ink.isCurrent(capture.snapshot);
  }

  async function submitAiMark(questionId, batch = null) {
    if (aiBatch?.running && aiBatch !== batch) return toast('Wait for AI marking to finish.', { type: 'info' });
    const question = bundle.questionsById.get(questionId);
    const state = question && aiState(question);
    if (!question || !state || state.capability !== 'available' || state.pending || ['confirm-image', 'result', 'accepted'].includes(state.phase)) return;
    const source = answerSource(question);
    if (!source) return toast('Add an answer before requesting a suggestion.', { type: 'error' });
    if (answerSources(question).length > 1 && !state.source) return toast('Choose which answer to mark.', { type: 'info' });
    if (batch && (!['typed', 'ink'].includes(source) || session.marks[questionId] != null)) return;
    state.pending = true;
    if (!sameAiState(questionId, state)) return;
    const accountId = api.cloudAccountId();
    const sessionId = session.session_id;
    const token = ++state.token;
    state.accountId = accountId;
    state.source = source;
    state.phase = 'requesting';
    delete state.message;
    delete state.outcome;
    refreshAiPanel(questionId, { follow: !batch });
    let outcome;
    try {
      if (source === 'typed') {
        const answerText = session.answers[questionId] || '';
        if (!answerText.trim()) throw new Error('Type an answer before requesting a suggestion.');
        if (answerText.length > aiMarkingAnswerLimit(question)) throw new Error('This answer is too long to mark with AI.');
        const attemptId = aiAttempt(question);
        const revision = await hashRevision(answerText);
        if (!sameAiState(questionId, state) || state.token !== token || api.cloudAccountId() !== accountId) return;
        const prerequisite = sessionPrerequisite(question);
        const capture = { token, source, accountId, sessionId, attemptId, revision, answerText, prerequisite };
        const result = await requestAiMarking({
          action: 'score', questionId: aiPart(question), attemptId, revision: `${session.started_at}:${revision}`, answerText,
          ...(prerequisite ? { prerequisite } : {}),
        }, { owner: accountId });
        const current = await aiStateIsCurrent(question, state, capture);
        if (!sameAiState(questionId, state)) return;
        if (!current) return invalidateAi(questionId, 'Your answer or account changed. Request a new suggestion.');
        state.capture = capture;
        outcome = applyMarkingResult(question, state, result) ? 'marked'
          : result.status === 'marked' ? 'abstained' : result.status;
      } else if (source === 'paper') {
        const record = script;
        const pages = scriptPages(question);
        if (!pages.length) throw new Error('Say which page this answer is on first.');
        const image = await paperMarkingImage({ pages });
        if (!sameAiState(questionId, state)) return;
        if (state.token !== token || api.cloudAccountId() !== accountId || session.session_id !== sessionId || script?.revision !== record.revision) {
          return invalidateAi(questionId, 'Your script changed. Request a new suggestion.');
        }
        state.snapshot = { attemptId: aiAttempt(question), revision: record.revision, image };
        state.phase = 'confirm-image';
        state.pending = false;
        refreshAiPanel(questionId);
        return;
      } else {
        const snapshot = await ink.snapshot(questionId);
        if (!sameAiState(questionId, state)) return;
        if (state.token !== token || api.cloudAccountId() !== accountId || session.session_id !== sessionId) {
          return invalidateAi(questionId, 'Your handwriting changed. Request a new suggestion.');
        }
        state.snapshot = snapshot;
        state.phase = 'confirm-image';
        state.pending = false;
        if (batch) return scoreAiHandwriting(questionId, batch);
        refreshAiPanel(questionId);
        return;
      }
    } catch (error) {
      if (state.token !== token) return;
      state.phase = 'error';
      state.message = error?.message || 'Could not create a suggestion. Your saved mark is unchanged.';
      outcome = 'failed';
    }
    state.pending = false;
    state.outcome = outcome;
    refreshAiPanel(questionId, { follow: !batch });
    return outcome;
  }

  async function scoreAiHandwriting(questionId, batch = null) {
    const question = bundle.questionsById.get(questionId);
    const state = question && aiState(question);
    if (!question || !state || state.phase !== 'confirm-image' || !state.snapshot || state.pending) return;
    const snapshot = state.snapshot;
    const capture = {
      token: state.token, source: state.source === 'paper' ? 'paper' : 'ink', accountId: state.accountId,
      sessionId: session.session_id, attemptId: snapshot.attemptId, snapshot, prerequisite: sessionPrerequisite(question),
    };
    const isActive = () => sameAiState(questionId, state) && state.token === capture.token;
    state.pending = true;
    state.phase = 'scoring';
    refreshAiPanel(questionId, { follow: !batch });
    try {
      const ready = await aiStateIsCurrent(question, state, capture);
      if (!isActive()) return;
      if (!ready) return invalidateAi(questionId, 'Your handwriting or account changed. Request a new preview.');
      const result = await requestAiMarking({
        action: 'score', questionId: aiPart(question), attemptId: capture.attemptId,
        revision: `${session.started_at}:${capture.source === 'paper' ? `paper-${snapshot.revision}` : snapshot.revision}`, image: snapshot.image,
        ...(capture.prerequisite ? { prerequisite: capture.prerequisite } : {}),
      }, { owner: capture.accountId });
      const current = await aiStateIsCurrent(question, state, capture);
      if (!isActive()) return;
      if (!current) return invalidateAi(questionId, 'Your handwriting or account changed. Request a new suggestion.');
      state.capture = capture;
      state.outcome = applyMarkingResult(question, state, result) ? 'marked'
        : result.status === 'marked' ? 'abstained' : result.status;
    } catch (error) {
      if (!isActive()) return;
      state.phase = 'error';
      state.message = error?.message || aiFailureMessage('failed');
      state.outcome = 'failed';
    }
    state.pending = false;
    refreshAiPanel(questionId, { follow: !batch });
    return state.outcome;
  }

  function writePickerValue(questionId, value) {
    const picker = element.querySelector(`[data-markbox="${CSS.escape(questionId)}"] [data-markpick]`);
    if (!picker) return;
    const button = picker.querySelector(`[data-pick="${value}"]`);
    if (button) { button.click(); return; }
    const range = picker.querySelector('[data-pick-range]');
    if (range) { range.value = String(value); range.dispatchEvent(new Event('input', { bubbles: true })); }
  }

  function clearAiOnlySessionMark(questionId) {
    if (session.status === 'completed' || session.mark_provenance?.[questionId] !== 'ai-suggested') return;
    delete session.marks[questionId];
    delete session.mark_provenance?.[questionId];
    delete session.ai_feedback?.[questionId];
    const picker = element.querySelector(`[data-markbox="${CSS.escape(questionId)}"] [data-markpick]`);
    if (picker) {
      picker.dataset.rag = 'none';
      picker.classList.add('is-unset');
      picker.style.setProperty('--fill', '0%');
      picker.querySelectorAll('[data-pick]').forEach(button => button.setAttribute('aria-checked', 'false'));
      const hidden = picker.querySelector('input[type="hidden"]');
      if (hidden) hidden.value = '';
      const range = picker.querySelector('[data-pick-range]');
      if (range) range.value = '0';
      const output = picker.querySelector('[data-pick-value]');
      if (output) output.innerHTML = `<span class="markpick__hint">${range ? 'Slide to your mark' : 'Tap your mark'}</span>`;
    }
    const markbar = $('[data-markbar]', element);
    if (markbar && !wholePaper) markbar.textContent = markbarText();
    persist();
  }

  async function acceptAiMark(questionId, { batch = false } = {}) {
    const question = bundle.questionsById.get(questionId);
    const state = question && aiState(question);
    if (!question || !state || state.phase !== 'result' || !state.suggestion || state.pending || (batch && session.marks[questionId] != null)) return;
    state.pending = true;
    refreshAiPanel(questionId, { follow: !batch });
    const capture = state.capture;
    if (!capture) return invalidateAi(questionId, 'This suggestion is out of date. Request a new one for your current answer.');
    const current = await aiStateIsCurrent(question, state, capture);
    if (!sameAiState(questionId, state)) return;
    if (!current) return invalidateAi(questionId, 'This suggestion is out of date. Request a new one for your current answer.');
    if (batch && session.marks[questionId] != null) { state.pending = false; return; }
    const previous = session.marks[questionId];
    const previousProvenance = session.mark_provenance?.[questionId];
    const previousFeedback = session.ai_feedback?.[questionId];
    const accepted = state.suggestion.marks;
    aiApplyingMark = questionId;
    writePickerValue(questionId, accepted);
    session.marks[questionId] = accepted;
    (session.mark_provenance ||= {})[questionId] = 'ai-suggested';
    const feedback = aiFeedbackRecord(state.suggestion);
    if (feedback) (session.ai_feedback ||= {})[questionId] = feedback; else delete session.ai_feedback?.[questionId];
    aiApplyingMark = null;
    state.phase = 'accepted';
    try {
      await api.saveSession(session, { silent: true });
      state.pending = false;
      if (session.marks[questionId] !== accepted || session.mark_provenance?.[questionId] !== 'ai-suggested') return;
      const markbar = $('[data-markbar]', element);
      if (markbar && !wholePaper) markbar.textContent = markbarText();
      refreshAiPanel(questionId, { follow: !batch });
      if (!batch) toast(`Suggested mark accepted: ${accepted}/${question.marks}.`, { type: 'success' });
      return true;
    } catch {
      state.pending = false;
      if (session.marks[questionId] === accepted) {
        aiApplyingMark = questionId;
        if (previous == null) {
          delete session.marks[questionId];
          const markbox = element.querySelector(`[data-markbox="${CSS.escape(questionId)}"]`);
          if (markbox) setHtml(markbox, markPicker({ id: questionId, automaticCredit: question.response_type === 'automatic_credit', max: question.marks, attr: 'marks' }));
        }
        else { session.marks[questionId] = previous; writePickerValue(questionId, previous); }
        aiApplyingMark = null;
        if (previousProvenance) (session.mark_provenance ||= {})[questionId] = previousProvenance;
        else delete session.mark_provenance?.[questionId];
        if (previousFeedback) (session.ai_feedback ||= {})[questionId] = previousFeedback;
        else delete session.ai_feedback?.[questionId];
      }
      state.phase = 'result';
      state.saveRetry = true;
      state.message = 'Could not save this mark. Your answer is still here; try again.';
      refreshAiPanel(questionId, { follow: !batch });
      toast('Could not save the mark. Try again.', { type: 'error' });
    }
  }

  const aiBatchEligible = !wholePaper && ['custom_test', 'full_paper'].includes(session.kind);
  const canAiBatch = () => aiBatchEligible && Boolean(api.cloudAccountId()) && aiCatalogue?.result?.entitled;
  const showAiBatch = () => canAiBatch() || (aiBatchEligible && Boolean(api.cloudAccountId()) && aiCatalogue?.failed);

  function aiBatchItem(question) {
    const id = question.question_id;
    const state = aiMarking.get(id);
    if (state?.suggestion && ['result', 'accepted'].includes(state.phase)) return { status: 'scored' };
    if (session.marks[id] != null) return { status: 'skip', reason: 'marked', note: 'Already marked' };
    const sources = answerSources(question);
    if (!sources.length) return { status: 'skip', reason: 'blank', note: 'No answer' };
    const coverage = aiEligible(question) && aiMarkingCoverage(aiCatalogue?.result, question);
    if (!coverage) return { status: 'skip', reason: 'unsupported', note: aiMarkingUnavailableReason(question) };
    const source = answerSource(question);
    if (!source) return { status: 'skip', note: 'Choose which answer to mark below' };
    if (source === 'paper') return { status: 'skip', note: 'Preview the tagged script pages before sending them below' };
    if (source === 'typed' && coverage.requiresAnswerImage) return { status: 'skip', note: 'This question needs a handwritten answer' };
    if (source === 'typed' && session.answers[id].length > aiMarkingAnswerLimit(question)) return { status: 'skip', note: 'Typed answer is too long for AI marking' };
    if (state?.pending) return { status: 'working' };
    if (state?.phase === 'confirm-image') return { status: 'skip', note: 'Confirm the open handwriting preview below' };
    if (state?.phase === 'error' && state.outcome) {
      const status = ['abstained', 'unavailable', 'quota'].includes(state.outcome) ? 'skip' : 'retry';
      return { status, note: state.message };
    }
    return { status: 'ready', source };
  }

  const aiBatchResults = () => questions.filter(question => aiBatchItem(question).status === 'scored');
  const aiBatchUnapplied = (scored = aiBatchResults()) => scored.filter(question => {
    const id = question.question_id;
    return aiMarking.get(id).phase === 'result' && session.marks[id] == null;
  });

  function aiBatchContents() {
    if (!showAiBatch()) return '';
    const heading = html`<div class="ai-marking__head"><h2 class="h2 ai-marking__title">AI marking</h2><span class="tag ai-marking__beta">BETA</span></div>`;
    if (aiCatalogue.failed) return html`${heading}${aiMarkingLookupError()}`;
    const parts = questions.map(question => ({ question, ...aiBatchItem(question) }));
    const ready = parts.filter(part => part.status === 'ready');
    const failed = parts.filter(part => part.status === 'retry');
    const notes = parts.filter(part => part.note);
    const blank = parts.filter(part => part.reason === 'blank').length;
    const unsupported = parts.filter(part => part.reason === 'unsupported').length;
    const marked = parts.filter(part => part.reason === 'marked').length;
    const skipped = [blank && `${blank} blank`, unsupported && `${unsupported} unsupported`, marked && `${marked} already marked`].filter(Boolean);
    const scored = parts.filter(part => part.status === 'scored').map(part => part.question);
    const unapplied = aiBatchUnapplied(scored);
    const awarded = scored.reduce((total, question) => total + aiMarking.get(question.question_id).suggestion.marks, 0);
    const scoredMax = scored.reduce((total, question) => total + question.marks, 0);
    const attemptMax = Math.max(sum(questions, question => question.marks), session.total_marks || 0);
    const partial = scored.length < questions.length || scoredMax < attemptMax;
    const running = Boolean(aiBatch?.running);
    const scoring = running && aiBatch.stage === 'marking';
    return html`${heading}
      ${ready.length || failed.length ? aiMarkingIntro(aiCatalogue.result.privacyUrl, { batch: true }) : ''}
      ${ready.length || failed.length || scoring ? html`<div class="row row--tight">
        ${ready.length || scoring ? html`<button type="button" class="btn btn--primary" data-ai-batch-start ${running ? 'disabled' : ''}>${icon('sparkle', { size: 15 })} ${scoring ? 'Marking answers…' : 'AI mark all eligible answers'}</button>` : ''}
        ${!running && failed.length ? html`<button type="button" class="btn ${ready.length ? '' : 'btn--primary'}" data-ai-batch-retry>Retry failed answers</button>` : ''}
        ${scoring ? html`<button type="button" class="btn" data-ai-batch-stop ${aiBatch.cancelled ? 'disabled' : ''}>Stop after current answers</button>` : ''}
      </div>` : ''}
      <p class="small muted" role="status" tabindex="-1">${aiBatch?.message || (ready.length ? `${plural(ready.length, 'answer')} ready for AI marking.` : 'No answers ready for AI marking. You can enter your marks below.')}</p>
      ${skipped.length ? html`<p class="small muted" data-ai-batch-skipped>${skipped.join(' · ')}</p>` : ''}
      ${notes.length ? html`<details class="fold" data-ai-batch-notes>
        <summary>${plural(notes.length, 'answer')} to check</summary>
        <ul>${notes.map(({ question, note }) => html`<li>${numberOf(question)} · ${note}</li>`)}</ul>
      </details>` : ''}
      ${scored.length ? html`<div class="ai-marking__result">
        <p class="ai-marking__mark">${partial ? 'Partial suggested total' : 'Suggested total'}: ${awarded} out of ${scoredMax}<span class="ai-marking__band"> · ${plural(scored.length, 'answer')}</span></p>
        ${partial ? html`<p class="small muted">AI covered ${scoredMax} of ${attemptMax} possible marks. Enter any remaining marks below.</p>` : ''}
        ${scored.map(question => {
          const suggestion = aiMarking.get(question.question_id).suggestion;
          const full = suggestion.marks >= question.marks;
          const note = full ? suggestion.earned?.[0] : suggestion.missing?.[0] || suggestion.earned?.[0];
          return html`<div class="ai-fb ${full ? 'ai-fb--good' : 'ai-fb--next'}" data-ai-batch-item><h4 class="ai-fb__title">${numberOf(question)} · ${suggestion.marks} out of ${question.marks}</h4>${note ? html`<ul><li>${note}</li></ul>` : ''}</div>`;
        })}
        ${unapplied.length ? html`<div class="row row--tight ai-marking__choose">
          <button type="button" class="btn btn--primary" data-ai-batch-apply ${running ? 'disabled' : ''}>${aiBatch?.stage === 'applying' && running ? 'Saving marks…' : `Use ${unapplied.length === scored.length ? 'these marks' : plural(unapplied.length, 'suggested mark')}`}</button>
          <span class="small muted">Or enter your own marks below.</span>
        </div>` : ''}
      </div>` : ''}`;
  }

  function refreshAiBatch() {
    const panel = element.querySelector('[data-ai-batch]');
    if (!panel) return;
    const active = panel.contains(document.activeElement);
    const notesOpen = panel.querySelector('[data-ai-batch-notes]')?.open;
    panel.hidden = !showAiBatch();
    setHtml(panel, aiBatchContents());
    const notes = panel.querySelector('[data-ai-batch-notes]');
    if (notes && notesOpen) notes.open = true;
    if (active) panel.querySelector('[role="status"]')?.focus({ preventScroll: true });
    const save = element.querySelector('[data-save-results]');
    if (save) save.disabled = Boolean(aiBatch?.running);
  }

  const currentAiBatch = batch => aiBatch === batch && element.isConnected && session.status === 'marking'
    && session.started_at === batch.startedAt && api.cloudAccountId() === batch.accountId;

  async function runAiBatch(event, button) {
    if (!canAiBatch() || session.status !== 'marking' || aiBatch?.running) return;
    const retry = button.hasAttribute('data-ai-batch-retry');
    const candidates = questions.filter(question => aiBatchItem(question).status === (retry ? 'retry' : 'ready'));
    if (!candidates.length) return;
    const batch = { running: true, stage: 'marking', accountId: api.cloudAccountId(), startedAt: session.started_at };
    aiBatch = batch;
    const total = candidates.length;
    let next = 0;
    let checked = 0;
    let quota = false;
    let progressFrame = 0;
    const progress = () => {
      batch.message = `${batch.cancelled ? 'Stopping. ' : ''}${checked} of ${total} answers checked.`;
      refreshAiBatch();
    };
    progress();
    async function worker() {
      while (currentAiBatch(batch) && !batch.cancelled && !quota && next < total) {
        const question = candidates[next++];
        const outcome = await submitAiMark(question.question_id, batch);
        if (!currentAiBatch(batch)) return;
        checked++;
        if (outcome === 'quota') quota = true;
        progressFrame ||= requestAnimationFrame(() => {
          progressFrame = 0;
          if (currentAiBatch(batch)) progress();
        });
      }
    }
    try {
      // Each submission goes through the same authenticated score and meter as an individual mark.
      const workerCount = Math.min(total, AI_BATCH_CONCURRENCY);
      await Promise.all(Array.from({ length: workerCount }, () => worker()));
      batch.message = quota ? 'The AI marking limit was reached. You can self-mark the remaining answers.'
        : batch.cancelled ? `Stopped after checking ${checked} of ${total} answers. Review the suggestions or mark the remaining answers.`
          : `Checked ${checked} of ${total} answers. Review the suggestions and any answers still to check.`;
    } finally {
      if (progressFrame) cancelAnimationFrame(progressFrame);
      batch.running = false;
      if (currentAiBatch(batch)) refreshAiBatch();
    }
  }

  async function applyAiBatch() {
    if (!aiBatchEligible || session.status !== 'marking' || aiBatch?.running) return;
    const suggestions = aiBatchUnapplied();
    if (!suggestions.length) return;
    const batch = { running: true, stage: 'applying', accountId: api.cloudAccountId(), startedAt: session.started_at };
    aiBatch = batch;
    refreshAiBatch();
    let saved = 0;
    try {
      for (const question of suggestions) {
        if (!currentAiBatch(batch)) return;
        if (await acceptAiMark(question.question_id, { batch: true })) saved++;
      }
    } finally {
      batch.running = false;
      batch.message = saved ? `Added ${plural(saved, 'suggested mark')} to this attempt.` : 'No marks were added. Review the suggestions below.';
      if (currentAiBatch(batch)) refreshAiBatch();
    }
  }

  const aiMarkingNote = () => '';

  const savedInk = question => inkPreview(session.ink_answers?.[question.question_id], question.question_id);
  const answerBlock = (part) => {
    const question = answerQuestion(part);
    const answer = session.answers[question.question_id];
    const pages = scriptPages(question);
    return html`${answer
      ? html`<div><p class="label">Your answer</p><div class="answer-text">${answer}</div></div>`
      : !session.ink_answers?.[question.question_id] && !pages.length ? html`<p class="small muted">No typed answer for this question. Mark the work you did on paper.</p>` : ''}
      ${savedInk(question)}
      ${scriptPagesBlock(pages, question.question_id)}`;
  };
  /** The answer and its mark scheme; side by side when the answer has script pages. */
  const answerAndScheme = (question, scheme) => html`<div class="answer-scheme${scriptPages(answerQuestion(question)).length ? ' answer-scheme--split' : ''}">
    <div class="answer-scheme__answer">${answerBlock(question)}</div>
    <div class="answer-scheme__scheme">${scheme}</div>
  </div>`;

  // ───────────────────────────────── stage: answering ─────────────────────────────────

  const paused = () => session.timer.mode !== 'off' && !isRunning(session);
  const pausedPanel = () => {
    const remaining = remainingSeconds(session);
    const at = remaining !== null ? `${fmtClock(Math.max(remaining, 0))} left` : `${fmtClock(elapsedMs(session) / 1000)} in`;
    return html`<section class="paused-panel">
      <p class="hand">take a breather</p>
      <h1 tabindex="-1">Paused</h1>
      <p>The clock stopped at ${at}. The questions are hidden while you’re paused, so the timing stays fair.</p>
      <button type="button" class="btn btn--primary btn--lg" data-pause>${icon('play', { size: 18 })} Resume</button>
      <p class="small muted">${api.isSignedIn() ? 'Your answers are saved to your account across your devices.' : 'Your guest answers last until you refresh or close this page.'}</p>
    </section>`;
  };

  function drawRun(target = element) {
    if (wholePaper) return drawWholePaper();
    if (scrollMode) return drawScroll();
    const index = clamp(session.current_index, 0, questions.length - 1);
    const position = itemAt(index);
    if (items[position].group) return drawLinkedRun(position);
    const question = questions[index];
    const id = question.question_id;
    const last = position === items.length - 1;
    const revealed = Boolean(session.revealed[id]);
    const exam = session.timer.mode === 'countdown';
    const compare = each && revealed; // question and mark scheme side by side

    setHtml(
      target,
      html`<div class="runner ${exam ? 'runner--exam' : 'runner--practice'}">
        ${bar({ stage: 'run', question, position })}
        ${eachPalette(position)}
        ${paused()
          ? pausedPanel()
          : html`<div class="runner__grid ${compare ? 'runner__grid--compare' : ''}" ${compare ? '' : html`data-qlayout="below"`}>
        <article class="card ruled tilt-1 qview" data-zoom-src="Question ${questions.length > 1 ? position + 1 : question.question_number}">
          <i class="tape tape--c" aria-hidden="true"></i>
          <header class="qview__head">
            <h1 class="qview__num" tabindex="-1">
              ${questions.length > 1
                ? html`Question ${position + 1}<span class="muted"> of ${items.length}</span>`
                : html`Question ${question.question_number}`}
            </h1>
            <div class="row row--tight">${marksPill(question.marks)} ${zoomButton('question')}</div>
          </header>
          ${practiceFormulaeLinks([bundle.papersById.get(question.paper_id)])}
          ${practiceReferencePanel([bundle.papersById.get(question.paper_id)], { questions: [question] })}
          <div data-zoom-body ${compare ? '' : 'data-fit'}>${questionBody(question)}</div>
          ${mistakeSlot(question)}
        </article>
        <div class="stack runner__side">
        ${compare
          ? html`<article class="card ruled tilt-1 qview qview--scheme" data-zoom-src="Mark scheme · question ${questions.length > 1 ? position + 1 : question.question_number}">
              <i class="tape tape--c" aria-hidden="true"></i>
              <header class="qview__head">
                <h1 class="qview__num" tabindex="-1">Mark scheme</h1>
                <div class="row row--tight">${marksPill(question.marks)} ${zoomButton('mark scheme')}</div>
              </header>
              <div data-zoom-body>${markSchemeBody(question)}</div>
              ${reportFold({ key: question.question_id, units: [question], paper: bundle.papersById.get(question.paper_id) })}
            </article>
            <section class="card stack" data-run-scheme-marks>${marksInput(question)} ${session.timer.mode !== 'off' ? '' : aiControls(question)} ${aiMarkingNote()}</section>`
          : ''}
        <section class="card ruled tilt-3 answer-card${isChoice(question) ? ' answer-card--choice' : ''}" data-zoom-src="Your answer">
          <i class="tape tape--c" aria-hidden="true"></i>
          ${isChoice(question) ? choiceAnswer(question, { label: numberOf(question), title: true }) : html`
          ${ink.controls(id, { auto: true, marks: question.marks })}
          ${api.isSignedIn() ? '' : html`<span class="hand">guest answers are temporary</span>`}
          ${writtenAnswer({ question, value: session.answers[id], accessibleLabel: `Your answer to ${numberOf(question)}` })}`}
        </section>
        </div>
        </div>
        ${each
          ? html`<footer class="runner__nav runner__nav--pinned">
              ${revealed
                ? html`<button type="button" class="btn" data-unreveal="${id}">${icon('chevronLeft', { size: 16 })} Go back</button>
                    <span class="spacer"></span>
                    ${last
                      ? html`<button type="button" class="btn btn--primary" data-finish>Finish</button>`
                      : html`<button type="button" class="btn btn--primary" data-go="${items[position + 1]?.start}">Next question ${icon('chevronRight', { size: 16 })}</button>`}`
                : html`<button type="button" class="btn" data-flag="${id}" aria-pressed="${Boolean(session.flagged[id])}">
                      ${icon('flag', { size: 16 })} ${session.flagged[id] ? 'Flagged' : 'Flag question'}
                    </button>
                    <span class="spacer"></span>
                    ${position > 0 ? html`<button type="button" class="btn" data-go="${items[position - 1].start}">${icon('chevronLeft', { size: 16 })} Previous</button>` : ''}
                    ${last
                      ? html`<button type="button" class="btn" data-finish>Finish</button>`
                      : html`<button type="button" class="btn" data-go="${items[position + 1]?.start}">Next ${icon('chevronRight', { size: 16 })}</button>`}
                    <button type="button" class="btn btn--primary" data-reveal="${id}">${icon('eye', { size: 16 })} Mark scheme</button>`}
            </footer>`
          : html`<footer class="runner__nav">
          <button type="button" class="btn" data-flag="${id}" aria-pressed="${Boolean(session.flagged[id])}">
            ${icon('flag', { size: 16 })} ${session.flagged[id] ? 'Flagged' : 'Flag for review'}
          </button>
          <span class="spacer"></span>
          ${questions.length > 1
            ? html`<button type="button" class="btn" data-go="${items[position - 1]?.start ?? 0}" ${position === 0 ? 'disabled' : ''}>${icon('chevronLeft', { size: 16 })} Previous</button>`
            : ''}
          ${last
            ? html`<button type="button" class="btn btn--primary" data-finish>${each ? 'Finish' : 'Finish and mark'}</button>`
            : html`<button type="button" class="btn btn--primary" data-go="${items[position + 1]?.start}">Next ${icon('chevronRight', { size: 16 })}</button>`}
        </footer>`}`}
      </div>`,
    );
    if (target === element && !compare && !paused()) fitQuestions();
    return undefined;
  }

  /** The number row in mark-as-you-go sessions: one button per question (a linked question is one). */
  function eachPalette(current) {
    if (items.length < 2) return '';
    return html`<nav class="palette" aria-label="Questions">
      ${items.map((item, position) => {
        const ids = item.questions.map((question) => question.question_id);
        const state = [
          position === current ? 'is-current' : '',
          ids.some(answered) ? 'is-answered' : '',
          ids.some((id) => session.flagged[id]) ? 'is-flagged' : '',
          ids.every((id) => session.marks[id] != null) ? 'is-marked' : '',
        ].join(' ');
        const notes = [ids.some((id) => session.flagged[id]) ? 'flagged' : '', ids.every((id) => session.marks[id] != null) ? 'marked' : ''].filter(Boolean).join(', ');
        return html`<button type="button" class="palette__item ${state}" data-go="${item.start}" aria-label="Question ${position + 1}${notes ? ` (${notes})` : ''}" aria-current="${position === current ? 'true' : 'false'}">
          ${position + 1}
        </button>`;
      })}
    </nav>`;
  }

  /** One linked question's parts, each with its own answer box (and, once revealed, scheme and marks). */
  function linkedParts(item, { scheme = false, fit = false, placeholder = 'Type your working here, or answer on paper.' } = {}) {
    const { entry } = item;
    return html`${linkedNote(entry)}
      <div data-zoom-body data-question-flow ${fit ? 'data-fit' : ''}>
        <div class="qgroup__intro">${linkedIntro(entry)}</div>
        ${item.questions.map((part) => {
          const label = linkedPartLabel(part, entry);
          const uses = linkedUses(part, entry);
          const spag = linkedSpagSource(part, entry);
          return html`<section class="runner__part qgroup__part" aria-label="Part ${label}" ${spag ? html`data-shared-answer="${part.question_id}"` : ''}>
            <div class="qsplit__head"><span class="field__label qgroup__partlabel"><b>${scheme ? 'Mark scheme ' : 'Part '}${label}</b><span class="small muted">${plural(part.marks, 'mark')}</span>${uses.length && !scheme ? html`<span class="qgroup__uses">${icon('chevronLeft', { size: 12 })} uses your answer to ${uses.join(' and ')}</span>` : ''}</span></div>
            ${scheme ? markSchemeBody(part, { wholeQuestion: false }) : linkedPartBody(part, entry)}
            ${scheme ? answerBlock(part) : ''}
            ${scheme
              ? html`${marksInput(part, `Marks for ${label}, out of ${part.marks}`)} ${session.timer.mode !== 'off' ? '' : aiControls(part)}`
              : spag ? '' : isChoice(part) ? choiceAnswer(part, { label: numberOf(part) }) : html`${ink.controls(part.question_id, { auto: true, marks: part.marks })}
                ${writtenAnswer({ question: part, value: session.answers[part.question_id], label: `Your answer to ${label}`,
                  accessibleLabel: `Your answer to ${numberOf(part)}`, placeholder })}`}
          </section>`;
        })}
        ${linkedReferences(entry)}
      </div>`;
  }

  function drawLinkedRun(position) {
    const item = items[position];
    const id = item.questions[0].question_id;
    const ref = linkedRef(item.entry, bundle.papersById);
    const revealed = Boolean(session.revealed[id]);
    const last = position === items.length - 1;
    const exam = session.timer.mode === 'countdown';
    const total = sum(item.questions, (part) => part.marks);
    setHtml(
      element,
      html`<div class="runner ${exam ? 'runner--exam' : 'runner--practice'}">
        ${bar({ stage: 'run', question: item.questions[0], position })}
        ${eachPalette(position)}
        ${paused()
          ? pausedPanel()
          : html`<article class="card ruled tilt-1 qview qgroup ${revealed ? 'qview--scheme' : ''}" data-zoom-src="Question ${position + 1} · ${ref}">
              <i class="tape tape--c" aria-hidden="true"></i>
              <header class="qview__head">
                <h1 class="qview__num" tabindex="-1">${items.length > 1 ? html`Question ${position + 1}<span class="muted"> of ${items.length}</span>` : html`Question ${item.questions[0].question_number}`}<span class="muted"> · ${ref}</span></h1>
                <div class="row row--tight">${marksPill(total)} ${zoomButton('question')}</div>
              </header>
              ${api.isSignedIn() ? '' : html`<span class="hand">guest answers are temporary</span>`}
              ${practiceFormulaeLinks(item.questions.map(part => bundle.papersById.get(part.paper_id)))}
              ${practiceReferencePanel(item.questions.map(part => bundle.papersById.get(part.paper_id)), { questions: item.questions })}
              ${linkedParts(item, { scheme: revealed && each, fit: !revealed })}
              ${revealed && each ? reportFold({ key: id, units: item.questions, paper: bundle.papersById.get(item.questions[0].paper_id), group: item.questions.length > 1 }) : ''}
              ${revealed && each ? aiMarkingNote() : ''}
            </article>`}
        ${each
          ? html`<footer class="runner__nav runner__nav--pinned">
              ${revealed
                ? html`<button type="button" class="btn" data-unreveal="${id}">${icon('chevronLeft', { size: 16 })} Go back</button>
                    <span class="spacer"></span>
                    ${last
                      ? html`<button type="button" class="btn btn--primary" data-finish>Finish</button>`
                      : html`<button type="button" class="btn btn--primary" data-go="${items[position + 1].start}">Next question ${icon('chevronRight', { size: 16 })}</button>`}`
                : html`<button type="button" class="btn" data-flag="${id}" aria-pressed="${Boolean(session.flagged[id])}">
                      ${icon('flag', { size: 16 })} ${session.flagged[id] ? 'Flagged' : 'Flag question'}
                    </button>
                    <span class="spacer"></span>
                    ${position > 0 ? html`<button type="button" class="btn" data-go="${items[position - 1].start}">${icon('chevronLeft', { size: 16 })} Previous</button>` : ''}
                    ${last
                      ? html`<button type="button" class="btn" data-finish>Finish</button>`
                      : html`<button type="button" class="btn" data-go="${items[position + 1].start}">Next ${icon('chevronRight', { size: 16 })}</button>`}
                    <button type="button" class="btn btn--primary" data-reveal="${id}">${icon('eye', { size: 16 })} Mark scheme for all parts</button>`}
            </footer>`
          : html`<footer class="runner__nav">
              <button type="button" class="btn" data-flag="${id}" aria-pressed="${Boolean(session.flagged[id])}">${icon('flag', { size: 16 })} ${session.flagged[id] ? 'Flagged' : 'Flag for review'}</button>
              <span class="spacer"></span>
              ${items.length > 1 ? html`<button type="button" class="btn" data-go="${items[position - 1]?.start ?? 0}" ${position === 0 ? 'disabled' : ''}>${icon('chevronLeft', { size: 16 })} Previous</button>` : ''}
              ${last
                ? html`<button type="button" class="btn btn--primary" data-finish>Finish and mark</button>`
                : html`<button type="button" class="btn btn--primary" data-go="${items[position + 1].start}">Next ${icon('chevronRight', { size: 16 })}</button>`}
            </footer>`}
      </div>`,
    );
    if (!paused() && !revealed) fitQuestions();
    return undefined;
  }

  // ── scrolling list (papers and timed tests marked at the end) ──

  const flagButton = (id) => html`<button type="button" class="btn btn--sm runner__flag" data-flag="${id}" aria-pressed="${Boolean(session.flagged[id])}">
    ${icon('flag', { size: 15 })} <span data-flag-label>${session.flagged[id] ? 'Flagged' : 'Flag for review'}</span>
  </button>`;

  function paletteItem(item, position, current) {
    const ids = item.questions.map((question) => question.question_id);
    const flagged = ids.some((id) => session.flagged[id]);
    const state = [
      position === current ? 'is-current' : '',
      ids.some(answered) ? 'is-answered' : '',
      flagged ? 'is-flagged' : '',
    ].join(' ');
    const label = fullPaper ? paperItemNumber(item) : position + 1;
    return html`<button type="button" class="palette__item ${state}" data-jump="${position}" aria-label="Question ${label}${flagged ? ' (flagged)' : ''}" aria-current="${position === current ? 'true' : 'false'}">${label}</button>`;
  }

  function paperItemNumber(item) {
    return (item.group ? linkedRef(item.entry) : questionRef(item.questions[0])).replace(/^Q/, '');
  }

  function drawScroll() {
    // In the scrolling list the remembered position counts questions as shown (a linked question is one).
    const current = clamp(session.current_index, 0, items.length - 1);
    const many = items.length > 1;
    setHtml(
      element,
      html`<div class="runner runner--scroll">
        <div class="runner__top">
          ${bar({ stage: 'run' })}
          ${many ? html`<nav class="palette" aria-label="Jump to a question">${items.map((item, position) => paletteItem(item, position, current))}</nav>` : ''}
        </div>
        ${paused()
          ? pausedPanel()
          : html`<div class="runner__list">
              ${fullPaper ? html`<header class="stack stack--sm">
                <h1 class="h2" tabindex="-1">${session.title}</h1>
                <p class="small muted">${[sessionLevel, subject.board, paperCode(paper, subject), session.total_marks != null ? `${session.total_marks} marks` : null].filter(Boolean).join(' · ')}</p>
              </header>` : ''}
              ${fullPaper ? html`${paperInstructions()}${scriptCard(script, { busy: scriptBusy, sitting: true })}` : html`
                ${practiceFormulaeLinks(questions.map(question => bundle.papersById.get(question.paper_id)))}
                ${practiceReferencePanel(questions.map(question => bundle.papersById.get(question.paper_id)), { questions })}
              `}
              ${items.map((item, position) => {
                const question = item.questions[0];
                const id = question.question_id;
                const label = fullPaper ? `Question ${paperItemNumber(item)}` : `Question ${many ? position + 1 : question.question_number}`;
                const title = !fullPaper && many ? html`${label}<span class="muted"> of ${items.length}</span>` : label;
                const section = fullPaper && question.section && question.section !== items[position - 1]?.questions[0].section
                  ? html`<p class="field__label runner__paper-section">${question.section}</p>` : '';
                if (item.group) {
                  return html`<section class="runner__item" data-item="${position}" id="runner-q${position + 1}" aria-label="${label}">
                    ${section}
                    <article class="card ruled qview qgroup" data-zoom-src="${label}">
                      <i class="tape tape--c" aria-hidden="true"></i>
                      <header class="qview__head">
                        ${position === 0 && !fullPaper ? html`<h1 class="sr-only" tabindex="-1">${session.title}</h1>` : ''}
                        <h2 class="qview__num">${title}${!fullPaper ? html`<span class="muted"> · ${linkedRef(item.entry, bundle.papersById)}</span>` : ''}</h2>
                        <div class="row row--tight">${marksPill(sum(item.questions, (part) => part.marks))} ${zoomButton('question')}</div>
                      </header>
                      ${api.isSignedIn() ? '' : html`<span class="hand">guest answers are temporary</span>`}
                      ${linkedParts(item, { placeholder: 'Optional. Type your working here, or answer on paper.' })}
                      <div class="row" style="margin-top:12px">${flagButton(id)}</div>
                    </article>
                  </section>`;
                }
                return html`<section class="runner__item" data-item="${position}" id="runner-q${position + 1}" aria-label="${label}">
                  ${section}
                  <div class="runner__grid" data-qlayout="below">
                    <article class="card ruled qview" data-zoom-src="${label}">
                      <i class="tape tape--c" aria-hidden="true"></i>
                      <header class="qview__head">
                        ${position === 0 && !fullPaper ? html`<h1 class="sr-only" tabindex="-1">${session.title}</h1>` : ''}
                        <h2 class="qview__num">
                          ${title}${!fullPaper && question.part_label ? html`<span class="muted"> · Part ${question.part_label}</span>` : ''}
                        </h2>
                        <div class="row row--tight">${marksPill(question.marks)} ${zoomButton('question')}</div>
                      </header>
                      <div data-zoom-body data-fit>${questionBody(question)}</div>
                      ${mistakeSlot(question)}
                    </article>
                    <div class="stack runner__side">
                      <section class="card ruled answer-card${isChoice(question) ? ' answer-card--choice' : ''}" data-zoom-src="Your answer · ${label.toLowerCase()}">
                        <i class="tape tape--c" aria-hidden="true"></i>
                        ${isChoice(question) ? choiceAnswer(question, { label, title: true }) : html`
                        ${ink.controls(id, { auto: true, marks: question.marks })}
                        ${api.isSignedIn() ? '' : html`<span class="hand">guest answers are temporary</span>`}
                        ${writtenAnswer({ question, value: session.answers[id], accessibleLabel: `Your answer to ${label}` })}`}
                      </section>
                      ${flagButton(id)}
                    </div>
                  </div>
                </section>`;
              })}
              <footer class="runner__end">
                <p class="muted">That’s the last question.</p>
                <button type="button" class="btn btn--primary" data-finish>Finish and mark</button>
              </footer>
            </div>`}
      </div>`,
    );
    if (!paused()) {
      fitQuestions();
      if (current > 0) requestAnimationFrame(() => scrollToItem(current, 'auto'));
    }
    return undefined;
  }

  const topOffset = () => ($('.runner__top', element)?.offsetHeight || 0) + 12;

  function scrollToItem(position, behavior = 'smooth') {
    const target = $(`[data-item="${position}"]`, element);
    if (!target) return;
    window.scrollTo({ top: target.getBoundingClientRect().top + window.scrollY - topOffset(), behavior });
  }

  // Strip spare printed answer lines without moving an editor while the pupil is using it.
  let layoutObserver;
  function fitQuestions() {
    layoutObserver?.disconnect();
    const bodies = $$('[data-fit], [data-question-flow]', element);
    const strokes = inkStrokeCount();
    const tidy = body => tidyQuestionImages(body, { whenIdle: whenInkIdle, wrote: () => inkStrokeCount() !== strokes });
    if (scrollMode) layoutObserver = observeQuestionLayouts(bodies, tidy);
    else bodies.forEach(tidy);
  }

  // The number row follows the question in view, and remembers it for when the student returns.
  let scrollFrame = 0;
  const onScroll = () => {
    if (scrollFrame || !scrollMode || session.status !== 'in_progress') return;
    scrollFrame = requestAnimationFrame(() => {
      scrollFrame = 0;
      const items = $$('[data-item]', element);
      if (!items.length) return;
      const line = topOffset() + window.innerHeight * 0.25;
      let current = 0;
      items.forEach((item, position) => { if (item.getBoundingClientRect().top <= line) current = position; });
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) current = items.length - 1;
      if (current === session.current_index) return;
      session.current_index = current;
      persist();
      $$('.palette__item', element).forEach((button, position) => {
        button.classList.toggle('is-current', position === current);
        button.setAttribute('aria-current', position === current ? 'true' : 'false');
      });
    });
  };
  const onResize = debounce(() => { if (session.status === 'in_progress') fitQuestions(); }, 250);
  window.addEventListener('resize', onResize);
  if (scrollMode) window.addEventListener('scroll', onScroll, { passive: true });

  function drawWholePaper() {
    const pdf = isSafeUrl(paper?.full_paper_pdf_url) ? paper.full_paper_pdf_url : null;
    const countdown = fmtMinutes(session.time_limit_minutes);
    const pacing = session.extra_time_pct
      ? `You have ${countdown}: ${optionPractice ? 'option practice of' : "the exam's"} ${fmtMinutes(session.base_minutes)} plus your ${session.extra_time_pct}% extra time.`
      : `You have ${countdown}${optionPractice ? ' for this option practice' : ', as in the exam'}.`;
    setHtml(
      element,
      html`<div class="runner">
        ${bar({ stage: 'run' })}
        ${session.timer.mode !== 'off' && !isRunning(session)
          ? banner(html`<strong>Paused.</strong> The clock is stopped. <button type="button" class="linkbtn" data-pause>Resume</button>`, { type: 'warn' })
          : ''}
        <article class="card stack">
          <h1 class="h2" tabindex="-1">${optionPractice ? 'Practise the option' : 'Sit the paper'}</h1>
          ${optionPractice ? html`<p class="muted">${optionPractice}</p>` : ''}
          <p class="muted">
            Work through the paper from its PDF or a printed copy. ${session.timer.mode === 'countdown' ? pacing : 'There is no time limit.'}
            When you finish, mark it with the mark scheme and enter your total out of ${session.total_marks}.
          </p>
          <div class="row">
            ${pdf
              ? html`<a class="btn" href="${pdf}" target="_blank" rel="noopener">${icon('file')} Open the question paper</a>`
              : paper?.official_source_url
                ? html`<a class="btn" href="${paper.official_source_url}" target="_blank" rel="noopener">Find it on the ${subject.board} site ${icon('external', { size: 15 })}</a>`
                : ''}
            ${assessmentResourceLinks(paper)}
            <button type="button" class="btn btn--primary" data-finish>Finish and enter marks</button>
          </div>
          ${pdf ? html`<iframe class="pdfframe" src="${pdf}" title="Question paper"></iframe>` : ''}
        </article>
        ${fullPaper ? scriptCard(script, { busy: scriptBusy, sitting: true, tagged: false }) : ''}
      </div>`,
    );
  }

  // ───────────────────────────────── stage: marking ─────────────────────────────────

  function markbarText() {
    const awarded = sum(questions, (question) => session.marks[question.question_id] || 0);
    const max = sum(questions, (question) => question.marks);
    return `${markedCount()} of ${questions.length} marked · ${awarded}/${max} so far`;
  }

  function drawMarking() {
    const markScheme = isSafeUrl(paper?.full_mark_scheme_pdf_url) ? paper.full_mark_scheme_pdf_url : null;
    setHtml(
      element,
      html`<div class="runner">
        ${bar({ stage: 'mark' })}
        <header class="mark-head">
          <h1 tabindex="-1">${wholePaper ? 'Mark your paper' : 'Mark your answers'}</h1>
          <span class="hand">you took ${fmtDuration(elapsedMs(session) / 1000)}${session.time_limit_minutes ? ` of ${fmtMinutes(session.time_limit_minutes)}${session.extra_time_pct ? ` (with ${session.extra_time_pct}% extra time)` : ''}` : ''}</span>
          ${wholePaper
            ? ''
            : html`<p class="muted">Compare each answer with its mark scheme and enter the marks you earned. Be strict: only give a mark where the mark scheme allows it.</p>`}
        </header>
        ${aiBatchEligible ? html`<section class="ai-marking ai-marking--batch" data-ai-batch aria-label="AI marking for this attempt" ${showAiBatch() ? '' : 'hidden'}>${aiBatchContents()}</section>` : ''}
        ${practiceFormulaeLinks(wholePaper ? [paper] : questions.map(question => bundle.papersById.get(question.paper_id)), { marking: true })}
        ${!wholePaper && practiceReferencePanel(questions.map(question => bundle.papersById.get(question.paper_id)), { questions, includeSynergy: false })}
        ${fullPaper ? scriptCard(script, { busy: scriptBusy, tagged: !wholePaper }) : ''}
        ${wholePaper
          ? html`<section class="card ruled stack mark-step">
              <i class="tape tape--c" aria-hidden="true"></i>
              <h2 class="card__title">1. Open the mark scheme</h2>
              <p>Mark your script with ${subject.board}’s official mark scheme. Be strict: only give a mark where the mark scheme allows it.</p>
              <div class="row">
                ${markScheme
                  ? html`<a class="btn" href="${markScheme}" target="_blank" rel="noopener">${icon('checkCircle')} Open the mark scheme</a>`
                  : paper?.official_source_url
                    ? html`<a class="btn" href="${paper.official_source_url}" target="_blank" rel="noopener">Find the mark scheme on the ${subject.board} site ${icon('external', { size: 15 })}</a>`
                    : ''}
                ${assessmentResourceLinks(paper, { review: true })}
                ${paperReportLink()}
              </div>
            </section>
            <section class="card ruled stack mark-step">
              <i class="tape tape--c" aria-hidden="true"></i>
              <h2 class="card__title">2. Enter your total</h2>
              <label class="field" style="max-width:260px">
                <span class="field__label">Marks out of ${session.total_marks}</span>
                <input class="input" type="number" min="0" max="${session.total_marks}" step="1" inputmode="numeric" value="${session.total_awarded ?? ''}" data-total />
              </label>
            </section>`
          : items.map((item, index) => {
              if (item.group) {
                const { entry } = item;
                return html`<article class="card ruled stack markcard">
                  <header class="row row--between">
                    <h2 class="h2">${fullPaper ? linkedRef(entry) : `Question ${index + 1}`}</h2>
                    <div class="row row--tight">${item.questions.some((part) => session.flagged[part.question_id]) ? html`<span class="tag">${icon('flag', { size: 13 })} Flagged</span>` : ''} ${marksPill(entry.marks)}</div>
                  </header>
                  <details class="fold" data-question-flow>
                    <summary>Show the question</summary>
                    ${linkedIntro(entry)}
                    ${item.questions.map((part) => html`<section class="stack stack--sm qgroup__part">
                      <h3 class="field__label">Part ${linkedPartLabel(part, entry)}</h3>
                      ${linkedPartBody(part, entry)}
                    </section>`)}
                    ${linkedReferences(entry)}
                  </details>
                  ${item.questions.map((part) => {
                    const label = linkedPartLabel(part, entry);
                    return html`<section class="stack stack--sm qgroup__part" aria-label="Part ${label}">
                      <h3 class="field__label">Part ${label} · ${plural(part.marks, 'mark')}</h3>
                      ${answerAndScheme(part, html`<p class="label">Mark scheme</p>${markSchemeBody(part, { wholeQuestion: false })}`)}
                      ${marksInput(part, `Marks for ${label}, out of ${part.marks}`)}
                      ${aiControls(part)}
                    </section>`;
                  })}
                  ${markingReport(item.questions.at(-1))}
                </article>`;
              }
              const [question] = item.questions;
              return html`<article class="card ruled stack markcard">
                  <header class="row row--between">
                    <h2 class="h2">${numberOf(question)}</h2>
                    <div class="row row--tight">${session.flagged[question.question_id] ? html`<span class="tag">${icon('flag', { size: 13 })} Flagged</span>` : ''} ${marksPill(question.marks)}</div>
                  </header>
                  <details class="fold">
                    <summary>Show the question</summary>
                    ${questionBody(question)}
                  </details>
                  ${answerAndScheme(question, html`<p class="label" style="margin-bottom:6px">Mark scheme</p>${markSchemeBody(question)}`)}
                  ${markingReport(question)}
                  ${marksInput(question)}
                  ${aiControls(question)}
                </article>`;
            })}
        <div class="markbar">
          <p class="num" data-markbar>${wholePaper ? 'Enter your total to finish' : markbarText()}</p>
          <button type="button" class="btn btn--primary btn--lg" data-save-results ${aiBatch?.running ? 'disabled' : ''}>Save results</button>
        </div>
      </div>`,
    );
  }

  // ───────────────────────────────── stage: results ─────────────────────────────────

  function drawResults() {
    const result = session.result;
    const rag = ragFor(result.percentage);
    const scored = questions.filter((question) => session.marks[question.question_id] != null);
    const topics = new Map();
    for (const question of scored) {
      const entry = topics.get(topicOf(question)) || { awarded: 0, max: 0 };
      entry.awarded += session.marks[question.question_id];
      entry.max += question.marks;
      topics.set(topicOf(question), entry);
    }
    const target = targetGrade(subject);
    const band = target && result.grade ? targetBand(result.grade, target, subject.grade_scheme) : null;
    // Below target (or, with no target/grade, a red score) is flagged plainly as needing improvement.
    const belowTarget = band === 'developing' || band === 'needs_work';
    // An older attempt saved with every mark blank has no score: show that, not 0% in red.
    const nothingMarked = !wholePaper && !result.max_marks;
    const needsImprovement = !nothingMarked && (belowTarget || (!band && rag === 'red'));
    const weakTopics = [...topics]
      .map(([name, entry]) => ({ name, share: percent(entry.awarded, entry.max) }))
      .filter((topic) => topic.share < 60)
      .sort((x, y) => x.share - y.share)
      .slice(0, 3);
    const history = session.paper_id
      ? paperHistory(api.getProgress().paper_attempts).filter((attempt) => attempt.paper_id === session.paper_id).reverse().slice(-5)
      : [];
    const levels = byDifficulty(
      scored.map((question) => ({ difficulty: question.difficulty, marks_awarded: session.marks[question.question_id], max_marks: question.marks })),
    ).filter((level) => level.count);

    setHtml(
      element,
      html`<div class="runner">
        ${bar({ stage: 'result' })}
        ${resultSaveFailed ? banner(html`Could not save your results. <button type="button" class="linkbtn" data-retry-save>Try saving again</button>`, { type: 'warn' }) : ''}
        ${!api.isSignedIn() ? banner(html`Your results are temporary. <a href="${links.signup('/hub')}">Create a free account</a> to save and track your marks and progress across your devices.`) : ''}
        <section class="card ruled result-hero">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="result-hero__left">
            <p class="hand">${KIND_LABELS[session.kind].toLowerCase()} complete</p>
            ${result.questions_unmarked ? html`<p class="small muted">${plural(result.questions_unmarked, 'question')} left unmarked. This score covers marked questions only and is not a full paper result.</p>` : ''}
            <h1 class="result-hero__score" tabindex="-1"${resultSaveFailed ? '' : html` aria-describedby="result-storage"`}>
              ${nothingMarked
                ? html`<span class="result-hero__value">Not marked</span>`
                : html`<span class="result-hero__value">${result.marks_awarded}</span><span class="result-hero__max"> / ${result.max_marks}</span>`}
            </h1>
            ${nothingMarked ? html`<p class="small muted">No question was given a mark, so there is no score. Try these again to answer and mark them.</p>` : ''}
          </div>
          <div class="result-hero__right">
            <div class="row" style="gap:16px;flex-wrap:nowrap">
              ${result.grade ? html`<span class="grade-stamp grade-stamp--lg" data-band="${band || ''}" data-rag="${band ? '' : rag}">${result.grade}</span>` : ''}
              <div>
                ${nothingMarked ? '' : html`<p class="result-hero__pct">${fmtPercent(result.percentage)}</p>`}
                <p class="muted">
                  ${[
                    result.grade ? `grade ${result.grade} on ${paper?.grade_boundaries?.length ? 'this paper’s boundaries' : 'indicative boundaries'}` : '',
                    band ? TARGET_BANDS[band].label.toLowerCase() + ` (target ${target})` : '',
                    result.duration_seconds ? `${fmtDuration(result.duration_seconds)}${session.time_limit_minutes ? ` of ${fmtMinutes(session.time_limit_minutes)}${session.extra_time_pct ? ` (${session.extra_time_pct}% extra time)` : ''}` : ''}` : '',
                  ].filter(Boolean).join(' · ')}
                </p>
              </div>
            </div>
            ${nothingMarked ? '' : meter(result.percentage, rag, `Score ${fmtPercent(result.percentage)}`)}
            <div class="row">
              <a class="btn btn--primary" href="${exitHref}" data-exit>${backLabel(exitRoute)}</a>
              ${api.isSignedIn() ? html`<a class="btn" href="${links.hub()}">Open the Data Hub</a>` : html`<a class="btn" href="${links.signup('/hub')}">Create a free account</a>`}
              ${wholePaper ? paperReportLink() : ''}
              ${!resultSaveFailed && (questions.length || sessionPaper) ? html`<button type="button" class="btn" data-retry>${icon('refresh', { size: 16 })} ${session.kind === 'full_paper' ? 'Sit it again' : 'Try these again'}</button>` : ''}
            </div>
            ${resultSaveFailed ? '' : html`<p id="result-storage" class="small muted" role="status"><span class="rag-dot" data-rag="green" style="width:10px;height:10px;vertical-align:-1px"></span> ${api.isSignedIn() ? 'Saved to your account and added to your Data Hub.' : 'Guest results are temporary. Create an account to save them across your devices.'}</p>`}
          </div>
        </section>
        ${needsImprovement
          ? html`<section class="card improve-note" data-band="${band || 'needs_work'}" role="note">
              <h2 class="improve-note__title">${belowTarget ? `Below your target of ${target}: this needs improvement` : 'This score needs improvement'}</h2>
              <p>${belowTarget
                ? `You got grade ${result.grade}, ${band === 'developing' ? 'one grade' : 'two or more grades'} under your target. `
                : ''}${weakTopics.length
                ? html`Focus on: ${weakTopics.map((topic, i) => html`${i ? ', ' : ''}<b>${topic.name}</b> (${fmtPercent(topic.share)})`)}. Re-read the mark scheme for the questions you dropped marks on, then try them again.`
                : 'Go through the mark scheme for the questions you dropped marks on, then try them again.'}</p>
            </section>`
          : ''}
        ${scored.length > 1 || history.length > 1
          ? html`<div class="result-cards">
              ${scored.length > 1
                ? html`<section class="card ruled tilt-2">
                    <i class="tape tape--l" aria-hidden="true"></i>
                    <h2 class="card__title">By topic</h2>
                    <div class="meterlist">
                      ${[...topics].map(([name, entry]) => {
                        const share = percent(entry.awarded, entry.max);
                        return html`<span class="meterlist__name">${name}</span>${meter(share, ragFor(share), `${name}: ${fmtPercent(share)}`)}
                          <span class="meterlist__value">${entry.awarded}/${entry.max}</span>`;
                      })}
                    </div>
                  </section>
                  <section class="card ruled tilt-3">
                    <i class="tape tape--r" aria-hidden="true"></i>
                    <h2 class="card__title">By difficulty</h2>
                    <div class="meterlist">
                      ${levels.map(
                        (level) =>
                          html`<span class="meterlist__name">${level.label}</span>${meter(level.percentage, level.rag, `${level.label}: ${fmtPercent(level.percentage)}`)}
                            <span class="meterlist__value">${level.awarded}/${level.max}</span>`,
                      )}
                    </div>
                  </section>`
                : ''}
              ${history.length > 1
                ? html`<section class="card ruled tilt-1">
                    <i class="tape tape--c" aria-hidden="true"></i>
                    <h2 class="card__title">This paper over time</h2>
                    <div class="minibars" role="img" aria-label="${history.map((attempt) => `${fmtDate(attempt.timestamp)}: ${fmtPercent(attempt.percentage)}`).join(', ')}">
                      ${history.map(
                        (attempt, index) =>
                          html`<span class="minibars__col ${index === history.length - 1 ? 'is-now' : ''}">
                            <b>${fmtPercent(attempt.percentage)}</b>
                            <i style="height:${Math.max(4, attempt.percentage)}%"></i>
                            <small>${index === history.length - 1 ? 'This time' : fmtDate(attempt.timestamp).replace(/ \d{4}$/, '')}</small>
                          </span>`,
                      )}
                    </div>
                  </section>`
                : ''}
            </div>`
          : ''}
        ${fullPaper ? scriptCard(script, { busy: scriptBusy, tagged: !wholePaper }) : ''}
        ${questions.length
          ? html`<section class="card ruled review-card">
              <i class="tape tape--c" aria-hidden="true"></i>
              <h2 class="card__title">Review</h2>
              ${practiceFormulaeLinks(questions.map(question => bundle.papersById.get(question.paper_id)))}
              ${practiceReferencePanel(questions.map(question => bundle.papersById.get(question.paper_id)), { questions, includeSynergy: false })}
              <p class="hand">open a question to see your answer next to the mark scheme</p>
              ${items.map((item) => {
                if (item.group) {
                  const marks = item.questions.map((part) => session.marks[part.question_id]);
                  const anyMarked = marks.some((mark) => mark != null);
                  const key = item.questions[0].question_id;
                  return html`<details class="fold fold--row" ${items.length === 1 ? 'open' : ''}>
                    <summary>
                      <span class="fold__title">${linkedRef(item.entry, bundle.papersById)}</span>
                      <span class="spacer"></span>
                      ${anyMarked ? html`<span class="review-card__marks">${sum(marks, (mark) => mark || 0)}/${item.entry.marks}</span>` : html`<span class="small muted">Not marked</span>`}
                    </summary>
                    <div class="stack" style="padding-top:12px" data-question-flow>
                      ${linkedIntro(item.entry)}
                      ${item.questions.map((part, index) => html`<section class="stack stack--sm qgroup__part">
                        <h3 class="field__label">Part ${linkedPartLabel(part, item.entry)} · ${marks[index] ?? 'Unmarked'}/${part.marks}</h3>
                        ${linkedPartBody(part, item.entry)}
                        ${answerAndScheme(part, html`<p class="label">Mark scheme</p>${markSchemeBody(part, {wholeQuestion: false})}`)}
                      </section>`)}
                      ${linkedReferences(item.entry)}
                      ${reportFold({key, units: item.questions, paper: bundle.papersById.get(item.entry.paper_id), group: true})}
                    </div>
                  </details>`;
                }
                const question = item.questions[0];
                const marks = session.marks[question.question_id];
                const share = marks == null ? null : percent(marks, question.marks);
                return html`<details class="fold fold--row" ${items.length === 1 ? 'open' : ''}>
                  <summary>
                    <span class="fold__title">${numberOf(question)}</span>
                    <span class="tag">${topicOf(question)}</span>
                    ${answered(question.question_id) ? '' : html`<span class="small muted">no answer</span>`}
                    <span class="spacer"></span>
                    ${marks == null ? html`<span class="small muted">Not marked</span>` : html`<span class="rag-dot" data-rag="${ragFor(share)}"></span><span class="review-card__marks">${marks}/${question.marks}</span>`}
                  </summary>
                  <div class="stack" style="padding-top:12px">
                    ${questionBody(question)}
                    ${answerAndScheme(question, html`<p class="label" style="margin-bottom:6px">Mark scheme</p>${markSchemeBody(question)}`)}
                    ${items[itemIndexOf.get(question.question_id)].questions.length === 1 ? markingReport(question) : ''}
                  </div>
                </details>
                ${items[itemIndexOf.get(question.question_id)].questions.length > 1 ? markingReport(question) : ''}`;
              })}
            </section>`
          : ''}
      </div>`,
    );
  }

  function draw({ focus = true } = {}) {
    ink.beforeRender();
    if (session.status === 'completed') drawResults();
    else if (session.status === 'marking') drawMarking();
    else drawRun();
    bindInkPreviews(element);
    if (script) hydrateRecordImages(element, script);
    if (session.status === 'in_progress') ink.afterRender();
    startCapabilityChecks();
    if (focus) $('h1', element)?.focus({ preventScroll: true });
  }

  // ───────────────────────────────── actions ─────────────────────────────────

  /** Unmarked questions with a typed or handwritten answer. */
  const answeredUnmarked = () => questions.filter((question) => !Number.isInteger(session.marks[question.question_id]) && (String(session.answers[question.question_id] || '').trim() || session.ink_answers?.[question.question_id]));
  const unmarkedMessage = (unmarked) => `${plural(unmarked, 'question')} ${unmarked === 1 ? 'has' : 'have'} no mark and will be left out of the score.`;

  /**
   * Waits for handwriting to reach this device's storage. If a write still fails, the student
   * chooses: stay (the strokes are kept in this tab and retried) or carry on without them.
   */
  async function inkStored() {
    if (await ink.flush()) return true;
    return confirmDialog({
      title: 'Handwriting not saved',
      message: 'At least one handwritten answer could not be saved on this device, even after a retry. Stay on this page to keep it, or carry on and it may be lost.',
      cancelLabel: 'Stay and keep it',
      confirmLabel: 'Carry on anyway',
      danger: true,
    });
  }

  let savingResults = false;
  async function complete() {
    if (savingResults) return;
    savingResults = true;
    try {
      if (!(await inkStored())) return;
      await finishSession(session, { questions, subject, paper, totalAwarded: session.total_awarded });
      resultSaveFailed = false;
      draw();
      window.scrollTo(0, 0);
    } catch {
      if (session.status === 'completed') {
        resultSaveFailed = true;
        draw();
        window.scrollTo(0, 0);
      } else {
        toast('Could not calculate your results. Try again.', { type: 'error' });
      }
    } finally {
      savingResults = false;
    }
  }

  async function finishAnswering() {
    if (each) {
      const written = answeredUnmarked();
      if (markedCount() === 0) {
        // Nothing marked: nothing to record. An answer (typed or handwritten) is not kept as a separate
        // "mark later" record, so ask first: Cancel keeps the attempt and its handwriting resumable.
        const hasInk = written.some((question) => session.ink_answers?.[question.question_id]);
        if (written.length && !(await confirmDialog({
          title: 'Leave without marking?',
          message: hasInk
            ? 'No marks were given, so nothing will be recorded and this attempt, including your handwritten answers, is deleted. Cancel to go back and mark them.'
            : 'No marks were given, so nothing will be recorded.',
          confirmLabel: 'Leave',
          danger: hasInk,
        }))) return;
        removed = true;
        await api.deleteSession(session.session_id);
        leave();
        return;
      }
      const unmarked = questions.length - markedCount();
      if (unmarked > 0) {
        const proceed = await confirmDialog({
          title: 'Finish now?',
          message: unmarkedMessage(unmarked),
          confirmLabel: 'Finish',
        });
        if (!proceed) return;
      }
      return complete();
    }
    const remaining = remainingSeconds(session);
    const clockLine = remaining !== null && remaining > 0 ? `The clock stops with ${fmtClock(remaining)} left` : 'The clock stops';
    const numbers = (list) => list.map((question) => numberOf(question).replace('Question ', 'Q').replace(' ', '')).join(', ');
    const unanswered = questions.filter((question) => !answered(question.question_id));
    const flagged = questions.filter((question) => session.flagged[question.question_id]);
    const askScript = fullPaper && !script?.pages?.length && !scriptBusy;
    const scriptBox = () => html`<div class="script-finish" data-finish-script>${script?.pages?.length
      ? html`<p class="small"><b>Script attached · ${plural(script.pages.length, 'page')}</b>${wholePaper ? '' : '. You\u2019ll say which questions are on each page next.'}</p>`
      : scriptBusy ? html`<p class="small" role="status">${scriptBusy}</p>`
        : html`<p class="small"><b>Did you write any answers on paper?</b> Attach your script now${wholePaper ? '' : ' so each answer shows beside its mark scheme'}.</p>
          <button type="button" class="btn btn--sm" data-finish-attach>${icon('paperclip', { size: 15 })} Attach your script</button>`}</div>`;
    const refreshBox = () => document.querySelectorAll('[data-finish-script]').forEach((box) => {
      const holder = document.createElement('div');
      setHtml(holder, scriptBox());
      box.replaceWith(holder.firstElementChild);
    });
    const onFinishAttach = async (event) => {
      if (!event.target.closest?.('[data-finish-attach]') || scriptBusy) return;
      const watch = setInterval(refreshBox, 300);
      const picker = createFilePicker(event.target.closest('dialog') || element);
      try { await addScriptPages(picker); } finally { clearInterval(watch); picker.destroy(); refreshBox(); }
    };
    if (askScript) document.addEventListener('click', onFinishAttach);
    if (aiBatchEligible) void startCapabilityChecks(false, { beforeReview: true });
    const proceed = await confirmDialog({
      title: wholePaper ? 'Finish the paper?' : 'Finish and mark?',
      message: wholePaper
        ? `${clockLine} and you can enter your marks.`
        : `${clockLine} and you’ll mark each answer against its mark scheme. You can’t go back to answering.`,
      extra: wholePaper
        ? (askScript ? scriptBox() : '')
        : html`${askScript ? scriptBox() : ''}<p class="row row--tight" style="margin-top:14px">
            <span class="tag">${questions.length - unanswered.length} answered</span>
            ${unanswered.length ? html`<span class="tag">${unanswered.length} not answered${unanswered.length <= 6 ? `: ${numbers(unanswered)}` : ''}</span>` : ''}
            ${flagged.length ? html`<span class="tag">${flagged.length} flagged: ${numbers(flagged)}</span>` : ''}
          </p>`,
      cancelLabel: 'Keep going',
      confirmLabel: 'Finish',
    });
    document.removeEventListener('click', onFinishAttach);
    if (!proceed) return;
    if (!(await inkStored())) return;
    pauseTimer(session);
    session.status = 'marking';
    await api.saveSession(session, { silent: true });
    draw();
    window.scrollTo(0, 0);
    // A script attached while sitting: say which questions are on each page straight away.
    if (!wholePaper && script?.pages?.length && !script.pages.some((page) => page.q?.length)) {
      const tagged = await openScriptTagger({ pages: script.pages.map((page) => ({ ...page })), questions: tagList(), subtitle: scriptSubtitle() });
      if (tagged) await saveScript(tagged);
    }
  }

  function setMarks(input, raw) {
    const id = input.dataset.marks;
    const question = bundle.questionsById.get(id);
    if (raw === '' || raw == null || Number.isNaN(Number(raw))) {
      delete session.marks[id];
      input.value = '';
    } else {
      const value = clamp(Math.round(Number(raw)), 0, question.marks);
      session.marks[id] = value;
      input.value = String(value);
    }
    if (aiApplyingMark !== id) {
      delete session.mark_provenance?.[id];
      delete session.ai_feedback?.[id];
      invalidateAi(id, 'Your mark changed. Request a new suggestion if you want to compare again.');
      refreshAiBatch();
      persist();
    }
    const markbar = $('[data-markbar]', element);
    if (markbar && !wholePaper) markbar.textContent = markbarText();
  }

  on(element, 'click', '[data-go]', (event, button) => {
    session.current_index = clamp(Number(button.dataset.go), 0, questions.length - 1);
    persist();
    draw();
    window.scrollTo(0, 0);
  });
  on(element, 'click', '[data-jump]', (event, button) => {
    const position = clamp(Number(button.dataset.jump), 0, items.length - 1);
    session.current_index = position;
    persist();
    $$('.palette__item', element).forEach((item, index) => {
      item.classList.toggle('is-current', index === position);
      item.setAttribute('aria-current', index === position ? 'true' : 'false');
    });
    scrollToItem(position);
  });
  const paletteFor = (id) => $$('.palette__item', element)[itemIndexOf.get(id) ?? -1];
  on(element, 'input', '[data-answer]', (event, area) => {
    if (area.value.trim()) session.answers[area.dataset.answer] = area.value;
    else delete session.answers[area.dataset.answer];
    clearAiOnlySessionMark(area.dataset.answer);
    invalidateAi(area.dataset.answer, 'Your answer changed. Request a new suggestion for the current answer.');
    persist();
    if (scrollMode) paletteFor(area.dataset.answer)?.classList.toggle('is-answered', answered(area.dataset.answer));
  });
  on(element, 'click', '[data-flag]', (event, button) => {
    const id = button.dataset.flag;
    if (session.flagged[id]) delete session.flagged[id];
    else session.flagged[id] = true;
    persist();
    if (scrollMode) {
      // Update in place so the page keeps its scroll position.
      button.setAttribute('aria-pressed', String(Boolean(session.flagged[id])));
      const label = $('[data-flag-label]', button);
      if (label) label.textContent = session.flagged[id] ? 'Flagged' : 'Flag for review';
      paletteFor(id)?.classList.toggle('is-flagged', Boolean(session.flagged[id]));
      return;
    }
    draw({ focus: false });
  });
  on(element, 'click', '[data-pause]', () => {
    if (isRunning(session)) pauseTimer(session);
    else startTimer(session);
    persist();
    draw({ focus: false });
  });
  on(element, 'click', '[data-stopwatch]', () => {
    session.timer.mode = 'stopwatch';
    startTimer(session);
    persist();
    draw({ focus: false });
  });
  on(element, 'click', '[data-reveal], [data-unreveal]', (event, button) => {
    const opening = button.dataset.reveal !== undefined;
    session.revealed[button.dataset.reveal ?? button.dataset.unreveal] = opening;
    persist();

    const item = items[itemAt(session.current_index)];
    const grid = $('.runner__grid', element);
    if (item.group || !grid) {
      draw({ focus: false });
    } else {
      // Swapping the comparison alone keeps the loaded question and live answer editor.
      const updates = document.createElement('div');
      drawRun(updates);
      const side = $('.runner__side', grid);
      grid.classList.toggle('runner__grid--compare', opening);
      if (opening) {
        delete grid.dataset.qlayout;
        side.prepend($('.qview--scheme', updates), $('[data-run-scheme-marks]', updates));
      } else {
        $('.qview--scheme', side)?.remove();
        $('[data-run-scheme-marks]', side)?.remove();
        grid.dataset.qlayout = 'below';
        fitQuestions();
      }
      $('.runner__nav--pinned', element).replaceWith($('.runner__nav--pinned', updates));
      startCapabilityChecks();
    }
    const heading = opening && grid && !item.group ? $('.qview--scheme .qview__num', element) : null;
    heading?.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    if (event.detail === 0) (heading || $(opening ? '[data-unreveal]' : '[data-reveal]', element))?.focus({ preventScroll: true });
  });
  bindMarkPickers(element);
  on(element, 'change', '[data-marks]', (event, input) => {
    setMarks(input, input.value);
    if (each && session.status === 'in_progress') advanceAfterMark();
  });
  on(element, 'input', '[data-total]', (event, input) => {
    session.total_awarded = input.value === '' ? null : clamp(Math.round(Number(input.value) || 0), 0, session.total_marks);
    const line = $('[data-markbar]', element);
    if (line) line.textContent = session.total_awarded == null ? 'Enter your total to finish' : `${session.total_awarded} out of ${session.total_marks}`;
    persist();
  });
  on(element, 'click', '[data-finish]', finishAnswering);
  on(element, 'click', '[data-retry-save]', complete);

  /** In mark-as-you-go mode, show a "Next" prompt once the current question has marks. */
  function advanceAfterMark() {
    const palette = $$('.palette__item', element);
    const item = items[itemAt(session.current_index)];
    if (item.questions.every((question) => session.marks[question.question_id] != null)) palette[itemAt(session.current_index)]?.classList.add('is-marked');
  }

  on(element, 'click', '[data-save-results]', async () => {
    if (aiBatch?.running) return;
    if (wholePaper) {
      if (session.total_awarded == null) return toast(`Enter your total out of ${session.total_marks} first.`, { type: 'error' });
      return complete();
    }
    if (questions.length && markedCount() === 0) {
      // A blank mark is not a zero: with nothing marked there is no score to save.
      return toast('Nothing is marked yet. Give each answer a mark (0 counts) before saving your results.', { type: 'error', timeout: 7000 });
    }
    const unmarked = questions.length - markedCount();
    if (unmarked > 0) {
      const proceed = await confirmDialog({
        title: 'Some questions are not marked',
        message: unmarkedMessage(unmarked),
        confirmLabel: 'Save results',
      });
      if (!proceed) return undefined;
    }
    return complete();
  });

  on(element, 'click', '[data-ai-catalogue-retry]', () => { void startCapabilityChecks(true); });
  on(element, 'click', '[data-ai-batch-start], [data-ai-batch-retry]', runAiBatch);
  on(element, 'click', '[data-ai-batch-apply]', applyAiBatch);
  on(element, 'click', '[data-ai-batch-stop]', () => {
    if (!aiBatch?.running || aiBatch.stage !== 'marking') return;
    aiBatch.cancelled = true;
    aiBatch.message = 'Finishing the answers already being checked…';
    refreshAiBatch();
  });
  on(element, 'click', '[data-ai-mark]', async (event, button) => { await submitAiMark(button.dataset.aiMark); refreshAiBatch(); });
  on(element, 'click', '[data-ai-score]', async (event, button) => { if (!aiBatch?.running) await scoreAiHandwriting(button.dataset.aiScore); refreshAiBatch(); });
  on(element, 'click', '[data-ai-accept]', async (event, button) => { if (!aiBatch?.running) await acceptAiMark(button.dataset.aiAccept); refreshAiBatch(); });
  on(element, 'click', '[data-ai-dismiss]', (event, button) => {
    const id = button.dataset.aiDismiss;
    const state = aiMarking.get(id);
    if (aiBatch?.running || !state || state.pending || state.phase !== 'result') return;
    state.token++;
    state.suggestion = null;
    state.snapshot = null;
    state.capture = null;
    state.saveRetry = false;
    state.phase = 'ready';
    state.message = '';
    refreshAiPanel(id);
    refreshAiBatch();
    toast('AI feedback discarded. Nothing was saved.', { type: 'info' });
  });
  on(element, 'change', '[data-ai-source]', (event, input) => {
    const state = aiMarking.get(input.dataset.aiSource);
    if (!state) return;
    state.source = input.value;
    invalidateAi(input.dataset.aiSource);
    refreshAiBatch();
  });

  const offAiAuth = api.events.on('auth', () => {
    aiCatalogue = undefined;
    aiBatch = undefined;
    aiMarking.clear();
    // Never in the middle of a stroke: the redraw rebuilds the writing area.
    if (session.status === 'marking' || session.status === 'in_progress' && each && session.timer.mode === 'off') {
      void whenInkIdle().then(() => { if (!removed) draw({ focus: false }); });
    }
  });

  // Exit links step back through history rather than adding a new entry, so the browser's
  // Back button never reopens a session the student has just left.
  on(element, 'click', '[data-exit]', (event) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    leave();
  });

  on(element, 'click', '[data-restart]', async () => {
    const proceed = await confirmDialog({
      title: 'Restart this attempt?',
      message: 'Your typed and handwritten answers, flags and marks in this attempt are cleared and the clock goes back to the start. Nothing from it is recorded.',
      cancelLabel: 'Keep going',
      confirmLabel: 'Restart',
    });
    if (!proceed) return;
    for (const state of aiMarking.values()) state.token++;
    aiMarking.clear();
    aiBatch = undefined;
    await ink.clearAll();
    Object.assign(session, {
      answers: {},
      flagged: {},
      marks: {},
      mark_provenance: {},
      ai_feedback: {},
      revealed: {},
      current_index: 0,
      status: 'in_progress',
      total_awarded: null,
      time_up_noted: false,
      started_at: new Date().toISOString(),
      timer: { mode: session.timer.mode, elapsed_ms: 0, running_since: null },
    });
    if (session.timer.mode !== 'off') startTimer(session);
    await api.saveSession(session, { silent: true });
    draw();
    window.scrollTo(0, 0);
    toast('Restarted. Nothing from the earlier attempt was kept.', { type: 'info' });
  });

  on(element, 'click', '[data-abandon]', async () => {
    const proceed = await confirmDialog({
      title: 'Abandon this attempt?',
      message: 'You leave now and nothing from this attempt is saved: no answers, no marks and nothing in your Data Hub. Results you saved before are not affected.',
      cancelLabel: 'Keep going',
      confirmLabel: 'Abandon',
      danger: true,
    });
    if (!proceed) return;
    removed = true;
    await api.deleteSession(session.session_id);
    leave();
    toast('Attempt abandoned. Nothing was recorded.', { type: 'info' });
  });

  on(element, 'click', '[data-retry]', async () => {
    const retry = retrySession(session);
    await api.saveSession(retry, { silent: true });
    context.navigate(routeOf(links.session(retry.session_id)), { replace: true });
  });

  const saveOnHide = () => {
    if (document.visibilityState === 'hidden' && !removed) api.saveSession(session, { silent: true });
  };
  document.addEventListener('visibilitychange', saveOnHide);
  // Closing or reloading the tab stops the clock, so a test never runs on unattended.
  const pauseOnLeave = () => {
    if (removed) return;
    if (session.status === 'in_progress') pauseTimer(session);
    api.saveSession(session, { silent: true });
  };
  window.addEventListener('pagehide', pauseOnLeave);

  // ── whole-paper script ──
  const filePicker = fullPaper ? createFilePicker(element) : null;
  const tagList = () => questions.map((question) => ({ id: question.question_id, label: questionRef(question) }));
  // While the paper is being sat only the script card changes, so answers, ink and the clock are untouched.
  const redrawScript = () => {
    if (session.status !== 'in_progress') return draw({ focus: false });
    for (const card of element.querySelectorAll('[data-script-card]')) {
      const holder = document.createElement('div');
      setHtml(holder, scriptCard(script, { busy: scriptBusy, sitting: true, tagged: !wholePaper }));
      card.replaceWith(holder.firstElementChild);
    }
    if (script) hydrateRecordImages(element, script);
  };
  const scriptSubtitle = () => session.title || '';

  async function saveScript(pages) {
    const previous = script;
    scriptBusy = pages.some((page) => page.blob) ? `Uploading ${plural(pages.filter((page) => page.blob).length, 'page')}…` : 'Saving…';
    redrawScript();
    try {
      script = await savePaperAnswer(scriptKey(session.session_id), pages, previous);
      for (const [id, state] of aiMarking) if (state.source === 'paper' && state.phase !== 'accepted') invalidateAi(id);
      toast(script ? 'Script saved.' : 'Script removed.', { type: 'success' });
    } catch (error) {
      toast(error?.message || 'Could not save your script.', { type: 'error' });
    } finally {
      scriptBusy = '';
      redrawScript();
    }
  }

  async function addScriptPages(picker = filePicker) {
    const have = script?.pages || [];
    const room = MAX_SCRIPT_PAGES - have.length;
    if (room <= 0) return toast(`You can attach up to ${MAX_SCRIPT_PAGES} pages for one paper.`, { type: 'info' });
    const files = await picker.pick();
    if (!files.length) return;
    scriptBusy = 'Preparing your pages…';
    redrawScript();
    let added;
    try {
      added = await filesToPages(files, room, MAX_SCRIPT_PAGES);
    } catch (error) {
      scriptBusy = '';
      redrawScript();
      return toast(error?.message || 'Could not read those files.', { type: 'error' });
    }
    scriptBusy = '';
    redrawScript();
    const pages = [...have.map((page) => ({ ...page })), ...added];
    // Pages added while sitting are tagged when the pupil finishes.
    const tagged = wholePaper || session.status === 'in_progress' ? pages : await openScriptTagger({ pages, questions: tagList(), subtitle: scriptSubtitle() });
    if (tagged) await saveScript(tagged);
  }

  on(element, 'click', '[data-script-attach], [data-script-add]', () => { if (!scriptBusy) addScriptPages(); });
  on(element, 'click', '[data-script-tag]', async () => {
    if (scriptBusy || !script) return;
    const tagged = await openScriptTagger({ pages: script.pages.map((page) => ({ ...page })), questions: tagList(), title: 'Which questions are on each page?', subtitle: scriptSubtitle() });
    if (tagged) await saveScript(tagged);
  });
  on(element, 'click', '[data-script-view]', () => viewScript(script));
  on(element, 'click', '[data-script-page]', (event, button) => viewScript(script, Number(button.dataset.scriptPage)));
  on(element, 'click', '[data-script-remove]', async () => {
    if (scriptBusy || !script) return;
    if (!(await confirmDialog({ title: 'Remove your script?', message: 'Its pages are deleted. Your marks are not affected.', confirmLabel: 'Remove', danger: true }))) return;
    await saveScript([]);
  });
  if (fullPaper) {
    loadPaperAnswer(scriptKey(session.session_id)).then((record) => {
      if (!record || !element.isConnected) return;
      script = record;
      redrawScript();
    }).catch(() => {});
  }

  draw();

  return () => {
    filePicker?.destroy();
    clearInterval(interval);
    layoutObserver?.disconnect();
    window.removeEventListener('scroll', onScroll);
    window.removeEventListener('resize', onResize);
    if (scrollFrame) cancelAnimationFrame(scrollFrame);
    document.removeEventListener('visibilitychange', saveOnHide);
    window.removeEventListener('pagehide', pauseOnLeave);
    offAiAuth();
    aiMarking.clear();
    ink.destroy();
    // Skip if it was deleted, or the student signed out (it then belongs to another progress record).
    if (removed || !api.getSession(session.session_id)) return;
    if (session.status === 'in_progress') pauseTimer(session); // the clock only runs while the paper is open
    // Opening something to have a look should not leave an "in progress" attempt behind:
    // an attempt with nothing typed, flagged or marked, and under a minute on the clock, is dropped.
    const untouched =
      session.status === 'in_progress' &&
      !Object.keys(session.marks).length &&
      !Object.keys(session.answers).length &&
      !Object.keys(session.ink_answers || {}).length &&
      !Object.keys(session.flagged).length &&
      (session.kind === 'single' || elapsedMs(session) < 60_000);
    removed = untouched;
    if (untouched) api.deleteSession(session.session_id);
    else if (session.status !== 'completed') api.saveSession(session, { silent: true });
  };
}
