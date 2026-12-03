// Set-text and option choices (Drama, English Literature, and option-based subjects such as
// Geography, Spanish, Psychology). Config comes from the subject or set-texts.config.js.
//
// A student's choice is stored under preferences.setTexts[subjectId] as { slotId: value }:
//   ''        or missing  not decided yet: every option in the slot is shown
//   optionId               (pick-one slots) only that option's questions and spec points are shown
//   [optionIds]            (pick-several slots, `pick` > 1) only those options are shown
//   'other'                (pick-one slots) an option we have no questions on: none are shown
//
// Options match questions by spec point (`points`), spec point id prefix (`prefixes`) or the
// question's `route_title` (`route_titles`) or `work.id` (`work_ids`). Questions that match no option are always kept.
// Choosing never changes learned ticks or attempts; hidden options come back when chosen
// again. Everything here is pure.

import { SET_TEXTS } from '../config/set-texts.config.js';

export const OTHER_TEXT = 'other';

/** The subject's slots, or null when it has none. */
export const setTextConfig = (subjectOrId) => {
  if (typeof subjectOrId === 'string') return SET_TEXTS[subjectOrId] || null;
  return subjectOrId?.set_texts || SET_TEXTS[subjectOrId?.subject_id] || null;
};
export const hasSetTexts = (subject) => Boolean(setTextConfig(subject)?.slots?.length);

/** Words for the UI: { plural: 'set texts' | 'options', one: 'text' | 'option' }. */
export const choiceNoun = (subject) => (setTextConfig(subject)?.noun === 'options' ? { plural: 'options', one: 'option' } : { plural: 'set texts', one: 'text' });

export const slotPick = (slot) => Math.max(1, slot.pick || 1);

/** Drops unknown slots and options. */
export function normaliseTexts(subject, raw) {
  const clean = {};
  for (const slot of setTextConfig(subject)?.slots || []) {
    const value = raw?.[slot.id];
    const known = (id) => slot.options.some((option) => option.id === id);
    if (slotPick(slot) > 1) {
      const ids = [...new Set(Array.isArray(value) ? value : value ? [value] : [])].filter(known);
      if (ids.length) clean[slot.id] = ids;
    } else if (typeof value === 'string' && (value === OTHER_TEXT || known(value))) clean[slot.id] = value;
  }
  return clean;
}

/** Has the student chosen something in every slot? */
export const textsConfigured = (subject, raw) => {
  const clean = normaliseTexts(subject, raw);
  return (setTextConfig(subject)?.slots || []).every((slot) => clean[slot.id]);
};

/** Does a spec point belong to an option? */
export const optionHasPoint = (option, id) => (option.points || []).includes(id) || (option.prefixes || []).some((prefix) => id.startsWith(prefix));

/** The options (with their slot) a question belongs to. */
export function questionOptions(subject, question) {
  const config = setTextConfig(subject);
  if (!config) return [];
  const points = [...new Set([...(question.primary_spec_points || []), ...(question.crossover_spec_points || [])])];
  const found = [];
  for (const slot of config.slots) {
    for (const option of slot.options) {
      const byPoint = points.some((id) => optionHasPoint(option, id));
      const byRoute = question.route_title && (option.route_titles || []).includes(question.route_title);
      const byWork = question.work?.id && option.work_ids?.includes(question.work.id);
      if (byPoint || byRoute || byWork) found.push({ slot, option });
    }
  }
  return found;
}

const chosen = (value, optionId) => (Array.isArray(value) ? value.includes(optionId) : value === optionId);

/**
 * Is a question visible with this choice? Slot by slot: when a question names several
 * options of one slot (an "either hot deserts or cold environments" question), it shows if
 * any of them is chosen.
 */
export function questionForTexts(subject, question, raw) {
  const choice = normaliseTexts(subject, raw);
  const bySlot = new Map();
  for (const { slot, option } of questionOptions(subject, question)) {
    if (!bySlot.has(slot.id)) bySlot.set(slot.id, []);
    bySlot.get(slot.id).push(option.id);
  }
  return [...bySlot].every(([slotId, ids]) => !choice[slotId] || ids.some((id) => chosen(choice[slotId], id)));
}

/** A test for spec point ids hidden by the choice (options not chosen in decided slots), or null. */
export function hiddenTextPoints(subject, raw) {
  const choice = normaliseTexts(subject, raw);
  const hiddenOptions = [];
  for (const slot of setTextConfig(subject)?.slots || []) {
    if (!choice[slot.id]) continue;
    for (const option of slot.options) if (!chosen(choice[slot.id], option.id)) hiddenOptions.push(option);
  }
  if (!hiddenOptions.length) return null;
  return (id) => hiddenOptions.some((option) => optionHasPoint(option, id));
}

/** The spec tree without hidden points (and without topics or sections left empty). */
export function textScopeSpec(spec, hidden) {
  if (!spec || !hidden) return spec;
  const sections = (spec.sections || [])
    .map((section) => ({
      ...section,
      // A topic that only held hidden points goes; a topic without points (a leaf) stays
      // unless its own id is hidden.
      topics: section.topics
        .filter((topic) => ((topic.points || []).length ? topic.points.some((point) => !hidden(point.id)) : !hidden(topic.id)))
        .map((topic) => (topic.points ? { ...topic, points: topic.points.filter((point) => !hidden(point.id)) } : topic)),
    }))
    .filter((section) => section.topics.length);
  return { ...spec, sections };
}

/** Titles of the chosen options, in slot order, for banners ("Othello · A Streetcar Named Desire"). */
export function chosenTitles(subject, raw) {
  const choice = normaliseTexts(subject, raw);
  const noun = choiceNoun(subject);
  return (setTextConfig(subject)?.slots || []).flatMap((slot) => {
    const value = choice[slot.id];
    if (!value) return [];
    if (value === OTHER_TEXT) return [`a ${noun.one} without questions yet`];
    const ids = Array.isArray(value) ? value : [value];
    return slot.options.filter((option) => ids.includes(option.id)).map((option) => option.short || option.title);
  });
}
