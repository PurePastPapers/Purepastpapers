// Optional "More info" notes for catalogue flashcards: short explanations of the terms,
// people and acts on a card, shown under the answer only when the learner asks for them.
// They are not part of the card and are never graded, so cards stay one fact each.
// Notes live in data/flashcards/more-info/<catalogue id>.json, keyed by a hash of the card front.

const SETS = new Set([
  'EDX_ALEVEL_HIST_9HI0_EXAM', 'AQA_ALEVEL_POL_7152_EXAMPLES', 'AQA_ALEVEL_POL_7152_CONTENT',
  'AQA_ALEVEL_PSYCH_7182_CONTENT', 'AQA_ALEVEL_PSYCH_7182_EVIDENCE',
  'AQA_ALEVEL_SOC_7192_CONTENT', 'AQA_ALEVEL_SOC_7192_EVIDENCE',
]);
const cache = new Map();

// FNV-1a over UTF-16 code units, as 8 hex digits. tools/flashcards/more_info_key.py matches it.
export function moreInfoKey(front) {
  const text = String(front ?? '').trim();
  let hash = 0x811c9dc5;
  for (let index = 0; index < text.length; index += 1) {
    hash ^= text.charCodeAt(index);
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash.toString(16).padStart(8, '0');
}

export function hasMoreInfo(catalogueId) {
  return SETS.has(catalogueId);
}

function load(catalogueId) {
  if (!cache.has(catalogueId)) {
    cache.set(catalogueId, fetch(`data/flashcards/more-info/${catalogueId}.json`)
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => data?.notes || null)
      .catch(() => { cache.delete(catalogueId); return null; }));
  }
  return cache.get(catalogueId);
}

// Returns [[term, text], ...] for this card, or null when the set or card has no note.
export async function moreInfoFor(catalogueId, card) {
  if (!hasMoreInfo(catalogueId) || !card) return null;
  const front = card.variant === 'reverse' ? card.back : card.front;
  const notes = await load(catalogueId);
  const entries = notes?.[moreInfoKey(front)];
  return Array.isArray(entries) && entries.length ? entries : null;
}

export function preloadMoreInfo(catalogueId) {
  if (hasMoreInfo(catalogueId)) void load(catalogueId);
}
