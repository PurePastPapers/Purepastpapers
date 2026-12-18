// Examki exam dates: how a pupil's upcoming tests shape when a question comes back.
//
// Plain FSRS knows nothing about a deadline, so a question answered well a few times is pushed
// months out, past the exam. A pupil can give each subject several dates: a topic test, a mock or
// the real exam. For a review, Examki aims at the next date that is close enough to count (see
// EXAM_KINDS) and pulls the due time in so that
//
//   1. the next review is never later than half the time left to that date, so a question that
//      keeps going well is seen at roughly 1/2, 1/4, 1/8 ... of the time left (never closer than
//      MIN_GAP_DAYS to the previous review), and
//   2. the last review is never later than LAST_REVIEW_BEFORE_EXAM_MS before the day starts,
//      and a step that would leave less than MIN_GAP_DAYS before that slot goes straight to it.
//
// FSRS still decides everything shorter than that (a miss still returns in minutes, a fresh
// question in a day). A date only ever shortens a due time. It never moves one later, never
// touches a card's FSRS memory state, and stops applying once its day arrives, when the next
// date takes over.
//
// A card belongs to a subject, not a topic, so a topic test pulls in the whole subject. To keep
// that from distorting the schedule weeks early, each kind only counts inside a lead window.
//
// Pure: no DOM, storage or network. The Edge Function, the page and the SQL in
// 20261214120000_examki_exam_dates.sql all use the same rules.

export const DAY_MS = 86_400_000;
/** The last review is due no later than this long before the day starts (00:00 UTC). */
export const LAST_REVIEW_BEFORE_EXAM_MS = 12 * 3_600_000;
/** Reviews are not pulled closer together than this, except to land before the deadline. */
export const MIN_GAP_DAYS = 2;
/** A date can be set up to this far ahead. */
export const MAX_EXAM_HORIZON_DAYS = 1100;
/** Dates per subject, and in all. */
export const MAX_DATES_PER_SUBJECT = 10;
export const MAX_DATES_IN_ALL = 60;

/**
 * What a pupil can add. `windowDays` is how far ahead the date starts to count: a topic test is
 * ignored until it is under two weeks away, a mock until it is under six, the real exam always.
 */
export const EXAM_KINDS = Object.freeze({
  test: Object.freeze({ label: 'Topic test', windowDays: 14 }),
  mock: Object.freeze({ label: 'Mock', windowDays: 42 }),
  exam: Object.freeze({ label: 'Exam', windowDays: null }),
});

const datePattern = /^(\d{4})-(\d{2})-(\d{2})$/;

function instant(value) {
  const time = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' ? Date.parse(value) : NaN;
  if (!Number.isFinite(time)) throw new TypeError('Examki requires a valid timestamp.');
  return time;
}

/** True for a real calendar date written YYYY-MM-DD. */
export function isExamDate(value) {
  if (typeof value !== 'string') return false;
  const match = datePattern.exec(value);
  if (!match) return false;
  const [, year, month, day] = match.map(Number);
  const check = new Date(Date.UTC(year, month - 1, day));
  return check.getUTCFullYear() === year && check.getUTCMonth() === month - 1 && check.getUTCDate() === day;
}

export const isExamKind = (value) => typeof value === 'string' && Object.hasOwn(EXAM_KINDS, value);

/** The moment the day starts (00:00 UTC), or null when there is no date. */
export function examDeadline(examOn) {
  if (examOn == null) return null;
  if (!isExamDate(examOn)) throw new RangeError('An Examki exam date must be a real date written YYYY-MM-DD.');
  const [year, month, day] = examOn.split('-').map(Number);
  return Date.UTC(year, month - 1, day);
}

/**
 * The date a review at `reviewedAt` aims at: the earliest of `exams` (`{ exam_on, kind }`) that
 * still has room for a review before it and is inside its lead window. null when none counts.
 */
export function examTarget(exams, reviewedAt) {
  if (!Array.isArray(exams) || !exams.length) return null;
  const reviewed = instant(reviewedAt);
  let best = null;
  for (const entry of exams) {
    const kind = entry?.kind ?? 'exam';
    if (!isExamKind(kind)) throw new RangeError('Unknown Examki date kind.');
    const deadline = examDeadline(entry?.exam_on);
    if (deadline == null || reviewed >= deadline - LAST_REVIEW_BEFORE_EXAM_MS) continue;
    const windowDays = EXAM_KINDS[kind].windowDays;
    if (windowDays != null && deadline - reviewed > windowDays * DAY_MS) continue;
    if (!best || deadline < best.deadline) best = { deadline, examOn: entry.exam_on };
  }
  return best?.examOn ?? null;
}

/**
 * Pull a due time in for the dates. `due` is what FSRS chose, `reviewedAt` is when the review
 * happened. Returns a Date that is never later than `due` and always after `reviewedAt`.
 * Unchanged when no date counts for this review.
 */
export function shapeDueForExam({ due, reviewedAt, exams }) {
  const dueAt = instant(due);
  const target = examTarget(exams, reviewedAt);
  if (target == null) return new Date(dueAt);
  const reviewed = instant(reviewedAt);
  const deadline = examDeadline(target);
  const latest = deadline - LAST_REVIEW_BEFORE_EXAM_MS;
  const gap = Math.max(MIN_GAP_DAYS * DAY_MS, (deadline - reviewed) / 2);
  let step = reviewed + gap;
  // If another normal step would squeeze the final review in too close behind this one, go
  // straight to the final slot instead of seeing the question twice in one evening.
  if (latest - step < MIN_GAP_DAYS * DAY_MS) step = latest;
  return new Date(Math.min(dueAt, step, latest));
}

/**
 * Whole calendar days from the pupil's today (their local date) to a date. 0 is today,
 * negative is past. null with no date.
 */
export function daysUntilExam(examOn, now = Date.now()) {
  if (examOn == null) return null;
  const deadline = examDeadline(examOn);
  const today = new Date(instant(now));
  return Math.round((deadline - Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())) / DAY_MS);
}

/** The next date still to come (today counts), for display: `{ exam_on, kind, days }` or null. */
export function nextExam(exams, now = Date.now()) {
  let best = null;
  for (const entry of Array.isArray(exams) ? exams : []) {
    if (!isExamDate(entry?.exam_on)) continue;
    const days = daysUntilExam(entry.exam_on, now);
    if (days >= 0 && (!best || days < best.days)) {
      best = { exam_on: entry.exam_on, kind: isExamKind(entry.kind) ? entry.kind : 'exam', days };
    }
  }
  return best;
}

/** Today's local date as YYYY-MM-DD, for the date input's minimum. */
export function localDateString(now = Date.now()) {
  const date = new Date(instant(now));
  const pad = (value) => String(value).padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

/** A date input value the server will accept: a real date from today to the horizon. */
export function validExamChoice(value, now = Date.now()) {
  if (!isExamDate(value)) return false;
  const days = daysUntilExam(value, now);
  return days >= 0 && days <= MAX_EXAM_HORIZON_DAYS;
}

/**
 * Check one subject's list before it is saved. Returns a message for the pupil, or null when it
 * is fine. Each entry is `{ exam_on, kind }`.
 */
export function examListProblem(list, now = Date.now()) {
  if (list.length > MAX_DATES_PER_SUBJECT) return `Keep it to ${MAX_DATES_PER_SUBJECT} dates for a subject.`;
  const seen = new Set();
  for (const { exam_on, kind } of list) {
    if (!validExamChoice(exam_on, now)) return 'Choose a date from today onwards.';
    if (!isExamKind(kind)) return 'Choose what each date is for.';
    if (seen.has(exam_on)) return 'Each date can only be added once for a subject.';
    seen.add(exam_on);
  }
  return null;
}
