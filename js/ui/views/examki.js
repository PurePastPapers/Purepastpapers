// Examki reviews the pupil’s own past-paper mistakes.
// Base screen: Design A subject tiles + Today sidebar (no memory graph).
// Subject screen (?subject=): dedicated header + FSRS memory charts + spec-point toggles.
// Study screen: Flashcards focus chrome + Practice’s ruled cards, question-fit auto-stacking,
// Apple Pencil drafts, AI marking and examiner’s reports.
import { isEnabled } from '../../config/phases.js';
import { $, $$, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { debounce, plural, startOfDay, uid } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { specIndex } from '../../data/content-repository.js';
import * as examki from '../../data/examki.js';
import { loadReportIndex, reportFold } from '../../data/examiner-reports.js';
import { evidenceHolds } from '../../data/ai-marking-evidence.js?v=synergy-review-1';
import { partRange } from '../../engine/linked-parts.js';
import { EXAM_KINDS, examListProblem, localDateString, MAX_DATES_PER_SUBJECT, MAX_EXAM_HORIZON_DAYS, nextExam } from '../../examki/exam.js?v=exam-2';
import { buildClaudeExport, plainText } from '../../examki/export.js?v=export-2';
import { BIG_QUESTION_MARKS, passesMarks } from '../../examki/pass.js';
import { whyAgain } from '../../examki/result.js?v=result-2';
import { earnedFullMarks } from '../../examki/scheduler.js?v=grades-2';
import { orderExamkiQueue, selectExamkiQuestion } from '../../examki/queue.js?v=examki-2';
import { QUOTA, QUOTA_CHOICES, normaliseDailyQuestions, quotaState, withinQuota } from '../../examki/quota.js?v=examki-quota-1';
import { bindExamkiAi, createExamkiAiCatalogue } from '../examki-ai.js?v=examki-reviews-2';
import { bindMemoryTabs, defaultMemorySubject, drawMemoryCharts, memoryModel, memorySection } from '../examki-memory.js?v=memory-8-pass-1';
import { icon } from '../icons.js';
import { bindInkPreviews, inkPreview } from '../ink-preview.js';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { tidyQuestionImages } from '../question-fit.js';
import { linkedIntro, linkedPartBody, linkedPartLabel, linkedRef, markSchemeBody, marksPill, questionBody, questionRef } from '../question-view.js';
import { mistakeSlot } from '../mistakes.js';
import { createSessionInk } from '../session-ink.js?v=paper-ink-1-answer-editor-1';
import { loadStudent } from '../student.js';
import { subjectColour, tintPage } from '../subject-colours.js';
import { banner, emptyState, loadingBlock, openModal, pageHead, subjectName } from '../ui.js';
import { zoomButton } from '../zoom.js';
import { choiceOnlyAnswer, isChoiceOnly, writtenAnswer } from '../answer-editor.js?v=1';
import { inkStrokeCount, whenInkIdle } from '../ink-editor.js?v=paper-ink-1-answer-editor-1';
import { dueMessage, examkiHomeScreen, examkiSubjectScreen } from './examki-home.js';

const FOCUS_KEY = 'ppp:examki-focus';

function readLearned() {
  try { return typeof api.learnedSet === 'function' ? api.learnedSet() : new Set(); }
  catch { return new Set(); }
}

// Reading time before a big question's last answer opens for editing. The bar has no numbers.
const EDIT_READ_MS = 120_000;
const answerDate = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium' });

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
  const getAiCatalogue = createExamkiAiCatalogue(owner);
  const askedSubject = typeof context.query?.subject === 'string' && context.query.subject ? context.query.subject : null;
  let focusId = null;
  context.setTitle(study ? 'Examki study' : 'Examki');
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = new URL('../../../css/examki.css?v=examki-design-a-1', import.meta.url).href;
  document.head.append(stylesheet);

  let model;
  let question;
  let result;
  let submission;
  let reviewTimer;
  let readTimer;
  let stage = 'loading';
  let settingBusy = false;
  const session = [];
  let plannedTotal = 0;
  let draft;
  let ink;
  let stopAi;
  let helpDialog;
  let stopMemory = null;
  let memoryView = null;
  let focusMode = (() => { try { return localStorage.getItem(FOCUS_KEY) === '1'; } catch { return false; } })();
  const localChoices = new Map();
  const reviewsKey = 'ppp:examki-reviews:' + owner;
  const moreKey = 'ppp:examki-more:' + owner;
  const today = () => new Date(startOfDay(Date.now())).toDateString();

  function choiceFor(subjectId, progress = api.getProgress()) {
    if (localChoices.has(subjectId)) return localChoices.get(subjectId);
    const saved = progress?.preferences?.examkiChoices?.[subjectId];
    const mode = ['all', 'learnt', 'choose'].includes(saved?.mode) ? saved.mode : 'all';
    const points = Array.isArray(saved?.points) ? saved.points : null;
    return { mode, points };
  }

  function specIdsFor(target) {
    return [...new Set([...(target?.primary_spec_points || []), ...(target?.crossover_spec_points || [])])];
  }

  function cardIncluded(specIds, choice, learned) {
    if (choice.mode === 'all') return true;
    if (!specIds.length) return true;
    if (choice.mode === 'learnt') return specIds.some((id) => learned.has(id));
    const chosen = new Set(choice.points || []);
    return specIds.some((id) => chosen.has(id));
  }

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

  function syncFocusClass() {
    document.documentElement.classList.toggle('ek-focus', viewActive && element.isConnected && study && focusMode);
  }

  function setFocusMode(enabled) {
    focusMode = Boolean(enabled);
    try { localStorage.setItem(FOCUS_KEY, focusMode ? '1' : '0'); } catch {}
    syncFocusClass();
    const button = $('[data-action="focus-mode"]', element);
    if (button) {
      button.setAttribute('aria-pressed', focusMode ? 'true' : 'false');
      setHtml(button, html`${icon(focusMode ? 'x' : 'eye', { size: 14 })} ${focusMode ? 'Exit focus' : 'Focus mode'}`);
    }
    if (study && stage === 'answer') scheduleFit();
  }

  const fitGrids = () => {
    if (!viewActive || !element.isConnected || !study || stage !== 'answer') return;
    const strokes = inkStrokeCount();
    for (const body of $$('[data-fit]', element)) {
      void tidyQuestionImages(body, { whenIdle: whenInkIdle, wrote: () => inkStrokeCount() !== strokes });
    }
  };
  const scheduleFit = debounce(fitGrids, 80);

  async function loadModel() {
    const queue = await examki.getQueue(owner);
    if (!current()) return null;
    const cards = Array.isArray(queue?.cards) ? queue.cards : [];
    const progress = api.getProgress();
    const learned = readLearned();
    const subjectIds = [...new Set([...(progress.enrolled_subjects || []), ...cards.map(card => card.subject_id).filter(Boolean)])];
    const { bundles } = await loadStudent(subjectIds);
    const asOf = Date.parse(queue?.as_of);
    const now = Number.isFinite(asOf) ? asOf : Date.now();
    focusId = askedSubject && subjectIds.includes(askedSubject) ? askedSubject : null;

    // Latest revision per card across all subjects
    const latestAll = new Map();
    for (const card of cards) {
      if (card.question_id && (!latestAll.has(card.question_id) || latestAll.get(card.question_id).revision <= card.revision)) {
        latestAll.set(card.question_id, card);
      }
    }

    const subjects = [...bundles].filter(([, bundle]) => bundle?.subject)
      .sort(([, a], [, b]) => subjectName(a.subject).localeCompare(subjectName(b.subject)));
    const examSupported = queue?.exam_dates != null && typeof queue.exam_dates === 'object' && !Array.isArray(queue.exam_dates);
    const examDates = examSupported ? Object.fromEntries(Object.entries(queue.exam_dates).filter(([, list]) => Array.isArray(list))) : {};
    const memory = memoryModel({
      subjects: subjects.map(([subjectId, bundle]) => ({ subjectId, bundle })),
      cards,
      reviews: Array.isArray(queue?.reviews) ? queue.reviews : [],
      now,
    });
    const recallBySubject = new Map(memory.map(({ memory: m }) => [m.subjectId, m.recallNow]));

    // Build per-subject tile & topic summaries
    const subjectSummaries = [];
    const includedCardIds = new Set();
    const unavailableCards = [];

    for (const [id, bundle] of subjects) {
      const subjectCards = [...latestAll.values()].filter(card => card.subject_id === id);
      const valid = [];
      for (const card of subjectCards) {
        const selection = selectExamkiQuestion(card.question_id, bundle, { holds: evidenceHolds, maxMarks: card.max_marks });
        if (selection) valid.push({ card, selection, specIds: specIdsFor(selection.target) });
        else if (!focusId || focusId === id) unavailableCards.push(card);
      }

      const specPointIds = [...new Set(valid.flatMap(entry => entry.specIds))];
      const rawChoice = choiceFor(id, progress);
      const choice = rawChoice.mode === 'choose' && rawChoice.points == null
        ? { mode: 'choose', points: specPointIds }
        : rawChoice;

      const activeEntries = valid.filter(entry => cardIncluded(entry.specIds, choice, learned));
      for (const entry of activeEntries) includedCardIds.add(entry.card.question_id);

      const dueEntries = activeEntries.filter(entry => Date.parse(entry.card.due_at) <= now);
      const scheduledEntries = activeEntries.filter(entry => Date.parse(entry.card.due_at) > now);
      const nextDueTime = scheduledEntries.map(entry => Date.parse(entry.card.due_at)).sort((a, b) => a - b)[0] || null;

      // Topic / spec-point tree for this subject's deck
      const topicMap = new Map();
      for (const entry of valid) {
        const isDue = Date.parse(entry.card.due_at) <= now;
        for (const pointId of entry.specIds) {
          const point = specIndex.get(pointId);
          const topic = specIndex.topicOf(pointId);
          if (!point || !topic) continue;
          if (!topicMap.has(topic.id)) {
            topicMap.set(topic.id, { id: topic.id, title: topic.title, points: new Map() });
          }
          const tGroup = topicMap.get(topic.id);
          if (!tGroup.points.has(pointId)) {
            const included = choice.mode === 'all' ? true
              : choice.mode === 'learnt' ? learned.has(pointId)
              : (choice.points || []).includes(pointId);
            tGroup.points.set(pointId, {
              id: pointId, code: point.code || '', title: point.title || pointId, due: 0, total: 0, included,
            });
          }
          const pEntry = tGroup.points.get(pointId);
          pEntry.total += 1;
          if (isDue) pEntry.due += 1;
        }
      }
      const topics = [...topicMap.values()].map(topic => {
        const points = [...topic.points.values()];
        const cardSet = new Set();
        const dueSet = new Set();
        for (const entry of valid) {
          if (entry.specIds.some(pid => topic.points.has(pid))) {
            cardSet.add(entry.card.question_id);
            if (Date.parse(entry.card.due_at) <= now) dueSet.add(entry.card.question_id);
          }
        }
        return { id: topic.id, title: topic.title, total: cardSet.size, due: dueSet.size, points };
      });

      const learntCount = valid.filter(entry => cardIncluded(entry.specIds, { mode: 'learnt' }, learned)).length;
      const chooseCount = valid.filter(entry => cardIncluded(entry.specIds, { mode: 'choose', points: choice.points ?? specPointIds }, learned)).length;
      const recall = recallBySubject.get(id);

      subjectSummaries.push({
        id,
        name: subjectName(bundle.subject),
        board: bundle.subject.board || '',
        code: bundle.subject.spec_code || '',
        colour: subjectColour(bundle.subject),
        subject: bundle.subject,
        total: valid.length,
        active: activeEntries.length,
        paused: valid.length - activeEntries.length,
        due: dueEntries.length,
        scheduled: scheduledEntries.length,
        nextDue: nextDueTime,
        exam: nextExam(examDates[id], now),
        recallPct: recall == null ? null : Math.round(recall * 100),
        choice,
        specPointIds,
        counts: { all: valid.length, learnt: learntCount, choose: chooseCount },
        topics,
      });
    }

    subjectSummaries.sort((a, b) => (b.due > 0) - (a.due > 0) || b.due - a.due || (b.total > 0) - (a.total > 0) || a.name.localeCompare(b.name));

    const inScope = card => (!focusId || card.subject_id === focusId) && includedCardIds.has(card.question_id);
    const scopedCards = [...latestAll.values()].filter(inScope);
    const due = [];
    for (const card of orderExamkiQueue(scopedCards, { now })) {
      const selection = selectExamkiQuestion(card.question_id, bundles.get(card.subject_id), { holds: evidenceHolds, maxMarks: card.max_marks });
      if (selection) due.push({ ...card, card, selection });
    }

    // The daily goal counts every subject, so a subject session spends the same goal.
    const serverReviews = Array.isArray(queue?.reviews);
    const dailyQuestions = normaliseDailyQuestions(progress.preferences?.examki?.dailyQuestions);
    const quota = quotaState({
      reviews: serverReviews ? queue.reviews : localReviews(),
      since: startOfDay(Date.now()),
      now: Date.now(),
      dailyQuestions,
      more: moreToday(),
    });
    const items = withinQuota(due, quota);
    const nextDue = scopedCards.map(card => Date.parse(card.due_at))
      .filter(time => time > now).sort((a, b) => a - b)[0];
    const hasMarked = progress.question_attempts.some(attempt => !focusId || attempt.subject_id === focusId)
      || progress.paper_attempts.some(attempt => !focusId || attempt.subject_id === focusId);

    return {
      queue, bundles, subjects, subjectSummaries, memory, items, due, quota,
      dailyQuestions, serverReviews, unavailableCards, nextDue, now, hasMarked, examDates, examSupported,
      latestAll, includedCardIds,
    };
  }

  // Everything Examki holds about this pupil's questions, as text to paste into Claude.
  function claudeExport(subjectId = null) {
    const { queue, bundles, subjectSummaries, latestAll, includedCardIds, now, dailyQuestions } = model;
    const subjects = subjectSummaries.filter((item) => !subjectId || item.id === subjectId);
    const wanted = new Set(subjects.map((item) => item.id));
    const rows = [];
    for (const card of latestAll.values()) {
      if (!wanted.has(card.subject_id)) continue;
      const bundle = bundles.get(card.subject_id);
      const selection = bundle && selectExamkiQuestion(card.question_id, bundle, { holds: evidenceHolds, maxMarks: card.max_marks });
      const row = { questionId: card.question_id, subjectId: card.subject_id };
      if (!selection) {
        // Still a real card: say so, with whatever the bundle can tell us about the question.
        const target = bundle?.questionsById.get(card.question_id);
        rows.push({
          ...row,
          reference: target ? questionRef(target, bundle.papersById) : card.question_id,
          status: 'unavailable',
          text: plainText(target?.content?.question_html),
          specs: target ? specIdsFor(target).map((id) => specIndex.get(id)).filter(Boolean).map(({ code, title }) => [code, title].filter(Boolean).join(' ')) : [],
        });
        continue;
      }
      const { target, parts } = selection;
      rows.push({
        ...row,
        reference: questionRef(target, bundle.papersById),
        status: !includedCardIds.has(card.question_id) ? 'paused' : Date.parse(card.due_at) <= now ? 'due' : 'scheduled',
        text: plainText(target.content?.question_html),
        specs: specIdsFor(target).map((id) => specIndex.get(id)).filter(Boolean).map(({ code, title }) => [code, title].filter(Boolean).join(' ')),
        prerequisites: Math.max(0, parts.length - 1),
      });
    }
    return buildClaudeExport({
      now,
      subjects,
      cards: [...latestAll.values()],
      reviews: Array.isArray(queue?.reviews) ? queue.reviews : [],
      attempts: api.getProgress().question_attempts || [],
      rows,
      retention: queue?.retention,
      dailyQuestions,
      scope: subjectId ? subjects[0]?.name || null : null,
    });
  }

  async function copyToClipboard(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.cssText = 'position:fixed;opacity:0;top:0;left:0';
      document.body.append(area);
      area.select();
      let done = false;
      try { done = document.execCommand('copy'); } catch { done = false; }
      area.remove();
      return done;
    }
  }

  function presentItem(nextItem) {
    const { selection } = nextItem;
    const bundle = model.bundles.get(nextItem.subject_id);
    const { target, parts } = selection;
    const linked = parts.length > 1
      ? { ...target, parts, part_label: partRange(parts, false), linked_group: { contiguous: false } }
      : null;
    return {
      item: nextItem, target, parts, linked, bundle, paper: selection.paper,
      reference: linked ? linkedRef(linked, bundle.papersById) : questionRef(target, bundle.papersById),
      tags: specIdsFor(target).map(id => specIndex.get(id)).filter(Boolean)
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

  // A subject's dates still to come, soonest first. Past dates are dropped, so saving tidies them away.
  const upcomingDates = (id) => (model.examDates[id] || [])
    .filter(entry => nextExam([entry], model.now))
    .map(({ exam_on, kind }) => ({ exam_on, kind: EXAM_KINDS[kind] ? kind : 'exam' }))
    .sort((a, b) => a.exam_on.localeCompare(b.exam_on));

  function examDatesCard() {
    if (!model?.examSupported || !model.subjects.length) return '';
    const min = localDateString(model.now);
    const max = localDateString(model.now + MAX_EXAM_HORIZON_DAYS * 86_400_000);
    const total = model.subjects.reduce((sum, [id]) => sum + upcomingDates(id).length, 0);
    const row = (id, entry, index) => html`<div class="examki__date-row">
      <input class="input" type="date" value="${entry.exam_on}" min="${min}" max="${max}" data-exam-date="${id}" aria-label="${subjectName(model.bundles.get(id).subject)} date ${index + 1}" />
      <select class="select" data-exam-kind="${id}" aria-label="What date ${index + 1} is for">
        ${Object.entries(EXAM_KINDS).map(([kind, { label }]) => html`<option value="${kind}" ${kind === entry.kind ? 'selected' : ''}>${label}</option>`)}
      </select>
    </div>`;
    return html`<details class="examki__settings card" data-exam-settings>
      <summary><strong>Test and exam dates</strong><span class="muted">${total ? plural(total, 'date') + ' set' : 'none set'}</span></summary>
      <form data-exam-form class="stack stack--sm">
        <p class="small muted">Add your topic tests, mocks and exams. Examki brings questions back before the next one that is close, and sees them more often as it gets nearer. A topic test counts from two weeks before, a mock from six, an exam always.</p>
        ${model.subjects.map(([id, bundle]) => {
          const dates = upcomingDates(id);
          const rows = dates.length < MAX_DATES_PER_SUBJECT ? [...dates, { exam_on: '', kind: 'exam' }] : dates;
          return html`<fieldset class="examki__dates"><legend class="field__label">${subjectName(bundle.subject)}</legend>
            ${rows.map((entry, index) => row(id, entry, index))}
          </fieldset>`;
        })}
        <p class="small muted">A topic test brings forward every question in the subject, not only that topic. Clear a date and save to remove it. Questions already brought forward stay as they are.</p>
        <div class="row"><button type="submit" class="btn btn--sm">Save dates</button><span class="small" role="status" data-exam-status></span></div>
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
        <li>Each review is rated by your marks: under half is Again, half or more is Hard, a pass without help is Good, and a pass without help plus "that felt easy" is Easy. A pass is full marks, or 75% on a question worth 9 marks or more. Again and Hard bring a question back tomorrow. Good and Easy push it further out.</li>
        <li>On a question worth 9 marks or more, you see your last answer first, then improve it instead of starting again.</li>
        <li>Each day, work through your goal of questions. Change the goal under Daily goal.</li>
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

  // A question's paper reference, never its topic, so the picker cues nothing.
  function memoryLabel(questionId) {
    for (const bundle of model.bundles.values()) {
      const entry = bundle.questionsById.get(questionId);
      if (entry) return questionRef(entry, bundle.papersById);
    }
    return 'A question';
  }

  function subjectMemoryCard() {
    if (!model || !focusId) return '';
    return memorySection(model.memory, focusId, model.queue.retention, { fixed: true, view: memoryView, labelOf: memoryLabel });
  }

  function drawMemory() {
    const section = $('[data-memory]', element);
    if (!section || !focusId) return;
    stopMemory = drawMemoryCharts(section, model.memory, focusId, model.queue.retention, memoryView);
    bindMemoryTabs(section, () => {}, (questionId) => {
      memoryView = questionId;
      stopMemory?.();
      const holder = document.createElement('div');
      holder.innerHTML = String(subjectMemoryCard());
      const replacement = holder.firstElementChild;
      section.replaceWith(replacement);
      drawMemory();
      $('[data-memory-question]', replacement)?.focus();
    });
  }

  function studyBar() {
    const activeSubject = question?.bundle?.subject || (focusId ? model?.bundles.get(focusId)?.subject : null);
    const colour = activeSubject ? subjectColour(activeSubject) : 'var(--ink)';
    const remaining = model ? Math.max(0, model.items.length - (stage === 'result' ? 1 : 0)) : 0;
    if (plannedTotal < session.length + remaining) plannedTotal = session.length + remaining;
    const pct = plannedTotal ? Math.round((100 * session.length) / plannedTotal) : session.length ? 100 : 0;
    const dots = session.length ? html`<ol class="examki-dots" aria-label="This session: ${session.filter(Boolean).length} with full marks out of ${session.length} reviews">
      ${session.slice(-12).map(full => html`<li data-full="${String(full)}"></li>`)}</ol>` : '';

    return html`<header class="ek-studytop">
      <span class="ek-studynav">
        <a class="linkbtn ek-studyback" href="${links.examki(focusId)}" data-exit>← Exit</a>
        <button type="button" class="btn btn--sm ek-focusbtn" data-action="focus-mode" aria-pressed="${focusMode ? 'true' : 'false'}">${icon(focusMode ? 'x' : 'eye', { size: 14 })} ${focusMode ? 'Exit focus' : 'Focus mode'}</button>
      </span>
      ${activeSubject ? html`<span class="ek-studyset" style="--sc:${colour}">
        <span class="ek-dot" style="--sc:${colour}" aria-hidden="true"></span>
        <span><b>${subjectName(activeSubject)}</b>${question ? ` · ${question.reference}` : ''}</span>
      </span>` : ''}
      <span class="row row--tight ek-study-meta">
        ${dots}
        ${model ? html`<span class="small muted ek-study-progress">${plural(remaining, 'review')} due</span>` : ''}
      </span>
    </header>
    <div class="ek-studymeter" style="--sc:${colour}" aria-hidden="true"><i style="width:${pct}%"></i></div>`;
  }

  function goalMet() {
    const waiting = model.due.length - model.items.length;
    return html`<p>Daily goal done.${waiting ? ` ${plural(waiting, 'more review is', 'more reviews are')} due, and will wait for tomorrow.` : ''}</p>
      ${waiting ? html`<p><button type="button" class="btn btn--sm" data-more>Do ${QUOTA.more} more</button></p>` : ''}`;
  }

  function emptyContent() {
    const focus = focusId ? model.bundles.get(focusId)?.subject : null;
    const met = model.quota.met && model.due.length > 0;
    return html`<section class="card ruled ek-empty" tabindex="-1" data-empty><i class="tape tape--c" aria-hidden="true"></i>${emptyState({
      iconName: 'check', title: met ? 'Done for today' : 'No reviews due',
      text: html`${session.length ? html`<p>${session.filter(Boolean).length} of ${plural(session.length, 'review')} earned full marks unaided.</p>` : ''}
        ${met ? goalMet() : model.nextDue ? html`<p class="small muted">Next review ${dueMessage(model.nextDue)}.</p>` : html`<p>You’re caught up for now.</p>`}
        ${focus ? html`<p><a href="${links.examkiStudy()}">Study all subjects</a></p>` : ''}`,
      action: html`<div class="row row--wrap examki__empty-actions"><button type="button" class="btn" data-next>Check for reviews</button>
        <a class="btn btn--ghost" href="${links.examki(focusId)}">Back to Examki</a></div>`,
    })}</section>`;
  }

  function lastAnswerCard() {
    const when = question.edit.at ? new Date(question.edit.at) : null;
    return html`<section class="card ruled tilt-3 answer-card ek-last" data-last-answer>
      <i class="tape tape--c" aria-hidden="true"></i>
      <span class="card__title">Your last answer${when && Number.isFinite(+when) ? html` <span class="small muted">· ${answerDate.format(when)}</span>` : ''}</span>
      <p class="examki__answer">${question.edit.answer}</p>
    </section>`;
  }

  // The newest typed answer to a big question, to read and then improve. Handwriting and paper
  // answers are not text, so they cannot be edited here and the question is answered as normal.
  function lastTypedAnswer(target) {
    if (!(target.marks >= BIG_QUESTION_MARKS) || draft.answers[target.question_id]?.trim()) return null;
    const go = api.attemptsFor(target.question_id).find(entry => typeof entry.answer === 'string' && entry.answer.trim());
    return go ? { answer: go.answer, at: go.answered_at || go.timestamp } : null;
  }

  function startRead() {
    question.readStart = Date.now();
    question.readDone = false;
    readTimer = setTimeout(() => {
      if (!current() || stage !== 'read') return;
      question.readDone = true;
      const go = $('[data-action="start-edit"]', element);
      if (go) go.disabled = false;
      $('[data-action="skip-read"]', element)?.remove();
    }, EDIT_READ_MS);
  }

  function partGrid(part, index) {
    const id = part.question_id;
    const answer = draft.answers[id] || '';
    const label = question.linked ? `Part ${linkedPartLabel(part, question.linked)}` : 'Question';
    const heading = question.linked
      ? `Part ${linkedPartLabel(part, question.linked)}`
      : `Question ${part.question_number}${part.part_label ? ` ${part.part_label}` : ''}`;
    const answerLabel = question.edit && part === question.target ? 'Your answer (edit it to make it better)'
      : question.linked ? `Your answer for ${label.toLowerCase()} (optional)` : 'Your answer (optional)';
    const compare = stage !== 'answer' && stage !== 'read';

    return html`<section class="examki__part runner__grid ${compare ? 'runner__grid--compare' : ''}" ${compare ? '' : html`data-qlayout="below"`} aria-label="${label}">
      <article class="card ruled tilt-1 qview" data-zoom-src="${label}">
        <i class="tape tape--c" aria-hidden="true"></i>
        <header class="qview__head">
          <h3 class="qview__num">${heading}</h3>
          <div class="row row--tight">${marksPill(part.marks)} ${zoomButton(label)}</div>
        </header>
        <div data-zoom-body ${compare ? '' : 'data-fit'}>${question.linked ? linkedPartBody(part, question.linked) : questionBody(part)}</div>
        ${mistakeSlot(part)}
      </article>

      <div class="stack runner__side">
        ${stage === 'read' ? (part === question.target ? lastAnswerCard() : html`<section class="card ruled tilt-3 answer-card"><p class="small muted">You answer this part after you start editing.</p></section>`)
          : compare ? html`<article class="card ruled tilt-1 qview qview--scheme" data-zoom-src="Mark scheme · ${label}">
          <i class="tape tape--c" aria-hidden="true"></i>
          <header class="qview__head">
            <h3 class="qview__num">Official mark scheme</h3>
            <div class="row row--tight">${marksPill(part.marks)} ${zoomButton('mark scheme')}</div>
          </header>
          <div data-zoom-body>${markSchemeBody(part, { wholeQuestion: false })}</div>
          <div data-examki-report="${id}"></div>
        </article>
        <section class="card stack stack--sm ek-markbox">
          ${answer.trim() ? html`<div><span class="field__label">${answerLabel}</span><p class="examki__answer">${answer}</p></div>` : ''}
          ${inkPreview(draft.ink_answers?.[id], id)}
          ${stage === 'mark' ? html`<div data-examki-ai="${id}"></div>` : ''}
          ${stage === 'result' ? html`<p><strong>${submission.marks[index]}/${part.marks}</strong> marks awarded</p>` : markPicker({
            id: `examki-mark-${index}`, attr: 'examki-mark', max: part.marks, value: submission?.marks[index],
          })}
        </section>`
          : html`<section class="card ruled tilt-3 answer-card" data-zoom-src="Your answer">
          <i class="tape tape--c" aria-hidden="true"></i>
          ${isChoiceOnly(part) ? choiceOnlyAnswer(part, answer, heading) : html`
            ${ink.controls(id, { auto: true, marks: part.marks })}
            ${writtenAnswer({ question: part, value: answer, label: answerLabel })}`}
        </section>`}
      </div>
    </section>`;
  }

  function questionCard() {
    const again = result ? !earnedFullMarks(result.rating) : false;
    const heading = stage === 'result' ? result.rating : stage === 'mark' ? 'Mark your answer'
      : stage === 'read' ? 'Read your last answer' : question.edit ? 'Improve your answer' : 'Answer the question';
    const resultNote = {
      Again: 'Under half the marks. This question comes back tomorrow so you can lock it in.',
      Hard: 'Part of the way there, but not a pass without help. It comes back tomorrow.',
      Good: 'A pass without help. Scheduled further ahead.',
      Easy: 'A pass without help, and it felt easy. Scheduled much further ahead.',
    }[result?.rating] || 'Saved.';
    return html`<form data-review-form class="stack">
      ${stage === 'result'
        ? html`<section class="card ek-result ${again ? 'ek-result--again' : 'ek-result--good'}" role="status">
            <div>
              <h2 id="examki-step" tabindex="-1">${heading}</h2>
              <p class="small muted">${resultNote}</p>
              ${again && submission?.why?.length ? html`<ul class="small ek-why" data-why>${submission.why.map(reason => html`<li>${reason}</li>`)}</ul>` : ''}
            </div>
            <div class="examki__next-due"><strong>Next review</strong>${dueMessage(result.due_at)}</div>
          </section>`
        : html`<div class="ek-stage-head">
            <h2 id="examki-step" tabindex="-1">${heading}</h2>
            ${stage === 'read' ? html`<div class="ek-read" role="img" aria-label="Reading time. The bar fills as you read."><i style="animation-duration:${EDIT_READ_MS}ms;animation-delay:-${Math.min(EDIT_READ_MS, Date.now() - question.readStart)}ms"></i></div>
              <p class="small muted">Read it through and think about how to make it better. Then you can change it.</p>` : ''}
          </div>`}

      ${question.linked ? html`<div class="card ruled stack stack--sm ek-linked-intro">
        <p class="small muted">Answer the linked parts in order. Later parts use your earlier work.</p>
        ${linkedIntro(question.linked)}
      </div>` : ''}

      ${question.parts.map(partGrid)}

      ${stage === 'result' && question.tags.length ? html`<details class="card question-context ek-specs">
        <summary>Specification points</summary><ul>${question.tags.map((tag) => html`<li>${tag}</li>`)}</ul>
      </details>` : ''}

      ${stage === 'mark' ? html`<section class="card stack stack--sm ek-submit-box">
        <label class="examki__check">
          <input type="checkbox" data-unaided ${submission?.unaided ? 'checked' : ''} />
          <span>I worked out my answer without help and can explain the steps that earn the marks.</span>
        </label>
        <label class="examki__check">
          <input type="checkbox" data-easy ${submission?.easy ? 'checked' : ''} />
          <span>That felt easy. Only counts if you pass without help.</span>
        </label>
        <p class="small muted">To pass, every part needs full marks (75% on a part worth ${BIG_QUESTION_MARKS} marks or more) and the first box ticked. Half the marks or more is Hard. Anything not a pass brings the question back tomorrow.</p>
        <div role="alert" data-mark-error></div>
      </section>` : html`<div role="alert" data-mark-error></div>`}

      <footer class="runner__nav runner__nav--pinned">
        ${stage === 'mark' ? html`<button type="button" class="btn" data-action="back-to-answer">${icon('chevronLeft', { size: 16 })} Go back</button>` : ''}
        ${stage === 'answer' ? html`<span class="small muted ek-nav-hint">Finish working before opening the mark scheme.</span>` : ''}
        <span class="spacer"></span>
        ${stage === 'result'
          ? html`<button type="button" class="btn btn--primary" data-next>Next question ${icon('chevronRight', { size: 16 })}</button>`
          : stage === 'read'
            ? html`${question.readDone ? '' : html`<button type="button" class="btn btn--ghost" data-action="skip-read">Skip reading</button>`}<button type="button" class="btn btn--primary" data-action="start-edit" ${question.readDone ? '' : html`disabled`}>Start editing</button>`
          : html`<button type="submit" class="btn btn--primary">${stage === 'answer' ? html`${icon('eye', { size: 16 })} Show mark scheme` : 'Save review'}</button>`}
      </footer>
    </form>`;
  }

  function draw(focus = false) {
    if (!current()) return;
    stopMemory?.();
    stopMemory = null;
    ink?.beforeRender();
    syncFocusClass();

    const held = model?.unavailableCards.length;
    const noticeHtml = held ? banner(`${plural(held, 'question')} could not be opened. Your review history is kept.`, { type: 'warn' })
      : model && askedSubject && !focusId ? banner('That subject is unavailable. Showing all subjects.', { type: 'info' }) : '';

    if (study) {
      const activeSubject = question?.bundle?.subject || (focusId ? model?.bundles.get(focusId)?.subject : null);
      tintPage(activeSubject || null);
      const content = stage === 'loading' ? loadingBlock('Loading reviews…')
        : stage === 'error' ? banner(html`Examki could not load your reviews. <button type="button" class="btn btn--sm" data-next>Try again</button>`, { type: 'error' })
          : question ? questionCard() : emptyContent();
      setHtml(element, html`<div class="ek-study">${studyBar()}${noticeHtml}${content}</div>`);
      if (stage === 'answer' && question) {
        ink?.afterRender();
        fitGrids();
      } else if (question) {
        bindInkPreviews(element);
        void renderReports();
      }
      if (focus) ($('#examki-step, [data-empty]', element) || $('[data-exit]', element))?.focus();
      return;
    }

    if (stage === 'loading') {
      tintPage(null);
      setHtml(element, html`<div class="ek">${loadingBlock('Loading reviews…')}</div>`);
      return;
    }
    if (stage === 'error') {
      tintPage(null);
      setHtml(element, html`<div class="ek">${banner(html`Examki could not load your reviews. <button type="button" class="btn btn--sm" data-next>Try again</button>`, { type: 'error' })}</div>`);
      return;
    }

    if (focusId) {
      const item = model.subjectSummaries.find(s => s.id === focusId);
      if (item) {
        context.setTitle('Examki · ' + item.name);
        tintPage(item.subject);
        setHtml(element, examkiSubjectScreen({
          item,
          quota: model.quota,
          itemsCount: model.items.length,
          memoryHtml: subjectMemoryCard(),
          noticeHtml,
        }));
        for (const box of $$('input[data-indeterminate="1"]', element)) box.indeterminate = true;
        drawMemory();
        if (focus) $('h1', element)?.focus();
        return;
      }
    }

    context.setTitle('Examki');
    tintPage(null);
    setHtml(element, examkiHomeScreen({
      completionAllowed,
      subjects: model.subjectSummaries,
      quota: model.quota,
      totalDue: model.due.length,
      itemsCount: model.items.length,
      nextDue: model.nextDue,
      hasMarked: model.hasMarked,
      unavailableCount: model.unavailableCards.length,
      dailyGoalHtml: dailyGoal(),
      examDatesHtml: examDatesCard(),
      retentionHtml: retention(),
      noticeHtml,
    }));
    if (focus) $('h1', element)?.focus();
  }

  async function next(focus = true) {
    if (!current() || settingBusy || stage === 'loading' && model !== undefined) return;
    clearTimeout(reviewTimer);
    clearTimeout(readTimer);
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
      if (question) {
        restoreDraft();
        question.edit = lastTypedAnswer(question.target);
        // Check coverage while the pupil is working. No answer is sent here.
        void getAiCatalogue().catch(() => {});
      }
      stage = study ? (question ? (question.edit ? 'read' : 'answer') : 'empty') : 'home';
      if (stage === 'read') startRead();
      const delay = model.nextDue - model.now;
      if (stage === 'empty' && delay < 2_147_000_000) reviewTimer = setTimeout(() => next(false), delay + 500);
    } catch (error) {
      console.warn(error);
      stage = 'error';
    }
    draw(focus);
  }

  async function saveChoice(subjectId, choice) {
    localChoices.set(subjectId, choice);
    try {
      const all = { ...(api.getProgress().preferences?.examkiChoices || {}) };
      all[subjectId] = choice.mode === 'choose'
        ? { mode: 'choose', points: choice.points || [] }
        : { mode: choice.mode };
      await api.setPreference('examkiChoices', all);
    } catch { /* Keep the in-memory filter active for this visit. */ }
    await next(false);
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

  async function saveReview(form, marks) {
    const targetIndex = question.parts.indexOf(question.target);
    const ticked = $('[data-unaided]', form)?.checked === true;
    const unaided = ticked && question.parts.every((part, index) => passesMarks(marks[index], part.marks));
    // "Felt easy" is only valid with an unaided pass, so it is dropped otherwise.
    const easy = unaided && $('[data-easy]', form)?.checked === true;
    if (!submission || submission.unaided !== unaided || submission.easy !== easy || submission.marks.some((mark, index) => mark !== marks[index])) {
      submission = { marks, unaided, easy, requestId: crypto.randomUUID(), attemptId: uid('att') };
    }
    submission.why = whyAgain({
      marksAwarded: marks[targetIndex], maxMarks: question.target.marks, ticked,
      shortParts: question.parts.filter((part, index) => index !== targetIndex && !passesMarks(marks[index], part.marks))
        .map(part => part.part_label || 'before this one'),
    });
    const saved = await examki.review(question.item.card, { marksAwarded: marks[targetIndex], unaided, easy, requestId: submission.requestId }, owner);
    if (['conflict', 'not_due'].includes(saved?.status)) return saved;
    if (saved?.status !== 'saved') throw new Error('Review did not save.');
    result = saved;
    // Also keep the reviewed question's mark as a practice attempt, so Examki work counts
    // wherever marks are totalled (the coin league reads question_attempts). Only the target
    // part, as on the server: the card already exists, so this adds no new card. The fixed
    // attempt ID makes a retried save update this attempt rather than add a second one.
    try {
      const typed = draft.answers[question.target.question_id];
      await api.saveQuestionMark(question.target, marks[targetIndex], {
        attemptId: submission.attemptId, origin: 'examki', answer: typed?.trim() ? typed : null,
      });
    } catch (error) {
      console.warn('Examki review saved; its practice attempt will sync with the next progress save.', error);
    }
    if (!model.serverReviews) noteReview({ question_id: question.item.question_id, reviewed_at: new Date().toISOString() });
    return saved;
  }

  const onKeyDown = (event) => {
    if (event.key === 'Escape' && study && focusMode && !event.defaultPrevented && !document.querySelector('dialog[open]')) {
      event.preventDefault();
      setFocusMode(false);
    }
  };
  document.addEventListener('keydown', onKeyDown);
  window.addEventListener('resize', scheduleFit);

  const off = [
    bindMarkPickers(element),
    on(element, 'click', '[data-next]', () => next()),
    on(element, 'click', '[data-examki-help]', showHelp),
    on(element, 'click', '[data-action="focus-mode"]', () => setFocusMode(!focusMode)),
    on(element, 'click', '[data-action="start-edit"], [data-action="skip-read"]', () => {
      if (stage !== 'read' || !question?.edit) return;
      clearTimeout(readTimer);
      const id = question.target.question_id;
      if (!draft.answers[id]?.trim()) draft.answers[id] = question.edit.answer;
      persistDraft(draft);
      stage = 'answer';
      draw(true);
    }),
    on(element, 'click', '[data-action="back-to-answer"]', () => {
      if (stage !== 'mark') return;
      stopAi?.();
      stopAi = null;
      stage = 'answer';
      draw(true);
    }),
    on(element, 'click', '[data-copy-claude]', async (_, button) => {
      if (!model || !current()) return;
      const status = $('[data-copy-status]', element);
      const say = (message) => { if (status) status.textContent = message; };
      let text;
      try {
        text = claudeExport(button.dataset.copyClaude || null);
      } catch {
        say('Could not build your data. Try again.');
        return;
      }
      const questions = (text.match(/^### /gm) || []).length;
      say(await copyToClipboard(text)
        ? `Copied ${plural(questions, 'question')}. Paste it into Claude.`
        : 'Your browser blocked copying. Allow clipboard access and try again.');
    }),
    on(element, 'click', '[data-more]', () => {
      try { localStorage.setItem(moreKey, JSON.stringify({ day: today(), more: moreToday() + QUOTA.more })); } catch {}
      next();
    }),

    // Subject spec-point filtering
    on(element, 'change', '[data-choice-mode]', async (_, input) => {
      const item = model?.subjectSummaries.find(s => s.id === focusId);
      if (!item) return;
      const mode = input.value;
      const points = mode === 'choose' ? (item.choice.points ?? item.specPointIds) : item.choice.points;
      await saveChoice(item.id, { mode, points });
    }),
    on(element, 'change', '[data-topic-toggle]', async (_, input) => {
      const item = model?.subjectSummaries.find(s => s.id === focusId);
      const topic = item?.topics.find(t => t.id === input.dataset.topicToggle);
      if (!item || !topic) return;
      const set = new Set(item.choice.points ?? item.specPointIds);
      for (const point of topic.points) {
        if (input.checked) set.add(point.id);
        else set.delete(point.id);
      }
      await saveChoice(item.id, { mode: 'choose', points: [...set] });
    }),
    on(element, 'change', '[data-point-toggle]', async (_, input) => {
      const item = model?.subjectSummaries.find(s => s.id === focusId);
      if (!item) return;
      const set = new Set(item.choice.points ?? item.specPointIds);
      if (input.checked) set.add(input.dataset.pointToggle);
      else set.delete(input.dataset.pointToggle);
      await saveChoice(item.id, { mode: 'choose', points: [...set] });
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
    on(element, 'submit', '[data-exam-form]', async (event, form) => {
      event.preventDefault();
      if (settingBusy || !current() || !model) return;
      const status = $('[data-exam-status]', form);
      const changes = [];
      for (const [id] of model.subjects) {
        const dates = $$('[data-exam-date]', form).filter(input => input.dataset.examDate === id).map(input => ({
          exam_on: input.value,
          kind: $$('[data-exam-kind]', form).find(select => select.closest('.examki__date-row') === input.closest('.examki__date-row'))?.value,
        })).filter(entry => entry.exam_on).sort((a, b) => a.exam_on.localeCompare(b.exam_on));
        if (JSON.stringify(dates) === JSON.stringify(upcomingDates(id))) continue;
        const problem = examListProblem(dates, model.now);
        if (problem) {
          status.textContent = `${subjectName(model.bundles.get(id).subject)}: ${problem}`;
          return;
        }
        changes.push([id, dates]);
      }
      if (!changes.length) { status.textContent = 'Nothing to save.'; return; }
      settingBusy = true;
      try {
        for (const [id, dates] of changes) await examki.setExamDates(id, dates, owner);
        if (!current()) return;
        settingBusy = false;
        // Saving dates brings forward questions that were due after them, so reload the queue.
        await next(false);
        const reopened = $('[data-exam-settings]', element);
        if (reopened) {
          reopened.open = true;
          $('[data-exam-status]', reopened).textContent = 'Saved';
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
      if (!question || !current() || stage === 'result' || stage === 'read') return;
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
          parts: question.parts, draft, ink, owner, getCatalogue: getAiCatalogue,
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
        session.push(earnedFullMarks(saved.rating));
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
    clearTimeout(readTimer);
    tintPage(null);
    document.documentElement.classList.remove('ek-focus');
    document.removeEventListener('keydown', onKeyDown);
    window.removeEventListener('resize', scheduleFit);
    stylesheet.remove();
    off.forEach(remove => remove());
  };
}
