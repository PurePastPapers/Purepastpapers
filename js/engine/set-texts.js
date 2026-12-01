// Set-text choices for Drama and English Literature (config in js/config/set-texts.config.js).
//
// A student's choice is stored under preferences.setTexts[subjectId] as { slotId: value }:
//   ''        or missing  not decided yet: every text in the slot is shown
//   optionId               only that text's questions and spec points are shown
//   'other'                a text we have no questions on: none of the slot's texts are shown
//
// Questions that match no option are always kept. Choosing never changes learned ticks or
// attempts; hidden texts come back when chosen again. Everything here is pure.

import { SET_TEXTS } from '../config/set-texts.config.js';

export const OTHER_TEXT = 'other';

/** The subject's set-text slots, or null when it has none. */
export const setTextConfig = (subjectOrId) => SET_TEXTS[typeof subjectOrId === 'string' ? subjectOrId : subjectOrId?.subject_id] || null;
export const hasSetTexts = (subject) => Boolean(setTextConfig(subject)?.slots?.length);

/** Drops unknown slots and options. */
export function normaliseTexts(subject, raw) {
  const clean = {};
  for (const slot of setTextConfig(subject)?.slots || []) {
    const value = raw?.[slot.id];
    if (value === OTHER_TEXT || slot.options.some((option) => option.id === value)) clean[slot.id] = value;
  }
  return clean;
}

/** Has the student chosen something in every slot? */
export const textsConfigured = (subject, raw) => {
  const clean = normaliseTexts(subject, raw);
  return (setTextConfig(subject)?.slots || []).every((slot) => clean[slot.id]);
};

/** The options (with their slot) a question belongs to. */
export function questionOptions(subject, question) {
  const config = setTextConfig(subject);
  if (!config) return [];
  const points = new Set([...(question.primary_spec_points || []), ...(question.crossover_spec_points || [])]);
  const found = [];
  for (const slot of config.slots) {
    for (const option of slot.options) {
      const byPoint = (option.points || []).some((id) => points.has(id));
      const byRoute = question.route_title && (option.route_titles || []).includes(question.route_title);
      if (byPoint || byRoute) found.push({ slot, option });
    }
  }
  return found;
}

/** Is a question visible with this choice? */
export function questionForTexts(subject, question, raw) {
  const choice = normaliseTexts(subject, raw);
  return questionOptions(subject, question).every(({ slot, option }) => !choice[slot.id] || choice[slot.id] === option.id);
}

/** Spec point ids hidden by the choice (points of texts not chosen in decided slots). */
export function hiddenTextPoints(subject, raw) {
  const choice = normaliseTexts(subject, raw);
  const hidden = new Set();
  for (const slot of setTextConfig(subject)?.slots || []) {
    if (!choice[slot.id]) continue;
    for (const option of slot.options) if (option.id !== choice[slot.id]) for (const id of option.points || []) hidden.add(id);
  }
  return hidden;
}

/** The spec tree without hidden points (and without topics left empty). */
export function textScopeSpec(spec, hidden) {
  if (!spec || !hidden?.size) return spec;
  const sections = (spec.sections || [])
    .map((section) => ({
      ...section,
      // A topic that only held hidden points goes; a topic without points (a leaf) stays.
      topics: section.topics
        .filter((topic) => !(topic.points || []).length || topic.points.some((point) => !hidden.has(point.id)))
        .map((topic) => (topic.points ? { ...topic, points: topic.points.filter((point) => !hidden.has(point.id)) } : topic)),
    }))
    .filter((section) => section.topics.length);
  return { ...spec, sections };
}

/** Titles of the chosen texts, in slot order, for banners ("Othello · A Streetcar Named Desire"). */
export function chosenTitles(subject, raw) {
  const choice = normaliseTexts(subject, raw);
  return (setTextConfig(subject)?.slots || []).map((slot) => {
    const value = choice[slot.id];
    if (!value) return null;
    if (value === OTHER_TEXT) return 'a text without questions yet';
    return slot.options.find((option) => option.id === value)?.title || null;
  }).filter(Boolean);
}
