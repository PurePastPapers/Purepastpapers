// Customisable Timed Test builder (PRD 4.3). Given an already-filtered pool of
// questions, picks a set whose estimated time adds up to the requested length,
// spread across topics, at the requested difficulty (or a balanced mix).
//
// Deterministic for a given seed, so "Shuffle" = new seed and a test can be rebuilt.

import { MIXED_RATIO, RAG } from '../config/app.config.js';
import { mulberry32, sum } from '../core/utils.js';

const DIFFICULTY_ORDER = { easy: 0, medium: 1, hard: 2, extra_hard: 3 };
// Fractional question estimates can add up a few machine rounding units past the budget.
const TIME_PRECISION = 1e9;
const stableMinutes = minutes => Math.round(minutes * TIME_PRECISION) / TIME_PRECISION;

export const minutesOf = (question) => question.estimated_minutes || Math.max(1, Math.round((question.marks || 1) * 1.2));
const partsOf = (question) => question.part_ids || [question.question_id];

/**
 * @param {object[]} pool  questions that already passed the filter engine
 * @param {object} options
 *   minutes         target length of the test
 *   difficulty      'mixed' | 'easy' | 'medium' | 'hard' | 'extra_hard'
 *   seed            integer
 *   latestAttempts  Map(question_id → attempt) to favour unseen questions
 *   preferUnseen    de-prioritise questions already answered well (default true)
 *   prioritiseWeak  put questions previously scored below green first (default false)
 *   topicOf         (question) → key used to spread the test across topics
 *   marks           when set, fill to this many marks instead of `minutes` of work
 *   pinned          questions that must stay in the test (kept through a shuffle)
 */
export function buildTest(pool, options) {
  const {
    minutes,
    difficulty = 'mixed',
    seed = 1,
    latestAttempts = new Map(),
    preferUnseen = true,
    prioritiseWeak = false,
    ratio = MIXED_RATIO,
    topicOf = (question) => question.primary_spec_points?.[0] ?? '',
    trials = 60,
    marks = null,
    pinned = [],
  } = options;

  const byMarks = Number(marks) > 0;
  const costOf = byMarks ? (question) => question.marks || 1 : minutesOf;
  const budget = byMarks ? Number(marks) : minutes;
  const pinnedParts = new Set(pinned.flatMap(partsOf));
  const allowed = difficulty === 'mixed' ? Object.keys(ratio) : [difficulty];
  const candidates = pool.filter((question) => allowed.includes(question.difficulty)
    && !partsOf(question).some((id) => pinnedParts.has(id)));
  const branchMinutes = new Map();
  const availableMinutes = sum(candidates, (question) => {
    const root = question.linked_group?.root_id;
    if (!root) return minutesOf(question);
    const previous = branchMinutes.get(root) || 0;
    const maximum = Math.max(previous, minutesOf(question));
    branchMinutes.set(root, maximum);
    return maximum - previous;
  });
  const tolerance = Math.max(2, Math.round(budget * 0.06));

  const priorities = new Map(candidates.map((question) => [question.question_id, questionPriority(question)]));
  const priority = (question) => priorities.get(question.question_id);

  function questionPriority(question) {
    const ids = question.part_ids || [question.question_id];
    const attempts = ids.map((id) => latestAttempts.get(id));
    if (attempts.some((attempt) => !attempt)) return 0; // unseen or incomplete linked question
    const maxMarks = sum(attempts, (attempt) => attempt.max_marks);
    const score = maxMarks > 0 ? (sum(attempts, (attempt) => attempt.marks_awarded) / maxMarks) * 100 : 0;
    const weak = score < RAG.green;
    if (prioritiseWeak && weak) return -1;
    if (!preferUnseen) return 0;
    return weak ? 1 : 2.5;
  }

  let best = null;
  for (let trial = 0; trial < trials && candidates.length; trial++) {
    const random = mulberry32((seed + trial * 7919) >>> 0);
    const attempt = assemble({ candidates, budget, costOf, pinned, mixed: difficulty === 'mixed', ratio, random, priority, topicOf });
    if (!best || attempt.score < best.score) best = attempt;
  }

  const chosen = best?.questions || [...pinned];
  // An essay can take longer than the smallest duration setting. Offer the
  // shortest matching question and give the student enough time to answer it.
  const oversized = !chosen.length && candidates.reduce((shortest, question) =>
    !shortest || costOf(question) < costOf(shortest) ? question : shortest, null);
  const questions = (oversized ? [oversized] : chosen).sort(
    (a, b) =>
      DIFFICULTY_ORDER[a.difficulty] - DIFFICULTY_ORDER[b.difficulty] ||
      a.marks - b.marks ||
      a.question_id.localeCompare(b.question_id),
  );
  const totalMinutes = stableMinutes(sum(questions, minutesOf));
  const totalMarks = sum(questions, (question) => question.marks);
  // A marks target has no clock of its own: give the time the questions need, to the next 5 minutes.
  const clock = byMarks ? Math.max(5, Math.ceil(totalMinutes / 5) * 5)
    : oversized || totalMinutes > minutes ? Math.ceil(totalMinutes) : minutes;
  const mix = {};
  for (const question of questions) mix[question.difficulty] = (mix[question.difficulty] || 0) + 1;

  return {
    questions,
    question_ids: questions.map((question) => question.question_id),
    total_minutes: totalMinutes,
    total_marks: totalMarks,
    target_minutes: minutes,
    target_marks: byMarks ? Number(marks) : null,
    time_limit_minutes: clock,
    available_minutes: stableMinutes(availableMinutes),
    candidate_count: candidates.length,
    // true when the pool simply does not hold enough matching questions to fill the time
    short: (byMarks ? totalMarks : totalMinutes) < budget - tolerance,
    mix,
    seed,
  };
}

function assemble({ candidates, budget, costOf, pinned, mixed, ratio, random, priority, topicOf }) {
  const chosen = [...pinned];
  const used = new Set(pinned.map((question) => question.question_id));
  const usedParts = new Set(pinned.flatMap(partsOf));
  const perTopic = new Map();
  for (const question of pinned) perTopic.set(topicOf(question), (perTopic.get(topicOf(question)) || 0) + 1);
  let total = sum(pinned, costOf);
  let staleness = 0;

  // Repeatedly take the best-ranked question that still fits the remaining budget.
  const fill = (bucket, budget) => {
    let remaining = budget;
    for (;;) {
      let pick = null;
      let pickWeight = Infinity;
      for (const question of bucket) {
        if (used.has(question.question_id) || costOf(question) > remaining + 1 / TIME_PRECISION
          || partsOf(question).some((id) => usedParts.has(id))) continue;
        const weight = priority(question) + random() + 0.75 * (perTopic.get(topicOf(question)) || 0);
        if (weight < pickWeight) {
          pickWeight = weight;
          pick = question;
        }
      }
      if (!pick) return;
      used.add(pick.question_id);
      for (const id of partsOf(pick)) usedParts.add(id);
      chosen.push(pick);
      remaining -= costOf(pick);
      total += costOf(pick);
      perTopic.set(topicOf(pick), (perTopic.get(topicOf(pick)) || 0) + 1);
      staleness += Math.max(0, priority(pick));
    }
  };

  if (mixed) {
    for (const [level, share] of Object.entries(ratio)) {
      const pinnedCost = sum(pinned.filter((question) => question.difficulty === level), costOf);
      fill(candidates.filter((question) => question.difficulty === level), Math.max(0, budget * share - pinnedCost));
    }
  }
  // Top up with anything that still fits. Never past the target: the clock is set to the
  // target, so a test must not hold more work than the time it gives (one question too long
  // for the shortest setting is handled separately in buildTest, with a longer clock).
  fill(candidates, budget - total);

  const repeats = sum([...perTopic.values()], (count) => Math.max(0, count - 1));
  return { questions: chosen, score: Math.abs(budget - total) + repeats * 0.15 + staleness * 0.2 };
}

/**
 * A question to put in place of `question`: same topic and difficulty and close in time
 * where possible, never one already in the test or sharing a part with it.
 * Returns null when nothing else in `pool` fits.
 */
export function findSwap(pool, question, { inTest = [], topicOf = () => '', random = Math.random } = {}) {
  const taken = new Set(inTest.filter((other) => other.question_id !== question.question_id).flatMap(partsOf));
  for (const id of partsOf(question)) taken.add(id);
  const scored = pool
    .filter((other) => !partsOf(other).some((id) => taken.has(id)))
    .map((other) => ({
      other,
      score: (topicOf(other) === topicOf(question) ? 0 : 10)
        + 4 * Math.abs((DIFFICULTY_ORDER[other.difficulty] ?? 1) - (DIFFICULTY_ORDER[question.difficulty] ?? 1))
        + Math.abs(minutesOf(other) - minutesOf(question)) / 2,
    }))
    .sort((a, b) => a.score - b.score);
  if (!scored.length) return null;
  // Pick among the closest few, so pressing Swap again gives a different question.
  const close = scored.filter((entry) => entry.score <= scored[0].score + 1).slice(0, 5);
  return close[Math.floor(random() * close.length)].other;
}

/** Orders a test: easiest first, hardest first, grouped by topic, or by source paper. */
export function orderTest(questions, order, { topicOf = () => '', paperOf = () => '' } = {}) {
  const byDifficulty = (a, b) => (DIFFICULTY_ORDER[a.difficulty] ?? 1) - (DIFFICULTY_ORDER[b.difficulty] ?? 1);
  const tie = (a, b) => (a.marks || 0) - (b.marks || 0) || a.question_id.localeCompare(b.question_id);
  const sorters = {
    easy: (a, b) => byDifficulty(a, b) || tie(a, b),
    hard: (a, b) => byDifficulty(b, a) || (b.marks || 0) - (a.marks || 0) || a.question_id.localeCompare(b.question_id),
    topic: (a, b) => String(topicOf(a)).localeCompare(String(topicOf(b))) || byDifficulty(a, b) || tie(a, b),
    paper: (a, b) => String(paperOf(a)).localeCompare(String(paperOf(b))) || a.question_id.localeCompare(b.question_id, undefined, { numeric: true }),
  };
  return sorters[order] ? [...questions].sort(sorters[order]) : [...questions];
}
