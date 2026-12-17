// Examki memory: what the per-question FSRS model says about each subject's review deck.
// Pure: no DOM, storage or network; time is injected. See docs/ALGORITHM.md section 6a.
//
// Only real model quantities are used. A card's stability and last review come from the server
// (examki_queue), written by scheduler.js with ts-fsrs 5.2.3 and its default FSRS-6 weights, so
// the forgetting curve here is the same one that set the card's due date. Cards exist only for
// questions the pupil dropped marks on, so none of this describes a whole subject's knowledge.

import {
  createEmptyCard, default_w as FSRS_WEIGHTS, forgetting_curve, fsrs, generatorParameters, Rating,
} from '../flashcards/vendor/ts-fsrs-5.2.3.mjs';
import { earnedFullMarks, gradeFromMarks, LEARNING_STEPS, MISS_RETRY_DAYS, missedRating, RELEARNING_STEPS } from './scheduler.js';

const DAY_MS = 86_400_000;

export const STABILITY_BANDS = Object.freeze([
  { id: 'unreviewed', label: 'Not reviewed yet', max: null },
  { id: 'days', label: 'Under a week', max: 7 },
  { id: 'weeks', label: '1 to 4 weeks', max: 28 },
  { id: 'months', label: '1 to 3 months', max: 90 },
  { id: 'long', label: 'Over 3 months', max: Infinity },
]);

function instant(value) {
  const ms = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' && value ? Date.parse(value) : NaN;
  return Number.isFinite(ms) ? ms : NaN;
}

/** The latest revision of each card, so a card is never counted twice. */
function latestCards(cards) {
  const latest = new Map();
  for (const card of Array.isArray(cards) ? cards : []) {
    if (!card?.question_id) continue;
    const previous = latest.get(card.question_id);
    if (!previous || (card.revision ?? 0) >= (previous.revision ?? 0)) latest.set(card.question_id, card);
  }
  return [...latest.values()];
}

/** A card the FSRS model has state for: reviewed at least once, with a positive stability. */
export function modelled(card, now) {
  const stability = Number(card?.stability);
  const last = instant(card?.last_review);
  return Number.isFinite(stability) && stability > 0 && Number.isFinite(last) && last <= now + 5 * 60_000;
}

/** FSRS-6 predicted chance of full unaided marks, `days` after now with no review in between. */
export function recallAt(card, now, days = 0) {
  const elapsed = Math.max(0, (now + days * DAY_MS - instant(card.last_review)) / DAY_MS);
  return forgetting_curve(FSRS_WEIGHTS, elapsed, Number(card.stability));
}

/**
 * Per subject: the review deck's predicted recall today and over the next `days` if nothing
 * is reviewed, the deck by stability band, and the pupil's real review results by week.
 */
export function subjectMemory({ cards = [], reviews = [], subjectId, now = Date.now(), days = 30, weeks = 8, historyDays = 56 }) {
  const at = instant(now);
  if (!Number.isFinite(at)) throw new TypeError('Examki memory requires a valid timestamp.');
  const deck = latestCards(cards).filter((card) => card.subject_id === subjectId);
  const reviewed = deck.filter((card) => modelled(card, at));
  const histories = reviewed.map((card) => ({ card, history: replayHistory(card, reviews) }));
  // A question whose latest review was a miss is not remembered yet: 0 until full marks without help.
  const missed = new Set(histories.filter(({ history }) => missedRating(history.steps.at(-1)?.rating)).map(({ card }) => card.question_id));
  const recallOf = (card, day) => (missed.has(card.question_id) ? 0 : recallAt(card, at, day));

  const curve = reviewed.length ? Array.from({ length: days + 1 }, (_, day) => ({
    day,
    recall: reviewed.reduce((total, card) => total + recallOf(card, day), 0) / reviewed.length,
  })) : [];

  const bands = STABILITY_BANDS.map((band) => ({ ...band, count: 0 }));
  for (const card of deck) {
    if (!modelled(card, at)) {
      bands[0].count += 1;
      continue;
    }
    const stability = Number(card.stability);
    bands.find((band, index) => index > 0 && stability < band.max).count += 1;
  }

  // Reviews carry no subject, so they are matched to the subject through their card.
  const inSubject = new Set(deck.map((card) => card.question_id));
  const start = new Date(at);
  start.setHours(0, 0, 0, 0);
  start.setDate(start.getDate() - (start.getDay() + 6) % 7 - (weeks - 1) * 7);
  const weekly = Array.from({ length: weeks }, (_, index) => {
    const from = new Date(start);
    from.setDate(start.getDate() + index * 7);
    return { start: from, good: 0, again: 0 };
  });
  const ends = weekly.map((week) => {
    const end = new Date(week.start);
    end.setDate(end.getDate() + 7);
    return end.getTime();
  });
  // Only the first review of each question per local day counts. The 1- and 5-minute retries
  // come straight after reading the mark scheme and are nearly always passed, so counting them
  // would inflate the pass rate (the same rule as the daily goal in quota.js).
  const counted = new Set();
  const inWindow = (Array.isArray(reviews) ? reviews : [])
    .map((review) => ({ review, time: instant(review?.reviewed_at) }))
    .filter(({ review, time }) => inSubject.has(review?.question_id) && Number.isFinite(time) && time <= at && time >= start.getTime())
    .sort((a, b) => a.time - b.time);
  for (const { review, time } of inWindow) {
    const day = new Date(time);
    day.setHours(0, 0, 0, 0);
    const key = `${review.question_id}|${day.getTime()}`;
    if (counted.has(key)) continue;
    counted.add(key);
    const week = weekly[ends.findIndex((end) => time < end)];
    if (!week) continue;
    // "good" is full marks unaided (Good or Easy); "again" is anything short of that.
    if (earnedFullMarks(review.rating)) week.good += 1;
    else if (missedRating(review.rating)) week.again += 1;
  }

  // Review history for the sawtooth: from the first review in view (at most `historyDays` back) to `days` ahead.
  const earliest = Math.min(...histories.flatMap(({ history }) => history.steps.map((step) => step.at)));
  const from = Number.isFinite(earliest) ? Math.max(earliest - 0.5 * DAY_MS, at - historyDays * DAY_MS) : at;
  const span = { from: Math.min(from, at - DAY_MS), to: at + days * DAY_MS, now: at };
  const history = histories.length ? {
    ...span,
    average: subjectSawtooth(histories.map(({ history: entry }) => entry), span),
    questions: histories.map(({ card, history: entry }) => ({
      questionId: card.question_id,
      reviews: entry.complete ? entry.steps.length : null,
      sawtooth: questionSawtooth(entry, span),
    })).sort((a, b) => (b.reviews ?? 0) - (a.reviews ?? 0)),
  } : null;

  return {
    subjectId,
    history,
    cards: deck.length,
    reviewedCards: reviewed.length,
    recallNow: curve.length ? curve[0].recall : null,
    curve,
    bands,
    weekly,
  };
}

/** The first whole day on which the deck's average predicted recall falls below `target` (0 to 1), or null. */
export function daysUntilBelow(curve, target) {
  const point = curve.find(({ recall }) => recall < target);
  return point ? point.day : null;
}

// ─────────────────────────────── review history ───────────────────────────────
//
// The sawtooth chart. Each review is replayed through scheduler.js, the same code the server
// runs, from the pupil's real review records. Stability does not depend on the target retention
// (only due dates do), so the replay reproduces the stored state exactly when the history is
// complete. A replay that does not end at the stored stability (history older than the server's
// 120-day window, or a missing record) is not trusted: only the stored last segment is used.

// Scheduler step settings. Examki used no steps until 12 December 2026 (PR 517), then one-minute
// learning and five-minute relearning steps, then no steps again (next-day retries). A card can
// have been reviewed in all three eras, so a replay is plain, then minute steps, then plain.
const MINUTE_STEPS = Object.freeze({ learning: ['1m'], relearning: ['5m'] });
const STEP_SETS = Object.freeze([
  { learning: [...LEARNING_STEPS], relearning: [...RELEARNING_STEPS] },
  MINUTE_STEPS,
]);

// The rating the server stored is what scheduled the card, so replay it. The rating rule has
// changed over time (Good or Again only, then four levels, then 75% on big questions), so
// recomputing from marks would replay old reviews wrongly. A review with no stored rating is
// graded from its marks.
const RATINGS = Object.freeze({ Again: Rating.Again, Hard: Rating.Hard, Good: Rating.Good, Easy: Rating.Easy });
function gradeOf(review) {
  return RATINGS[review.rating]
    ?? gradeFromMarks({ marksAwarded: review.marks, maxMarks: Number(review.max_marks), unaided: review.unaided === true });
}

function replayWith(own, from, to) {
  const [plain, minutes] = STEP_SETS.map(({ learning, relearning }) => fsrs(generatorParameters({
    enable_fuzz: false, learning_steps: learning, relearning_steps: relearning,
  })));
  let card = null;
  const steps = [];
  own.forEach((review, index) => {
    const at = new Date(instant(review.reviewed_at));
    const grade = gradeOf(review);
    card = (index >= from && index < to ? minutes : plain).next(card ?? createEmptyCard(at), at, grade).card;
    steps.push({ at: at.getTime(), rating: Rating[grade], stability: card.stability });
  });
  return steps;
}

/**
 * Each review of one card, replayed: when, how it went, and the stability it produced.
 * Stability does not depend on the target retention (only due dates do). The replay is trusted
 * only when it ends exactly at the stored stability and last review; it tries the current steps,
 * the old steps, and each point at which the change could have happened between two reviews.
 */
export function replayHistory(card, reviews = []) {
  const own = (Array.isArray(reviews) ? reviews : [])
    .filter((review) => review?.question_id === card?.question_id && Number.isFinite(instant(review?.reviewed_at))
      && Number.isSafeInteger(review.marks) && Number.isSafeInteger(Number(review.max_marks)))
    .sort((a, b) => instant(a.reviewed_at) - instant(b.reviewed_at));
  const stored = Number(card?.stability);
  // `from` to `to` is the stretch of reviews made while minute steps were in use (empty: none).
  for (let from = 0; own.length && from <= own.length; from += 1) {
    for (let to = from; to <= own.length; to += 1) {
      let steps;
      try {
        steps = replayWith(own, from, to);
      } catch {
        return fallback(card, stored);
      }
      const last = steps[steps.length - 1];
      if (Math.abs(last.stability - stored) <= 1e-6 * Math.max(1, stored) && Math.abs(last.at - instant(card.last_review)) < 1000) {
        return { complete: true, steps };
      }
    }
  }
  return fallback(card, stored);
}

function fallback(card, stored) {
  // Fall back to the stored state alone: one segment from the last review. A card still in
  // Learning or Relearning (minute-step era) was last rated Again. Since then a miss is the only
  // review that comes back within MISS_RETRY_DAYS, so a card due that soon after its last review
  // is treated as last missed; the rare pass that short is drawn as a miss, never the reverse.
  const gap = instant(card?.due_at) - instant(card?.last_review);
  const rating = card?.phase === 'Learning' || card?.phase === 'Relearning'
    || (Number.isFinite(gap) && gap > 0 && gap <= MISS_RETRY_DAYS * 86_400_000 + 1000) ? 'Again' : null;
  return modelled(card, Infinity)
    ? { complete: false, steps: [{ at: instant(card.last_review), rating, stability: stored }] }
    : { complete: false, steps: [] };
}

/**
 * One marker per local day: the day's first result (a miss stays a miss even if a retry minutes
 * later passed, matching the weekly pass count), and whether the day held the first review.
 */
function byDay(reviews) {
  const days = new Map();
  for (const review of reviews) {
    const day = new Date(review.t);
    day.setHours(0, 0, 0, 0);
    const key = day.getTime();
    const previous = days.get(key);
    days.set(key, { t: previous ? previous.t : review.t, rating: previous ? previous.rating : review.rating, first: Boolean(previous?.first || review.first), count: (previous?.count ?? 0) + 1 });
  }
  return [...days.values()];
}

/**
 * Predicted recall at `time` from one review. After a miss the line is 0 until the next review:
 * FSRS puts R back to 1 straight after any review (the pupil has just read the scheme), which on
 * a chart of "chance of full marks" would make a miss look like it helped.
 */
const recallSince = (step, time) => (missedRating(step.rating) ? 0
  : forgetting_curve(FSRS_WEIGHTS, Math.max(0, (time - step.at) / DAY_MS), step.stability));

/**
 * One question's sawtooth, from `from` to `to` (ms), sampled every `sampleHours`.
 * `solid`: the remembered curve up to now. `projection`: from now to `to`, a prediction.
 * `ghosts`: each superseded segment continued as if that later review had not happened, until
 * it falls below `floor`. `jumps`: the step at each later review. Values are 0 to 1.
 */
export function questionSawtooth(history, { from, to, now, floor = 0.5, sampleHours = 6 }) {
  const steps = history.steps.filter((step) => step.at <= now);
  if (!steps.length) return null;
  const sample = (step, start, end) => {
    const points = [];
    for (let t = start; t < end; t += sampleHours * 3_600_000) points.push({ t, value: recallSince(step, t) });
    points.push({ t: end, value: recallSince(step, end) });
    return points;
  };
  const solid = [];
  const ghosts = [];
  const jumps = [];
  steps.forEach((step, index) => {
    const next = steps[index + 1];
    const end = next ? next.at : now;
    if (end > from) solid.push(sample(step, Math.max(step.at, from), end));
    // Retries a few minutes apart are drawn at day scale: no grey line for a curve that lasted under 12 hours.
    if (next) {
      jumps.push({ t: next.at, from: recallSince(step, next.at), to: recallSince(next, next.at), rating: next.rating });
      // Where the old curve would have gone with no review: until it falls below the floor.
      const stop = Math.min(to, next.at + 400 * DAY_MS);
      const ghost = [];
      for (let t = next.at; t <= stop; t += sampleHours * 3_600_000) {
        const value = recallSince(step, t);
        ghost.push({ t, value });
        if (value < floor) break;
      }
      if (next.at - step.at >= 12 * 3_600_000 && ghost.length > 1 && ghost[ghost.length - 1].t > from) ghosts.push(ghost.filter((point) => point.t >= from));
    }
  });
  const last = steps[steps.length - 1];
  return {
    complete: history.complete,
    first: steps[0].at,
    reviews: byDay(steps.map(({ at, rating }, index) => ({ t: at, rating, first: index === 0 && history.complete }))),
    solid,
    ghosts,
    jumps,
    projection: sample(last, now, to),
  };
}

/**
 * A subject's average sawtooth: at each moment, the mean predicted recall of the cards reviewed
 * by then (each enters at its first review). Jumps happen at every review and when a card enters.
 * Cards whose history could not be fully replayed enter at their stored last review.
 */
export function subjectSawtooth(histories, { from, to, now, sampleHours = 6 }) {
  const cards = histories.map((history) => history.steps.filter((step) => step.at <= now)).filter((steps) => steps.length);
  if (!cards.length) return null;
  const events = [...new Set(cards.flatMap((steps) => steps.map((step) => step.at)))].filter((t) => t > from && t <= now).sort((a, b) => a - b);
  const valueAt = (t, { before = false } = {}) => {
    let total = 0;
    let count = 0;
    for (const steps of cards) {
      let current = null;
      for (const step of steps) if (before ? step.at < t : step.at <= t) current = step;
      if (!current) continue;
      total += recallSince(current, t);
      count += 1;
    }
    return count ? { value: total / count, count } : null;
  };
  const times = [];
  for (let t = from; t < now; t += sampleHours * 3_600_000) times.push(t);
  const solid = [];
  let run = [];
  const push = (t, point) => {
    if (point) run.push({ t, value: point.value });
    else if (run.length) { solid.push(run); run = []; }
  };
  let eventIndex = 0;
  const jumps = [];
  for (const t of [...times, now]) {
    while (eventIndex < events.length && events[eventIndex] <= t) {
      const at = events[eventIndex];
      const before = valueAt(at, { before: true });
      const after = valueAt(at);
      push(at, before);
      if (run.length) { solid.push(run); run = []; }
      if (before && after) jumps.push({ t: at, from: before.value, to: after.value });
      push(at, after);
      eventIndex += 1;
    }
    push(t, valueAt(t));
  }
  if (run.length) solid.push(run);
  const projection = [];
  for (let t = now; t < to; t += sampleHours * 3_600_000) projection.push({ t, value: valueAt(t).value });
  projection.push({ t: to, value: valueAt(to).value });
  const reviews = byDay(cards.flatMap((steps) => steps.map(({ at, rating }) => ({ t: at, rating }))).filter(({ t }) => t >= from).sort((a, b) => a.t - b.t));
  return { solid, ghosts: [], jumps, projection, reviews, cards: cards.length, complete: histories.every((history) => history.complete) };
}
