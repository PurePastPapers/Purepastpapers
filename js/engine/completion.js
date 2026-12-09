// The 100% page (owner request, 3 December 2026): of every official past paper question a
// student can practise, how many have they answered, and how many are at full marks, for
// each subject, topic and spec point, and what pace finishes them by the student's dates.
// Pure functions over the progress document and the loaded question banks: no DOM, no storage.
//
// Counting rules (kept in line with the Data Hub):
// - One unit per separately marked question part, from the same pool Practice offers.
// - "Answered" means the question has a valid mark (self, AI or teacher marked).
// - "Full" means its latest mark is full marks; "lost" means its latest mark is below full.
// - "Waiting" means an answer is saved but not marked yet; it is not answered until marked.
// - A question counts towards every spec point, topic and section of its primary spec points,
//   once per node.
// - A topic the student has marked "not in my course" removes every question that needs it
//   (any of its primary spec points sits in that topic), even one also tagged with a topic
//   they do take, because they will never sit it.

import { hasValidMark } from './analytics.js';

const DAY_MS = 86_400_000;

/** The units to count: one per separately marked part, each question once. */
export function completionUnits(entries) {
  const seen = new Set();
  const units = [];
  for (const entry of entries || []) {
    for (const question of entry.parts || [entry]) {
      if (!question?.question_id || seen.has(question.question_id)) continue;
      seen.add(question.question_id);
      units.push(question);
    }
  }
  return units;
}

// Year 12 content. Subjects whose questions carry a reviewed introduced_year use it (AS
// content is Year 12). Edexcel A-level History has no year tags, but its AS (8HI0) is
// Papers 1 and 2, so those papers count as Year 12. Other subjects have no Year 12 split.
const AS_PAPERS = { EDX_ALEVEL_HIST_9HI0: ['1', '2'] };

/** The Year 12 questions among a subject's units, or null when the subject has no split. */
export function yearTwelveUnits(units, { subjectId, paperCodeOf = () => '' } = {}) {
  if (units.some((unit) => [12, 13].includes(Number(unit.introduced_year)))) {
    return units.filter((unit) => Number(unit.introduced_year) === 12);
  }
  const papers = AS_PAPERS[subjectId];
  if (papers) return units.filter((unit) => papers.includes(String(paperCodeOf(unit) || '').charAt(0)));
  return null;
}

/** The next 1 June: a stand-in until the student saves their mock date. */
export function defaultMockDate(now = new Date()) {
  return `${now.getMonth() >= 5 ? now.getFullYear() + 1 : now.getFullYear()}-06-01`; // from June on, next year
}

/**
 * Per question: the latest valid mark and the first time it was marked. Saved, unmarked
 * answers are kept as a set of question ids.
 */
export function questionStates(attempts, savedIds = []) {
  const latest = new Map();
  const first = new Map();
  for (const attempt of attempts || []) {
    if (!hasValidMark(attempt)) continue;
    const current = latest.get(attempt.question_id);
    if (!current || attempt.timestamp >= current.timestamp) latest.set(attempt.question_id, attempt);
    const earliest = first.get(attempt.question_id);
    if (!earliest || attempt.timestamp < earliest) first.set(attempt.question_id, attempt.timestamp);
  }
  return { latest, first, saved: new Set(savedIds) };
}

/** 'full' | 'lost' | 'waiting' | 'new' */
export function statusOf(questionId, states) {
  const latest = states.latest.get(questionId);
  if (latest) return latest.marks_awarded >= latest.max_marks ? 'full' : 'lost';
  return states.saved.has(questionId) ? 'waiting' : 'new';
}

/** Does answering this question need a topic (or spec point) the student has excluded? */
export function needsExcluded(question, excluded, specIndex) {
  if (!excluded?.size) return false;
  return (question.primary_spec_points || []).some((tag) =>
    excluded.has(tag) || specIndex.lineage(tag).some((node) => excluded.has(node.id)));
}

const blank = () => ({ total: 0, answered: 0, full: 0, lost: 0, waiting: 0, new: 0 });

function add(entry, status) {
  entry.total += 1;
  entry[status] += 1;
  if (status === 'full' || status === 'lost') entry.answered += 1;
}

/** Adds counts together (for overall totals across subjects). */
export function sumCounts(list) {
  const sum = blank();
  for (const entry of list) for (const key of Object.keys(sum)) sum[key] += entry?.[key] || 0;
  return sum;
}

/** Share of the total, 0-100, or null when there is nothing to count. */
export const share = (part, total) => (total > 0 ? (100 * part) / total : null);

/**
 * One subject's completion.
 * @returns {{ totals, nodes: Map<string, object>, excludedCount: number, units: {question, status}[] }}
 */
export function subjectCompletion({ units, specIndex, states, excluded = [] }) {
  const skip = new Set(excluded);
  const totals = blank();
  const nodes = new Map();
  const counted = [];
  let excludedCount = 0;
  for (const question of units) {
    if (needsExcluded(question, skip, specIndex)) {
      excludedCount += 1;
      continue;
    }
    const status = statusOf(question.question_id, states);
    add(totals, status);
    const credited = new Set();
    for (const tag of question.primary_spec_points || []) {
      const lineage = specIndex.lineage(tag);
      if (!lineage.length) credited.add(tag);
      for (const node of lineage) credited.add(node.id);
    }
    for (const id of credited) {
      if (!nodes.has(id)) nodes.set(id, blank());
      add(nodes.get(id), status);
    }
    counted.push({ question, status });
  }
  return { totals, nodes, excludedCount, units: counted };
}

/**
 * When counted questions were first answered, and when the ones now at full marks were last
 * marked (their latest mark is the full one). Used for the recent pace.
 */
export function progressEvents(counted, states) {
  const answered = [];
  const full = [];
  for (const { question, status } of counted) {
    const first = states.first.get(question.question_id);
    if (first) answered.push(first);
    if (status === 'full') full.push(states.latest.get(question.question_id).timestamp);
  }
  return { answered, full };
}

// ── dates and pace ──

/** Whole calendar days (local time), so clock changes don't shift the count. */
const dayNumber = (date) => {
  const d = new Date(date);
  return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY_MS);
};

/** 'YYYY-MM-DD' → local midnight, or null. */
export function parseDay(value) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value || ''));
  if (!match) return null;
  const date = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
  return date.getMonth() === Number(match[2]) - 1 ? date : null;
}

const dayString = (date) => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

/**
 * Suggested dates, for a student who hasn't set their own: answer everything by the next
 * 1 September (the start of the next school year), and have everything at full marks by the
 * 1 May after that (before the summer exams). The page lets the student change both.
 */
export function defaultTargets(now = new Date()) {
  let year = now.getFullYear();
  if (dayNumber(new Date(year, 8, 1)) <= dayNumber(now)) year += 1;
  return { answeredBy: `${year}-09-01`, fullBy: `${year + 1}-05-01` };
}

/** The student's saved dates where valid, otherwise the suggestions. */
export function resolveTargets(saved, now = new Date()) {
  const fallback = defaultTargets(now);
  return {
    answeredBy: parseDay(saved?.answeredBy) ? saved.answeredBy : fallback.answeredBy,
    fullBy: parseDay(saved?.fullBy) ? saved.fullBy : fallback.fullBy,
  };
}

/**
 * What it takes to finish `remaining` questions by `target` ('YYYY-MM-DD', inclusive), and
 * how the recent pace compares. The recent pace counts events in the last `windowDays` days,
 * or since the first event if that is more recent, so a new start isn't averaged over weeks
 * that hadn't begun.
 *
 * Today's target is fixed for the day: what was left at the start of today divided by the
 * days left, today included. Doing questions today counts towards it (`doneToday`,
 * `moreToday`) instead of shrinking it; missing a day raises the next day's target.
 * status: 'done' | 'overdue' | 'no_pace' | 'on_track' | 'behind'
 */
export function pace({ remaining, target, events = [], now = new Date(), windowDays = 28 }) {
  const today = dayNumber(now);
  const end = parseDay(target);
  const daysLeft = end ? dayNumber(end) - today + 1 : null; // today counts as a day to work
  const days = events.map(dayNumber).filter((day) => day <= today);
  const firstDay = days.length ? Math.min(...days) : null;
  const span = firstDay === null ? windowDays : Math.max(1, Math.min(windowDays, today - firstDay + 1));
  const recent = days.filter((day) => day > today - span).length;
  const perDayRecent = recent / span;
  const doneToday = days.filter((day) => day === today).length;
  const leftAtStart = Math.max(0, remaining) + doneToday;
  const result = {
    remaining, target, daysLeft, recent, span, doneToday,
    recentPerWeek: perDayRecent * 7,
    perDay: null, perWeek: null, todayTarget: 0, moreToday: 0, projected: null, status: 'done',
  };
  if (remaining <= 0) return result;
  if (!end || daysLeft <= 0) return { ...result, status: 'overdue', todayTarget: leftAtStart, moreToday: remaining };
  result.perDay = remaining / daysLeft;
  result.perWeek = result.perDay * 7;
  result.todayTarget = Math.ceil(leftAtStart / daysLeft);
  result.moreToday = Math.max(0, result.todayTarget - doneToday);
  if (!recent) return { ...result, status: 'no_pace' };
  const daysNeeded = Math.ceil(remaining / perDayRecent);
  const projected = new Date(now);
  projected.setHours(0, 0, 0, 0);
  projected.setDate(projected.getDate() + daysNeeded - 1);
  result.projected = dayString(projected);
  result.status = dayNumber(projected) <= dayNumber(end) ? 'on_track' : 'behind';
  return result;
}

/** A calendar day number (from dayNumber) as 'YYYY-MM-DD'. */
export const dayKey = (day) => new Date(day * DAY_MS).toISOString().slice(0, 10);

/**
 * The "Road to 100%" plan for one goal (`total` questions by `target`), from the events
 * that count towards it (for example the times questions were first answered).
 * - The plan line runs straight from the first day of work (the first event, or today) to
 *   the goal date: `planBy(day)` is how many should be done by the end of that day.
 * - Today's target is what was left at the start of today divided by the days left, today
 *   included, as in pace(). Each earlier day's target was worked out the same way that day.
 * - `ahead` compares what is done with what the plan wanted by the end of yesterday, so a
 *   morning is never counted as behind.
 * - `projection` carries the last seven days' pace forward a week, for a dotted line.
 */
export function roadPlan({ total, events = [], target, now = new Date(), projectionDays = 7 }) {
  const today = dayNumber(now);
  const goal = parseDay(target);
  const end = goal ? dayNumber(goal) : today;
  const days = events.map(dayNumber).filter((day) => day <= today).sort((a, b) => a - b);
  const start = days.length ? Math.min(days[0], today) : today;
  const doneBy = (day) => {
    let count = 0;
    for (const value of days) {
      if (value > day) break;
      count += 1;
    }
    return count;
  };
  const targetFor = (day) => {
    const left = Math.max(0, total - doneBy(day - 1));
    const daysLeft = end - day + 1;
    return daysLeft > 0 ? Math.ceil(left / daysLeft) : left;
  };
  const length = Math.max(1, end - start + 1);
  const planBy = (day) => Math.min(total, Math.max(0, (total * (day - start + 1)) / length));
  const done = days.length;
  const doneToday = done - doneBy(today - 1);
  const targetToday = targetFor(today);
  const planned = today > start ? planBy(today - 1) : 0;
  const weekStart = today - ((new Date(now).getDay() + 6) % 7); // Monday
  const sinceMonday = done - doneBy(weekStart - 1);
  const lastWeek = done - doneBy(today - 7);
  const ahead = Math.round(done - planned);
  const points = [];
  for (let day = start; day <= today; day += 1) points.push({ day, done: doneBy(day) });
  const reach = Math.max(0, Math.min(projectionDays, end - today));
  return {
    total, done, doneToday, targetToday,
    moreToday: Math.max(0, targetToday - doneToday),
    left: Math.max(0, total - done),
    daysLeft: end - today + 1,
    start, end, today, planned, ahead, points, planBy, targetFor,
    lastDays: [today - 2, today - 1, today].map((day) => ({ day, done: doneBy(day) - doneBy(day - 1), target: targetFor(day) })),
    weekAverage: sinceMonday / (today - weekStart + 1),
    projection: { day: today + reach, done: Math.min(total, done + (lastWeek / 7) * reach) },
  };
}

// ── the market view (owner request, 9 Dec 2026): the Road to 100% drawn like a stock ──

export const LEVEL_STEP = 4; // the big goal in 4% levels
const STREAK_LEVELS = [3, 7, 14, 30, 60, 100, 200, 365];

/**
 * Everything the stock-market card shows, from a roadPlan: each day's answers against
 * that day's target (green = target beaten, red = missed; today stays "open" until its
 * target is met), the 7-day average, runs of green days, the best day, weekly mini goals
 * and the 4% levels of the big goal with a projection at the last 7 days' pace.
 */
export function marketView(plan, { now = new Date() } = {}) {
  const { start, today, total } = plan;
  const doneAt = (day) => (day < start ? 0 : plan.points[Math.min(day, today) - start]?.done ?? 0);
  const days = plan.points.map((point) => {
    const that = point.done - doneAt(point.day - 1);
    const target = plan.targetFor(point.day);
    const isToday = point.day === today;
    const state = that >= target && (target > 0 || that > 0) ? 'up' : isToday ? 'open' : 'down';
    return { day: point.day, that, target, total: point.done, state, plan: plan.planBy(point.day) };
  });
  days.forEach((day, index) => {
    const window = days.slice(Math.max(0, index - 6), index + 1);
    day.average = window.reduce((sum, item) => sum + item.that, 0) / window.length;
  });
  // A run of green days: up to today if today's target is met, otherwise up to yesterday.
  let run = 0;
  for (let index = days.length - 1; index >= 0; index -= 1) {
    if (days[index].state === 'open') continue;
    if (days[index].state !== 'up') break;
    run += 1;
  }
  const closed = days.filter((day) => day.state !== 'open');
  const green = closed.filter((day) => day.state === 'up').length;
  const best = days.reduce((top, day) => (day.that > (top?.that ?? 0) ? day : top), null);
  const sumDays = (from, to) => doneAt(to) - doneAt(from - 1);
  const last7 = sumDays(today - 6, today) / 7;
  const prev7 = sumDays(today - 13, today - 7) / 7;
  const historyDays = today - start + 1;

  // Weekly mini goals, Monday to Sunday.
  const weekStart = today - ((new Date(now).getDay() + 6) % 7);
  const thisWeek = sumDays(weekStart, today);
  const lastWeek = weekStart > start ? sumDays(weekStart - 7, weekStart - 1) : 0;
  const fullWeeks = Math.max(0, Math.min(4, Math.floor((weekStart - start) / 7)));
  const weekAverage = fullWeeks ? sumDays(weekStart - 7 * fullWeeks, weekStart - 1) / fullWeeks : 0;
  const neededWeek = Math.ceil(plan.targetToday * 7);
  // Growth is measured against the 4-week average, so the goal stays winnable as the total grows.
  const growthTarget = Math.max(1, weekAverage > 0 ? Math.ceil(weekAverage * 1.2) : neededWeek);
  const streakTarget = STREAK_LEVELS.find((level) => level > run) ?? run + 100;
  const streakCleared = [...STREAK_LEVELS].reverse().find((level) => level <= run) ?? 0;

  // The big goal in 4% levels.
  const percent = total ? (100 * plan.done) / total : 0;
  const nextLevel = Math.min(100, (Math.floor(percent / LEVEL_STEP) + 1) * LEVEL_STEP);
  const neededFor = (level) => Math.ceil((level * total) / 100);
  const perDay = last7;
  const crossed = [];
  for (let level = LEVEL_STEP; level <= percent + 1e-9 && level <= 100; level += LEVEL_STEP) {
    const day = days.find((item) => item.total >= neededFor(level));
    if (day) crossed.push({ level, day: day.day });
  }
  const upcoming = [];
  for (let level = nextLevel; level <= 100 && upcoming.length < 3 && percent < 100; level += LEVEL_STEP) {
    const left = neededFor(level) - plan.done;
    upcoming.push({ level, left, day: perDay > 0 ? today + Math.ceil(left / perDay) : null });
  }
  return {
    days, run, green, closedDays: closed.length, best, last7, prev7, historyDays, percent,
    trend: historyDays < 8 ? 'new' : last7 > prev7 * 1.05 ? 'up' : last7 < prev7 * 0.95 ? 'down' : 'flat',
    goals: {
      // Growth of the total since Monday, like a share price's week so far.
      growth: { target: growthTarget, done: thisWeek, average: weekAverage, weeks: fullWeeks, totalGrowth: plan.done - thisWeek > 0 ? thisWeek / (plan.done - thisWeek) : null, hit: thisWeek >= growthTarget },
      streak: { run, target: streakTarget, cleared: streakCleared, hit: run >= 7 },
      week: { done: thisWeek, last: lastWeek, hit: lastWeek > 0 && thisWeek > lastWeek },
      level: { level: nextLevel, needed: neededFor(nextLevel), left: Math.max(0, neededFor(nextLevel) - plan.done), days: perDay > 0 ? Math.ceil(Math.max(0, neededFor(nextLevel) - plan.done) / perDay) : null, hit: percent >= 100 },
    },
    levels: { step: LEVEL_STEP, crossed, upcoming, perDayPercent: total ? (100 * perDay) / total : 0 },
  };
}

/** The next 10% step for a subject: how many more answered questions reach it. */
export function nextMilestone(answered, total, step = 10) {
  if (!total || answered >= total) return null;
  const done = (100 * answered) / total;
  const percent = Math.min(100, (Math.floor(done / step) + 1) * step);
  return { percent, more: Math.ceil((percent * total) / 100) - answered };
}

// ── text for a planning assistant ──

// Rounded down, like the page: 99.6% is not 100% yet.
const pct = (part, total) => (total > 0 ? `${Math.floor((100 * part) / total)}%` : 'n/a');
const countLine = (c) => `answered ${c.answered}/${c.total} (${pct(c.answered, c.total)}), full marks ${c.full}/${c.total} (${pct(c.full, c.total)})${c.waiting ? `, waiting to mark ${c.waiting}` : ''}`;
const nodeLine = (label, c) => `${label}: ${c.answered}/${c.total} answered, ${c.full} full${c.waiting ? `, ${c.waiting} waiting` : ''}`;

function paceLine(label, p, fmt) {
  if (p.status === 'done') return `${label}: done.`;
  if (p.status === 'overdue') return `${label}: the date has passed with ${p.remaining} left.`;
  const need = `${p.remaining} left, ${p.daysLeft} days, need ${p.perDay.toFixed(1)} a day (${Math.ceil(p.perWeek)} a week); today: target ${p.todayTarget}, done ${p.doneToday}, ${p.moreToday} more`;
  if (p.status === 'no_pace') return `${label}: ${need}; no progress in the last ${p.span} days.`;
  return `${label}: ${need}; recent pace ${p.recentPerWeek.toFixed(1)} a week, projected finish ${fmt(p.projected)} (${p.status === 'on_track' ? 'on track' : 'behind'}).`;
}

/**
 * Plain text of the whole page for a planning assistant (the revision diary): goal dates,
 * overall counts, pace, and every subject's topics and spec points.
 * subjects: [{ name, totals, excluded: string[], topics: [{label, counts}], points: [{label, counts}] }]
 */
export function completionText({ asOf, targets, overall, answeredPace, fullPace, subjects, fmt = (day) => day, yearTwelve = false }) {
  const what = yearTwelve ? 'Year 12 past paper question' : 'past paper question';
  const out = [
    yearTwelve ? '# PurePastPapers 100% progress: Year 12 content only (for my Year 12 mocks)' : '# PurePastPapers 100% progress',
    `As of ${asOf}. Goal: answer every ${what} by ${fmt(targets.answeredBy)}, then have every one at full marks by ${fmt(targets.fullBy)}.`,
    'A question is answered once it has a mark (self, AI or teacher). Full means its latest mark is full marks. Waiting means answered but not marked yet. Each separately marked part counts as one question.',
    '',
    `Overall: ${countLine(overall)}.`,
    paceLine(`Answer everything by ${fmt(targets.answeredBy)}`, answeredPace, fmt),
    paceLine(`Everything at full marks by ${fmt(targets.fullBy)}`, fullPace, fmt),
  ];
  for (const subject of subjects) {
    out.push('', `## ${subject.name}`, `${countLine(subject.totals)}.`);
    if (subject.excluded.length) out.push(`Not in my course (not counted): ${subject.excluded.join('; ')}.`);
    out.push('Topics:');
    for (const topic of subject.topics) out.push(`- ${nodeLine(topic.label, topic.counts)}`);
    out.push('Spec points:');
    for (const point of subject.points) out.push(`- ${nodeLine(point.label, point.counts)}`);
  }
  return `${out.join('\n')}\n`;
}
