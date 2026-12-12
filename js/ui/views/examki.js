// Examki: a daily revision plan built from the pupil's own marks (js/examki/planner.js).
// Due reviews, fresh questions on weak or fading specification points and never-practised
// points share the pupil's daily minutes. Reviews are private to the signed-in pupil and use
// the official question renderers. The topic stays hidden until the answer is marked, so it
// cannot cue the answer; the reason for each question is shown with its result.
//
// Two screens share this module: the Examki home (#/complete/examki) holds today's plan,
// the forecast, priorities and settings; the study screen (#/complete/examki/study, focus
// layout) shows only progress and one question at a time. Both take an optional ?subject= to
// split Examki by subject: the home shows that subject's plan, forecast and priorities, and the
// study screen serves only its reviews and questions, inside the same daily budget.

import { isEnabled } from '../../config/phases.js';
import { $, $$, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { fmtMinutes, plural, startOfDay, uid } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { specIndex } from '../../data/content-repository.js';
import * as examki from '../../data/examki.js';
import { evidenceHolds } from '../../data/ai-marking-evidence.js';
import { completionUnits } from '../../engine/completion.js';
import { partRange } from '../../engine/linked-parts.js';
import { minutesOf } from '../../engine/test-builder.js';
import { savedTier } from '../../engine/tiers.js';
import { resolveExamkiQuestion, selectExamkiQuestion } from '../../examki/queue.js?v=examki-2';
import {
  buildPlan, describeReason, dueForecast, normaliseDailyMinutes, parseExamDate, reviewCalibration, studyStreak, workDone,
} from '../../examki/planner.js?v=examki-3';
import { columnChart } from '../charts.js';
import { bindMemoryTabs, defaultMemorySubject, drawMemoryCharts, memoryModel, memorySection } from '../examki-memory.js';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { linkedIntro, linkedPartBody, linkedPartLabel, linkedRef, markSchemeBody, marksPill, questionBody, questionRef } from '../question-view.js';
import { loadStudent, questionAvailability } from '../student.js';
import { scStyle, tintPage } from '../subject-colours.js';
import { banner, emptyState, loadingBlock, pageHead, subjectName } from '../ui.js';
import { icon } from '../icons.js';
import { zoomButton } from '../zoom.js';

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });
const dayFormat = new Intl.DateTimeFormat('en-GB', { weekday: 'short' });
const longDayFormat = new Intl.DateTimeFormat('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
const MINUTE_CHOICES = [10, 15, 20, 25, 30, 45, 60, 90, 120];
const EXTRA_MINUTES = 10;
const SEEN_TTL_MS = 48 * 3_600_000;
const LOCAL_REVIEW_TTL_MS = 3 * 86_400_000;
const KIND_LABEL = { review: 'Review', new: 'New topic', weak: 'Weak spot', fading: 'Fading', solid: 'Keep fresh' };
const STATUS_LABEL = { weak: 'Weak spot', fading: 'Fading', new: 'Not practised yet', solid: 'Secure' };

const greeting = (time = new Date()) => {
  const hour = time.getHours();
  return hour < 5 ? 'Late one' : hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening';
};
const kindLabel = (item) => (item.kind === 'weak' ? KIND_LABEL[item.reason?.kind] || KIND_LABEL.weak : KIND_LABEL[item.kind]);
const localDay = (time = Date.now()) => new Date(startOfDay(time)).toDateString();

function pointLabel(id) {
  const node = id ? specIndex.get(id) : null;
  if (!node) return 'this topic';
  return node.code ? `${node.title} (${node.code})` : node.title;
}

function dueMessage(value) {
  if (!value) return '';
  const when = new Date(value);
  if (!Number.isFinite(+when)) return '';
  const minutes = Math.ceil((when - Date.now()) / 60_000);
  const label = minutes <= 0 ? 'Due now' : minutes < 60 ? `In ${minutes} ${minutes === 1 ? 'minute' : 'minutes'}` : dateFormat.format(when);
  return html`<time datetime="${when.toISOString()}">${label}</time>`;
}

// Small per-device records. Each read and write tolerates blocked or full storage.
function readStore(key, fallback) {
  try {
    const value = JSON.parse(localStorage.getItem(key));
    return value ?? fallback;
  } catch {
    return fallback;
  }
}

function writeStore(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Storage is optional: the plan still works without it.
  }
}

function planSettings(progress) {
  const saved = progress?.preferences?.examki || {};
  const examDates = {};
  for (const [id, value] of Object.entries(saved.examDates || {})) if (parseExamDate(value)) examDates[id] = value;
  return { dailyMinutes: normaliseDailyMinutes(saved.dailyMinutes), examDates };
}

export async function mount(element, context) {
  const owner = api.cloudAccountId();
  const current = () => element.isConnected && Boolean(owner) && api.cloudAccountId() === owner;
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
  // A subject session, if the subject is one of the pupil's. Checked again once the model loads.
  const askedSubject = typeof context.query?.subject === 'string' && context.query.subject ? context.query.subject : null;
  let focusId = null;
  context.setTitle(study ? 'Examki study' : 'Examki');
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = new URL('../../../css/examki.css?v=examki-7', import.meta.url).href;
  document.head.append(stylesheet);

  const seenKey = `ppp:examki-seen:${owner}`;
  const reviewsKey = `ppp:examki-reviews:${owner}`;
  const extraKey = `ppp:examki-extra:${owner}`;
  const answers = new Map();
  let model = null;
  let item = null;
  let question;
  let result;
  let submission;
  let stage = 'loading';
  let settingBusy = false;
  let notice = '';
  let stopChart = null;
  let stopMemory = null;
  // The subject shown in "How well you remember it" on the home screen.
  let memorySubject = null;
  // A question id to show its own memory curve, or null for the subject average.
  let memoryView = null;
  // This visit's answers on the study screen, for the progress dots and the closing summary.
  const session = [];

  // Question parts shown with their scheme on this device, so a prerequisite seen inside a
  // review is not served again as a fresh question a minute later.
  function seenParts() {
    const now = Date.now();
    const entries = Object.entries(readStore(seenKey, {})).filter(([, time]) => Number(time) > now - SEEN_TTL_MS);
    return new Map(entries.map(([id, time]) => [id, Number(time)]));
  }
  function noteSeen(ids) {
    const seen = seenParts();
    for (const id of ids) seen.set(id, Date.now());
    writeStore(seenKey, Object.fromEntries(seen));
  }
  // Used only when the server does not yet return review history (before its migration).
  function localReviews() {
    const since = Date.now() - LOCAL_REVIEW_TTL_MS;
    const list = readStore(reviewsKey, []);
    return Array.isArray(list) ? list.filter((review) => Date.parse(review?.reviewed_at) > since) : [];
  }
  function noteReview(review) {
    writeStore(reviewsKey, [...localReviews(), review]);
  }
  function extraMinutes() {
    const saved = readStore(extraKey, null);
    return saved?.day === localDay() && Number.isInteger(saved.minutes) ? saved.minutes : 0;
  }

  async function loadModel() {
    const queue = await examki.getQueue(owner);
    if (!current()) return null;
    const progress = api.getProgress();
    const cards = Array.isArray(queue?.cards) ? queue.cards : [];
    const subjectIds = [...new Set([...(progress.enrolled_subjects || []), ...cards.map((card) => card?.subject_id).filter(Boolean)])];
    const { bundles, learned } = await loadStudent(subjectIds);
    const settings = planSettings(progress);
    const excludedBySubject = progress.preferences?.completion?.excluded || {};
    const questionsById = new Map();
    const bundleOf = new Map();
    const subjects = [];
    for (const [id, bundle] of bundles) {
      for (const [questionId, entry] of bundle.questionsById) {
        questionsById.set(questionId, entry);
        bundleOf.set(questionId, bundle);
      }
      const availability = questionAvailability(bundle, savedTier(bundle.subject, progress));
      subjects.push({
        subjectId: id, bundle, examDate: settings.examDates[id] || null, excluded: excludedBySubject[id] || [],
        units: availability.state === 'populated' ? completionUnits(availability.entries) : [],
        resolve: (questionId, card) => selectExamkiQuestion(questionId, bundle, { holds: evidenceHolds, maxMarks: card ? card.max_marks : null }),
      });
    }
    const minutesFor = (questionId, { part } = {}) => {
      const entry = questionsById.get(questionId);
      if (!entry) return 1;
      if (part) return minutesOf(entry);
      const selection = resolveExamkiQuestion(questionId, bundleOf.get(questionId));
      return selection ? selection.parts.reduce((total, unit) => total + minutesOf(unit), 0) : minutesOf(entry);
    };
    const serverReviews = Array.isArray(queue?.reviews);
    const reviews = serverReviews ? queue.reviews : localReviews();
    const asOf = Date.parse(queue?.as_of);
    const now = Number.isFinite(asOf) ? asOf : Date.now();
    const done = workDone({ attempts: progress.question_attempts, reviews, since: startOfDay(Date.now()), minutesFor });
    focusId = askedSubject && subjects.some((entry) => entry.subjectId === askedSubject && entry.bundle?.subject) ? askedSubject : null;
    const plan = buildPlan({
      onlySubject: focusId,
      subjects, attempts: progress.question_attempts, reviews, cards, questionsById, specIndex, learned, now,
      dailyMinutes: settings.dailyMinutes, extraMinutes: extraMinutes(), doneMinutes: done.minutes, seed: owner, seen: seenParts(),
    });
    return {
      queue, cards, subjects, bundles, settings, plan, done, now, serverReviews,
      streak: studyStreak({ attempts: progress.question_attempts, reviews, now: Date.now() }),
      calibration: reviewCalibration(focusId ? reviews.filter((review) => questionsById.get(review?.question_id)?.subject_id === focusId) : reviews, { now }),
      forecast: dueForecast({ cards: focusId ? cards.filter((card) => card?.subject_id === focusId) : cards, lastSeen: plan.lastSeen, now }),
      learning: subjects.some(({ bundle }) => specIndex.subjectLeaves(bundle.subject.subject_id).some((leaf) => learned.has(leaf))),
    };
  }

  function presentItem(next) {
    const { selection } = next;
    const bundle = model.bundles.get(next.subject_id);
    const { target, parts } = selection;
    const linked = parts.length > 1
      ? { ...target, parts, part_label: partRange(parts, false), linked_group: { contiguous: false } }
      : null;
    return {
      item: next, target, parts, linked, bundle,
      reference: linked ? linkedRef(linked, bundle.papersById) : questionRef(target, bundle.papersById),
      tags: [...new Set([...(target.primary_spec_points || []), ...(target.crossover_spec_points || [])])]
        .map((id) => specIndex.get(id)).filter(Boolean)
        .map(({ code, title }) => [code, title].filter(Boolean).join(' ')),
    };
  }

  // ─────────────────────────────── rendering ───────────────────────────────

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

  // Minutes done of today's budget, as a ring. The text beside it carries the same numbers.
  function ring(done, budget) {
    const share = budget > 0 ? Math.min(done / budget, 1) : 0;
    const radius = 42;
    const length = 2 * Math.PI * radius;
    return html`<div class="examki-ring" data-full="${share >= 1 ? 'true' : 'false'}">
      <svg viewBox="0 0 100 100" role="img" aria-label="${fmtMinutes(Math.round(done))} of ${fmtMinutes(budget)} revised today">
        <circle class="examki-ring__track" cx="50" cy="50" r="${radius}" />
        <circle class="examki-ring__fill" cx="50" cy="50" r="${radius}" stroke-dasharray="${length.toFixed(2)}"
          stroke-dashoffset="${(length * (1 - share)).toFixed(2)}" />
      </svg>
      <span class="examki-ring__label" aria-hidden="true">${share >= 1 ? icon('check', { size: 30 }) : html`<strong>${Math.round(done)}</strong><span>of ${budget} min</span>`}</span>
    </div>`;
  }

  function streakChip() {
    const { days, today: counted } = model.streak;
    if (days < 2) return '';
    const text = counted ? `${days} days in a row` : `${days} days in a row. Keep it going today`;
    return html`<p class="examki-streak small">${icon('bolt', { size: 15 })}<span>${text}</span></p>`;
  }

  function today() {
    if (!model) return '';
    const { plan, done } = model;
    const left = plan.items.reduce((total, entry) => total + entry.minutes, 0);
    const status = plan.remaining <= 0
      ? 'Done for today. Nice work.'
      : plan.items.length ? `${plural(plan.items.length, 'question')} left, about ${fmtMinutes(left)}.` : 'Nothing else is ready yet.';
    return html`<section class="card examki-today" aria-labelledby="examki-today-title">
      ${ring(done.minutes, plan.budget)}
      <div class="examki-today__body">
        <p class="examki-today__greet">${greeting()} · ${longDayFormat.format(new Date())}</p>
        <h2 id="examki-today-title">Today’s plan${focusId && model.bundles.get(focusId)?.subject ? html`<span class="examki-today__subject"> · ${model.bundles.get(focusId).subject.subject}</span>` : ''}</h2>
        <p>${status}${plan.readyReviews ? ` ${plural(plan.readyReviews, 'review')} ready.` : ''}</p>
        <p class="small muted">${plural(done.items, 'question')} done · ${fmtMinutes(done.minutes)} of ${fmtMinutes(plan.budget)}</p>
        ${streakChip()}
        ${todayAction()}
      </div>
    </section>`;
  }

  function todayAction() {
    const { plan, done, forecast } = model;
    if (plan.remaining <= 0) {
      return html`<div class="examki-today__actions row row--wrap">
        <a class="btn" href="${links.examkiStudy(focusId)}" data-extra>Do ${EXTRA_MINUTES} more minutes</a></div>`;
    }
    if (!plan.items.length) {
      const nextDay = forecast.days.find((day, index) => index > 0 && day.count > 0);
      return nextDay ? html`<p class="small muted">Next review on ${longDayFormat.format(nextDay.date)}.</p>` : '';
    }
    return html`<div class="examki-today__actions row row--wrap">
      <a class="btn btn--primary" href="${links.examkiStudy(focusId)}" data-start>${done.items ? 'Continue today’s plan' : 'Start today’s plan'}</a></div>`;
  }

  function sortedSubjects() {
    return model.subjects.filter(({ bundle }) => bundle?.subject)
      .sort((a, b) => subjectName(a.bundle.subject).localeCompare(subjectName(b.bundle.subject)));
  }

  // Splits the home by subject. Each tab is a link, so a subject view can be bookmarked.
  function subjectTabs() {
    if (!model) return '';
    const entries = sortedSubjects();
    if (entries.length < 2) return '';
    return html`<nav class="examki-tabs" aria-label="Examki by subject"><ul>
      <li><a href="${links.examki()}" aria-current="${focusId ? 'false' : 'page'}">All subjects</a></li>
      ${entries.map(({ subjectId, bundle }) => html`<li style="${scStyle(bundle.subject)}"><a href="${links.examki(subjectId)}"
        aria-current="${focusId === subjectId ? 'page' : 'false'}"><span class="examki-tabs__dot" aria-hidden="true"></span>${bundle.subject.subject}</a></li>`)}
    </ul></nav>`;
  }

  // One card per subject with work in it. Counts only, never topic names, so nothing cues a question.
  function subjectCards() {
    if (!model) return '';
    const entries = sortedSubjects();
    if (entries.length < 2 || focusId) return '';
    const finished = model.plan.remaining <= 0;
    return html`<section class="examki-subjects" aria-labelledby="examki-subjects-title">
      <div class="examki-subjects__head">
        <h2 id="examki-subjects-title" class="card__title">Study one subject</h2>
        <p class="small muted">Only that subject’s reviews and questions. It counts towards today’s minutes.</p>
      </div>
      <ul class="examki-subjects__grid">${entries.map(({ subjectId, bundle }) => {
        const ready = model.plan.readyBySubject?.get(subjectId) || 0;
        const points = model.plan.points.filter((state) => state.subject_id === subjectId);
        const secure = points.filter((state) => state.status === 'solid').length;
        const weak = points.filter((state) => state.status === 'weak').length;
        const name = subjectName(bundle.subject);
        return html`<li class="card examki-subject" style="${scStyle(bundle.subject)}">
          <h3 class="examki-subject__name">${name}</h3>
          <p class="examki-subject__ready">${ready ? html`<strong>${ready}</strong> ${ready === 1 ? 'review' : 'reviews'} ready` : 'No reviews due'}</p>
          <p class="small muted">${points.length ? `${secure} of ${plural(points.length, 'topic')} secure${weak ? `, ${weak} weak` : ''}` : 'No questions to plan yet'}</p>
          <div class="examki-subject__actions">
            <a class="btn btn--sm examki-subject__go" href="${links.examkiStudy(subjectId)}" ${finished ? 'data-extra' : ''}
              aria-label="${finished ? `Do ${EXTRA_MINUTES} more minutes of ${name}` : `Study ${name}`}">${finished ? `+${EXTRA_MINUTES} min` : 'Study'}</a>
            <a class="examki-subject__open small" href="${links.examki(subjectId)}" aria-label="Open ${name} in Examki">Open</a>
          </div>
        </li>`;
      })}</ul>
    </section>`;
  }

  function studyBar() {
    const focus = focusId ? model?.bundles.get(focusId)?.subject : null;
    const progress = model ? html`<div class="examki-studybar__progress">
        <span class="small">${plural(model.done.items, 'question')} done · ${fmtMinutes(model.done.minutes)} of ${fmtMinutes(model.plan.budget)}</span>
        <progress class="examki-today__bar" max="${model.plan.budget}" value="${Math.min(model.done.minutes, model.plan.budget)}" aria-label="Minutes revised today"></progress>
      </div>` : html`<div class="examki-studybar__progress"></div>`;
    const dots = session.length ? html`<ol class="examki-dots" aria-label="This session: ${session.filter((entry) => entry.full).length} of ${session.length} with full marks">
        ${session.slice(-12).map((entry) => html`<li data-full="${entry.full ? 'true' : 'false'}"></li>`)}</ol>` : '';
    return html`<header class="examki-studybar">
      <a class="btn btn--sm btn--ghost" href="${links.examki(focusId)}" data-exit>Exit</a>
      ${focus ? html`<span class="examki-focus small" style="${scStyle(focus)}">${subjectName(focus)} only</span>` : ''}
      ${progress}
      ${dots}
    </header>`;
  }

  function partBlock(part, index) {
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
        </div>`}
      </div>
      <div class="qsplit__side stack stack--sm">
        ${stage === 'answer' ? html`<label class="field">
          <span class="field__label">${answerLabel}</span>
          <textarea class="textarea" rows="5" data-answer="${index}" spellcheck="false" placeholder="Type here or work on paper">${answers.get(index)}</textarea>
        </label>` : html`${answers.get(index)?.trim() ? html`<div><span class="field__label">${answerLabel}</span><p class="examki__answer">${answers.get(index)}</p></div>` : ''}
          ${stage === 'result' ? html`<p><strong>${submission.marks[index]}/${part.marks}</strong> marks awarded</p>` : markPicker({
            id: `examki-mark-${index}`, attr: 'examki-mark', max: part.marks, value: submission?.marks[index],
          })}`}
      </div>
    </section>`;
  }

  function resultTitle() {
    if (question.item.kind === 'review') return result?.rating === 'Again' ? 'Again' : 'Good';
    return submission?.marks.every((mark, index) => mark === question.parts[index].marks) ? 'Full marks' : 'Marks dropped';
  }

  // One short, honest line under the result. It never claims more than the marks show.
  function resultNote() {
    const full = submission?.marks.every((mark, index) => mark === question.parts[index].marks);
    if (question.item.kind === 'review') {
      return result?.rating === 'Again'
        ? 'Better to find the gap now than in the exam. It comes back soon.'
        : 'You remembered it. It comes back later, further apart.';
    }
    return full ? 'Every mark. That one is in good shape.' : 'Now you know where the marks go. It will come back for another go.';
  }

  function resultTone() {
    if (question.item.kind === 'review') return result?.rating === 'Again' ? 'again' : 'good';
    return submission?.marks.every((mark, index) => mark === question.parts[index].marks) ? 'good' : 'again';
  }

  function resultAside() {
    if (question.item.kind === 'review') {
      return html`<div class="examki__next-due" role="status"><strong>Next review</strong>${dueMessage(result?.due_at)}</div>`;
    }
    const dropped = submission.marks.some((mark, index) => mark < question.parts[index].marks);
    return html`<div class="examki__next-due" role="status"><strong>Saved to your progress</strong>
      <span>${dropped ? 'It joins your Examki reviews from tomorrow.' : 'Nothing to review here.'}</span></div>`;
  }

  function questionCard() {
    const review = question.item.kind === 'review';
    const subject = question.bundle?.subject;
    const why = stage === 'result' ? describeReason(question.item.reason, { pointLabel: pointLabel(question.item.point_id) }) : '';
    return html`<section class="card examki__review" aria-labelledby="examki-step">
      <header class="examki__question-head" ${stage === 'result' ? html`data-tone="${resultTone()}"` : ''}>
        <div>
          <p class="examki__meta small"><span class="badge examki__kind" data-kind="${question.item.kind}">${kindLabel(question.item)}</span>
            <span class="muted">${subject ? subjectName(subject) : ''} · ${question.reference}</span></p>
          <h2 id="examki-step" tabindex="-1">${stage === 'result' ? resultTitle() : stage === 'mark' ? 'Mark your answer' : 'Answer the question'}</h2>
          ${stage === 'result' ? html`<p class="examki__note">${resultNote()}</p>` : ''}
        </div>
        ${stage === 'result' ? resultAside() : marksPill(question.parts.reduce((total, part) => total + part.marks, 0))}
      </header>
      <form data-review-form class="examki__review-main stack">
        ${stage === 'answer' ? html`<p class="muted">Work through each step, even if the question looks familiar. Finish before opening the mark scheme.</p>` : ''}
        ${stage === 'mark' ? html`<p class="muted">${review
          ? 'Use the official scheme to award each mark. Full marks earned without help count as Good. Anything else counts as Again.'
          : 'Use the official scheme to award each mark. Your marks are saved to your progress like any practice question.'}</p>` : ''}
        ${question.linked ? html`<div class="stack stack--sm"><p class="small muted">Answer the linked parts in order. Later parts use your earlier work.</p>${linkedIntro(question.linked)}</div>` : ''}
        ${question.parts.map(partBlock)}
        ${why ? html`<p class="examki__why">${why}</p>` : ''}
        ${stage === 'result' && question.tags.length ? html`<details class="question-context">
          <summary>Specification points</summary><ul>${question.tags.map((tag) => html`<li>${tag}</li>`)}</ul>
        </details>` : ''}
        ${stage === 'mark' && review ? html`<label class="examki__check">
          <input type="checkbox" data-unaided ${submission?.unaided ? 'checked' : ''} />
          <span>I worked out my answer without help and can explain the steps that earn the marks.</span>
        </label>` : ''}
        <div role="alert" data-mark-error></div>
        <div class="examki__actions row row--wrap">
          ${stage === 'result' ? html`<button type="button" class="btn btn--primary" data-next>Next question</button>`
            : html`<button type="submit" class="btn btn--primary">${stage === 'answer' ? 'Show mark scheme' : review ? 'Save review' : 'Save marks'}</button>`}
        </div>
      </form>
    </section>`;
  }

  // Home only: kinds, subjects and minutes, never topics, so nothing cues a question.
  function upNext() {
    if (!model || model.plan.remaining <= 0) return '';
    const rest = model.plan.items.slice(0, 6);
    if (!rest.length) return '';
    return html`<section class="card examki-upnext" aria-labelledby="examki-upnext-title">
      <h2 id="examki-upnext-title" class="card__title">Up next</h2>
      <ol class="examki-upnext__list">${rest.map((entry) => {
        const subject = model.bundles.get(entry.subject_id)?.subject;
        return html`<li><span class="badge examki__kind" data-kind="${entry.kind}">${kindLabel(entry)}</span>
          <span>${subject ? subjectName(subject) : ''}</span><span class="muted small">${fmtMinutes(entry.minutes)}</span></li>`;
      })}</ol>
    </section>`;
  }

  function sessionSummary() {
    if (!session.length) return '';
    const full = session.filter((entry) => entry.full).length;
    const minutes = session.reduce((total, entry) => total + entry.minutes, 0);
    return html`<div class="examki-summary" role="status">
      <p class="examki-summary__title">This session</p>
      <dl class="examki-summary__stats">
        <div><dt>Questions</dt><dd>${session.length}</dd></div>
        <div><dt>Full marks</dt><dd>${full}</dd></div>
        <div><dt>About</dt><dd>${fmtMinutes(Math.round(minutes))}</dd></div>
      </dl>
    </div>`;
  }

  function emptyContent() {
    const { plan, forecast } = model;
    const focus = focusId ? model.bundles.get(focusId)?.subject : null;
    if (plan.remaining <= 0) {
      return html`<section class="card examki__empty" tabindex="-1" data-empty>${sessionSummary()}${emptyState({
        iconName: 'check', title: 'Done for today',
        text: html`You revised for ${fmtMinutes(model.done.minutes)} today. Tomorrow’s plan is ready from midnight.`,
        action: html`<div class="row row--wrap examki__empty-actions"><button type="button" class="btn" data-extra>Do ${EXTRA_MINUTES} more minutes</button>
          <a class="btn btn--ghost" href="${links.examki(focusId)}">Back to Examki</a></div>`,
      })}</section>`;
    }
    const nextDay = forecast.days.find((day, index) => index > 0 && day.count > 0);
    const text = plan.unavailableCards.length && !plan.readyReviews
      ? 'Some questions could not be opened and are still in your deck.'
      : focus ? html`Nothing else in ${subjectName(focus)} is ready right now. <a href="${links.examkiStudy()}">Study all subjects</a>`
        : nextDay ? html`Next review on ${longDayFormat.format(nextDay.date)}.`
          : 'Questions appear here after you drop marks in an eligible past-paper attempt, or as soon as your subjects have questions to practise.';
    return html`<section class="card examki__empty" tabindex="-1" data-empty>${sessionSummary()}${emptyState({
      iconName: 'clock', title: 'You’re caught up', text,
      action: html`<div class="row row--wrap examki__empty-actions"><button type="button" class="btn" data-next>Check for reviews</button>
        <a class="btn btn--ghost" href="${links.examki(focusId)}">Back to Examki</a></div>`,
    })}</section>`;
  }

  function forecastCard() {
    if (!model) return '';
    const { forecast, calibration, queue } = model;
    const scheduled = forecast.days.some((day) => day.count) || forecast.later;
    let check = '';
    if (calibration.reviews >= 10) {
      const rate = Math.round(calibration.rate * 100);
      const target = queue.retention;
      const advice = rate < target - 10 ? 'You are forgetting more than your target, so raising the target would bring questions back sooner.'
        : rate > target + 10 ? 'You are remembering more than your target, so lowering it would space questions further apart.'
          : 'That is close to your target.';
      check = html`<p class="small">In the last 30 days you got full marks without help on ${rate}% of ${calibration.reviews} reviews. Your target is ${target}%. ${advice}</p>`;
    }
    return html`<section class="card examki-forecast" aria-labelledby="examki-forecast-title">
      <h2 id="examki-forecast-title" class="card__title">Reviews due in the coming fortnight</h2>
      ${scheduled ? html`<div class="examki-forecast__chart" data-forecast-chart></div>
        <p class="small muted">Scheduled reviews only, from today. Each day’s plan also adds fresh questions, and later dates move as you answer.${forecast.later ? ` ${plural(forecast.later, 'more review is', 'more reviews are')} scheduled after that.` : ''}</p>`
        : html`<p class="small muted">No reviews are scheduled yet. Questions you drop marks on are added here.</p>`}
      ${check}
    </section>`;
  }

  function priorities() {
    if (!model) return '';
    return html`<details class="card examki-priorities" data-priorities>
      <summary><strong>Your revision priorities</strong><span class="muted small">What the plan is working on, and why</span></summary>
      <div data-priorities-body></div>
    </details>`;
  }

  // Rendered only when opened, so topic names never sit beside an unanswered question.
  function prioritiesBody() {
    const ranked = [...model.plan.points].sort((a, b) => b.score - a.score).slice(0, 10);
    if (!ranked.length) return html`<p class="small muted">Add subjects with practice questions to see your priorities.</p>`;
    const percent = (value) => `${Math.round(value * 100)}%`;
    return html`<ol class="examki-priorities__list">${ranked.map((state) => {
      const subject = model.bundles.get(state.subject_id)?.subject;
      const detail = state.attempts
        ? `${percent(state.mastery)} of marks · drops marks on ${percent(state.lossRate)} of attempts · last practised ${state.daysSince < 1 ? 'today' : `${Math.floor(state.daysSince)} ${Math.floor(state.daysSince) === 1 ? 'day' : 'days'} ago`}`
        : 'Not practised yet';
      return html`<li>
        <div class="examki-priorities__head"><strong>${pointLabel(state.id)}</strong>
          <span class="badge" data-status="${state.status}">${STATUS_LABEL[state.status]}</span></div>
        <span class="small muted">${subject ? subjectName(subject) : ''}${state.seriesTotal ? ` · in ${state.appearances} of ${state.seriesTotal} exam series` : ''}</span>
        <span class="small">${detail}</span>
      </li>`;
    })}</ol>
    ${model.learning ? '' : html`<p class="small muted">Tick the topics you have been taught in <a href="${links.subjects()}">My subjects</a> and new topics will only come from those.</p>`}`;
  }

  function planSettingsForm() {
    if (!model) return '';
    const { dailyMinutes, examDates } = model.settings;
    const choices = [...new Set([...MINUTE_CHOICES, dailyMinutes])].sort((a, b) => a - b);
    const subjects = model.subjects.filter(({ bundle }) => bundle?.subject).sort((a, b) => subjectName(a.bundle.subject).localeCompare(subjectName(b.bundle.subject)));
    return html`<details class="examki__settings card" data-plan-settings>
      <summary><strong>Plan settings</strong><span class="muted">${fmtMinutes(dailyMinutes)} a day</span></summary>
      <form data-plan-form class="stack stack--sm">
        <label class="field"><span class="field__label">Minutes a day</span>
          <select class="select" name="minutes">${choices.map((value) => html`<option value="${value}" ${value === dailyMinutes ? 'selected' : ''}>${fmtMinutes(value)}</option>`)}</select>
        </label>
        ${subjects.length ? html`<fieldset class="examki__exams stack stack--sm"><legend class="field__label">First exam date</legend>
          ${subjects.map(({ subjectId, bundle }) => html`<label class="field"><span class="small">${subjectName(bundle.subject)}</span>
            <input class="input" type="date" name="exam:${subjectId}" value="${examDates[subjectId] || ''}" /></label>`)}
          <p class="small muted">As an exam gets closer, the plan leans harder on that subject.</p>
        </fieldset>` : ''}
        <div class="row"><button type="submit" class="btn btn--sm">Save plan settings</button><span class="small" role="status" data-plan-status></span></div>
      </form>
    </details>`;
  }

  function draw(focus = false) {
    if (!current()) return;
    stopChart?.();
    stopChart = null;
    stopMemory?.();
    stopMemory = null;
    const settled = stage !== 'loading' && stage !== 'error';
    const content = stage === 'loading' ? loadingBlock('Planning your revision…')
      : stage === 'error' ? banner(html`Examki could not load your reviews. <button type="button" class="btn btn--sm" data-next>Try again</button>`, { type: 'error' })
        : study ? (question ? questionCard() : emptyContent()) : '';
    if (study) {
      const focus = focusId ? model?.bundles.get(focusId)?.subject : null;
      tintPage(focus || null);
      setHtml(element, html`<div class="examki examki--study stack">
        ${studyBar()}
        ${notice ? banner(notice, { type: 'warn' }) : ''}
        ${content}
      </div>`);
      if (focus) ($('#examki-step, [data-empty]', element) || $('[data-exit]', element))?.focus();
      return;
    }
    const focusSubject = focusId ? model?.bundles.get(focusId)?.subject : null;
    tintPage(focusSubject || null);
    setHtml(element, html`${pageHead({
      title: focusSubject ? `Examki: ${focusSubject.subject}` : 'Examki',
      sub: focusSubject ? `Your ${subjectName(focusSubject)} reviews and questions. Minutes count towards today’s plan.` : 'Your daily revision plan, built from the marks you drop.',
      crumbs: [{ label: 'Home', href: links.home() }, { label: '100%', href: completionAllowed ? links.complete() : undefined },
        ...(focusSubject ? [{ label: 'Examki', href: links.examki() }, { label: focusSubject.subject }] : [{ label: 'Examki' }])],
    })}
      <div class="examki stack">
        ${settled ? subjectTabs() : ''}
        ${settled ? today() : ''}
        ${notice ? banner(notice, { type: 'warn' }) : ''}
        ${content}
        ${settled ? html`${subjectCards()}${memoryCard()}${upNext()}${forecastCard()}${priorities()}${planSettingsForm()}` : ''}
        ${retention()}
      </div>`);
    const chart = $('[data-forecast-chart]', element);
    if (chart && model) {
      stopChart = columnChart(chart, {
        unit: 'reviews', tableLabel: 'Day', height: 170,
        data: model.forecast.days.map((day, index) => ({
          label: index === 0 ? 'Today' : dayFormat.format(day.date), value: day.count, detail: longDayFormat.format(day.date),
        })),
      });
    }
    if (model) drawMemory();
    if (focus) $('h1', element)?.focus();
  }

  function memoryCard() {
    if (!model) return '';
    model.memory ??= memoryModel({
      subjects: model.subjects, cards: model.cards, reviews: model.serverReviews ? model.queue.reviews : localReviews(), now: model.now,
    });
    // A page already about one subject (focusId) shows only that subject, with no picker.
    memorySubject = defaultMemorySubject(model.memory, focusId || memorySubject);
    return memorySection(model.memory, memorySubject, model.queue.retention, { fixed: Boolean(focusId), view: memoryView, labelOf: memoryLabel });
  }

  // A question's paper reference, never its topic, so the picker cues nothing.
  function memoryLabel(questionId) {
    for (const bundle of model.bundles.values()) {
      const question = bundle.questionsById.get(questionId);
      if (question) return questionRef(question, bundle.papersById);
    }
    return 'A question';
  }

  // Charts and subject buttons for the memory section. Switching subject redraws only that section.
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

  async function next(focus = true) {
    if (!current()) return;
    if (settingBusy) {
      setTimeout(() => next(focus), 250);
      return;
    }
    question = result = submission = item = null;
    notice = '';
    answers.clear();
    stage = 'loading';
    draw();
    try {
      model = await loadModel();
      if (!model || !current()) return;
      item = study ? model.plan.items[0] || null : null;
      question = item ? presentItem(item) : null;
      stage = study ? (question ? 'answer' : 'empty') : 'home';
      if (askedSubject && !focusId) notice = 'That subject is not in your plan, so this is the plan for all your subjects.';
      else if (model.plan.unavailableCards.length && (question || !study)) {
        notice = `${plural(model.plan.unavailableCards.length, 'question')} could not be opened and ${model.plan.unavailableCards.length === 1 ? 'is' : 'are'} still in your deck.`;
      }
    } catch (error) {
      console.warn(error);
      stage = 'error';
    }
    draw(focus);
  }

  async function saveFresh(form, marks) {
    if (!submission || submission.marks.some((mark, index) => mark !== marks[index])) {
      // Attempt IDs survive a changed mark, so a retry updates rather than duplicates.
      submission = { marks, unaided: false, attemptIds: submission?.attemptIds || question.parts.map(() => uid('att')),
        group: submission?.group || uid('examki') };
    }
    for (const [index, part] of question.parts.entries()) {
      await api.saveQuestionMark(part, marks[index], {
        attemptId: submission.attemptIds[index], groupAttemptId: submission.group,
        answer: answers.get(index)?.trim() ? answers.get(index) : null, origin: 'examki',
      });
    }
    result = { status: 'saved', fresh: true };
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
    if (!model.serverReviews) {
      noteReview({ question_id: question.item.question_id, marks: marks[targetIndex], max_marks: question.target.marks,
        rating: saved.rating, reviewed_at: new Date().toISOString() });
    }
    return saved;
  }

  const off = [
    bindMarkPickers(element),
    on(element, 'click', '[data-next]', () => next()),
    on(element, 'click', '[data-extra]', () => {
      writeStore(extraKey, { day: localDay(), minutes: extraMinutes() + EXTRA_MINUTES });
      // On the home screen the link carries on to the study screen.
      if (study) next();
    }),
    // toggle does not bubble: listen in the capture phase.
    on(element, 'toggle', '[data-priorities]', (_, details) => {
      const body = $('[data-priorities-body]', details);
      if (details.open && model && body && !body.childElementCount) setHtml(body, prioritiesBody());
    }, true),
    on(element, 'input', '[data-answer]', (_, input) => answers.set(Number(input.dataset.answer), input.value)),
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
    on(element, 'submit', '[data-plan-form]', async (event, form) => {
      event.preventDefault();
      if (settingBusy || !current() || !model) return;
      const status = $('[data-plan-status]', form);
      const data = new FormData(form);
      const examDates = {};
      for (const [key, value] of data) {
        if (!key.startsWith('exam:') || !value) continue;
        if (!parseExamDate(value)) {
          status.textContent = 'Check the exam dates.';
          return;
        }
        examDates[key.slice(5)] = value;
      }
      const previous = api.getProgress().preferences?.examki || {};
      settingBusy = true;
      try {
        await api.setPreference('examki', { ...previous, dailyMinutes: normaliseDailyMinutes(Number(data.get('minutes'))), examDates });
        if (!current()) return;
        settingBusy = false;
        await next(false);
        const reopened = $('[data-plan-settings]', element);
        if (reopened) {
          reopened.open = true;
          $('[data-plan-status]', reopened).textContent = 'Plan saved';
        }
      } catch {
        if (current() && form.isConnected) status.textContent = 'Could not save. Try again.';
      } finally {
        settingBusy = false;
      }
    }),
    on(element, 'submit', '[data-review-form]', async (event, form) => {
      event.preventDefault();
      if (!question || !current() || stage === 'result') return;
      if (stage === 'answer') {
        noteSeen(question.parts.map((part) => part.question_id));
        stage = 'mark';
        draw(true);
        return;
      }
      const button = $('button[type="submit"]', form);
      if (button.disabled) return;
      const picks = $$('[data-examki-mark]', form);
      const error = $('[data-mark-error]', form);
      const missing = picks.find((input) => input.value === '');
      if (missing) {
        error.textContent = 'Award marks for every part, including zero if needed.';
        $('button, input[type="range"]', missing.closest('[data-markpick]'))?.focus();
        return;
      }
      const marks = picks.map((input) => Number(input.value));
      const review = question.item.kind === 'review';
      const label = review ? 'Save review' : 'Save marks';
      error.textContent = '';
      button.disabled = true;
      button.textContent = 'Saving…';
      try {
        const saved = review ? await saveReview(form, marks) : await saveFresh(form, marks);
        if (!current()) return;
        if (review && ['conflict', 'not_due'].includes(saved?.status)) {
          setHtml(error, html`This question’s schedule changed. <button type="button" class="btn btn--sm" data-next>Reload reviews</button>`);
          $('[data-next]', error)?.focus();
          button.disabled = false;
          button.textContent = label;
          return;
        }
        session.push({ full: marks.every((mark, index) => mark === question.parts[index].marks)
          && (!review || saved?.rating === 'Good'), minutes: question.item.minutes || 0 });
        stage = 'result';
        draw(true);
      } catch {
        if (!current()) return;
        error.textContent = review ? 'Could not save this review. Try again.' : 'Could not save your marks. Try again.';
        button.disabled = false;
        button.textContent = label;
        button.focus({ preventScroll: true });
      }
    }),
  ];
  await next(false);
  return () => {
    stopChart?.();
    stopMemory?.();
    tintPage(null);
    stylesheet.remove();
    off.forEach((remove) => remove());
  };
}
