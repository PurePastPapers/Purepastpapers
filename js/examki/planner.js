// Examki planner: what a student should revise today, and why.
//
// The unit of decision is the specification point. Every graded official attempt
// (Practice, tests, papers and Examki reviews) is evidence about the points its question
// is tagged with. Each point gets three numbers in [0, 1]:
//
//   weakness    how many marks the student drops there (mark share) blended with how
//               often they drop any mark at all. Losing one mark on every question is a
//               consistent, fixable weakness even when the mark share looks high.
//   retention   the chance they still remember it over the planning horizon, from a
//               forgetting curve whose stability grows with full-mark days and resets
//               after a miss.
//   importance  marks the point carries per exam series in this subject's bank,
//               relative to the subject's median point.
//
//   need  = 1 - (1 - weakness) * retention        (chance of losing marks there now)
//   score = need * importance * urgency            (urgency rises as the exam nears)
//
// The daily plan spends the student's minutes across three buckets: due Examki reviews,
// fresh questions on weak or fading points, and never-practised points. Unused time
// flows to the next bucket. Picks are penalised for repeating a point, topic or subject
// so a session interleaves. The plan is seeded by the day, so it is stable on refresh.
//
// Every constant in MODEL is a judgement call, not a fitted parameter. docs/EXAMKI.md
// explains each one and how to tune it once there is real review data.
//
// Pure: no DOM, no storage, no network. Time and randomness are injected.

import { mulberry32 } from '../core/utils.js';
import { hasValidMark } from '../engine/analytics.js';
import { needsExcluded } from '../engine/completion.js';
import { isUnlocked } from '../engine/filter-engine.js';
import { minutesOf } from '../engine/test-builder.js';

export const PLANNER_VERSION = 'examki-planner-1';

export const MODEL = Object.freeze({
  /** Marks this many days old count half as much as today's. */
  recencyHalfLifeDays: 60,
  /** A re-attempt of a question already seen counts this much: the scheme was shown. */
  repeatWeight: 0.5,
  /** A crossover tag shares this much of an attempt's evidence, split across its points. */
  crossoverShare: 0.5,
  /** Bayesian shrinkage, in marks: point towards topic, topic towards subject, subject towards the default. */
  pointPriorMarks: 4,
  topicPriorMarks: 6,
  subjectPriorMarks: 10,
  defaultMastery: 0.6,
  /** Shrinkage for the "drops any mark" rate, in attempts. */
  lossPriorAttempts: 1,
  /** Share of weakness that comes from how often marks are dropped, rather than how many. */
  lossWeight: 0.4,
  /** Point memory stability: days after the first full-mark day, growth per further full-mark day, cap. */
  stabilityBaseDays: 3,
  stabilityGrowth: 2.5,
  stabilityMaxDays: 180,
  /** Stability after the most recent attempt dropped marks. */
  missStabilityDays: 1,
  /** Look this far ahead when asking "will they still remember it?", capped by the exam date. */
  horizonDays: 7,
  maxHorizonDays: 14,
  /** Never serve the same question again within this many hours of last seeing it. */
  minGapHours: 16,
  /** Urgency rises linearly to urgencyMax as the exam approaches within this window. */
  urgencyWindowDays: 60,
  urgencyMax: 1.5,
  importanceMin: 0.5,
  importanceMax: 2,
  /** A due review is a known miss on the student's own schedule. */
  cardBoost: 1.15,
  /** At most this much extra for a long-overdue card. */
  overdueWeight: 0.25,
  /** Share of today's minutes for each bucket. Unused time flows on. */
  quotas: Object.freeze({ review: 0.5, weak: 0.3, new: 0.2 }),
  /** A pick may overrun its bucket by this share (or 3 minutes). */
  fitTolerance: 0.25,
  samePointPenalty: 0.2,
  sameTopicPenalty: 0.5,
  sameSubjectPenalty: 0.85,
  maxPerPoint: 2,
  maxItems: 40,
  /** Status labels (display only; scoring is continuous). */
  weakThreshold: 0.35,
  fadingThreshold: 0.7,
  dailyMinutes: Object.freeze({ default: 25, min: 5, max: 180 }),
});

const DAY_MS = 86_400_000;
const HOUR_MS = 3_600_000;
const FORGETTING_FACTOR = 19 / 81;
const FORGETTING_DECAY = -0.5;
const DIFFICULTY_LEVEL = { easy: 0, medium: 1, hard: 2, extra_hard: 3 };
const CLOCK_SKEW_MS = 5 * 60_000;

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

export function instant(value) {
  const ms = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' && value ? Date.parse(value) : NaN;
  return Number.isFinite(ms) ? ms : NaN;
}

/** FSRS-style power forgetting curve: 0.9 at t = stability. */
export function retrievability(elapsedDays, stabilityDays) {
  if (!(stabilityDays > 0)) return 0;
  return (1 + FORGETTING_FACTOR * Math.max(0, elapsedDays) / stabilityDays) ** FORGETTING_DECAY;
}

/** The whole-number daily minutes a student asked for, or the default. */
export function normaliseDailyMinutes(value) {
  const { default: fallback, min, max } = MODEL.dailyMinutes;
  const minutes = Number(value);
  return Number.isInteger(minutes) && minutes >= min && minutes <= max ? minutes : fallback;
}

/** A valid 'YYYY-MM-DD' calendar date, or null. */
export function parseExamDate(value) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value || ''));
  if (!match) return null;
  const date = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
  return date.getMonth() === Number(match[2]) - 1 && date.getDate() === Number(match[3]) ? date : null;
}

/** Whole days from the start of `now`'s day to the exam day; null when unset or past. */
export function daysToExam(examDate, now) {
  const exam = parseExamDate(examDate);
  if (!exam) return null;
  const today = new Date(now);
  today.setHours(0, 0, 0, 0);
  const days = Math.round((exam.getTime() - today.getTime()) / DAY_MS);
  return days >= 0 ? days : null;
}

function hashSeed(text) {
  let hash = 2166136261;
  for (const char of String(text)) {
    hash ^= char.codePointAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

// ─────────────────────────────── evidence ───────────────────────────────

const officialQuestion = (question) => Boolean(question) && question.source_type === 'real_past_paper' && !question.is_sample;

/**
 * Graded official evidence from progress attempts and Examki reviews, oldest first.
 * Invalid marks, unknown or unofficial questions and unreadable times are dropped.
 * `first` marks the earliest evidence on each question; later ones are re-attempts.
 */
export function collectEvidence({ attempts = [], reviews = [], questionsById, now = Date.now() }) {
  const at = instant(now);
  const evidence = [];
  const seenAttempts = new Set();
  for (const attempt of Array.isArray(attempts) ? attempts : []) {
    if (!attempt || typeof attempt.question_id !== 'string' || !hasValidMark(attempt)) continue;
    if (attempt.source_type != null && attempt.source_type !== 'real_past_paper') continue;
    if (!Number.isInteger(attempt.marks_awarded) || !Number.isInteger(attempt.max_marks)) continue;
    const question = questionsById.get(attempt.question_id);
    if (!officialQuestion(question)) continue;
    const time = instant(attempt.timestamp);
    if (!Number.isFinite(time) || time > at + CLOCK_SKEW_MS) continue;
    const key = attempt.attempt_id || `${attempt.question_id}|${attempt.timestamp}`;
    if (seenAttempts.has(key)) continue;
    seenAttempts.add(key);
    evidence.push({ question_id: attempt.question_id, subject_id: question.subject_id, marks: attempt.marks_awarded,
      max: attempt.max_marks, at: Math.min(time, at), source: attempt.origin === 'examki' ? 'examki-practice' : 'practice' });
  }
  for (const review of Array.isArray(reviews) ? reviews : []) {
    if (!review || typeof review.question_id !== 'string') continue;
    const max = Number(review.max_marks);
    const marks = Number(review.marks);
    if (!Number.isInteger(max) || !Number.isInteger(marks) || max <= 0 || marks < 0 || marks > max) continue;
    const question = questionsById.get(review.question_id);
    if (!officialQuestion(question)) continue;
    const time = instant(review.reviewed_at);
    if (!Number.isFinite(time) || time > at + CLOCK_SKEW_MS) continue;
    evidence.push({ question_id: review.question_id, subject_id: question.subject_id, marks, max,
      at: Math.min(time, at), source: 'examki-review' });
  }
  evidence.sort((a, b) => a.at - b.at || a.marks / a.max - b.marks / b.max);
  const seenQuestions = new Set();
  for (const item of evidence) {
    item.first = !seenQuestions.has(item.question_id);
    seenQuestions.add(item.question_id);
  }
  return evidence;
}

/** Latest time each question was attempted or reviewed. */
export function lastSeenByQuestion(evidence, cards = []) {
  const last = new Map();
  const note = (id, time) => {
    if (Number.isFinite(time) && !(last.get(id) >= time)) last.set(id, time);
  };
  for (const item of evidence) note(item.question_id, item.at);
  for (const card of cards) note(card?.question_id, instant(card?.last_review));
  return last;
}

// ─────────────────────────── spec-point analysis ───────────────────────────

/** How an attempt's evidence splits across leaf spec points. Primary tags first. */
export function tagShares(question, specIndex) {
  const primary = [...specIndex.expand(question?.primary_spec_points || [])];
  const primarySet = new Set(primary);
  const crossover = [...specIndex.expand(question?.crossover_spec_points || [])].filter((id) => !primarySet.has(id));
  const shares = new Map();
  for (const id of primary) shares.set(id, 1 / primary.length);
  for (const id of crossover) shares.set(id, MODEL.crossoverShare / crossover.length);
  return { primary, crossover, shares };
}

const topicOf = (leaf, specIndex) => specIndex.get?.(leaf)?.parent || leaf;
const seriesKey = (unit) => (unit.year && unit.series ? `${unit.year}|${unit.series}` : `paper|${unit.paper_id}`);

/** Marks per exam series each point carries in a subject's eligible bank, and how often it appears. */
export function examWeights(units, specIndex, sharesOf = (unit) => tagShares(unit, specIndex)) {
  const series = new Set();
  const marks = new Map();
  const appearances = new Map();
  const unitsByPoint = new Map();
  for (const unit of units) {
    const key = seriesKey(unit);
    series.add(key);
    const { primary, shares } = sharesOf(unit);
    for (const [id, share] of shares) marks.set(id, (marks.get(id) || 0) + (unit.marks || 0) * share);
    for (const id of primary) {
      if (!appearances.has(id)) appearances.set(id, new Set());
      appearances.get(id).add(key);
      if (!unitsByPoint.has(id)) unitsByPoint.set(id, []);
      unitsByPoint.get(id).push(unit);
    }
  }
  const seriesTotal = series.size;
  const perSeries = new Map([...marks].map(([id, total]) => [id, total / Math.max(1, seriesTotal)]));
  const positive = [...perSeries.values()].filter((value) => value > 0).sort((a, b) => a - b);
  const median = positive.length ? positive[Math.floor((positive.length - 1) / 2)] : 0;
  const importance = new Map();
  for (const [id, value] of perSeries) {
    importance.set(id, median > 0 ? clamp(Math.sqrt(value / median), MODEL.importanceMin, MODEL.importanceMax) : 1);
  }
  return {
    seriesTotal,
    importance,
    marksPerSeries: perSeries,
    appearances: new Map([...appearances].map(([id, keys]) => [id, keys.size])),
    unitsByPoint,
  };
}

function blankSums() {
  return { gained: 0, available: 0, lossWeight: 0, countWeight: 0 };
}

function statusOf(state) {
  if (!state.attempts) return 'new';
  if (state.weakness >= MODEL.weakThreshold) return 'weak';
  return state.retention < MODEL.fadingThreshold ? 'fading' : 'solid';
}

/**
 * Per-point state for one subject: mastery, how often marks are dropped, memory, need,
 * exam importance and score. Points in `weights.unitsByPoint` are the servable ones.
 */
export function analyseSubject({ subjectId, evidence, questionsById, specIndex, weights, now = Date.now(),
  horizonDays = MODEL.horizonDays, urgency = 1, sharesOf = (question) => tagShares(question, specIndex) }) {
  const at = instant(now);
  const points = new Map();
  const point = (id) => {
    if (!points.has(id)) {
      points.set(id, { id, subject_id: subjectId, topic_id: topicOf(id, specIndex), ...blankSums(),
        attempts: 0, questions: new Set(), lastAt: NaN, lastFull: null, fullDays: new Set() });
    }
    return points.get(id);
  };
  const subjectSums = blankSums();
  for (const item of evidence) {
    const question = questionsById.get(item.question_id);
    if (!question || question.subject_id !== subjectId) continue;
    const ageDays = Math.max(0, at - item.at) / DAY_MS;
    const weight = 0.5 ** (ageDays / MODEL.recencyHalfLifeDays) * (item.first ? 1 : MODEL.repeatWeight);
    const full = item.marks >= item.max;
    for (const [id, share] of sharesOf(question).shares) {
      const state = point(id);
      const w = weight * share;
      state.gained += w * item.marks;
      state.available += w * item.max;
      state.countWeight += w;
      if (!full) state.lossWeight += w;
      state.attempts += 1;
      state.questions.add(item.question_id);
      // Evidence is oldest first; equal times keep the worse result (sorted lower first, so a later
      // equal-time full mark must not hide a same-moment miss).
      if (!(item.at < state.lastAt)) {
        state.lastFull = item.at === state.lastAt ? state.lastFull && full : full;
        state.lastAt = item.at;
      }
      if (full) state.fullDays.add(Math.floor(item.at / DAY_MS));
    }
    subjectSums.gained += weight * item.marks;
    subjectSums.available += weight * item.max;
  }

  // Every servable point exists, even with no evidence.
  for (const id of weights.unitsByPoint.keys()) point(id);

  const topics = new Map();
  for (const state of points.values()) {
    const topic = topics.get(state.topic_id) || blankSums();
    topic.gained += state.gained;
    topic.available += state.available;
    topics.set(state.topic_id, topic);
  }
  const subjectPrior = (subjectSums.gained + MODEL.subjectPriorMarks * MODEL.defaultMastery)
    / (subjectSums.available + MODEL.subjectPriorMarks);

  for (const state of points.values()) {
    const topic = topics.get(state.topic_id);
    const topicPrior = (topic.gained + MODEL.topicPriorMarks * subjectPrior) / (topic.available + MODEL.topicPriorMarks);
    state.prior = topicPrior;
    state.mastery = (state.gained + MODEL.pointPriorMarks * topicPrior) / (state.available + MODEL.pointPriorMarks);
    state.lossRate = (state.lossWeight + MODEL.lossPriorAttempts * (1 - topicPrior)) / (state.countWeight + MODEL.lossPriorAttempts);
    state.weakness = clamp((1 - MODEL.lossWeight) * (1 - state.mastery) + MODEL.lossWeight * state.lossRate, 0, 1);
    if (state.attempts) {
      state.daysSince = Math.max(0, at - state.lastAt) / DAY_MS;
      state.stability = state.lastFull
        ? Math.min(MODEL.stabilityMaxDays, MODEL.stabilityBaseDays * MODEL.stabilityGrowth ** Math.max(0, state.fullDays.size - 1))
        : MODEL.missStabilityDays;
      state.retention = retrievability(state.daysSince + horizonDays, state.stability);
      state.need = 1 - (1 - state.weakness) * state.retention;
    } else {
      state.daysSince = null;
      state.stability = null;
      state.retention = null;
      // Untested: assume it was taught but not practised; the topic's record sets the expectation.
      state.need = state.weakness;
    }
    state.importance = weights.importance.get(state.id) ?? MODEL.importanceMin;
    state.appearances = weights.appearances.get(state.id) || 0;
    state.seriesTotal = weights.seriesTotal;
    state.urgency = urgency;
    state.servable = weights.unitsByPoint.has(state.id);
    state.score = state.need * state.importance * urgency;
    state.status = statusOf(state);
    state.questionCount = state.questions.size;
    delete state.questions;
    delete state.fullDays;
  }
  return { points, subjectPrior };
}

// ─────────────────────────────── the plan ───────────────────────────────

function partsMinutes(selection) {
  return selection.parts.reduce((total, part) => total + minutesOf(part), 0);
}

function targetDifficulty(state) {
  if (!state.attempts) return 0.5;
  if (state.mastery < 0.45) return 0.5;
  return state.mastery < 0.75 ? 1.25 : 2;
}

/**
 * Examki work already served today, so the day's buckets and per-point limits hold across
 * the many plans built in a day (the page rebuilds the plan after every answer).
 *
 * Reviews count towards the review bucket. A fresh question (its parts share a
 * group_attempt_id) counts as weak when any point it is tagged with had evidence before it,
 * otherwise as new. Each item counts once against every point and topic it is tagged with,
 * and once against its subject.
 */
export function todayWork({ attempts = [], reviews = [], evidence = [], since, questionsById, sharesOf,
  specIndex, minutesFor = () => 1 }) {
  const start = instant(since);
  const minutes = { review: 0, weak: 0, new: 0 };
  const items = [];
  if (!Number.isFinite(start)) return { minutes, items };
  const firstSeen = new Map();
  for (const item of evidence) {
    const question = questionsById.get(item.question_id);
    if (!question) continue;
    for (const id of sharesOf(question).shares.keys()) if (!(firstSeen.get(id) <= item.at)) firstSeen.set(id, item.at);
  }
  const tagged = (questions) => {
    const points = new Set();
    for (const question of questions) for (const id of sharesOf(question).primary) points.add(id);
    return { points: [...points], topics: [...new Set([...points].map((id) => topicOf(id, specIndex)))] };
  };
  const groups = new Map();
  for (const attempt of Array.isArray(attempts) ? attempts : []) {
    if (attempt?.origin !== 'examki' || !hasValidMark(attempt)) continue;
    const time = instant(attempt.timestamp);
    const question = questionsById.get(attempt.question_id);
    if (!(time >= start) || !question) continue;
    const key = attempt.group_attempt_id || attempt.attempt_id || `${attempt.question_id}|${attempt.timestamp}`;
    const group = groups.get(key) || { at: time, questions: [], minutes: 0 };
    group.at = Math.min(group.at, time);
    group.questions.push(question);
    group.minutes += minutesFor(attempt.question_id, { part: true });
    groups.set(key, group);
  }
  for (const group of groups.values()) {
    const { points, topics } = tagged(group.questions);
    const bucket = points.some((id) => firstSeen.get(id) < group.at) ? 'weak' : 'new';
    minutes[bucket] += group.minutes;
    items.push({ bucket, subject_id: group.questions[0].subject_id, points, topics });
  }
  for (const review of Array.isArray(reviews) ? reviews : []) {
    const question = questionsById.get(review?.question_id);
    if (!question || !(instant(review.reviewed_at) >= start)) continue;
    minutes.review += minutesFor(review.question_id, { part: false });
    items.push({ bucket: 'review', subject_id: question.subject_id, ...tagged([question]) });
  }
  return { minutes, items };
}

/**
 * Today's plan across subjects.
 *
 * subjects: [{ subjectId, units, resolve(questionId, card?) → { parts, target } | null,
 *              examDate?, excluded?: string[] }]
 * cards: Examki queue cards ({ question_id, subject_id, due_at, last_review?, stability?, lapses? }).
 * doneMinutes: Examki work already done today (see workDone).
 * since: start of the student's day. When given, today's served work (todayWork) is charged to
 *   each bucket and to the per-point, topic and subject counts, so the shares and limits hold
 *   for the day rather than for one plan.
 * minutesFor(questionId, { part }): sizes today's work; defaults to the question's minutes.
 * onlySubject: plan from one subject only (a subject session). Its reviews and fresh questions
 *              share the same daily budget; other subjects' cards are left out, not unavailable.
 */
export function buildPlan({
  subjects = [], attempts = [], reviews = [], cards = [], questionsById, specIndex, learned = new Set(),
  now = Date.now(), dailyMinutes, extraMinutes = 0, doneMinutes = 0, seed = 'examki', seen = new Map(), onlySubject = null,
  since = null, minutesFor = null,
}) {
  const at = instant(now);
  if (!Number.isFinite(at)) throw new TypeError('The Examki planner needs a valid time.');
  const random = mulberry32(hashSeed(`${seed}|${new Date(at).toDateString()}`));
  const budget = normaliseDailyMinutes(dailyMinutes) + Math.max(0, Math.floor(Number(extraMinutes) || 0));
  const done = Math.max(0, Number(doneMinutes) || 0);
  const evidence = collectEvidence({ attempts, reviews, questionsById, now: at });
  const lastSeen = lastSeenByQuestion(evidence, cards);
  // Parts shown on this device (prerequisites of a review are not recorded on the server).
  for (const [id, time] of seen instanceof Map ? seen : []) {
    const value = instant(time);
    if (Number.isFinite(value) && !(lastSeen.get(id) >= value)) lastSeen.set(id, value);
  }
  const gapMs = MODEL.minGapHours * HOUR_MS;
  const rested = (id) => !(lastSeen.get(id) > at - gapMs);
  const cardIds = new Set(cards.map((card) => card?.question_id).filter(Boolean));
  const seenQuestions = new Set(evidence.map((item) => item.question_id));
  const shareCache = new Map();
  const sharesOf = (question) => {
    if (!shareCache.has(question.question_id)) shareCache.set(question.question_id, tagShares(question, specIndex));
    return shareCache.get(question.question_id);
  };

  const analyses = new Map();
  const pointStates = [];
  for (const subject of subjects) {
    if (!subject?.subjectId || !Array.isArray(subject.units)) continue;
    if (onlySubject && subject.subjectId !== onlySubject) continue;
    const examDays = daysToExam(subject.examDate, at);
    const horizonDays = examDays == null ? MODEL.horizonDays : clamp(examDays, 1, MODEL.maxHorizonDays);
    const urgency = examDays == null ? 1
      : 1 + (MODEL.urgencyMax - 1) * clamp((MODEL.urgencyWindowDays - examDays) / MODEL.urgencyWindowDays, 0, 1);
    const excluded = new Set(subject.excluded || []);
    const leaves = specIndex.subjectLeaves?.(subject.subjectId) || [];
    const textbookIds = new Set(subject.units.flatMap((unit) => Object.values(unit.textbook_requirements || {}).flatMap((entry) => entry?.ids || [])));
    const hasLearning = leaves.some((id) => learned.has(id)) || [...textbookIds].some((id) => learned.has(id));
    const allowed = (unit) => (!hasLearning || isUnlocked(unit, learned, specIndex))
      && !(excluded.size && needsExcluded(unit, excluded, specIndex));
    const eligible = new Set(subject.units.map((unit) => unit.question_id));
    const weights = examWeights(subject.units, specIndex, sharesOf);
    const { points } = analyseSubject({ subjectId: subject.subjectId, evidence, questionsById, specIndex, weights,
      now: at, horizonDays, urgency, sharesOf });
    analyses.set(subject.subjectId, { subject, weights, points, allowed, eligible, hasLearning, examDays, horizonDays, urgency });
    for (const state of points.values()) {
      if (state.servable && !(excluded.size && (excluded.has(state.id) || excluded.has(state.topic_id)))) pointStates.push(state);
    }
  }

  // A card follows the same gate as a fresh question: every part must be in the subject's
  // eligible units (tier and module route) and pass the covered and excluded topic rules.
  // Gated cards stay in the deck but are not served or forecast.
  const gatedCards = new Set();
  const passesGate = (analysis, questions) => questions.every((question) => question
    && analysis.eligible.has(question.question_id) && analysis.allowed(question));
  for (const card of cards) {
    const analysis = analyses.get(card?.subject_id);
    const target = questionsById.get(card?.question_id);
    if (analysis && target && !passesGate(analysis, [target])) gatedCards.add(card.question_id);
  }

  // Due reviews: ready when due and not seen in the last few hours.
  const reviewCandidates = [];
  const unavailableCards = [];
  let waitingCards = 0;
  const readyBySubject = new Map();
  for (const card of cards) {
    const due = instant(card?.due_at);
    if (!card?.question_id || !Number.isFinite(due) || due > at || gatedCards.has(card.question_id)) continue;
    if (onlySubject && card.subject_id !== onlySubject) continue;
    const analysis = analyses.get(card.subject_id);
    const selection = analysis ? analysis.subject.resolve?.(card.question_id, card) : null;
    if (!selection) {
      unavailableCards.push(card.question_id);
      continue;
    }
    if (!passesGate(analysis, selection.parts)) {
      gatedCards.add(card.question_id);
      continue;
    }
    if (!rested(card.question_id)) {
      waitingCards += 1;
      continue;
    }
    const { primary } = sharesOf(selection.target);
    const states = primary.map((id) => analysis.points.get(id)).filter(Boolean);
    const lead = states.sort((a, b) => b.score - a.score)[0];
    const stability = Number(card.stability);
    const lastReview = instant(card.last_review);
    const cardRetention = stability > 0 && Number.isFinite(lastReview)
      ? retrievability((at - lastReview) / DAY_MS, stability) : null;
    const overdueDays = (at - due) / DAY_MS;
    readyBySubject.set(card.subject_id, (readyBySubject.get(card.subject_id) || 0) + 1);
    // The point's need already measures forgetting; overdueness only breaks ties between cards.
    const overdue = 1 + MODEL.overdueWeight * (cardRetention == null ? Math.min(overdueDays / 14, 1) : 1 - cardRetention);
    const base = lead ? lead.score : MODEL.importanceMin * analysis.urgency;
    reviewCandidates.push({
      kind: 'review', bucket: 'review', subject_id: card.subject_id, question_id: card.question_id,
      point_id: lead?.id || null, topic_id: lead?.topic_id || null, card, selection,
      minutes: partsMinutes(selection), score: base * MODEL.cardBoost * overdue,
      reason: { kind: 'review', overdueDays, lapses: Number(card.lapses) || 0, state: lead || null },
    });
  }

  const remaining = budget - done;
  const result = {
    version: PLANNER_VERSION, generatedAt: new Date(at).toISOString(), budget, done, remaining: Math.max(0, remaining),
    items: [], points: pointStates, analyses, unavailableCards, waitingCards, lastSeen, gatedCards,
    readyReviews: reviewCandidates.length, readyBySubject, onlySubject: onlySubject || null, today: null,
  };
  if (remaining <= 0) return result;

  // Fresh-question candidates are points; their question is picked when they win.
  const pointCandidates = { weak: [], new: [] };
  for (const state of pointStates) {
    pointCandidates[state.attempts ? 'weak' : 'new'].push(state);
  }

  const chosen = [];
  const used = new Set();
  const perPoint = new Map();
  const perTopic = new Map();
  const perSubject = new Map();
  const tieBreak = new Map();
  const jitter = (key) => {
    if (!tieBreak.has(key)) tieBreak.set(key, random());
    return tieBreak.get(key);
  };
  const today = since == null ? null : todayWork({
    attempts, reviews, evidence, since, questionsById, sharesOf, specIndex,
    minutesFor: minutesFor || ((id) => (questionsById.has(id) ? minutesOf(questionsById.get(id)) : 1)),
  });
  result.today = today;
  for (const item of today?.items || []) {
    for (const id of item.points) perPoint.set(id, (perPoint.get(id) || 0) + 1);
    for (const id of item.topics) perTopic.set(id, (perTopic.get(id) || 0) + 1);
    perSubject.set(item.subject_id, (perSubject.get(item.subject_id) || 0) + 1);
  }
  const penalty = (pointId, topicId, subjectId) => MODEL.samePointPenalty ** (perPoint.get(pointId) || 0)
    * MODEL.sameTopicPenalty ** (perTopic.get(topicId) || 0)
    * MODEL.sameSubjectPenalty ** (perSubject.get(subjectId) || 0);

  /** The best servable question for a point that fits `maxMinutes`, or null. */
  function pickQuestion(state, maxMinutes = Infinity) {
    const analysis = analyses.get(state.subject_id);
    const target = targetDifficulty(state);
    const options = (analysis.weights.unitsByPoint.get(state.id) || []).filter((unit) => !used.has(unit.question_id)
      && !cardIds.has(unit.question_id) && rested(unit.question_id) && analysis.allowed(unit));
    // Unseen questions first (a fresh question tests the skill, not memory of a scheme), then the
    // difficulty that suits the student's record on this point, then newer papers.
    options.sort((a, b) => Number(seenQuestions.has(a.question_id)) - Number(seenQuestions.has(b.question_id))
      || Math.abs((DIFFICULTY_LEVEL[a.difficulty] ?? 1) - target) - Math.abs((DIFFICULTY_LEVEL[b.difficulty] ?? 1) - target)
      || Number(minutesOf(a) > maxMinutes) - Number(minutesOf(b) > maxMinutes)
      || (Number(b.year) || 0) - (Number(a.year) || 0)
      || jitter(`q:${a.question_id}`) - jitter(`q:${b.question_id}`));
    let resolved = 0;
    for (const unit of options) {
      if (resolved >= 25) break;
      const selection = analysis.subject.resolve?.(unit.question_id);
      resolved += 1;
      if (!selection || selection.parts.some((part) => used.has(part.question_id) || !rested(part.question_id))) continue;
      const minutes = partsMinutes(selection);
      if (minutes <= maxMinutes) return { unit, selection, minutes };
    }
    return null;
  }

  const taken = new Set();
  const exhausted = new Set();
  let spentTotal = 0;

  function take(item, key) {
    chosen.push(item);
    taken.add(key);
    for (const part of item.selection.parts) used.add(part.question_id);
    if (item.point_id) perPoint.set(item.point_id, (perPoint.get(item.point_id) || 0) + 1);
    if (item.topic_id) perTopic.set(item.topic_id, (perTopic.get(item.topic_id) || 0) + 1);
    perSubject.set(item.subject_id, (perSubject.get(item.subject_id) || 0) + 1);
    spentTotal += item.minutes;
  }

  function fill(buckets, allowance, { again = false } = {}) {
    const skipped = new Set();
    let spent = 0;
    while (chosen.length < MODEL.maxItems && spentTotal < remaining) {
      const left = allowance - spent;
      // The plan's first item may be longer than its allowance, but only from a bucket with time left.
      const first = chosen.length === 0 && allowance > 0;
      if (left <= 0 && !first) break;
      const limit = first ? Infinity : left + Math.max(3, allowance * MODEL.fitTolerance);
      let best = null;
      let bestScore = -Infinity;
      let bestTie = Infinity;
      for (const bucket of buckets) {
        const list = bucket === 'review' ? reviewCandidates : pointCandidates[bucket];
        for (const candidate of list) {
          const review = bucket === 'review';
          const key = review ? `q:${candidate.question_id}` : `p:${candidate.id}`;
          if (skipped.has(key) || exhausted.has(key) || (taken.has(key) && (review || !again))) continue;
          if (review && (used.has(candidate.question_id) || candidate.minutes > limit)) continue;
          const pointId = review ? candidate.point_id : candidate.id;
          if (pointId && (perPoint.get(pointId) || 0) >= MODEL.maxPerPoint) continue;
          const adjusted = candidate.score * penalty(pointId, candidate.topic_id, candidate.subject_id);
          // Equal scores: the longest-due review first, otherwise the day's seeded order.
          const tie = review ? instant(candidate.card.due_at) : jitter(key);
          if (adjusted > bestScore * (1 + 1e-12) || (adjusted >= bestScore * (1 - 1e-12) && tie < bestTie)) {
            best = { bucket, candidate, key };
            bestScore = adjusted;
            bestTie = tie;
          }
        }
      }
      if (!best) break;
      if (best.bucket === 'review') {
        take(best.candidate, best.key);
        spent += best.candidate.minutes;
        continue;
      }
      const state = best.candidate;
      const pick = pickQuestion(state, limit);
      if (!pick) {
        // Nothing fits what is left; if nothing fits at all, the point has no servable question today.
        (Number.isFinite(limit) && pickQuestion(state) ? skipped : exhausted).add(best.key);
        continue;
      }
      take({
        kind: best.bucket === 'new' ? 'new' : 'weak', bucket: best.bucket, subject_id: state.subject_id,
        question_id: pick.unit.question_id, point_id: state.id, topic_id: state.topic_id,
        selection: pick.selection, minutes: pick.minutes, score: state.score, card: null,
        reason: { kind: best.bucket === 'new' ? 'new' : state.status, state },
      }, best.key);
      spent += pick.minutes;
    }
    return spent;
  }

  // With today's work known, each bucket gets its share of the whole day less what it has
  // already used; otherwise its share of what is left.
  let carry = 0;
  for (const bucket of ['review', 'weak', 'new']) {
    if (spentTotal >= remaining || chosen.length >= MODEL.maxItems) break;
    const allowance = today
      ? Math.max(0, MODEL.quotas[bucket] * budget + carry - today.minutes[bucket])
      : MODEL.quotas[bucket] * remaining + carry;
    carry = Math.max(0, allowance - fill([bucket], allowance));
  }
  // Whatever time is left goes to the best remaining work of any kind; a point may now
  // appear a second time (heavily penalised) with a different question.
  if (spentTotal < remaining) fill(['review', 'weak', 'new'], remaining - spentTotal, { again: true });

  result.items = chosen;
  result.plannedMinutes = spentTotal;
  return result;
}

// ─────────────────────────── progress and forecast ───────────────────────────

/**
 * Examki work done since `since` (start of the student's day): Examki reviews and
 * practice attempts saved from an Examki plan. minutesFor(questionId) sizes each.
 */
export function workDone({ attempts = [], reviews = [], since, minutesFor = () => 1 }) {
  const start = instant(since);
  let minutes = 0;
  let items = 0;
  const groups = new Set();
  for (const attempt of Array.isArray(attempts) ? attempts : []) {
    if (attempt?.origin !== 'examki' || !hasValidMark(attempt) || !(instant(attempt.timestamp) >= start)) continue;
    minutes += minutesFor(attempt.question_id, { part: true });
    const group = attempt.group_attempt_id || attempt.attempt_id || `${attempt.question_id}|${attempt.timestamp}`;
    if (!groups.has(group)) {
      groups.add(group);
      items += 1;
    }
  }
  for (const review of Array.isArray(reviews) ? reviews : []) {
    if (!review?.question_id || !(instant(review.reviewed_at) >= start)) continue;
    minutes += minutesFor(review.question_id, { part: false });
    items += 1;
  }
  return { minutes: Math.round(minutes * 10) / 10, items };
}

/**
 * Consecutive local days with any Examki work (a review, or a practice attempt saved from a
 * plan), ending today or, if nothing is done yet today, yesterday. Feedback only: the planner
 * never reads it. Returns { days, today } where today says whether today already counts.
 */
export function studyStreak({ attempts = [], reviews = [], now = Date.now() }) {
  const dayKey = (time) => {
    const date = new Date(time);
    return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
  };
  const active = new Set();
  const at = instant(now);
  for (const attempt of Array.isArray(attempts) ? attempts : []) {
    const time = instant(attempt?.timestamp);
    if (attempt?.origin === 'examki' && hasValidMark(attempt) && Number.isFinite(time) && time <= at) active.add(dayKey(time));
  }
  for (const review of Array.isArray(reviews) ? reviews : []) {
    const time = instant(review?.reviewed_at);
    if (review?.question_id && Number.isFinite(time) && time <= at) active.add(dayKey(time));
  }
  const cursor = new Date(at);
  cursor.setHours(12, 0, 0, 0);
  const today = active.has(dayKey(cursor));
  if (!today) cursor.setDate(cursor.getDate() - 1);
  let days = 0;
  while (active.has(dayKey(cursor))) {
    days += 1;
    cursor.setDate(cursor.getDate() - 1);
  }
  return { days, today };
}

/**
 * Reviews due on each of the next `days` local days (index 0 = today, including overdue).
 * A question seen in the last few hours is shown when it becomes ready, not when it is due.
 * Exact for scheduled reviews only: future answers change later dates.
 */
export function dueForecast({ cards = [], lastSeen = new Map(), now = Date.now(), days = 14 }) {
  const at = instant(now);
  const start = new Date(at);
  start.setHours(0, 0, 0, 0);
  const boundaries = Array.from({ length: days + 1 }, (_, index) => {
    const day = new Date(start);
    day.setDate(start.getDate() + index);
    return day.getTime();
  });
  const counts = new Array(days).fill(0);
  let later = 0;
  for (const card of cards) {
    const due = instant(card?.due_at);
    if (!Number.isFinite(due)) continue;
    const ready = Math.max(due, (lastSeen.get(card.question_id) ?? -Infinity) + MODEL.minGapHours * HOUR_MS);
    if (ready < boundaries[1]) counts[0] += 1;
    else if (ready >= boundaries[days]) later += 1;
    else counts[boundaries.findIndex((boundary, index) => ready >= boundary && ready < boundaries[index + 1])] += 1;
  }
  return { days: boundaries.slice(0, days).map((time, index) => ({ date: new Date(time), count: counts[index] })), later };
}

/** Share of recent reviews passed, to compare with the target retention. */
export function reviewCalibration(reviews = [], { now = Date.now(), days = 30 } = {}) {
  const since = instant(now) - days * DAY_MS;
  const recent = (Array.isArray(reviews) ? reviews : []).filter((review) => instant(review?.reviewed_at) >= since);
  const passed = recent.filter((review) => review.rating === 'Good').length;
  return { reviews: recent.length, passed, rate: recent.length ? passed / recent.length : null };
}

// ─────────────────────────────── explanations ───────────────────────────────

const pct = (value) => `${Math.round(value * 100)}%`;

function ago(days) {
  if (days == null) return '';
  if (days < 1) return 'today';
  const whole = Math.floor(days);
  return whole === 1 ? 'yesterday' : `${whole} days ago`;
}

/** One plain sentence on why an item is in today's plan. */
export function describeReason(reason, { pointLabel = 'this topic' } = {}) {
  const state = reason?.state;
  const exam = state?.seriesTotal ? ` It came up in ${state.appearances} of ${state.seriesTotal} exam series.` : '';
  if (reason?.kind === 'review') {
    const days = Math.floor(reason.overdueDays || 0);
    const due = days >= 1 ? `It was due ${days === 1 ? 'yesterday' : `${days} days ago`}.` : 'It is due today.';
    const where = state ? ` You have ${pct(state.mastery)} of marks on ${pointLabel} so far.` : '';
    return `You dropped marks on this question before.${where} ${due}`;
  }
  if (reason?.kind === 'new') return `You have not practised ${pointLabel} yet.${exam}`;
  if (!state) return '';
  const record = `${pct(state.mastery)} of marks on ${pointLabel}, last practised ${ago(state.daysSince)}`;
  if (state.lossRate >= 0.5 && state.mastery >= 0.6) {
    return `You usually drop a mark or two on ${pointLabel} (${pct(state.lossRate)} of attempts): ${record}.${exam}`;
  }
  if (reason.kind === 'fading') return `${pointLabel} is fading: ${record}.${exam}`;
  if (reason.kind === 'solid') return `Keeping ${pointLabel} fresh: ${record}.${exam}`;
  return `Weak spot: ${record}.${exam}`;
}
