// The Comprehensive Data Hub (PRD 4.4): every question attempt, topic mastery with
// Red / Amber / Green ratings, and paper and test history with grade trends.
// One filter row (subject) scopes every number, chart and table on the page.

import { DIFFICULTIES, GRADE_SCHEMES, LIMITS, PAPER_TYPES, RAG, RAG_LABELS } from '../../config/app.config.js';
import { isEnabled } from '../../config/phases.js';
import { $, html, on, setHtml } from '../../core/dom.js';
import { fmtDate, fmtDayMonth, fmtDuration, fmtRelative, percent, plural, uniq } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { privateStudySummary } from '../../data/study-summary.js';
import { lostMarks } from '../../engine/study-summary.js';
import { getBundles, specIndex } from '../../data/content-repository.js';
import {
  attemptCounts, byDifficulty, currentStreak, latestByQuestion, masteryByNode, paperHistory, ragFor, scoreOf, totals, weeklyActivity,
} from '../../engine/analytics.js';
import { columnChart, lineChart } from '../charts.js';
import { doodle } from '../doodles.js';
import { icon } from '../icons.js';
import { questionRef, questionSnippet } from '../question-view.js';
import { attemptInSubject, loadStudent, startQuestionSet, startSingle } from '../student.js';
import { tintPage } from '../subject-colours.js';
import { confirmDialog, difficultyBadge, emptyState, fmtPercent, groupDot, meter, openModal, pageHead, ragBadge, soonBadge, subjectChoiceLabel, subjectName, toast } from '../ui.js';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { savedAiFeedback } from '../ai-feedback.js?v=ai-marking-saved-3';
import { mistakesEnabled } from '../mistakes.js';
import { mistakeSummary } from '../../engine/mistakes.js';
import { links } from '../../core/links.js';
import { bindInkPreviews, inkPreview } from '../ink-preview.js?v=marking-ink-2';
import { flashcardsTab, mountFlashcardsTab } from './hub-flashcards.js?v=hub-flashcards-1';
import { MAX_CUSTOM_PRESETS, allPresets, customPresets, decodePreview, orderOf, presetId, presetModules } from '../hub-presets.js?v=hub-builder-5';
import { MARK_BANDS, attemptsByNode, byMarks, markBandOf, paperTypeBreakdown, topicRanking } from '../../engine/hub-breakdown.js';
import { loadScripts } from '../../data/paper-answers.js?v=paper-scripts-1';
import { openScriptViewer } from '../paper-script.js?v=paper-scripts-2';

// The Breakdown tab keeps the id "topics" so older links to ?tab=topics still open it.
const ALL_TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'questions', label: 'Questions', module: 'tab.questions' },
  { id: 'topics', label: 'Breakdown', module: 'tab.breakdown' },
  { id: 'papers', label: 'Papers and tests', module: 'tab.papers' },
  { id: 'flashcards', label: 'Flashcards', module: 'tab.flashcards' },
];
// Shown only once an attempt has saved AI feedback. Not a preset module: it is not something to switch off.
const AI_TAB = { id: 'ai', label: 'AI feedback' };
// Only for accounts on the 'mistakes' preview list (js/ui/mistakes.js).
const MISTAKES_TAB = { id: 'mistakes', label: 'Mistakes' };

const BREAKDOWN_VIEWS = [
  { id: 'topics', label: 'By topic', module: 'breakdown.topics' },
  { id: 'papers', label: 'By paper type', module: 'breakdown.papers' },
  { id: 'spec', label: 'By spec point', module: 'breakdown.spec' },
];

const HISTORY_TYPES = [
  { id: 'all', label: 'All' },
  { id: 'real_past_paper', label: PAPER_TYPES.real_past_paper.plural },
  { id: 'user_custom_test', label: PAPER_TYPES.user_custom_test.plural },
  { id: 'ai_past_paper', label: PAPER_TYPES.ai_past_paper.plural, feature: 'aiPastPapers' },
  { id: 'predicted_paper', label: PAPER_TYPES.predicted_paper.plural, feature: 'predictedPapers' },
];

/** A marked homework answer in the shape of a practice attempt, flagged so it cannot be changed or removed here. */
function homeworkAttempt(record) {
  return {
    attempt_id: `homework:${record.homework_id}:${record.question_id}`,
    question_id: record.question_id, subject_id: record.subject_id || undefined,
    marks_awarded: record.marks_awarded, max_marks: record.max_marks,
    timestamp: record.timestamp, answered_at: record.timestamp,
    marked_by: record.marked_by, feedback: record.feedback || null,
    homework: { id: record.homework_id, title: record.homework_title, personalised: Boolean(record.personalised) },
  };
}

/** Small "Homework" label; in the attempts list it also names the homework and who marked it. */
function homeworkTag(attempt, full = false) {
  if (!attempt.homework) return '';
  const by = attempt.marked_by === 'teacher' ? 'marked by your teacher' : 'self-marked';
  return html` <span class="tag tag--homework" title="${attempt.homework.title} · ${by}">${icon('file', { size: 12 })} Homework</span>${full ? html` <span class="small muted">${attempt.homework.title} · ${by}</span>` : ''}`;
}

export async function mount(element, context) {
  context.setTitle('Data Hub');
  const student = await loadStudent();
  const { progress } = student;
  // Teacher-set homework counts once it has a mark (the pupil's own, or the teacher's after a review).
  // It is read from the homework records each time, never copied into progress, so a later
  // teacher re-mark shows here and the class Data Hub never counts it twice.
  const homework = (typeof api.studentHomeworkRecords === 'function' ? await api.studentHomeworkRecords() : []).map(homeworkAttempt);
  const ownAttempts = [...progress.question_attempts, ...homework];
  const bundles = new Map(student.bundles);
  // Keep history for subjects that have since been removed from "My subjects".
  // Answers saved to mark later count too, so they stay visible and markable after unenrolling.
  const mistakesOn = await mistakesEnabled();
  const strays = uniq([...ownAttempts, ...progress.paper_attempts, ...(progress.saved_answers || []), ...(mistakesOn ? progress.mistakes || [] : [])].map((attempt) => attempt.subject_id).filter(Boolean)).filter((id) => !bundles.has(id));
  for (const [id, bundle] of await getBundles(strays)) bundles.set(id, bundle);
  const subjectOrder = [...bundles.keys()];
  const choices = [...bundles.values()].map(bundle => bundle.subject);
  const choiceLabel = (bundle, name) => subjectChoiceLabel(bundle.subject, choices, name);

  // The preset (Light, Default or Advanced) decides which modules the page shows.
  // ?preview=… is the preset builder's live preview: the page drawn with an unsaved preset.
  const previewing = Boolean(context.query.preview);
  document.documentElement.classList.toggle('hub-preview', previewing);
  const preset = presetModules(presetId(progress.preferences), progress.preferences, previewing ? decodePreview(context.query.preview) : null);
  const { has } = preset;
  // Overview always comes first; a preset of your own can put the other tabs in any order.
  const byOrder = (list, key = (item) => item) => (items) => {
    const order = orderOf(preset, list);
    return items.slice().sort((a, b) => order.indexOf(key(a)) - order.indexOf(key(b)));
  };
  const TABS = has('tabs') ? [ALL_TABS[0], ...byOrder('tabs', (item) => item.module)(ALL_TABS.slice(1).filter((item) => has(item.module)))] : [];
  if (TABS.length && progress.question_attempts.some((attempt) => attempt.ai_feedback)) TABS.push(AI_TAB);
  if (mistakesOn) { if (!TABS.length) TABS.push(ALL_TABS[0]); TABS.push(MISTAKES_TAB); }
  const tab = TABS.some((candidate) => candidate.id === context.query.tab) ? context.query.tab : 'overview';
  const subjectId = bundles.has(context.query.subject) ? context.query.subject : 'all';
  const scope = subjectId === 'all' ? [...bundles.values()] : [bundles.get(subjectId)];
  const views = byOrder('breakdown', (item) => item.module)(BREAKDOWN_VIEWS.filter((view) => has(view.module)));
  const view = has('breakdown.picker') && (context.query.view === 'all' || views.some((item) => item.id === context.query.view))
    ? context.query.view
    : preset.breakdownView || views[0]?.id;
  const href = (next) => {
    // A chosen paper type, topic or section belongs to one subject, so changing subject clears it.
    const keep = 'subject' in next ? {} : { type: context.query.type, topic: context.query.topic, section: context.query.section };
    const target = { tab, subject: subjectId, view: context.query.view, ...keep, ...next };
    const onBreakdown = target.tab === 'topics';
    return links.hub({
      tab: target.tab, subject: target.subject === 'all' ? null : target.subject,
      view: onBreakdown ? target.view : null, type: onBreakdown ? target.type : null, topic: onBreakdown ? target.topic : null, section: onBreakdown ? target.section : null,
      preview: context.query.preview || null,
    });
  };

  const attempts = ownAttempts.filter((attempt) => scope.some((bundle) => attemptInSubject(attempt, bundle)));
  const aiList = progress.question_attempts.filter((attempt) => attempt.ai_feedback && scope.some((bundle) => attemptInSubject(attempt, bundle)))
    .sort((a, b) => ((a.edited_at || a.timestamp) < (b.edited_at || b.timestamp) ? 1 : -1));
  const latest = latestByQuestion(attempts);
  const latestList = [...latest.values()].sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1));
  // Answers saved to mark later: done, but with no score yet.
  const waitingList = (progress.saved_answers || []).filter((entry) => scope.some((bundle) => attemptInSubject(entry, bundle)))
    .sort((a, b) => (a.updated_at < b.updated_at ? 1 : -1));
  const answeredCount = new Set([...latest.keys(), ...waitingList.map((entry) => entry.question_id)]).size;
  const paperAttempts = paperHistory(progress.paper_attempts, { subjectId: subjectId === 'all' ? null : subjectId });
  const find = (questionId) => {
    for (const bundle of scope) {
      const question = bundle.questionsById.get(questionId);
      if (question) return { question, bundle };
    }
    return null;
  };
  const cleanups = [];

  // Questions whose latest mark is below full marks, grouped by subject, most marks dropped first.
  // A test session belongs to one subject, so the dialog picks one.
  const wrongBySubject = new Map();
  for (const attempt of lostMarks(latest)) {
    const found = find(attempt.question_id);
    if (!found) continue;
    const id = found.bundle.subject.subject_id;
    if (!wrongBySubject.has(id)) wrongBySubject.set(id, { bundle: found.bundle, questions: [] });
    wrongBySubject.get(id).questions.push(found.question);
  }
  const wrongCount = [...wrongBySubject.values()].reduce((total, entry) => total + entry.questions.length, 0);

  function wrongTestButton() {
    return html`<button type="button" class="btn btn--primary hub-wrong-test" data-wrong-test ${wrongCount ? '' : 'disabled'}
      title="${wrongCount ? '' : 'Nothing to redo yet: every question you have marked has full marks.'}">
      ${icon('refresh', { size: 16 })} Test me on what I got wrong${wrongCount ? html` <span class="hub-wrong-test__count">${wrongCount}</span>` : ''}
    </button>`;
  }

  async function startWrongTest() {
    const subjects = [...wrongBySubject.values()];
    if (!subjects.length) return;
    const limitFor = (entry) => Math.min(entry.questions.length, LIMITS.questionSetMax);
    const nameOf = (entry) => choiceLabel(entry.bundle, subjectName(entry.bundle.subject));
    const first = subjects[0];
    const hint = (entry) => `You lost marks on ${plural(entry.questions.length, 'question')} in ${nameOf(entry)}. `
      + `The test starts with the ones you dropped most marks on${entry.questions.length > LIMITS.questionSetMax ? `, up to ${LIMITS.questionSetMax} at a time` : ''}.`;
    const choice = await openModal({
      title: 'Test me on what I got wrong',
      body: html`<div class="stack">
        ${subjects.length > 1
          ? html`<label class="field"><span class="field__label">Subject</span>
              <select class="select" name="subject">${subjects.map((entry) => html`<option value="${entry.bundle.subject.subject_id}">${nameOf(entry)} (${entry.questions.length})</option>`)}</select>
            </label>`
          : html`<input type="hidden" name="subject" value="${first.bundle.subject.subject_id}" />`}
        <label class="field"><span class="field__label">Number of questions</span>
          <input class="input" type="number" name="count" inputmode="numeric" min="1" max="${limitFor(first)}" step="1" value="${Math.min(10, limitFor(first))}" required />
        </label>
        <p class="small muted" data-wrong-hint>${hint(first)}</p>
      </div>`,
      onOpen: (dialog) => {
        const select = dialog.querySelector('select[name="subject"]');
        select?.addEventListener('change', () => {
          const entry = wrongBySubject.get(select.value);
          const input = dialog.querySelector('input[name="count"]');
          input.max = limitFor(entry);
          input.value = Math.min(Number(input.value) || 10, limitFor(entry));
          dialog.querySelector('[data-wrong-hint]').textContent = hint(entry);
        });
      },
      actions: [
        { label: 'Cancel', cancel: true },
        {
          label: 'Start test',
          variant: 'primary',
          validate: (dialog) => {
            const entry = wrongBySubject.get(dialog.querySelector('[name="subject"]').value);
            const count = Number(dialog.querySelector('input[name="count"]').value);
            return Number.isInteger(count) && count >= 1 && count <= limitFor(entry) ? null : `Choose a whole number from 1 to ${limitFor(entry)}.`;
          },
          collect: (dialog) => ({
            subjectId: dialog.querySelector('[name="subject"]').value,
            count: Number(dialog.querySelector('input[name="count"]').value),
          }),
        },
      ],
    });
    if (!choice) return;
    const entry = wrongBySubject.get(choice.subjectId);
    const questions = entry.questions.slice(0, choice.count);
    startQuestionSet({
      subject: entry.bundle.subject, questions,
      title: `${nameOf(entry)}: ${plural(questions.length, 'question')} I got wrong`,
    }, context.navigate);
  }

  // ───────────────────────────────── overview ─────────────────────────────────

  function overview() {
    const homeworkCount = attempts.filter((attempt) => attempt.homework).length;
    const score = totals(latestList);
    const levels = byMarks(latestList);
    const recent = [...attempts, ...waitingList.map((entry) => ({ ...entry, waiting: true, timestamp: entry.updated_at }))]
      .sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1)).slice(0, preset.recentCount || 8);
    const statCards = {
      'stat.answered': has('stat.answered') && html`<div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Questions answered</span><span class="stat__value">${answeredCount}</span><span class="stat__note">${plural(attempts.length, 'marked attempt')}${homeworkCount ? ` · ${homeworkCount} from homework` : ''}${waitingList.length ? html` · <a href="${links.hub({ tab: 'questions', subject: subjectId === 'all' ? null : subjectId, show: 'waiting' })}">${waitingList.length} not marked yet</a>` : ''}</span></div>`,
      'stat.average': has('stat.average') && html`<div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i>
          <span class="stat__label">Average score</span><span class="stat__value">${fmtPercent(score.percentage)}</span>
          <span class="stat__note">${score.count ? ragBadge(ragFor(score.percentage)) : 'latest attempt at each question'}</span>
        </div>`,
      'stat.marks': has('stat.marks') && html`<div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Marks earned</span><span class="stat__value">${score.awarded}<span class="stat__of"> / ${score.max}</span></span></div>`,
      'stat.papers': has('stat.papers') && html`<div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Papers and tests</span><span class="stat__value">${paperAttempts.length}</span></div>`,
      'stat.streak': has('stat.streak') && html`<div class="stat ruled stat--streak"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Day streak</span><span class="stat__value">${currentStreak(attempts)}</span>${doodle('flame', 'streak-flame')}</div>`,
    };
    const stats = orderOf(preset, 'stats').map((id) => statCards[id]).filter(Boolean);
    const weekly = has('overview.weekly') && html`<section class="card ruled tilt-2">
          <i class="tape tape--l" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Questions answered each week</h2><span class="small muted">Last 8 weeks</span></div>
          <div data-chart="activity"></div>
        </section>`;
    const difficulty = has('overview.marks') && html`<section class="card ruled tilt-4">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Accuracy by question marks</h2><span class="small muted">Latest attempt at each question</span></div>
          ${levels.length
            ? html`<div class="meterlist">
                ${levels.map(
                  (level) =>
                    html`<span class="meterlist__name">${level.label}</span>${meter(level.percentage, level.rag, `${level.label}: ${fmtPercent(level.percentage)}`)}
                      <span class="meterlist__value">${fmtPercent(level.percentage)} · ${plural(level.count, 'question')}</span>`,
                )}
              </div>`
            : html`<p class="muted small">Answer some questions to see how you do on short and long questions.</p>`}
        </section>`;
    const focus = has('overview.focus') && focusCard();
    const papers = has('overview.recent-papers') && recentPapersCard();
    const bySubject = has('overview.by-subject') && subjectId === 'all' && scope.length > 1
        ? html`<section class="card ruled tilt-1">
          <i class="tape tape--r" aria-hidden="true"></i>
            <div class="card__head"><h2 class="card__title">By subject</h2></div>
            <div class="table-wrap">
              <table class="table">
                <thead><tr><th>Subject</th><th class="num">Questions</th><th>Average score</th><th class="num">Papers and tests</th><th><span class="sr-only">Open</span></th></tr></thead>
                <tbody>
                  ${scope.map((bundle) => {
                    const mine = latestList.filter((attempt) => attemptInSubject(attempt, bundle));
                    const result = totals(mine);
                    return html`<tr>
                      <td>${groupDot(bundle.subject)} <a href="${href({ subject: bundle.subject.subject_id })}">${choiceLabel(bundle, subjectName(bundle.subject))}</a></td>
                      <td class="num">${mine.length}</td>
                      <td>${mine.length ? ragBadge(ragFor(result.percentage), result.percentage) : html`<span class="muted small">No attempts</span>`}</td>
                      <td class="num">${progress.paper_attempts.filter((attempt) => attempt.subject_id === bundle.subject.subject_id).length}</td>
                      <td class="right"><a class="btn btn--sm btn--ghost" href="${href({ tab: 'topics', subject: bundle.subject.subject_id })}">Breakdown</a></td>
                    </tr>`;
                  })}
                </tbody>
              </table>
            </div>
          </section>`
        : '';
    const recentCard = has('overview.recent') && html`<section class="card ruled tilt-3">
          <i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Recent activity</h2>${has('tab.questions') ? html`<a class="small" href="${href({ tab: 'questions' })}">All questions</a>` : ''}</div>
        <ul class="activity">
          ${recent.map((attempt) => {
            const found = find(attempt.question_id);
            return html`<li>
              <span class="small muted nowrap">${fmtRelative(attempt.timestamp)}</span>
              <span class="activity__what">
                ${found ? html`${choiceLabel(found.bundle)} · ${questionRef(found.question, found.bundle.papersById)}` : 'Question no longer in the bank'}
              </span>
              ${attempt.waiting
                ? html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Not marked yet</span>`
                : html`${ragBadge(ragFor(scoreOf(attempt)), null, { label: false })}<span class="num small">${attempt.marks_awarded}/${attempt.max_marks}</span>${homeworkTag(attempt)}`}
            </li>`;
          })}
        </ul>
      </section>`;
    const moreLink = has('overview.flashcards-link') && html`<p class="hub-more small muted">
          ${icon('flashcards', { size: 15 })} <a href="${links.flashcards()}">Your flashcards</a>
          · Want more detail? <button type="button" class="linklike" data-hub-mode="default">Switch to Default</button> or <button type="button" class="linklike" data-hub-mode="advanced">Advanced</button>.
        </p>`;
    // The cards go in the preset's order. Small cards next to each other sit side by side
    // in pairs; a lone small card and the big ones take the full width.
    const cards = { 'overview.focus': focus, 'overview.weekly': weekly, 'overview.marks': difficulty, 'overview.recent-papers': papers,
      'overview.by-subject': bySubject, 'overview.recent': recentCard, 'overview.flashcards-link': moreLink };
    const HALF = new Set(['overview.focus', 'overview.weekly', 'overview.marks', 'overview.recent-papers']);
    const rows = [];
    for (const id of orderOf(preset, 'cards')) {
      if (!cards[id]) continue;
      const last = rows.at(-1);
      if (HALF.has(id) && last?.half && last.items.length < 2) last.items.push(cards[id]);
      else rows.push({ half: HALF.has(id), items: [cards[id]] });
    }
    return html`<div class="stack stack--lg">
      ${stats.length ? html`<section class="grid grid--stats ${stats.length < 4 ? 'grid--stats-few' : ''}" aria-label="Summary">${stats}</section>` : ''}
      ${rows.map((row) => (row.items.length > 1 ? html`<div class="grid grid--2">${row.items}</div>` : row.items[0]))}
    </div>`;
  }

  // Topics to work on and strongest topics, across the subjects in scope.
  function focusCard() {
    const rows = [];
    for (const bundle of scope) {
      const mastery = masteryByNode(latest, bundle.questionsById, specIndex);
      for (const row of topicRanking(bundle, mastery)) if (row.entry.count >= 2) rows.push({ ...row, bundle });
    }
    rows.sort((a, b) => a.entry.percentage - b.entry.percentage);
    const weak = rows.filter((row) => row.entry.rag !== 'green').slice(0, 3);
    const strong = rows.slice().reverse().filter((row) => row.entry.rag === 'green').slice(0, 3);
    const line = (row) => html`<li class="focus__row">
        <span class="focus__name">${row.topic.title}${scope.length > 1 ? html`<span class="small muted"> · ${choiceLabel(row.bundle)}</span>` : ''}</span>
        ${ragBadge(row.entry.rag, row.entry.percentage, { label: false })}
        <a class="btn btn--sm btn--ghost" href="${links.practice({ subject: row.bundle.subject.subject_id, topic: row.topic.id, mode: 'individual' })}">Practise</a>
      </li>`;
    return html`<section class="card ruled tilt-2">
      <i class="tape tape--l" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Your topics</h2><span class="small muted">Latest attempt at each question</span></div>
      ${rows.length
        ? html`<p class="label">To work on</p>
          ${weak.length ? html`<ul class="focus">${weak.map(line)}</ul>` : html`<p class="small muted">Nothing below ${RAG.green}% right now.</p>`}
          <p class="label" style="margin-top:12px">Strongest</p>
          ${strong.length ? html`<ul class="focus">${strong.map(line)}</ul>` : html`<p class="small muted">No topic at ${RAG.green}% or more yet.</p>`}`
        : html`<p class="muted small">Answer a few questions in a topic to see how you are doing in it.</p>`}
    </section>`;
  }

  function recentPapersCard() {
    const recentPapers = paperAttempts.slice().sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1)).slice(0, 4);
    return html`<section class="card ruled tilt-4">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Latest papers and tests</h2></div>
      ${recentPapers.length
        ? html`<ul class="focus">${recentPapers.map((attempt) => html`<li class="focus__row">
            <span class="focus__name">${attempt.title || 'Test'}<span class="small muted"> · ${fmtRelative(attempt.timestamp)}</span></span>
            ${ragBadge(ragFor(attempt.percentage), attempt.percentage, { label: false })}
            ${attempt.grade ? html`<span class="tag">Grade ${attempt.grade}</span>` : html`<span></span>`}
          </li>`)}</ul>`
        : html`<p class="muted small">Sit a paper or a timed test and your score shows here.</p>`}
    </section>`;
  }

  function mountOverviewCharts() {
    const target = $('[data-chart="activity"]', element);
    if (!target) return;
    const weeks = weeklyActivity(attempts, 8);
    cleanups.push(
      columnChart(target, {
        unit: 'questions',
        tableLabel: 'Week starting',
        data: weeks.map((week) => ({
          label: fmtDayMonth(week.start),
          value: week.questions,
          detail: `Week of ${fmtDayMonth(week.start)}${week.max ? ` · ${week.awarded}/${week.max} marks` : ''}`,
        })),
      }),
    );
  }

  // ───────────────────────────────── questions ─────────────────────────────────

  const questionFilters = { status: context.query.show === 'waiting' && waitingList.length ? 'waiting' : 'all', marks: 'all' };

  function questionsTable() {
    const counts = attemptCounts(attempts);
    const difficultyOf = (entry) => entry.difficulty ?? find(entry.question_id)?.question.difficulty;
    // A question answered again and saved to mark later shows once, as waiting for its mark.
    const newestWaiting = new Map();
    for (const entry of waitingList) if (!newestWaiting.has(entry.question_id)) newestWaiting.set(entry.question_id, entry);
    const waitingCounts = new Map();
    for (const entry of waitingList) waitingCounts.set(entry.question_id, (waitingCounts.get(entry.question_id) || 0) + 1);
    const all = [
      ...[...newestWaiting.values()].map((entry) => ({ ...entry, waiting: true, timestamp: entry.updated_at, difficulty: difficultyOf(entry) })),
      ...latestList.filter((attempt) => !newestWaiting.has(attempt.question_id)),
    ].sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1));
    const rows = all.filter(
      (attempt) =>
        (questionFilters.status === 'all' || (questionFilters.status === 'waiting' ? attempt.waiting : !attempt.waiting && ragFor(scoreOf(attempt)) === questionFilters.status)) &&
        (questionFilters.marks === 'all' || markBandOf(attempt.max_marks ?? find(attempt.question_id)?.question.marks ?? 0).id === questionFilters.marks),
    );
    if (!rows.length) return html`<p class="muted" style="padding:16px 0">No questions match these filters.</p>`;
    return html`<div class="table-wrap">
        <table class="table">
          <thead>
            <tr><th>Question</th><th>Topic</th><th>Latest score</th>${has('questions.tries-col') ? html`<th class="num">Tries</th>` : ''}<th>Last tried</th><th><span class="sr-only">Actions</span></th></tr>
          </thead>
          <tbody>
            ${rows.slice(0, 200).map((attempt) => {
              const found = find(attempt.question_id);
              const score = scoreOf(attempt);
              return html`<tr>
                <td class="qcell">
                  ${found
                    ? html`<span class="small muted">${subjectId === 'all' ? `${choiceLabel(found.bundle)} · ` : ''}${questionRef(found.question, found.bundle.papersById)}</span>
                        <span class="qcell__text">${questionSnippet(found.question, 90)}</span>`
                    : html`<span class="muted">Question no longer in the bank</span>`}
                </td>
                <td>${found ? html`<span class="tag">${specIndex.topicOf(found.question.primary_spec_points[0])?.title || '—'}</span>` : ''}</td>
                <td class="nowrap">${attempt.waiting
                  ? html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Not marked yet</span>`
                  : html`${ragBadge(ragFor(score), score, { label: false })} <span class="small muted num">${attempt.marks_awarded}/${attempt.max_marks}</span>${homeworkTag(attempt)}`}</td>
                ${has('questions.tries-col') ? html`<td class="num">${(counts.get(attempt.question_id) || 0) + (waitingCounts.get(attempt.question_id) || 0)}</td>` : ''}
                <td class="nowrap small">${fmtRelative(attempt.timestamp)}</td>
                <td class="right">${found ? (attempt.waiting
                  ? html`<span class="row row--tight" style="justify-content:flex-end;flex-wrap:nowrap"><button type="button" class="btn btn--sm btn--primary" data-mark-later="${attempt.attempt_id}">Mark it</button><button type="button" class="btn btn--sm" data-attempts="${attempt.question_id}">All attempts</button></span>`
                  : html`<span class="row row--tight" style="justify-content:flex-end;flex-wrap:nowrap"><button type="button" class="btn btn--sm" data-attempts="${attempt.question_id}">All attempts</button><button type="button" class="btn btn--sm" data-retry="${attempt.question_id}" title="Answer it again and save a new score">Retry</button></span>`) : ''}</td>
              </tr>`;
            })}
          </tbody>
        </table>
      </div>
      ${rows.length > 200 ? html`<p class="small muted" style="margin-top:10px">Showing the 200 most recent of ${rows.length}.</p>` : ''}`;
  }

  function questionsTab() {
    const weak = latestList.filter((attempt) => scoreOf(attempt) < RAG.green && find(attempt.question_id));
    const chip = (group, value, label) =>
      html`<button type="button" class="chip ${group === 'difficulty' && value !== 'all' ? `chip--difficulty chip--difficulty-${value}` : ''}" data-qfilter="${group}" data-value="${value}" aria-pressed="${questionFilters[group] === value}">${label}</button>`;
    return html`<section class="card ruled tilt-2">
          <i class="tape tape--l" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">Every question you have answered</h2>
        ${!has('questions.retry-weak') ? '' : subjectId === 'all'
          ? html`<span class="small muted">Choose a subject above to retry its weak questions as a set.</span>`
          : html`<button type="button" class="btn btn--sm btn--primary" data-retry-weak ${weak.length ? '' : 'disabled'}>
              ${icon('refresh', { size: 15 })} Retry ${Math.min(weak.length, LIMITS.questionSetMax)} below ${RAG.green}%
            </button>`}
      </div>
      <div class="stack stack--sm" style="margin-bottom:14px">
        <div class="chips" role="group" aria-label="Filter by result">
          ${chip('status', 'all', 'All results')} ${waitingList.length ? chip('status', 'waiting', `Not marked yet (${waitingList.length})`) : ''} ${chip('status', 'red', RAG_LABELS.red)} ${chip('status', 'amber', RAG_LABELS.amber)} ${chip('status', 'green', RAG_LABELS.green)}
        </div>
        ${has('questions.marks-filter') ? html`<div class="chips" role="group" aria-label="Filter by marks">
          ${chip('marks', 'all', 'Any number of marks')} ${byMarks(latestList).map((band) => chip('marks', band.id, band.label))}
        </div>` : ''}
      </div>
      <div data-qtable>${questionsTable()}</div>
    </section>`;
  }

  // ───────────────────────────────── topics ─────────────────────────────────

  const marksLine = (attempts) => byMarks(attempts || []).map((band) => `${band.label} ${fmtPercent(band.percentage)}`).join(' · ');

  function topicsForSubject(bundle, sectionId = null) {
    const mastery = masteryByNode(latest, bundle.questionsById, specIndex);
    const byNode = attemptsByNode(latest, bundle.questionsById, specIndex);
    const learned = api.learnedSet();
    return html`${bundle.spec.sections.filter((section) => !sectionId || section.id === sectionId).map(
      (section) =>
        html`<section class="card ruled tilt-4">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="card__head">
            <h2 class="card__title">${section.title}</h2>
            ${mastery.get(section.id) ? ragBadge(mastery.get(section.id).rag, mastery.get(section.id).percentage) : html`<span class="small muted">No attempts yet</span>`}
          </div>
          ${section.topics.map((topic) => {
            const entry = mastery.get(topic.id);
            const leaves = specIndex.leavesOf(topic.id);
            const learnedCount = leaves.filter((id) => learned.has(id)).length;
            return html`<details class="fold fold--row">
              <summary>
                <span class="fold__title"><span class="tree__code">${topic.code}</span> ${topic.title}</span>
                <span class="small muted nowrap">${learnedCount}/${leaves.length} learned</span>
                <span class="topicbar">${entry ? meter(entry.percentage, entry.rag, `${topic.title}: ${fmtPercent(entry.percentage)}`) : meter(0, 'none', 'No attempts')}</span>
                <span class="topicbar__value">${entry ? ragBadge(entry.rag, entry.percentage, { label: false }) : html`<span class="small muted">—</span>`}</span>
              </summary>
              <div class="stack stack--sm" style="padding:10px 0 4px">
                ${entry
                  ? html`<p class="small muted">${plural(entry.count, 'question')} answered · ${entry.awarded}/${entry.max} marks · ${marksLine(byNode.get(topic.id))}</p>`
                  : html`<p class="small muted">No questions answered in this topic yet.</p>`}
                <ul class="pointlist">
                  ${topic.points.map((point) => {
                    const pointEntry = mastery.get(point.id);
                    return html`<li>
                      <span class="tree__code">${point.code}</span>
                      <span class="pointlist__title">${point.title}</span>
                      <span class="small muted nowrap">${learned.has(point.id) ? html`${icon('check', { size: 14 })} Learned` : 'Not yet learned'}</span>
                      <span class="nowrap">${pointEntry ? ragBadge(pointEntry.rag, pointEntry.percentage, { label: false }) : html`<span class="small muted">No data</span>`}</span>
                    </li>`;
                  })}
                </ul>
                <p><a class="btn btn--sm" href="${links.practice({ subject: bundle.subject.subject_id, topic: topic.id, mode: 'individual' })}">Practise this topic</a></p>
              </div>
            </details>`;
          })}
        </section>`,
    )}`;
  }

  // Breakdown: by topic, by paper type and by spec point. A preset picks which views exist;
  // the picker shows one of them or all of them. Each view has a dropdown to narrow it to
  // one topic, one paper type or one section of the spec.
  function breakdownTab() {
    const shown = view === 'all' ? views : views.filter((item) => item.id === view);
    const single = subjectId !== 'all';
    const masteryFor = new Map(scope.map((bundle) => [bundle.subject.subject_id, masteryByNode(latest, bundle.questionsById, specIndex)]));
    const typesFor = new Map(scope.map((bundle) => [bundle.subject.subject_id, paperTypeBreakdown(bundle, latest, paperAttempts)]));
    const render = {
      topics: () => topicsView(masteryFor, typesFor),
      papers: () => paperTypesView(typesFor),
      spec: () => specView(masteryFor),
    };
    return html`<div class="stack">
      ${has('breakdown.picker') && views.length > 1
        ? html`<nav class="chips hub-views" aria-label="Breakdown">
            <span class="label">Show</span>
            ${[{ id: 'all', label: 'All' }, ...views].map((item) => html`<a class="chip ${item.id === view ? 'is-on' : ''}" href="${href({ view: item.id })}" aria-current="${item.id === view ? 'true' : 'false'}">${item.label}</a>`)}
          </nav>`
        : ''}
      <p class="muted small">
        ${ragBadge('green')} ${RAG.green}% or more &nbsp; ${ragBadge('amber')} ${RAG.amber}–${RAG.green - 1}% &nbsp; ${ragBadge('red')} below ${RAG.amber}%.
        Ratings use your latest attempt at each question.${single ? html` <a href="${links.subject(subjectId)}">Edit what you have learned</a>` : ''}
      </p>
      ${shown.map((item) => html`<div class="stack hub-view">
        ${shown.length > 1 ? html`<h2 class="hub-view__title">${item.label}</h2>` : ''}
        ${render[item.id]()}
      </div>`)}
    </div>`;
  }

  // A dropdown that narrows one view. With every subject showing, options are grouped by
  // subject and picking one also picks that subject.
  function narrowSelect(param, label, allLabel, optionsFor) {
    const current = context.query[param] || '';
    const groups = scope.map((bundle) => ({ bundle, options: optionsFor(bundle) })).filter((group) => group.options.length);
    const option = (bundle, item) => html`<option value="${bundle.subject.subject_id}|${item.value}" ${subjectId !== 'all' && item.value === current ? 'selected' : ''}>${item.label}</option>`;
    return html`<label class="field hub-narrow">
      <span class="field__label">${label}</span>
      <select class="select" data-narrow="${param}">
        <option value="">${allLabel}</option>
        ${subjectId !== 'all'
          ? groups.flatMap((group) => (group.options.some((item) => item.group)
            ? [...new Set(group.options.map((item) => item.group))].map((name) => html`<optgroup label="${name}">${group.options.filter((item) => item.group === name).map((item) => option(group.bundle, item))}</optgroup>`)
            : group.options.map((item) => option(group.bundle, item))))
          : groups.map((group) => html`<optgroup label="${choiceLabel(group.bundle, subjectName(group.bundle.subject))}">${group.options.map((item) => option(group.bundle, item))}</optgroup>`)}
      </select>
    </label>`;
  }

  // ── by topic ──
  const specOrder = (bundle, topic) => bundle.spec.sections.flatMap((section) => section.topics).indexOf(topic);
  function topicsView(masteryFor, typesFor) {
    const select = narrowSelect('topic', 'Topic', 'All topics', (bundle) => topicRanking(bundle, masteryFor.get(bundle.subject.subject_id))
      .sort((a, b) => specOrder(bundle, a.topic) - specOrder(bundle, b.topic))
      .map(({ topic, section }) => ({ value: topic.id, label: topic.title, group: section.title })));
    const bundle = scope[0];
    const chosen = subjectId !== 'all' && context.query.topic && topicRanking(bundle, masteryFor.get(subjectId)).find((row) => row.topic.id === context.query.topic);
    if (chosen) return html`${select}${topicDetail(bundle, chosen, masteryFor.get(subjectId), typesFor.get(subjectId))}`;
    return html`${select}${subjectId !== 'all'
      ? topicsList(bundle, masteryFor.get(subjectId))
      : html`<div class="grid grid--2">${scope.map((item) => topicsList(item, masteryFor.get(item.subject.subject_id), 5))}</div>`}`;
  }

  // Every topic answered in, weakest first (or the weakest few, for one subject among several).
  function topicsList(bundle, mastery, limit = 0) {
    const ranked = topicRanking(bundle, mastery);
    const rows = limit ? ranked.slice(0, limit) : ranked;
    return html`<section class="card ruled tilt-1">
      <i class="tape tape--r" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">${limit ? choiceLabel(bundle, subjectName(bundle.subject)) : 'Every topic, weakest first'}</h2>
        ${limit ? html`<a class="btn btn--sm" href="${href({ subject: bundle.subject.subject_id, view: 'topics' })}">All topics</a>` : html`<span class="small muted">${plural(ranked.length, 'topic')} answered in</span>`}
      </div>
      ${rows.length
        ? html`<div class="topicrank ${limit ? 'topicrank--short' : ''}">
            ${rows.map(({ topic, section, entry }) => html`<div class="topicrank__row">
              <span class="topicrank__name"><a href="${href({ subject: bundle.subject.subject_id, view: 'topics', topic: topic.id })}">${topic.title}</a><span class="small muted">${limit ? '' : ` · ${section.title}`} · ${plural(entry.count, 'question')}</span></span>
              ${meter(entry.percentage, entry.rag, `${topic.title}: ${fmtPercent(entry.percentage)}`)}
              <span class="topicrank__value">${ragBadge(entry.rag, entry.percentage, { label: false })}</span>
              ${limit ? '' : html`<a class="btn btn--sm btn--ghost" href="${links.practice({ subject: bundle.subject.subject_id, topic: topic.id, mode: 'individual' })}">Practise</a>`}
            </div>`)}
          </div>`
        : html`<p class="muted small">No questions answered yet.</p>`}
    </section>`;
  }

  function marksMeters(bands) {
    return bands.length
      ? html`<div class="meterlist">${bands.map((band) => html`<span class="meterlist__name">${band.label}</span>${meter(band.percentage, band.rag, `${band.label}: ${fmtPercent(band.percentage)}`)}
          <span class="meterlist__value">${fmtPercent(band.percentage)} · ${plural(band.count, 'question')}</span>`)}</div>`
      : html`<p class="small muted">No questions yet.</p>`;
  }

  function topicDetail(bundle, { topic, section, entry }, mastery, types) {
    const learned = api.learnedSet();
    const inTypes = types.map((group) => ({ group, item: group.topics.find((candidate) => candidate.topic.id === topic.id) })).filter((row) => row.item);
    return html`<div class="stack">
      <section class="card ruled tilt-2 hub-detail">
        <i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head">
          <h2 class="card__title">${topic.title}<span class="small muted"> · ${section.title}</span></h2>
          <a class="btn btn--sm btn--primary" href="${links.practice({ subject: bundle.subject.subject_id, topic: topic.id, mode: 'individual' })}">Practise this topic</a>
        </div>
        <div class="hub-detail__big">${ragBadge(entry.rag, entry.percentage)}<span class="small muted">${plural(entry.count, 'question')} answered · ${entry.awarded}/${entry.max} marks</span></div>
      </section>
      <div class="grid grid--2">
        <section class="card ruled tilt-4">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Spec points in this topic</h2></div>
          <ul class="pointlist">
            ${topic.points.map((point) => {
              const pointEntry = mastery.get(point.id);
              return html`<li>
                <span class="tree__code">${point.code}</span>
                <span class="pointlist__title">${point.title}</span>
                <span class="small muted nowrap">${learned.has(point.id) ? html`${icon('check', { size: 14 })} Learned` : 'Not yet learned'}</span>
                <span class="nowrap">${pointEntry ? ragBadge(pointEntry.rag, pointEntry.percentage, { label: false }) : html`<span class="small muted">No data</span>`}</span>
              </li>`;
            })}
          </ul>
        </section>
        <div class="stack">
          <section class="card ruled tilt-1">
            <i class="tape tape--r" aria-hidden="true"></i>
            <div class="card__head"><h2 class="card__title">This topic in each paper type</h2></div>
            ${inTypes.length
              ? html`<div class="meterlist">${inTypes.map(({ group, item }) => html`<span class="meterlist__name"><a href="${href({ view: 'papers', type: group.key, topic: null })}">${group.name}</a></span>${meter(item.percentage, item.rag, `${group.name}: ${fmtPercent(item.percentage)}`)}
                  <span class="meterlist__value">${ragBadge(item.rag, item.percentage, { label: false })} · ${plural(item.count, 'question')}</span>`)}</div>`
              : html`<p class="small muted">None of these questions came from a past paper.</p>`}
          </section>
          <section class="card ruled tilt-3">
            <i class="tape tape--c" aria-hidden="true"></i>
            <div class="card__head"><h2 class="card__title">By question marks</h2></div>
            ${marksMeters(byMarks(attemptsByNode(latest, bundle.questionsById, specIndex).get(topic.id) || []))}
          </section>
        </div>
      </div>
    </div>`;
  }

  // ── by paper type ──
  function paperTypesView(typesFor) {
    const select = narrowSelect('type', 'Paper type', 'All paper types', (bundle) => typesFor.get(bundle.subject.subject_id).map((group) => ({ value: group.key, label: group.name })));
    const chosen = subjectId !== 'all' && context.query.type && typesFor.get(subjectId).find((group) => group.key === context.query.type);
    if (chosen) return html`${select}${paperTypeDetail(scope[0], chosen)}`;
    return html`${select}${subjectId !== 'all'
      ? paperTypesList(scope[0], typesFor.get(subjectId))
      : html`<div class="grid grid--2">${scope.map((bundle) => paperTypesList(bundle, typesFor.get(bundle.subject.subject_id)))}</div>`}`;
  }

  const sittingLine = (sitting) => html`<li class="focus__row">
      <span class="focus__name">${sitting.title || sitting.paperName}<span class="small muted"> · ${fmtRelative(sitting.timestamp)}</span></span>
      ${ragBadge(ragFor(sitting.percentage), sitting.percentage, { label: false })}
      ${sitting.grade ? html`<span class="tag">Grade ${sitting.grade}</span>` : html`<span></span>`}
    </li>`;

  // Pure Mathematics, Statistics, Mechanics...: every year, level and tier counted together.
  function paperTypesList(bundle, groups) {
    const single = subjectId !== 'all';
    return html`<section class="card ruled tilt-3">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">${single ? 'Each type of paper, across every year' : choiceLabel(bundle, subjectName(bundle.subject))}</h2>
        ${single ? html`<span class="small muted">From questions you answered and papers you sat</span>` : html`<a class="btn btn--sm" href="${href({ subject: bundle.subject.subject_id, view: 'papers' })}">Details</a>`}
      </div>
      ${groups.length
        ? html`<div class="paperrank">
            ${groups.map((group) => html`<div class="paperrank__row">
              <span class="paperrank__name"><a href="${href({ subject: bundle.subject.subject_id, view: 'papers', type: group.key })}"><strong>${group.name}</strong></a><span class="small muted">${group.count ? ` · ${plural(group.count, 'question')}` : ''}${group.sittings.length ? ` · ${plural(group.sittings.length, 'full paper')} sat` : ''}</span></span>
              ${group.percentage != null ? meter(group.percentage, group.rag, `${group.name}: ${fmtPercent(group.percentage)}`) : meter(0, 'none', 'No questions answered')}
              <span class="paperrank__value">${group.percentage != null ? ragBadge(group.rag, group.percentage, { label: false }) : html`<span class="small muted">—</span>`}</span>
              ${single && (group.weakest || group.sittings.length)
                ? html`<div class="paperrank__more small muted">
                    ${group.weakest ? html`<span>Weakest topic: <strong>${group.weakest.topic.title}</strong> (${fmtPercent(group.weakest.percentage)})</span>` : ''}
                    ${group.strongest ? html`<span>Strongest: <strong>${group.strongest.topic.title}</strong> (${fmtPercent(group.strongest.percentage)})</span>` : ''}
                    ${group.sittings.length ? html`<span>Latest full paper: <strong>${fmtPercent(group.sittings[0].percentage)}</strong>${group.sittings[0].grade ? ` (${group.sittings[0].grade})` : ''}</span>` : ''}
                  </div>`
                : ''}
            </div>`)}
          </div>`
        : html`<p class="muted small">Answer past paper questions or sit a paper to see how you do on each type.</p>`}
    </section>`;
  }

  function paperTypeDetail(bundle, group) {
    return html`<div class="stack">
      <section class="card ruled tilt-2 hub-detail">
        <i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head">
          <h2 class="card__title">${group.name}</h2>
          <span class="small muted">Papers ${group.codes.join(', ')}</span>
        </div>
        <div class="hub-detail__big">${group.percentage != null ? ragBadge(group.rag, group.percentage) : ''}<span class="small muted">${plural(group.count, 'question')} answered · ${group.awarded}/${group.max} marks${group.sittings.length ? ` · ${plural(group.sittings.length, 'full paper')} sat` : ''}</span></div>
      </section>
      <div class="grid grid--2">
        <section class="card ruled tilt-4">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Topics in ${group.name}</h2><span class="small muted">Weakest first</span></div>
          ${group.topics.length
            ? html`<div class="topicrank topicrank--compact">${group.topics.map((item) => html`<div class="topicrank__row">
                <span class="topicrank__name"><a href="${href({ view: 'topics', topic: item.topic.id, type: null })}">${item.topic.title}</a><span class="small muted"> · ${plural(item.count, 'question')}</span></span>
                ${meter(item.percentage, item.rag, `${item.topic.title}: ${fmtPercent(item.percentage)}`)}
                <span class="topicrank__value">${ragBadge(item.rag, item.percentage, { label: false })}</span>
                <a class="btn btn--sm btn--ghost" href="${links.practice({ subject: bundle.subject.subject_id, topic: item.topic.id, mode: 'individual' })}">Practise</a>
              </div>`)}</div>`
            : html`<p class="small muted">No topic data yet.</p>`}
        </section>
        <div class="stack">
          <section class="card ruled tilt-1">
            <i class="tape tape--r" aria-hidden="true"></i>
            <div class="card__head"><h2 class="card__title">Full papers sat</h2></div>
            ${group.sittings.length ? html`<ul class="focus">${group.sittings.map(sittingLine)}</ul>` : html`<p class="small muted">You have not sat a full ${group.name} paper yet.</p>`}
          </section>
          <section class="card ruled tilt-3">
            <i class="tape tape--c" aria-hidden="true"></i>
            <div class="card__head"><h2 class="card__title">By question marks</h2></div>
            ${marksMeters(group.byMarks)}
          </section>
        </div>
      </div>
    </div>`;
  }

  // ── by spec point ──
  function specView(masteryFor) {
    const select = narrowSelect('section', 'Part of the spec', 'Whole spec', (bundle) => bundle.spec.sections.map((section) => ({ value: section.id, label: section.title })));
    if (subjectId !== 'all') {
      const sectionId = scope[0].spec.sections.some((section) => section.id === context.query.section) ? context.query.section : null;
      return html`${select}${topicsForSubject(scope[0], sectionId)}`;
    }
    return html`${select}<div class="grid grid--2">${scope.map((bundle) => weakestPoints(bundle, masteryFor.get(bundle.subject.subject_id)))}</div>`;
  }

  function weakestPoints(bundle, mastery) {
    const points = bundle.spec.sections.flatMap((section) => section.topics.flatMap((topic) => topic.points))
      .map((point) => ({ point, entry: mastery.get(point.id) }))
      .filter((item) => item.entry)
      .sort((a, b) => a.entry.percentage - b.entry.percentage)
      .slice(0, 5);
    return html`<section class="card ruled tilt-4">
      <i class="tape tape--l" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">${choiceLabel(bundle, subjectName(bundle.subject))}</h2>
        <a class="btn btn--sm" href="${href({ subject: bundle.subject.subject_id, view: 'spec' })}">All spec points</a>
      </div>
      ${points.length
        ? html`<p class="label" style="margin-bottom:8px">Lowest scoring spec points</p>
          <div class="meterlist">
            ${points.map(({ point, entry }) => html`<span class="meterlist__name"><span class="tree__code">${point.code}</span> ${point.title}</span>${meter(entry.percentage, entry.rag, `${point.title}: ${fmtPercent(entry.percentage)}`)}
              <span class="meterlist__value">${ragBadge(entry.rag, entry.percentage, { label: false })}</span>`)}
          </div>`
        : html`<p class="muted small">No questions answered yet.</p>`}
    </section>`;
  }

  // ───────────────────────────────── papers and tests ─────────────────────────────────

  let historyType = 'all';
  let scripts = null; // session id → whole-paper script (js/ui/paper-script.js)

  function historyTable() {
    const rows = paperAttempts.filter((attempt) => historyType === 'all' || attempt.paper_type === historyType);
    const exports = new Set(api.exportedTests().map(test => test.paper_id));
    if (!rows.length) return html`<p class="muted" style="padding:16px 0">Nothing here yet.</p>`;
    return html`<div class="table-wrap">
      <table class="table">
        <thead>
          <tr><th>Date</th><th>Paper or test</th><th>Type</th><th class="num">Score</th><th>Result</th>${has('papers.time-col') ? html`<th>Time taken</th>` : ''}<th><span class="sr-only">Actions</span></th></tr>
        </thead>
        <tbody>
          ${rows.map((attempt) => {
            const bundle = bundles.get(attempt.subject_id);
            const isPaper = bundle?.papersById.has(attempt.paper_id);
            return html`<tr>
              <td class="nowrap">${fmtDate(attempt.timestamp)}</td>
              <td>
                ${isPaper
                  ? html`<a href="${links.paper(attempt.subject_id, attempt.paper_id)}">${attempt.title}</a>`
                  : attempt.title || 'Practice'}
                ${bundle ? html`<br /><span class="small muted">${choiceLabel(bundle, subjectName(bundle.subject))}</span>` : ''}
              </td>
              <td><span class="badge ${attempt.paper_type === 'real_past_paper' ? 'badge--official' : ''}">${PAPER_TYPES[attempt.paper_type]?.label || attempt.paper_type}</span></td>
              <td class="num">${attempt.marks_awarded}/${attempt.max_marks}</td>
              <td class="nowrap">${ragBadge(ragFor(attempt.percentage), attempt.percentage, { label: false })} ${attempt.grade ? html`<span class="tag">Grade ${attempt.grade}</span>` : ''}</td>
              ${has('papers.time-col') ? html`<td class="nowrap small">${attempt.duration_seconds ? fmtDuration(attempt.duration_seconds) : '—'}</td>` : ''}
              <td class="right">
                ${scripts?.has(attempt.session_id) ? html`<button type="button" class="btn btn--sm" data-hub-script="${attempt.session_id}">${icon('paperclip', { size: 14 })} Script · ${plural(scripts.get(attempt.session_id).pages.length, 'page')}</button> ` : ''}
                ${attempt.session_kind === 'offline_test'
                  ? (exports.has(attempt.paper_id)
                    ? html`<a class="btn btn--sm btn--ghost" href="${links.exportedTest(attempt.paper_id, { attempt: attempt.session_id })}">Review ${attempt.score_mode === 'overall' ? 'overall score' : 'question marks'}</a>`
                    : '')
                  : attempt.session_id && api.getSession(attempt.session_id) ? html`<a class="btn btn--sm btn--ghost" href="${links.session(attempt.session_id)}">Review</a>` : ''}
              </td>
            </tr>`;
          })}
        </tbody>
      </table>
    </div>`;
  }

  // Spec points (primary and crossover) and their topics for a question; `fallback` when it is no longer in the bank.
  function specOf(questionId, fallback = []) {
    const question = find(questionId)?.question;
    const listed = question ? [...(question.primary_spec_points || []), ...(question.crossover_spec_points || [])] : fallback;
    const points = [...new Set(listed)].filter((id) => specIndex.has(id));
    const topics = [...new Set(points.map((id) => specIndex.topicOf(id)?.id).filter(Boolean))];
    return { points, topics };
  }
  const specAttrs = (spec) => html`data-spec-item data-spec-points="${spec.points.join(' ')}" data-spec-topics="${spec.topics.join(' ')}"`;

  // "Topic or spec point" dropdown for a list of items, grouped by topic, built from the items' own spec points.
  function specFilter(specs) {
    const groups = new Map();
    for (const spec of specs) {
      for (const point of spec.points) {
        const topic = specIndex.topicOf(point);
        const key = topic?.id || 'other';
        if (!groups.has(key)) groups.set(key, { topic, subject: specIndex.subjectOf(point), points: new Map() });
        const group = groups.get(key);
        group.points.set(point, (group.points.get(point) || 0) + 1);
      }
    }
    if (!groups.size) return '';
    const topicCount = (key) => specs.filter((spec) => spec.topics.includes(key)).length;
    const subjectPrefix = (group) => (subjectId === 'all' && group.subject && bundles.has(group.subject) ? `${choiceLabel(bundles.get(group.subject))} · ` : '');
    return html`<div class="ai-filter">
        <label class="field ai-filter__field"><span class="field__label">Topic or spec point</span>
          <select class="input" data-spec-filter>
            <option value="">All topics and spec points</option>
            ${[...groups.entries()].map(([key, group]) => html`<optgroup label="${subjectPrefix(group)}${group.topic ? specIndex.label(group.topic.id) : 'Other'}">
              ${group.topic ? html`<option value="topic:${key}">All of ${specIndex.label(key, { code: false })} (${topicCount(key)})</option>` : ''}
              ${[...group.points.entries()].map(([point, count]) => html`<option value="point:${point}">${specIndex.label(point)} (${count})</option>`)}
            </optgroup>`)}
          </select>
        </label>
        <p class="small muted ai-filter__count" data-spec-count aria-live="polite">Showing ${specs.length} of ${specs.length}${subjectId === 'all' ? ' · use the subject buttons above to pick a subject' : ''}</p>
      </div>`;
  }

  function aiFeedbackTab() {
    const shown = aiList.slice(0, 300);
    const filter = specFilter(shown.map((attempt) => specOf(attempt.question_id)));
    return html`<section class="card ruled tilt-2" data-spec-scope>
          <i class="tape tape--l" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">AI feedback you kept</h2><span class="small muted">Only suggestions you used are saved here</span></div>
      ${aiList.length ? filter : ''}
      ${aiList.length ? html`<div data-spec-list><ol class="ai-list">${shown.map((attempt) => {
        const found = find(attempt.question_id);
        return html`<li class="ai-list__item" ${specAttrs(specOf(attempt.question_id))}>
          <div class="ai-list__head">
            ${found
              ? html`<span class="small muted">${subjectId === 'all' ? `${choiceLabel(found.bundle)} · ` : ''}${questionRef(found.question, found.bundle.papersById)}</span>
                  <span class="qcell__text">${questionSnippet(found.question, 120)}</span>`
              : html`<span class="muted">Question no longer in the bank</span>`}
            <span class="small muted">${fmtRelative(attempt.edited_at || attempt.timestamp)} · <b class="num">${attempt.marks_awarded}/${attempt.max_marks}</b> <span class="tag">AI suggested</span></span>
          </div>
          ${attempt.answer ? html`<p class="attempt-answer small">${attempt.answer}</p>` : ''}
          ${savedAiFeedback(attempt, { open: true })}
          ${found ? html`<button type="button" class="btn btn--sm btn--ghost" data-attempts="${attempt.question_id}">All attempts</button>` : ''}
        </li>`;
      })}</ol>
      <p class="muted small" data-spec-empty hidden>No saved AI feedback for that topic or spec point.</p></div>` : html`<p class="muted small">No saved AI feedback for this subject yet.</p>`}
    </section>`;
  }

  function mistakesTab() {
    const log = (progress.mistakes || []).filter((entry) => subjectId === 'all' || entry.subject_id === subjectId);
    const summary = mistakeSummary(log);
    const newest = (key) => (a, b) => ((a[key] || a.created_at) < (b[key] || b.created_at) ? 1 : -1);
    const open = log.filter((entry) => entry.status === 'open').sort(newest('written_at'));
    const fixed = log.filter((entry) => entry.status === 'fixed').sort(newest('fixed_at'));
    const SOURCES = { practice: 'Practice', test: 'Test', homework: 'Homework', examki: 'Examki' };
    const item = (entry) => {
      const found = find(entry.question_id);
      return html`<li class="mistake-list__item" ${specAttrs(specOf(entry.question_id, entry.spec_points))}>
        <div class="mistake-list__head">
          ${found ? html`<span class="small muted">${subjectId === 'all' ? `${choiceLabel(found.bundle)} · ` : ''}${questionRef(found.question, found.bundle.papersById)}</span>
              <span class="qcell__text">${questionSnippet(found.question, 120)}</span>`
            : html`<span class="muted small">Question no longer in the bank</span>`}
          <span class="small muted">${fmtRelative(entry.written_at || entry.created_at)} · <b class="num">${entry.marks_awarded}/${entry.max_marks}</b> · ${SOURCES[entry.source] || 'Practice'}${entry.wider ? ' · shows on similar questions' : ''}${entry.repeats ? ` · made again ${plural(entry.repeats, 'time')}` : ''}${entry.status === 'fixed' && entry.fixed_at ? ` · fixed ${fmtRelative(entry.fixed_at).toLowerCase()}` : ''}</span>
        </div>
        <p class="mistake-list__note">${entry.note}</p>
        ${entry.status === 'open' ? html`<div class="row row--tight">
          ${found ? html`<button type="button" class="btn btn--sm btn--primary" data-mistake-retry="${entry.question_id}">${icon('refresh', { size: 14 })} Try it again</button>` : ''}
          <button type="button" class="btn btn--sm" data-mistake-fixed="${entry.mistake_id}" data-question="${entry.question_id}">I fixed this</button>
        </div>` : ''}
      </li>`;
    };
    const percentFixed = summary.written ? (summary.fixed / summary.written) * 100 : 0;
    const filter = specFilter([...open, ...fixed].map((entry) => specOf(entry.question_id, entry.spec_points)));
    return html`<div class="stack stack--lg" data-mistakes-tab data-spec-scope>
      <section class="card ruled tilt-1">
        <i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Your mistakes</h2><span class="small muted">Anything you score under 75% on</span></div>
        <p><b class="num">${summary.fixed}</b> fixed of <b class="num">${summary.written}</b> written${summary.open ? html` · <b class="num">${summary.open}</b> still open` : ''}</p>
        ${meter(percentFixed, percentFixed >= RAG.green ? 'green' : percentFixed >= RAG.amber ? 'amber' : 'red', `${Math.round(percentFixed)}% of your mistakes fixed`)}
        ${filter ? html`<div style="margin-top:14px">${filter}</div>` : ''}
        ${summary.pending ? html`<p class="small" style="margin-top:10px">${plural(summary.pending, 'mistake')} still to write up. <button type="button" class="btn btn--sm btn--primary" data-mistakes-write>Write ${summary.pending === 1 ? 'it' : 'them'} now</button></p>` : ''}
      </section>
      <section class="card ruled tilt-2">
        <i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Open</h2><span class="small muted">Shown when you try the question again</span></div>
        ${open.length ? html`<div data-spec-list><ol class="mistake-list">${open.map(item)}</ol><p class="muted small" data-spec-empty hidden>No open mistakes for that topic or spec point.</p></div>` : html`<p class="muted small">Nothing open. Score under 75% on a question and you will be asked what went wrong.</p>`}
      </section>
      <section class="card ruled tilt-3">
        <i class="tape tape--r" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Fixed</h2><span class="small muted">${plural(fixed.length, 'mistake')} you have put right</span></div>
        ${fixed.length ? html`<div data-spec-list><ol class="mistake-list mistake-list--fixed">${fixed.map(item)}</ol><p class="muted small" data-spec-empty hidden>No fixed mistakes for that topic or spec point.</p></div>` : html`<p class="muted small">When you tick “I fixed this” on a question, it moves here.</p>`}
      </section>
    </div>`;
  }

  function papersTab() {
    const schemes = uniq(scope.map((bundle) => GRADE_SCHEMES[bundle.subject.grade_scheme]?.label).filter(Boolean));
    const trend = has('papers.trend') && html`<section class="card ruled tilt-3">
          <i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Scores over time</h2><span class="small muted">Each point is one paper or test</span></div>
        ${paperAttempts.length ? html`<div data-chart="trend"></div>` : html`<p class="muted small">Sit a paper or a timed test and your scores will be plotted here.</p>`}
      </section>`;
    const history = html`<section class="card ruled tilt-2">
          <i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">History</h2><a class="btn btn--sm" href="${links.exportedTests()}">Exported tests</a></div>
        ${has('papers.type-filter') ? html`<div class="chips" role="group" aria-label="Filter by type" style="margin-bottom:14px">
          ${HISTORY_TYPES.map((type) => {
            const available = !type.feature || isEnabled(type.feature);
            return html`<button type="button" class="chip" data-history="${type.id}" aria-pressed="${historyType === type.id}" ${available ? '' : 'disabled'}>
              ${type.label}${available ? '' : html` ${soonBadge(type.feature)}`}
            </button>`;
          })}
        </div>` : ''}
        <div data-history-table>${historyTable()}</div>
        <p class="small muted" style="margin-top:12px">Grades are indicative (${schemes.join(', ')}): real boundaries change with every paper and series.</p>
      </section>`;
    const parts = { 'papers.trend': trend, 'papers.history': history };
    return html`<div class="stack stack--lg">${orderOf(preset, 'papers').map((id) => parts[id]).filter(Boolean)}</div>`;
  }

  function mountTrendChart() {
    const target = $('[data-chart="trend"]', element);
    if (!target) return;
    const series = [];
    for (const [id, bundle] of bundles) {
      const points = paperAttempts
        .filter((attempt) => attempt.subject_id === id)
        .sort((a, b) => (a.timestamp < b.timestamp ? -1 : 1))
        .map((attempt) => ({ t: attempt.timestamp, value: attempt.percentage, title: attempt.title }));
      // The colour slot is fixed by the subject's position in the student's list, so a
      // subject keeps its colour whatever the filter shows.
      if (points.length) series.push({ name: choiceLabel(bundle), slot: Math.min(8, subjectOrder.indexOf(id) + 1), points });
    }
    if (series.length) cleanups.push(lineChart(target, { series: series.slice(0, 8) }));
  }

  // ───────────────────────────────── page ─────────────────────────────────

  // Light / Default / Advanced. Saved with the account, so it follows the student around.
  // The student's own presets sit after the built-in ones, with a pencil to change them.
  function modeSwitch() {
    if (previewing) return '';
    const canAdd = customPresets(progress.preferences).length < MAX_CUSTOM_PRESETS;
    return html`<div class="hub-mode">
      <span class="label" id="hub-mode-label">View</span>
      <div class="seg seg--sm" role="radiogroup" aria-labelledby="hub-mode-label">
        ${allPresets(progress.preferences).map(([id, item]) => html`<span class="hub-mode__opt"><button type="button" class="seg__opt ${item.custom ? 'seg__opt--mine' : ''}" role="radio" aria-checked="${id === preset.id}" data-hub-mode="${id}" title="${item.blurb}">${item.label}</button>${item.custom && id === preset.id
          ? html`<a class="seg__edit" href="#/hub/preset?id=${encodeURIComponent(id)}" aria-label="Edit or delete ${item.label}" title="Edit or delete">${icon('pencil', { size: 14 })}</a>` : ''}</span>`)}
      </div>
      ${canAdd
        ? html`<a class="btn btn--sm hub-mode__new" href="#/hub/preset">${icon('plus', { size: 14 })} Create a new preset</a>`
        : html`<span class="small muted" title="You can keep ${MAX_CUSTOM_PRESETS} presets of your own. Delete one to make another.">${MAX_CUSTOM_PRESETS} of ${MAX_CUSTOM_PRESETS} presets made</span>`}
    </div>`;
  }

  const hasData = api.exportedTests().length || ownAttempts.length > 0 || progress.paper_attempts.length > 0 || (progress.saved_answers || []).length > 0 || (mistakesOn && (progress.mistakes || []).length > 0);
  const body = tab === 'flashcards'
    ? flashcardsTab()
    : !hasData
    ? emptyState({
        iconName: 'chart',
        title: 'Your Data Hub fills up as you practise',
        text: 'Answer questions, sit a paper or build a timed test. Every mark is logged here by question, topic and paper.',
        action: html`<a class="btn btn--primary" href="${links.practice()}">Start practising</a>`,
      })
    : tab === 'questions'
      ? questionsTab()
      : tab === 'topics'
        ? breakdownTab()
        : tab === 'papers'
          ? papersTab()
          : tab === 'ai'
            ? aiFeedbackTab()
            : tab === 'mistakes'
              ? mistakesTab()
              : overview();

  tintPage(subjectId === 'all' ? null : bundles.get(subjectId).subject);
  setHtml(
    element,
    html`${pageHead({
        title: 'Data Hub',
        sub: 'everything you’ve done, in one place: questions, topics, papers, tests and flashcards',
        crumbs: [{ label: 'Home', href: links.home() }, { label: 'Data Hub', href: links.hub() }, ...(subjectId === 'all' ? [] : [{ label: choiceLabel(bundles.get(subjectId)) }])],
        actions: modeSwitch(),
      })}
      <div data-study-summary-link hidden></div>
      <nav class="chips subject-pills" aria-label="Subject">
        <a class="chip ${subjectId === 'all' ? 'is-on' : ''}" href="${href({ subject: 'all' })}" aria-current="${subjectId === 'all' ? 'true' : 'false'}">All subjects</a>
        ${[...bundles.values()].map(
          (bundle) =>
            html`<a class="chip ${bundle.subject.subject_id === subjectId ? 'is-on' : ''}" href="${href({ subject: bundle.subject.subject_id })}" aria-current="${bundle.subject.subject_id === subjectId ? 'true' : 'false'}">${groupDot(bundle.subject)}${choiceLabel(bundle)}</a>`,
        )}
      </nav>
      <div class="hub-tabs-row">
        ${TABS.length
          ? html`<nav class="seg hub-tabs" aria-label="Data Hub sections">
              ${TABS.map((item) => html`<a class="seg__opt ${item.id === tab ? 'is-on' : ''}" href="${href({ tab: item.id })}" aria-current="${item.id === tab ? 'page' : 'false'}">${item.label}</a>`)}
            </nav>`
          : ''}
        ${tab === 'overview' && has('wrong-test') ? wrongTestButton() : ''}
      </div>
      ${body}`,
  );
  const cloudAccount = api.cloudAccountId();
  if (cloudAccount && has('study-summary-link')) {
    privateStudySummary({ accessOnly: true }).then((allowed) => {
      if (allowed !== true || api.cloudAccountId() !== cloudAccount || !element.isConnected) return;
      const slot = $('[data-study-summary-link]', element);
      setHtml(slot, html`<a class="btn btn--sm" href="${links.studySummary()}">My study summary</a>`);
      slot.hidden = false;
    }).catch(() => {});
  }
  if (hasData && tab === 'overview') mountOverviewCharts();
  if (hasData && tab === 'papers') mountTrendChart();
  if (hasData && tab === 'papers') {
    loadScripts().then((found) => {
      scripts = found;
      const table = $('[data-history-table]', element);
      if (found.size && table?.isConnected) setHtml(table, historyTable());
    }).catch(() => {});
  }
  on(element, 'click', '[data-hub-script]', (event, button) => {
    const id = button.dataset.hubScript;
    const record = scripts?.get(id);
    const attempt = paperAttempts.find((item) => item.session_id === id);
    if (!record || !attempt) return;
    const sitting = api.getSession(id);
    const bundle = bundles.get(attempt.subject_id);
    const questions = (sitting?.question_ids || []).map((qid) => bundle?.questionsById.get(qid)).filter(Boolean)
      .map((question) => ({ id: question.question_id, label: questionRef(question), marks: sitting.marks?.[question.question_id], max: question.marks }));
    openScriptViewer({
      record,
      questions,
      subtitle: [attempt.title, fmtDate(attempt.timestamp), `${attempt.marks_awarded}/${attempt.max_marks}`, attempt.grade ? `Grade ${attempt.grade}` : ''].filter(Boolean).join(' · '),
      reviewHref: sitting ? links.session(id) : '',
    });
  });
  if (tab === 'flashcards') {
    const subjectNames = new Map([...bundles.values()].map((bundle) => [bundle.subject.subject_id, choiceLabel(bundle)]));
    void mountFlashcardsTab($('[data-hub-flashcards]', element), { subjectId, subjectNames, preferences: progress.preferences, preset });
  }

  // In the builder's preview, only moving round the Data Hub works: links and buttons that
  // would leave it, start something or change a mark are switched off, so there's no way
  // to get lost inside the preview.
  if (previewing) {
    const blocker = (event) => {
      const target = event.target instanceof Element ? event.target.closest('a[href], button') : null;
      if (!target) return;
      const href = target.getAttribute('href') || '';
      const staysInHub = target.tagName === 'A' ? /^#\/hub(\?|$)/.test(href) : !target.matches('[data-hub-mode], [data-attempts], [data-mark-later], [data-retry], [data-retry-weak], [data-wrong-test]');
      if (staysInHub) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      toast('Links and buttons that leave the Data Hub are switched off in the preview.');
    };
    element.addEventListener('click', blocker, true);
    cleanups.push(() => element.removeEventListener('click', blocker, true));
  }
  on(element, 'click', '[data-hub-mode]', async (event, button) => {
    if (button.dataset.hubMode === preset.id) return;
    await api.setPreference('hubMode', button.dataset.hubMode);
    context.navigate(links.hub({ subject: subjectId === 'all' ? null : subjectId }).slice(1), { replace: true });
  });
  on(element, 'change', '[data-narrow]', (event, select) => {
    const [subject, value] = select.value ? select.value.split('|') : [subjectId, ''];
    const next = { [select.dataset.narrow]: value || null };
    // Each view's dropdown keeps the others' choices only within one subject.
    const target = subject !== subjectId ? { subject, ...next } : next;
    context.navigate(href(target).slice(1));
  });
  on(element, 'click', '[data-qfilter]', (event, button) => {
    questionFilters[button.dataset.qfilter] = button.dataset.value;
    for (const chip of element.querySelectorAll(`[data-qfilter="${button.dataset.qfilter}"]`)) chip.setAttribute('aria-pressed', String(chip === button));
    setHtml($('[data-qtable]', element), questionsTable());
  });
  on(element, 'click', '[data-history]', (event, button) => {
    historyType = button.dataset.history;
    for (const chip of element.querySelectorAll('[data-history]')) chip.setAttribute('aria-pressed', String(chip === button));
    setHtml($('[data-history-table]', element), historyTable());
  });
  // Every go at a question, with its answer: change any mark, or mark a go saved for later.
  const reload = () => context.navigate(location.hash.slice(1) || '/hub', { replace: true });
  const clock = (iso) => new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  const whenLabel = (iso) => `${fmtRelative(iso)} at ${clock(iso)}`;
  const markLater = (attemptId) => {
    const entry = (progress.saved_answers || []).find((candidate) => candidate.attempt_id === attemptId);
    const found = entry && find(entry.question_id);
    if (found) startSingle(found.question, context.navigate, { attempts: { [entry.question_id]: entry } });
  };
  async function changeMark(attempt, found) {
    const value = await openModal({
      title: `Change your mark for ${questionRef(found.question, found.bundle.papersById)}`,
      body: html`<p class="small muted">Your attempt from ${whenLabel(attempt.answered_at || attempt.timestamp).toLowerCase()} is marked ${attempt.marks_awarded}/${attempt.max_marks}. Changing it corrects that attempt; your other attempts stay as they are.</p>
        ${attempt.answer ? html`<p class="attempt-answer small">${attempt.answer}</p>` : ''}
        <div style="margin-top:14px">${markPicker({ id: 'change', max: attempt.max_marks, value: attempt.marks_awarded, attr: 'change-mark-value' })}</div>`,
      onOpen: (dialog) => bindMarkPickers(dialog),
      actions: [
        { label: 'Cancel', cancel: true },
        { label: 'Save new mark', variant: 'primary', collect: (dialog) => Number(dialog.querySelector('[data-change-mark-value]').value) },
      ],
    });
    if (value == null || Number.isNaN(value)) return;
    await api.changeQuestionMark(attempt.attempt_id, value);
    toast(`Mark changed to ${value}/${attempt.max_marks}.`, { type: 'success' });
    reload();
  }
  // Topic / spec point filter on the AI feedback and Mistakes tabs: hide items without a match.
  on(element, 'change', '[data-spec-filter]', (event, select) => {
    const scope = select.closest('[data-spec-scope]') || element;
    const [kind, id] = select.value.split(/:(.*)/s);
    const items = [...scope.querySelectorAll('[data-spec-item]')];
    let visible = 0;
    for (const item of items) {
      const match = !select.value || (item.dataset[kind === 'topic' ? 'specTopics' : 'specPoints'] || '').split(' ').includes(id);
      item.hidden = !match;
      if (match) visible += 1;
    }
    const count = $('[data-spec-count]', scope);
    if (count) count.textContent = `Showing ${visible} of ${items.length}`;
    for (const list of scope.querySelectorAll('[data-spec-list]')) {
      const empty = $('[data-spec-empty]', list);
      if (empty) empty.hidden = Boolean(list.querySelector('[data-spec-item]:not([hidden])'));
    }
  });
  on(element, 'click', '[data-mistake-retry]', (event, button) => {
    const found = find(button.dataset.mistakeRetry);
    if (found) startSingle(found.question, context.navigate);
  });
  if (tab === 'mistakes') cleanups.push(api.events.on('mistakes', () => { if (element.isConnected) reload(); }));
  on(element, 'click', '[data-attempts]', async (event, button) => {
    const questionId = button.dataset.attempts;
    const found = find(questionId);
    if (!found) return;
    const list = [...api.attemptsFor(questionId), ...homework.filter((attempt) => attempt.question_id === questionId)]
      .sort((a, b) => ((a.answered_at || a.timestamp) < (b.answered_at || b.timestamp) ? 1 : -1));
    const picked = await openModal({
      title: `Your attempts at ${questionRef(found.question, found.bundle.papersById)}`,
      wide: true,
      body: html`<p class="small muted">Every attempt is kept with your answer. Your progress uses the newest marked one.</p>
        <ol class="attempt-list-full">
          ${list.map((attempt, index) => html`<li class="attempt-full">
            <div class="attempt-full__head">
              <b>Attempt ${list.length - index}</b><span class="small muted">${whenLabel(attempt.answered_at || attempt.timestamp)}</span>
              ${attempt.waiting
                ? html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Not marked yet</span>`
                : html`${ragBadge(ragFor(scoreOf(attempt)), null, { label: false })}<span class="num small">${attempt.marks_awarded}/${attempt.max_marks}</span>${attempt.marked_by === 'ai-suggested' ? html`<span class="tag">AI suggested</span>` : ''}${attempt.mark_edits?.length ? html`<span class="small muted">(changed)</span>` : ''}${homeworkTag(attempt, true)}`}
              ${attempt.homework ? '' : html`<span class="attempt-full__actions">${attempt.waiting
                ? html`<button type="submit" class="btn btn--sm btn--primary" name="pick" value="mark:${attempt.attempt_id}">Mark it</button>`
                : html`<button type="submit" class="btn btn--sm" name="pick" value="change:${attempt.attempt_id}">Change mark</button>`}
                <button type="submit" class="btn btn--sm btn--ghost attempt-full__remove" name="pick" value="remove:${attempt.attempt_id}" aria-label="Remove attempt ${list.length - index}">${icon('trash', { size: 15 })} Remove</button></span>`}
            </div>
            ${attempt.homework ? (attempt.feedback ? html`<p class="attempt-answer small"><b>Teacher feedback:</b> ${attempt.feedback}</p>` : '') : attempt.answer ? html`<p class="attempt-answer small">${attempt.answer}</p>` : !attempt.has_ink ? html`<p class="attempt-answer small muted">No typed answer (done on paper)</p>` : ''}
            ${attempt.has_ink ? inkPreview(attempt.attempt_id, attempt.question_id) : ''}
            ${savedAiFeedback(attempt)}
          </li>`)}
        </ol>`,
      onOpen: (dialog) => {
        // The buttons in the list close the dialog with their own choice.
        dialog.addEventListener('click', (clickEvent) => {
          const pick = clickEvent.target.closest('button[name="pick"]');
          if (!pick) return;
          clickEvent.preventDefault();
          dialog.dataset.pick = pick.value;
          dialog.querySelector('.modal__foot button[type="submit"]').click();
        });
        bindInkPreviews(dialog);
      },
      actions: [
        { label: 'Close', cancel: true },
        { label: 'Answer it again', variant: 'primary', collect: (dialog) => dialog.dataset.pick || 'retry' },
      ],
    });
    if (!picked) return;
    // Attempt ids from tests contain a colon too ("ses_…:question"), so split on the first one only.
    const split = picked.indexOf(':');
    const kind = split < 0 ? picked : picked.slice(0, split);
    const attemptId = split < 0 ? '' : picked.slice(split + 1);
    if (kind === 'retry') return startSingle(found.question, context.navigate);
    if (kind === 'mark') return markLater(attemptId);
    const attempt = list.find((candidate) => candidate.attempt_id === attemptId);
    if (kind === 'remove' && attempt) {
      const number = list.length - list.indexOf(attempt);
      const sure = await confirmDialog({
        title: `Remove attempt ${number}?`,
        message: `Your attempt from ${whenLabel(attempt.answered_at || attempt.timestamp).toLowerCase()} ${attempt.waiting ? '(not marked yet)' : `(${attempt.marks_awarded}/${attempt.max_marks})`} and its answer will be deleted. Your other attempts stay. This can’t be undone.`,
        confirmLabel: 'Remove attempt',
        danger: true,
      });
      if (!sure) return;
      try {
        await api.removeAttempt(attempt.attempt_id);
      } catch (error) {
        return toast(error.message, { type: 'error' });
      }
      toast(`Attempt ${number} removed.`, { type: 'success' });
      return reload();
    }
    if (attempt) changeMark(attempt, found);
  });
  on(element, 'click', '[data-mark-later]', (event, button) => markLater(button.dataset.markLater));
  on(element, 'click', '[data-retry]', (event, button) => {
    const found = find(button.dataset.retry);
    if (found) startSingle(found.question, context.navigate);
  });
  on(element, 'click', '[data-wrong-test]', () => startWrongTest());
  on(element, 'click', '[data-retry-weak]', () => {
    const bundle = scope[0];
    const questions = latestList
      .filter((attempt) => scoreOf(attempt) < RAG.green)
      .sort((a, b) => scoreOf(a) - scoreOf(b))
      .map((attempt) => bundle.questionsById.get(attempt.question_id))
      .filter(Boolean)
      .slice(0, LIMITS.questionSetMax);
    if (questions.length) startQuestionSet({ subject: bundle.subject, questions, title: `${bundle.subject.subject}: retry ${plural(questions.length, 'question')}` }, context.navigate);
  });

  return () => cleanups.forEach((dispose) => dispose());
}
