import {
  createEmptyCard,
  FSRSVersion,
  fsrs,
  generatorParameters,
  Rating,
  State,
} from '../flashcards/vendor/ts-fsrs-5.2.3.mjs';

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
 * and the Edge Function refuses a mismatch, so change all three together.
 *   Good  full marks, unaided
 *   Easy  full marks, unaided, and the pupil ticked "that felt easy"
 *   Hard  half the marks or more but not a full unaided answer (including full marks with help)
 *   Again under half the marks
 * `easy` counts only with full unaided marks; anything else with it ticked is refused.
 */
export function gradeFromMarks({ marksAwarded, maxMarks, unaided, easy = false }) {
  if (!Number.isSafeInteger(marksAwarded) || !Number.isSafeInteger(maxMarks)
    || maxMarks <= 0 || marksAwarded < 0 || marksAwarded > maxMarks) {
    throw new RangeError('Enter a valid mark before reviewing an Examki question.');
  }
  const unaidedFull = marksAwarded === maxMarks && unaided === true;
  if (easy === true && !unaidedFull) throw new RangeError('Easy needs full marks without help.');
  if (unaidedFull) return easy === true ? Rating.Easy : Rating.Good;
  return marksAwarded * 2 >= maxMarks ? Rating.Hard : Rating.Again;
}

/** Full unaided marks: Good or Easy. Hard and Again are both "not there yet". */
export const earnedFullMarks = (rating) => rating === 'Good' || rating === 'Easy';
export const missedRating = (rating) => rating === 'Again' || rating === 'Hard';

// Newly missed cards retry after one minute. Established cards that lapse retry after five.
export const LEARNING_STEPS = Object.freeze(['1m']);
export const RELEARNING_STEPS = Object.freeze(['5m']);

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
export function rateExamkiCard({ state, marksAwarded, maxMarks, unaided, easy = false, reviewedAt, retention = DEFAULT_RETENTION }) {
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
  return {
    card: {
      ...card,
      due: card.due.toISOString(),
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
