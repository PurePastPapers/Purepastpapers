// Extra time for pupils with exam access arrangements (for example 25%).
// A pupil sets their own percentage on the Account page; it lengthens every countdown on
// the site (timed past papers and timed tests). Teachers can set it per pupil for timed homework.

export const EXTRA_TIME_CHOICES = [0, 10, 25, 50, 100];
export const EXTRA_TIME_MAX = 100;

/** A whole percentage from 0 to 100; anything else counts as no extra time. */
export function normaliseExtraTime(value) {
  const pct = Math.round(Number(value));
  return Number.isFinite(pct) && pct > 0 ? Math.min(pct, EXTRA_TIME_MAX) : 0;
}

/** The pupil's own setting, from their saved preferences. */
export const extraTimeOf = (preferences) => normaliseExtraTime(preferences?.extraTimePct);

/** 90 minutes with 25% → 113 (rounded up to the next whole minute, as exam boards do). */
export function withExtraTime(minutes, pct) {
  const extra = normaliseExtraTime(pct);
  if (!minutes || !extra) return minutes;
  return Math.ceil(minutes * (1 + extra / 100) - 1e-9);
}
