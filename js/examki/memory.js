// Examki memory: what the per-question FSRS model says about each subject's review deck.
// Pure: no DOM, storage or network; time is injected. See docs/ALGORITHM.md section 6a.
//
// Only real model quantities are used. A card's stability and last review come from the server
// (examki_queue), written by scheduler.js with ts-fsrs 5.2.3 and its default FSRS-6 weights, so
// the forgetting curve here is the same one that set the card's due date. Cards exist only for
// questions the pupil dropped marks on, so none of this describes a whole subject's knowledge.

import { default_w as FSRS_WEIGHTS, forgetting_curve } from '../flashcards/vendor/ts-fsrs-5.2.3.mjs';

const DAY_MS = 86_400_000;

export const STABILITY_BANDS = Object.freeze([
  { id: 'unreviewed', label: 'Not reviewed yet', max: null },
  { id: 'days', label: 'Under a week', max: 7 },
  { id: 'weeks', label: '1 to 4 weeks', max: 28 },
  { id: 'months', label: '1 to 3 months', max: 90 },
  { id: 'long', label: 'Over 3 months', max: Infinity },
]);

function instant(value) {
  const ms = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' && value ? Date.parse(value) : NaN;
  return Number.isFinite(ms) ? ms : NaN;
}

/** The latest revision of each card, so a card is never counted twice. */
function latestCards(cards) {
  const latest = new Map();
  for (const card of Array.isArray(cards) ? cards : []) {
    if (!card?.question_id) continue;
    const previous = latest.get(card.question_id);
    if (!previous || (card.revision ?? 0) >= (previous.revision ?? 0)) latest.set(card.question_id, card);
  }
  return [...latest.values()];
}

/** A card the FSRS model has state for: reviewed at least once, with a positive stability. */
export function modelled(card, now) {
  const stability = Number(card?.stability);
  const last = instant(card?.last_review);
  return Number.isFinite(stability) && stability > 0 && Number.isFinite(last) && last <= now + 5 * 60_000;
}

/** FSRS-6 predicted chance of full unaided marks, `days` after now with no review in between. */
export function recallAt(card, now, days = 0) {
  const elapsed = Math.max(0, (now + days * DAY_MS - instant(card.last_review)) / DAY_MS);
  return forgetting_curve(FSRS_WEIGHTS, elapsed, Number(card.stability));
}

/**
 * Per subject: the review deck's predicted recall today and over the next `days` if nothing
 * is reviewed, the deck by stability band, and the pupil's real review results by week.
 */
export function subjectMemory({ cards = [], reviews = [], subjectId, now = Date.now(), days = 30, weeks = 8 }) {
  const at = instant(now);
  if (!Number.isFinite(at)) throw new TypeError('Examki memory requires a valid timestamp.');
  const deck = latestCards(cards).filter((card) => card.subject_id === subjectId);
  const reviewed = deck.filter((card) => modelled(card, at));

  const curve = reviewed.length ? Array.from({ length: days + 1 }, (_, day) => ({
    day,
    recall: reviewed.reduce((total, card) => total + recallAt(card, at, day), 0) / reviewed.length,
  })) : [];

  const bands = STABILITY_BANDS.map((band) => ({ ...band, count: 0 }));
  for (const card of deck) {
    if (!modelled(card, at)) {
      bands[0].count += 1;
      continue;
    }
    const stability = Number(card.stability);
    bands.find((band, index) => index > 0 && stability < band.max).count += 1;
  }

  // Reviews carry no subject, so they are matched to the subject through their card.
  const inSubject = new Set(deck.map((card) => card.question_id));
  const start = new Date(at);
  start.setHours(0, 0, 0, 0);
  start.setDate(start.getDate() - (start.getDay() + 6) % 7 - (weeks - 1) * 7);
  const weekly = Array.from({ length: weeks }, (_, index) => {
    const from = new Date(start);
    from.setDate(start.getDate() + index * 7);
    return { start: from, good: 0, again: 0 };
  });
  const ends = weekly.map((week) => {
    const end = new Date(week.start);
    end.setDate(end.getDate() + 7);
    return end.getTime();
  });
  for (const review of Array.isArray(reviews) ? reviews : []) {
    const time = instant(review?.reviewed_at);
    if (!inSubject.has(review?.question_id) || !Number.isFinite(time) || time > at || time < start.getTime()) continue;
    const week = weekly[ends.findIndex((end) => time < end)];
    if (!week) continue;
    if (review.rating === 'Good') week.good += 1;
    else if (review.rating === 'Again') week.again += 1;
  }

  return {
    subjectId,
    cards: deck.length,
    reviewedCards: reviewed.length,
    recallNow: curve.length ? curve[0].recall : null,
    curve,
    bands,
    weekly,
  };
}

/** The first whole day on which the deck's average predicted recall falls below `target` (0 to 1), or null. */
export function daysUntilBelow(curve, target) {
  const point = curve.find(({ recall }) => recall < target);
  return point ? point.day : null;
}
