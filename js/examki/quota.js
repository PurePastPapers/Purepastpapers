// Examki daily goal: a number of questions a day, not minutes.
//
// A question counts once a day, however many times it is reviewed. A miss now comes back the
// next day, so a question is normally reviewed once a day, but a card still due from the older
// minute-long retries can come up twice. Once the goal is met, only questions already reviewed
// today are still served; new questions wait for tomorrow or for "Do more".
//
// Pure: no DOM, storage or network. Time is injected.

export const QUOTA = Object.freeze({ default: 5, min: 5, max: 10, more: 5 });
export const QUOTA_CHOICES = Object.freeze([5, 6, 7, 8, 9, 10]);

const CLOCK_SKEW_MS = 5 * 60_000;

const instant = (value) => (value instanceof Date ? value.getTime()
  : typeof value === 'number' ? value
    : typeof value === 'string' && value ? Date.parse(value) : NaN);

/** The whole-number daily goal a pupil saved, or the default. */
export function normaliseDailyQuestions(value) {
  const goal = Number(value);
  return Number.isInteger(goal) && goal >= QUOTA.min && goal <= QUOTA.max ? goal : QUOTA.default;
}

/** Distinct questions reviewed from `since` (start of the pupil's day) up to `now`. */
export function reviewedToday(reviews, { since, now = Date.now() }) {
  const start = instant(since);
  const end = instant(now) + CLOCK_SKEW_MS;
  const ids = new Set();
  if (!Number.isFinite(start)) return ids;
  for (const review of Array.isArray(reviews) ? reviews : []) {
    const time = instant(review?.reviewed_at);
    if (typeof review?.question_id === 'string' && time >= start && time <= end) ids.add(review.question_id);
  }
  return ids;
}

/** Today's goal, progress and whether it is met. `more` is extra questions asked for today. */
export function quotaState({ reviews = [], since, now = Date.now(), dailyQuestions, more = 0 }) {
  const reviewed = reviewedToday(reviews, { since, now });
  const extra = Number.isInteger(more) && more > 0 ? more : 0;
  const goal = normaliseDailyQuestions(dailyQuestions) + extra;
  return { goal, done: reviewed.size, met: reviewed.size >= goal, reviewed };
}

/** The due items the pupil may do now: all of them until the goal is met, then only retries. */
export function withinQuota(items, state) {
  return state.met ? items.filter((item) => state.reviewed.has(item.question_id)) : items;
}
