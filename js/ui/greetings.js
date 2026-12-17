/**
 * Home screen greeting: one per date of the year (js/ui/greetings-daily.js), so the
 * heading fits the day, such as a festival, an awareness day or the birthday of
 * someone pupils study. Special days also swap the small handwritten line under
 * the heading for a short fact about the day.
 */
import { DAILY_GREETINGS } from './greetings-daily.js';

/** The line under the heading when a date has no note of its own. */
export const DEFAULT_NOTE = 'where would you like to go?';

const dateKey = (date) => `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

/**
 * The greeting for `name` on `date` (the pupil's own local date): `{ heading, note }`.
 * A date with a second greeting (`also`) picks one of the two each visit.
 */
export function greetingFor(name, date = new Date(), random = Math.random) {
  const entry = DAILY_GREETINGS[dateKey(date)] ?? DAILY_GREETINGS['01-01'];
  const line = entry.also && random() < 0.5 ? entry.also : entry.greeting;
  return { heading: line.replaceAll('[name]', name), note: entry.note ?? DEFAULT_NOTE };
}
