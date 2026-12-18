import {
  createEmptyCard,
  FSRSVersion,
  fsrs,
  generatorParameters,
  Rating,
  State,
} from '../flashcards/vendor/ts-fsrs-5.2.3.mjs';
import { DAY_MS, shapeDueForExam } from './exam.js';
import { passesMarks } from './pass.js';

export const SCHEDULER_VERSION = `ts-fsrs@5.2.3/${FSRSVersion}`;
export const DEFAULT_RETENTION = 75;
export const MIN_RETENTION = 60;
export const MAX_RETENTION = 90;
// No question waits longer than this, so each one comes back at least twice a year before
// GCSE or A-level exams. Without it four Goods in a row reach about 21 years (ts-fsrs default
// maximum_interval is 36,500 days). See docs/ALGORITHM.md section 5.
export const MAX_INTERVAL_DAYS = 180;

const schedulerStates = [State.New, State.Learning, State.Review, State.Relearning];

function timestamp(value) {
  const milliseconds = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' ? Date.parse(value) : NaN;
  const result = new Date(milliseconds);
  if (!Number.isFinite(result.getTime())) throw new TypeError('Examki requires a valid timestamp.');
  return result;
}

/** Examki preferences are stored as a whole percentage. FSRS uses a fraction. */
export function validateExamkiRetention(retention) {
  if (!Number.isInteger(retention) || retention < MIN_RETENTION || retention > MAX_RETENTION) {
    throw new RangeError(`Examki retention must be a whole percentage from ${MIN_RETENTION} to ${MAX_RETENTION}.`);
  }
  return retention;
}

/**
 * Four levels, from marks and two ticks. The database derives the same rating (prepare_review)
 * and the Edge Function refuses a mismatch, so change all three together. A "pass" is full marks,
 * or 75% on a question worth 9 marks or more (js/examki/pass.js).
 *   Good  a pass, unaided
 *   Easy  a pass, unaided, and the pupil ticked "that felt easy"
 *   Hard  half the marks or more but not an unaided pass (including a pass with help)
 *   Again under half the marks
 * `easy` counts only with an unaided pass; anything else with it ticked is refused.
 */
export function gradeFromMarks({ marksAwarded, maxMarks, unaided, easy = false }) {
  if (!Number.isSafeInteger(marksAwarded) || !Number.isSafeInteger(maxMarks)
    || maxMarks <= 0 || marksAwarded < 0 || marksAwarded > maxMarks) {
    throw new RangeError('Enter a valid mark before reviewing an Examki question.');
  }
  const unaidedPass = passesMarks(marksAwarded, maxMarks) && unaided === true;
  if (easy === true && !unaidedPass) throw new RangeError('Easy needs a pass without help.');
  if (unaidedPass) return easy === true ? Rating.Easy : Rating.Good;
  return marksAwarded * 2 >= maxMarks ? Rating.Hard : Rating.Again;
}

/** A pass without help: Good or Easy. Hard and Again are both "not there yet". */
export const earnedFullMarks = (rating) => rating === 'Good' || rating === 'Easy';
export const missedRating = (rating) => rating === 'Again' || rating === 'Hard';

// No minute-long steps. A retry a minute after reading the mark scheme only tests memory of the
// scheme, and a run of new misses becomes a pile of "answer it again now" loops. (Examki used
// one-minute and five-minute steps from 12 December 2026 until next-day retries; before
// PR 517 it also had none. js/examki/memory.js replays all three eras.)
export const LEARNING_STEPS = Object.freeze([]);
export const RELEARNING_STEPS = Object.freeze([]);
// Without steps FSRS can send a lapsed established card out for a week or more. A review that is
// not there yet (Again or Hard) always comes back within a day, so it is never left to fade.
export const MISS_RETRY_DAYS = 1;

function restoreCard(state, reviewedAt) {
  if (state == null) return createEmptyCard(reviewedAt);
  const phase = State[state.state];
  if (!schedulerStates.includes(phase)) throw new TypeError('Invalid Examki card state.');
  const due = timestamp(state.due);
  const lastReview = state.last_review == null ? undefined : timestamp(state.last_review);
  if (lastReview && reviewedAt < lastReview) throw new RangeError('Examki review predates the previous review.');
  return { ...createEmptyCard(due), ...state, due, last_review: lastReview, state: phase };
}

/** Applies a single graded review. Use the trusted persisted preferences and review time. */
export function rateExamkiCard({
  state, marksAwarded, maxMarks, unaided, easy = false, reviewedAt, retention = DEFAULT_RETENTION, exams = [],
}) {
  const grade = gradeFromMarks({ marksAwarded, maxMarks, unaided, easy });
  const review = timestamp(reviewedAt);
  const scheduler = fsrs(generatorParameters({
    request_retention: validateExamkiRetention(retention) / 100,
    enable_fuzz: false,
    maximum_interval: MAX_INTERVAL_DAYS,
    learning_steps: [...LEARNING_STEPS],
    relearning_steps: [...RELEARNING_STEPS],
  }));
  const { card } = scheduler.next(restoreCard(state, review), review, grade);
  // An Again or Hard comes back within a day, and exam dates pull a due time in (js/examki/exam.js). Both
  // only ever shorten a due time. Memory state is untouched.
  const missDue = grade === Rating.Again || grade === Rating.Hard
    ? new Date(Math.min(card.due.getTime(), review.getTime() + MISS_RETRY_DAYS * DAY_MS)) : card.due;
  const due = shapeDueForExam({ due: missDue, reviewedAt: review, exams });
  const shaped = due.getTime() !== card.due.getTime();
  return {
    card: {
      ...card,
      due: due.toISOString(),
      ...(shaped ? { scheduled_days: Math.max(0, Math.round((due.getTime() - review.getTime()) / DAY_MS)) } : {}),
      state: State[card.state],
      last_review: card.last_review.toISOString(),
    },
    log: {
      rating: Rating[grade],
      rating_value: grade,
      review: review.toISOString(),
      scheduler_version: SCHEDULER_VERSION,
      target_retention: retention,
    },
  };
}
