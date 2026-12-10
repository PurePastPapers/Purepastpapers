// Cram mode (William, 10 Dec 2026): the same FSRS formula as normal study, but
// time is replaced by order. Each card shown moves a session clock on by one
// minute, so an interval of N minutes means "N cards later". A card leaves the
// cram once FSRS would not show it again until tomorrow or later. Cram never
// writes to the real review schedule: every state here is a session copy.
import { createCard, previewRatings, rateCard } from './scheduler.js';

export const MINUTE = 60_000;
export const DONE_AFTER = 24 * 60 * MINUTE;
const GRADES = ['Again', 'Hard', 'Good', 'Easy'];

function startState(card, now) {
  const state = card?.state;
  if (card?.revision > 0 && state && typeof state === 'object' && state.due) return { ...state };
  return createCard(now);
}

/** How a scheduled interval reads in cram terms: a number of cards, or done. */
export function cardsLater(intervalMs) {
  if (!(intervalMs < DONE_AFTER)) return null;
  return Math.max(1, Math.round(intervalMs / MINUTE));
}

export function createCram(cards, { retention = 0.9, now = Date.now() } = {}) {
  const items = cards.map((card, order) => ({ card, state: startState(card, now), at: order * MINUTE, order, shown: 0, done: false }));
  let clock = 0;
  let seen = 0;

  const remaining = () => items.filter((item) => !item.done);
  const realTime = () => new Date(now + clock);

  function current() {
    let best = null;
    for (const item of items) {
      if (item.done) continue;
      if (!best || item.at < best.at || (item.at === best.at && item.order < best.order)) best = item;
    }
    if (best && best.at > clock) clock = best.at; // Nothing else waiting: jump ahead.
    return best;
  }

  /** What each grade would do to the current card, as cards later (null = done). */
  function preview() {
    const item = current();
    if (!item) return null;
    const ratings = previewRatings(item.state, realTime(), retention);
    return Object.fromEntries(GRADES.map((name) => [name, cardsLater(ratings[name].interval_ms)]));
  }

  function rate(grade) {
    const item = current();
    if (!item) return null;
    const result = rateCard(item.state, grade, realTime(), retention);
    item.state = result.card;
    item.shown++;
    seen++;
    const later = cardsLater(Date.parse(result.card.due) - realTime().getTime());
    if (later == null) item.done = true;
    else item.at = clock + (later + 0.5) * MINUTE; // After `later` other cards.
    clock += MINUTE;
    return { card: item.card, later };
  }

  return {
    current: () => current()?.card || null,
    peek() {
      const now = current();
      return remaining().filter((item) => item !== now).sort((a, b) => a.at - b.at || a.order - b.order)[0]?.card || null;
    },
    preview,
    rate,
    get total() { return items.length; },
    get learnt() { return items.length - remaining().length; },
    get seen() { return seen; },
    get finished() { return !remaining().length; },
  };
}
