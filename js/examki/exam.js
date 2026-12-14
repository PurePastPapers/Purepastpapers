// Examki exam dates: how a pupil's first exam in a subject shapes when a question comes back.
//
// Plain FSRS knows nothing about a deadline, so a question answered well a few times is pushed
// months out, past the exam. Once a subject has an exam date, every due date is pulled in so that
//
//   1. the next review is never later than half the time left to the exam, so a question that
//      keeps going well is seen at roughly 1/2, 1/4, 1/8 ... of the time left (never closer than
//      MIN_GAP_DAYS to the previous review), and
//   2. the last review is never later than LAST_REVIEW_BEFORE_EXAM_MS before the exam starts,
//      and a step that would leave less than MIN_GAP_DAYS before that slot goes straight to it.
//
// FSRS still decides everything shorter than that (a miss still comes back in minutes, a fresh
// question in a day). The date only ever shortens a due time. It never moves one later, never
// touches a card's FSRS memory state, and stops applying once the exam day arrives.
//
// Pure: no DOM, storage or network. The Edge Function, the page and the SQL in
// 20261214120000_examki_exam_dates.sql all use the same two numbers.

export const DAY_MS = 86_400_000;
/** The last review is due no later than this long before the exam day starts (UTC). */
export const LAST_REVIEW_BEFORE_EXAM_MS = 12 * 3_600_000;
/** Reviews are not pulled closer together than this, except to land before the deadline. */
export const MIN_GAP_DAYS = 2;
/** An exam date can be set up to this far ahead. */
export const MAX_EXAM_HORIZON_DAYS = 1100;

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
  const time = Date.UTC(year, month - 1, day);
  const check = new Date(time);
  return check.getUTCFullYear() === year && check.getUTCMonth() === month - 1 && check.getUTCDate() === day;
}

/** The moment the exam day starts (00:00 UTC), or null when there is no exam date. */
export function examDeadline(examOn) {
  if (examOn == null) return null;
  if (!isExamDate(examOn)) throw new RangeError('An Examki exam date must be a real date written YYYY-MM-DD.');
  const [year, month, day] = examOn.split('-').map(Number);
  return Date.UTC(year, month - 1, day);
}

/**
 * Pull a due time in for the exam. `due` is what FSRS chose, `reviewedAt` is when the review
 * happened. Returns a Date that is never later than `due` and always after `reviewedAt`.
 * Unchanged when there is no exam date, when the exam has started, or when it is too close for a
 * later review to fit before it.
 */
export function shapeDueForExam({ due, reviewedAt, examOn }) {
  const dueAt = instant(due);
  const deadline = examDeadline(examOn);
  if (deadline == null) return new Date(dueAt);
  const reviewed = instant(reviewedAt);
  const latest = deadline - LAST_REVIEW_BEFORE_EXAM_MS;
  if (reviewed >= latest) return new Date(dueAt);
  const gap = Math.max(MIN_GAP_DAYS * DAY_MS, (deadline - reviewed) / 2);
  let step = reviewed + gap;
  // If another normal step would squeeze the final review in too close behind this one, go
  // straight to the final slot instead of seeing the question twice in one evening.
  if (latest - step < MIN_GAP_DAYS * DAY_MS) step = latest;
  return new Date(Math.min(dueAt, step, latest));
}

/**
 * Whole calendar days from the pupil's today (their local date) to the exam day. 0 is today,
 * negative is past. null with no exam date.
 */
export function daysUntilExam(examOn, now = Date.now()) {
  if (examOn == null) return null;
  const deadline = examDeadline(examOn);
  const today = new Date(instant(now));
  return Math.round((deadline - Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())) / DAY_MS);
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
