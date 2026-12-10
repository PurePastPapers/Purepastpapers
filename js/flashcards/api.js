import { SUPABASE_PUBLISHABLE_KEY, SUPABASE_URL } from '../config/supabase.config.js';
import { cloudAccountId } from '../data/api.js';
import { getClient } from '../data/adapters/supabase-adapter.js';

const rest = '/rest/v1/';
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const requiredAccount = 'Sign in with a cloud account to use private flashcard decks.';
const studyTimeout = 15_000;
const mediaTypes = new Set(['image/png', 'image/jpeg', 'image/gif', 'image/webp', 'audio/mpeg', 'audio/ogg', 'audio/wav', 'audio/mp4']);

export const hasCloudAccount = () => Boolean(cloudAccountId());

class FlashcardError extends Error {
  constructor(message, { status, code, retryable = false } = {}) {
    super(message);
    this.status = status;
    this.code = code;
    this.retryable = retryable;
  }
}

// Capture the session owner at the start of a workflow. Each request validates it
// again so switching accounts cannot publish a previous account's staged imports.
async function connection() {
  const owner = cloudAccountId();
  if (!owner) throw new FlashcardError(requiredAccount);
  const client = await getClient();
  async function request(path, { query, method = 'GET', body, preference, signal } = {}) {
    const { data, error } = await client.auth.getSession();
    const session = data?.session;
    if (error || session?.user?.id !== owner || cloudAccountId() !== owner) {
      throw new FlashcardError('Your account changed. Sign in again to continue.', { status: 401 });
    }
    const url = new URL(path, SUPABASE_URL);
    if (query) url.search = new URLSearchParams(query);
    const headers = {
      apikey: SUPABASE_PUBLISHABLE_KEY,
      Authorization: `Bearer ${session.access_token}`,
    };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (preference) headers.Prefer = preference;
    let response;
    try {
      response = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body), cache: 'no-store', signal });
    } catch {
      throw new FlashcardError('Could not connect. Check your connection and retry.', { retryable: true });
    }
    if (cloudAccountId() !== owner) throw new FlashcardError('Your account changed. Open Flashcards again.', { status: 401 });
    const result = await response.json().catch(() => null);
    if (signal?.aborted) throw new FlashcardError('The request timed out. Please retry.', { retryable: true });
    if (!response.ok) {
      let message = 'Flashcards could not save your changes. Please try again.';
      if (response.status === 401) message = 'Sign in again to use Flashcards.';
      if (response.status === 403 || result?.code === '42501') message = 'This deck or card is unavailable for your account.';
      if (result?.code === '23503') message = 'This item is linked to other cards or decks. Refresh and try again.';
      if (result?.code === '23514' || result?.code === '22023') message = 'Check the card content or deck settings and try again.';
      if (response.status === 413) message = 'This file or card is too large to upload.';
      throw new FlashcardError(message, {
        status: response.status,
        code: result?.code,
        retryable: response.status === 408 || response.status === 429 || response.status >= 500,
      });
    }
    return result;
  }
  return {
    owner,
    request,
    read: (table, query, signal) => request(`${rest}${table}`, { query, signal }),
    write: (table, method, body, query, preference = 'return=representation') =>
      request(`${rest}${table}`, { method, body, query, preference }),
    rpc: (name, body = {}, signal) => request(`${rest}rpc/${name}`, { method: 'POST', body, signal }),
  };
}

const eq = (value) => `eq.${value}`;
const record = (rows) => rows?.[0];
const selectId = (id) => ({ id: eq(id) });
const cardFields = 'id,note_id,deck_id,variant,suspended,type,front,back,tags,revision,state,due_at,subdeck_path';

async function readAll(db, table, query) {
  const pageSize = 200;
  const rows = [];
  for (let offset = 0; ; offset += pageSize) {
    const page = await db.read(table, { ...query, limit: pageSize, offset });
    rows.push(...page);
    if (page.length < pageSize) return rows;
  }
}

export async function listDecks({ sync = true } = {}) {
  if (!hasCloudAccount()) return [];
  const db = await connection();
  return db.rpc(sync ? 'flashcard_open_decks' : 'flashcard_list_decks');
}

export async function createDeck({ title, parent_id = null }) {
  const db = await connection();
  return record(await db.write('flashcard_decks', 'POST', {
    user_id: db.owner, title: title.trim(), parent_id,
  }));
}

export async function updateDeck(id, { title, target_retention, new_limit, parent_id }) {
  const db = await connection();
  if (parent_id !== undefined) await checkParent(db, id, parent_id);
  return record(await db.write('flashcard_decks', 'PATCH', {
    title: title?.trim(), retention: target_retention, new_limit, parent_id,
  }, selectId(id)));
}

async function checkParent(db, id, parentId) {
  const decks = await db.rpc('flashcard_list_decks');
  const byId = new Map(decks.map((deck) => [deck.id, deck]));
  const seen = new Set([id]);
  for (let parent = parentId; parent; parent = byId.get(parent)?.parent_id) {
    if (seen.has(parent) || !byId.has(parent) || byId.get(parent).catalogue_id) {
      throw new FlashcardError('Choose a parent deck outside this deck’s own hierarchy.');
    }
    seen.add(parent);
  }
}

export async function deleteDeck(id) {
  return (await connection()).rpc('flashcard_delete_deck', { p_deck_id: id });
}

export async function listCards(deckId) {
  return readAll(await connection(), 'flashcard_visible_cards', {
    deck_id: eq(deckId), order: 'created_at.asc,id.asc',
    select: cardFields,
  });
}

export async function getCard(deckId, cardId) {
  const db = await connection();
  const rows = await db.read('flashcard_visible_cards', {
    deck_id: eq(deckId), id: eq(cardId), select: cardFields, limit: 1,
  }, AbortSignal.timeout?.(studyTimeout));
  if (!Array.isArray(rows)) throw new FlashcardError('Could not load this card. Please retry.', { retryable: true });
  return record(rows) ?? null;
}

export async function listCardPage(deckId, {
  subdeckPath = '', query = '', page = 1, pageSize = 30,
  specPoint = '', status = 'all', availability = 'all', sort = 'oldest',
} = {}) {
  const db = await connection();
  return db.rpc('flashcard_manage_cards', {
    p_deck_id: deckId, p_subdeck_path: subdeckPath || null, p_query: query,
    p_page: page, p_page_size: pageSize,
    p_filters: { specPoint, status, availability, sort },
  });
}

export async function listDeckSpecPoints(deckId) {
  return (await connection()).rpc('flashcard_deck_spec_points', { p_deck_id: deckId });
}

/** Distinct spec-tag combinations in a deck with card counts (see spec-map.js). */
export async function listDeckSpecSets(deckId) {
  return (await connection()).rpc('flashcard_deck_spec_sets', { p_deck_id: deckId });
}

/** Review history for one set: totals, cards remembered and reviews each week. */
export async function deckProgress(deckId, weeks = 8) {
  return (await connection()).rpc('flashcard_deck_progress', { p_deck_id: deckId, p_weeks: weeks });
}

/** Review history for every set, for the Data Hub: per set totals and reviews per day. */
export async function hubSummary() {
  const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
  return (await connection()).rpc('flashcard_hub_summary', { p_tz: tz });
}

/** Keep only the chosen cards in study. Cards left out keep their review history. */
export async function applySpecSelection(deckId, { mapped, allowed, general }) {
  return (await connection()).rpc('flashcard_apply_spec_selection', {
    p_deck_id: deckId, p_mapped: mapped, p_allowed: allowed, p_include_general: general,
  });
}

export async function listDeckTopics(deckId) {
  const db = await connection();
  return db.rpc('flashcard_deck_topics', { p_deck_id: deckId });
}

export async function saveNote({ id = null, deck_id, type, front, back, tags, confirm_remove = false }) {
  const db = await connection();
  let variants = type === 'cloze'
    ? [...new Set(Array.from(front.matchAll(/\{\{c([1-9]\d{0,3})::[\s\S]+?\}\}/g), (match) => `cloze:${match[1]}`))]
    : type === 'reverse' ? ['forward', 'reverse'] : ['forward'];
  if (id && type !== 'cloze') {
    const existing = await db.read('flashcard_visible_cards', { note_id: eq(id), select: 'variant', limit: 100 });
    variants = existing.map((card) => card.variant);
  }
  if (!variants.length) throw new FlashcardError('Add a valid cloze deletion or reload the card.');
  return db.rpc('flashcard_save_note', {
    p_note_id: id, p_deck_id: deck_id, p_type: type, p_front: front, p_back: back,
    p_tags: [...new Set(tags)], p_variants: variants, p_confirm_remove: confirm_remove,
  });
}

export async function updateCard(id, { deck_id, suspended }) {
  return record(await (await connection()).write('flashcard_cards', 'PATCH', { deck_id, suspended }, selectId(id)));
}

export async function deleteCard(id) {
  return (await connection()).rpc('flashcard_delete_card', { p_card_id: id });
}

export async function deleteNote(id) {
  return (await connection()).write('flashcard_notes', 'DELETE', undefined, selectId(id));
}

export async function getStudyQueue(deckId, { subdeckPath = null } = {}) {
  const result = await (await connection()).rpc('flashcard_study_queue', {
    p_deck_id: deckId, p_subdeck_path: subdeckPath,
  }, AbortSignal.timeout?.(studyTimeout));
  if (!result) throw new FlashcardError('This deck is unavailable. Return to My decks and refresh.');
  return result;
}

export async function setTopicSuspension(deckId, subdeckPath, suspended) {
  return (await connection()).rpc('flashcard_set_topic_suspension', {
    p_deck_id: deckId, p_subdeck_path: subdeckPath || null, p_suspended: suspended,
  });
}

export async function setFilteredSuspension(deckId, {
  subdeckPath = '', query = '', specPoint = '', status = 'all', availability = 'all',
}, suspended) {
  return (await connection()).rpc('flashcard_set_filtered_suspension', {
    p_deck_id: deckId, p_subdeck_path: subdeckPath || null, p_query: query,
    p_filters: { specPoint, status, availability }, p_suspended: suspended,
  });
}

export async function reviewCard(card, grade, requestId) {
  const result = await (await connection()).request('/functions/v1/flashcard-review', {
    method: 'POST',
    signal: AbortSignal.timeout?.(studyTimeout),
    body: { cardId: card.id, revision: card.revision, grade, requestId },
  });
  if (result?.status === 'saved') return result;
  const messages = {
    missing: 'This card is no longer available.',
    conflict: 'This card was already rated in another session.',
    missing_or_moved: 'This card has moved. Reload its study queue.',
    settings_changed: 'The deck settings changed. Show the answer and rate the card again.',
    suspended: 'This card is suspended.',
    not_due: 'This card is scheduled for later.',
    new_limit_reached: 'You reached this deck’s daily limit for new cards.',
  };
  if (!Object.hasOwn(messages, result?.status)) {
    throw new FlashcardError('The review could not be confirmed. Retry to check whether it was saved.', { retryable: true });
  }
  throw new FlashcardError(messages[result.status], { code: result.status });
}

const encoder = new TextEncoder();
const hexLookup = Array.from({ length: 256 }, (_, byte) => byte.toString(16).padStart(2, '0'));
function hex(buffer) {
  const bytes = new Uint8Array(buffer);
  if (typeof bytes.toHex === 'function') return bytes.toHex();
  const output = [];
  for (let start = 0; start < bytes.length; start += 8192) {
    output.push(Array.from(bytes.subarray(start, start + 8192), (byte) => hexLookup[byte]).join(''));
  }
  return output.join('');
}

async function digest(value) {
  const bytes = typeof value === 'string' ? encoder.encode(value) : value;
  return hex(await crypto.subtle.digest('SHA-256', bytes));
}

function uuidFromHash(hash) {
  return `${hash.slice(0, 8)}-${hash.slice(8, 12)}-8${hash.slice(13, 16)}-a${hash.slice(17, 20)}-${hash.slice(20, 32)}`;
}

export async function readMedia(id, { catalogue = false, asBlob = false } = {}) {
  if (!uuid.test(id)) throw new FlashcardError('Invalid media reference.');
  const db = await connection();
  const personal = catalogue ? null : record(await db.read('flashcard_media', { id: eq(id), select: 'data,mime_type' }));
  const row = personal ?? record(await db.rpc('flashcard_catalogue_media_content', { p_id: id }));
  if (!row || !mediaTypes.has(row.mime_type) || typeof row.data !== 'string' || !row.data.startsWith('\\x')) {
    throw new FlashcardError('This media is unavailable.');
  }
  const data = decodeBytea(row.data);
  const blob = new Blob([data], { type: row.mime_type });
  return asBlob ? blob : URL.createObjectURL(blob);
}

function decodeBytea(value) {
  if (typeof Uint8Array.fromHex === 'function') return Uint8Array.fromHex(value.slice(2));
  const data = new Uint8Array((value.length - 2) / 2);
  const nibble = (code) => code <= 57 ? code - 48 : (code | 32) - 87;
  for (let index = 0, offset = 2; index < data.length; index++, offset += 2) {
    data[index] = (nibble(value.charCodeAt(offset)) << 4) | nibble(value.charCodeAt(offset + 1));
  }
  return data;
}

const preparedImports = new WeakMap();

function prepareImport(parsed) {
  if (!preparedImports.has(parsed)) {
    preparedImports.set(parsed, (async () => {
      const notes = await Promise.all(parsed.notes.map(async (note) => ({
        ...note,
        cards: await Promise.all(note.cards.map(async (card) => ({
          variant: card.variant,
          deck: card.deck || '',
          suspended: card.suspended === true,
          sourceKey: await digest(card.sourceKey || JSON.stringify([note.type, note.front, note.back, card.variant])),
        }))),
      })));
      const allKeys = notes.flatMap((note) => note.cards.map((card) => card.sourceKey));
      return { notes, allKeys };
    })());
  }
  return preparedImports.get(parsed);
}

async function countDuplicates(db, allKeys) {
  const unique = [...new Set(allKeys)];
  let duplicates = allKeys.length - unique.length;
  for (let start = 0; start < unique.length; start += 5000) {
    duplicates += await db.rpc('flashcard_count_existing_sources', { p_source_keys: unique.slice(start, start + 5000) });
  }
  return duplicates;
}

// Source keys are unique across the account, including cards moved to other decks.
export async function previewImport(_deckId, parsed) {
  const { allKeys } = await prepareImport(parsed);
  if (!allKeys.length) return { accepted: 0, duplicates: 0 };
  const db = await connection();
  const duplicates = await countDuplicates(db, allKeys);
  return { accepted: allKeys.length - duplicates, duplicates };
}

async function uploadMedia(db, batchId, media, onProgress) {
  const entries = [...(media || [])].filter(([, blob]) =>
    mediaTypes.has(blob.type) && blob.size > 0 && blob.size <= 10 * 1024 * 1024);
  const references = new Map();
  if (!entries.length) return references;

  let next = 0;
  let done = 0;
  let failure;
  const resolved = new Map();
  const report = () => onProgress?.({ stage: 'media', done, total: entries.length });
  report();

  async function upload(source, mimeType, bytes) {
    let row = record(await db.read('flashcard_media', { source_key: eq(source), select: 'id' }));
    if (!row) {
      row = record(await db.write('flashcard_media', 'POST', {
        user_id: db.owner, source_key: source, mime_type: mimeType,
        data: `\\x${hex(bytes)}`, import_id: batchId,
      }, { select: 'id', on_conflict: 'user_id,source_key' }, 'resolution=ignore-duplicates,return=representation'));
      row ??= record(await db.read('flashcard_media', { source_key: eq(source), select: 'id' }));
    }
    if (!row) throw new FlashcardError('A media upload could not be confirmed. Please retry.');
    return row.id;
  }

  async function consume() {
    while (!failure && next < entries.length) {
      const [name, blob] = entries[next++];
      try {
        const bytes = await blob.arrayBuffer();
        const source = await digest(`${blob.type}:${await digest(bytes)}`);
        if (!resolved.has(source)) resolved.set(source, upload(source, blob.type, bytes));
        references.set(name, await resolved.get(source));
        done++;
        report();
      } catch (error) { failure ??= error; }
    }
  }

  // Bound concurrent bytea encodes and requests. Wait for in-flight writes before
  // showing retry or cancellation controls, so a previous attempt cannot race them.
  await Promise.all(Array.from({ length: Math.min(3, entries.length) }, consume));
  if (failure) throw failure;
  return references;
}

function storedMedia(content, references) {
  if (!content?.includes('data-flashcard-name')) return content || '';
  const template = document.createElement('template');
  template.innerHTML = content;
  for (const node of template.content.querySelectorAll('img[data-flashcard-name],audio[data-flashcard-name]')) {
    const id = references.get(node.dataset.flashcardName);
    if (!id) {
      node.replaceWith(document.createTextNode(node.localName === 'img' ? '[Image unavailable]' : '[Audio unavailable]'));
    } else if (node.localName === 'audio') {
      node.replaceWith(document.createTextNode(`[sound:media:${id}]`));
    } else {
      node.removeAttribute('data-flashcard-name');
      node.setAttribute('src', `media:${id}`);
    }
  }
  return template.innerHTML;
}

function importDecks(db, batchId, rootId, decks) {
  const children = new Map(decks.map((deck) => [JSON.stringify([deck.parent_id, deck.title]), deck.id]));
  const paths = new Map([['', rootId]]);
  async function deckFor(path) {
    if (paths.has(path)) return paths.get(path);
    const names = path.split('::').map((name) => name.trim()).filter(Boolean);
    let parent = rootId;
    for (const title of names) {
      const part = title.slice(0, 200);
      const key = JSON.stringify([parent, part]);
      let child = children.get(key);
      if (!child) {
        child = uuidFromHash(await digest(JSON.stringify([batchId, parent, part])));
        await db.write('flashcard_decks', 'POST', {
          id: child, user_id: db.owner, title: part, parent_id: parent, import_id: batchId,
        }, { on_conflict: 'id' }, 'resolution=ignore-duplicates,return=minimal');
        children.set(key, child);
      }
      parent = child;
    }
    paths.set(path, parent);
    return parent;
  }
  return deckFor;
}

export async function commitImport(deckId, parsed, { onProgress } = {}) {
  const db = await connection();
  const prepared = await prepareImport(parsed);
  const fingerprint = await digest(JSON.stringify([deckId, ...prepared.allKeys,
    ...prepared.notes.map((note) => [note.front, note.back, note.tags, note.cards.map((card) => card.deck)]),
  ]));
  // Batch ids are derived from the file so an interrupted upload resumes in the same
  // batch. A finished batch is reused only while all of its cards still exist; if the
  // student deleted some, the next attempt id stages just the missing cards.
  let batchId;
  for (let attempt = 0; ; attempt++) {
    if (attempt >= 50) throw new FlashcardError('This file has been imported too many times. Edit it or import into another deck.');
    batchId = uuidFromHash(await digest(attempt ? `${db.owner}:${fingerprint}:${attempt}` : `${db.owner}:${fingerprint}`));
    const started = await db.rpc('flashcard_begin_import', { p_batch_id: batchId });
    if (started?.status === 'active_batch') {
      throw new FlashcardError('Another import is unfinished. Open its original file to finish it or cancel it from Import.');
    }
    if (started?.status !== 'complete') break;
    if (await countDuplicates(db, prepared.allKeys) < prepared.allKeys.length) continue;
    // Everything is already saved, for example after a lost confirmation: report that batch.
    const result = await db.rpc('flashcard_finish_import', { p_batch_id: batchId });
    return { imported: result.accepted, duplicates: Math.max(0, prepared.allKeys.length - result.accepted) };
  }

  const hasSubdecks = prepared.notes.some((note) => note.cards.some((card) => card.deck));
  const decks = hasSubdecks ? await db.rpc('flashcard_list_decks') : [];
  const deckFor = importDecks(db, batchId, deckId, decks.filter((deck) => !deck.catalogue_id));
  const references = await uploadMedia(db, batchId, parsed.media, onProgress);
  const noteKeys = await Promise.all(prepared.notes.map((note) =>
    digest(note.key ?? JSON.stringify([note.type, note.front, note.back]))));
  let done = 0;
  let chunk = [];
  let chunkSize = 0;
  async function flush() {
    if (!chunk.length) return;
    await db.rpc('flashcard_import_chunk', { p_batch_id: batchId, p_notes: chunk });
    done += chunk.reduce((count, note) => count + note.cards.length, 0);
    onProgress?.({ stage: 'cards', done, total: prepared.allKeys.length });
    chunk = [];
    chunkSize = 0;
  }
  onProgress?.({ stage: 'cards', done, total: prepared.allKeys.length });
  for (const [index, note] of prepared.notes.entries()) {
    const cards = [];
    for (const { deck, ...card } of note.cards) cards.push({ ...card, deckId: deck ? await deckFor(deck) : deckId });
    const row = { key: noteKeys[index], type: note.type, front: storedMedia(note.front, references), back: storedMedia(note.back, references), tags: note.tags, cards };
    const size = encoder.encode(JSON.stringify(row)).length;
    if (chunk.length >= 250 || chunkSize + size > 1_500_000) await flush();
    chunk.push(row);
    chunkSize += size;
  }
  await flush();
  onProgress?.({ stage: 'publishing' });
  const result = await db.rpc('flashcard_finish_import', { p_batch_id: batchId });
  const imported = result?.accepted;
  if (!Number.isSafeInteger(imported)) throw new FlashcardError('The import could not be confirmed. Retry this preview to check.');
  return { imported, duplicates: Math.max(0, prepared.allKeys.length - imported) };
}

export async function cancelImport() {
  return (await connection()).rpc('flashcard_cancel_import');
}

const subjectLabels = {
  EDX_ALEVEL_BIOL_9BN0: 'Biology',
  EDX_ALEVEL_PHYS_9PH0: 'Physics',
  EDX_ALEVEL_MATH_9MA0: 'Mathematics',
  EDX_GCSE_MATH_1MA1: 'Mathematics',
  AQA_ALEVEL_ENGLIT_7712: 'English Literature A',
  AQA_ALEVEL_ENGLIT_7717: 'English Literature B',
  AQA_ALEVEL_PSYCH_7182: 'Psychology',
  AQA_ALEVEL_SOC_7192: 'Sociology',
  EDX_ALEVEL_HIST_9HI0: 'History',
  AQA_ALEVEL_HIST_7042: 'History',
  EDX_GCSE_BIOL_1BI0: 'Biology',
  EDX_GCSE_CHEM_1CH0: 'Chemistry',
  EDX_GCSE_PHYS_1PH0: 'Physics',
  EDX_GCSE_COMBSCI_1SC0: 'Combined Science',
  AQA_GCSE_BIOL_8461: 'Biology',
  AQA_GCSE_CHEM_8462: 'Chemistry',
  AQA_GCSE_PHYS_8463: 'Physics',
  AQA_GCSE_COMBSCI_8464: 'Combined Science: Trilogy',
  AQA_GCSE_COMBSCI_8465: 'Combined Science: Synergy',
  AQA_GCSE_MATH_8300: 'Mathematics',
  AQA_GCSE_CS_8525: 'Computer Science',
  AQA_ALEVEL_GEOG_7037: 'Geography',
  OCR_GCSE_CS_J277: 'Computer Science',
  OCR_L3_IT_AAQ: 'IT: Data Analytics',
  AQA_ALEVEL_BIO_7402: 'Biology',
  AQA_ALEVEL_CHEM_7405: 'Chemistry',
  AQA_ALEVEL_PHYS_7408: 'Physics',
  OCR_ALEVEL_BIO_H420: 'Biology',
  OCR_ALEVEL_PHYS_H556: 'Physics',
  AQA_ALEVEL_CS_7517: 'Computer Science',
  AQA_ALEVEL_MATH_7357: 'Mathematics',
  EDX_ALEVEL_FMATH_9FM0: 'Further Mathematics',
  OCR_ALEVEL_FMATH_H645: 'Further Mathematics',
  OCR_L3_APPSCI_AAQ: 'Applied Science',
  OCR_ALEVEL_CHEM_H432: 'Chemistry',
  AQA_ALEVEL_POL_7152: 'Politics',
  EDX_ALEVEL_ENGLIT_9ET0: 'English Literature',
  OCR_GCSE_HIST_J411: 'History',
  EDUQAS_GCSE_ENGLIT_C720QS: 'English Literature',
  EDUQAS_GCSE_DRAMA_C690QS: 'Drama',
  OCR_ALEVEL_CS_H446: 'Computer Science',
  OCR_L3_SPORT_CTEC: 'Sport',
  OCR_L3_BUS_CTEC: 'Business',
  OCR_GCSE_SPORT_J829: 'Sport Studies',
  OCR_GCSE_SPORT_J828: 'Sport Science',
  AQA_GCSE_BUS_8132: 'Business',
  AQA_GCSE_GEOG_8035: 'Geography',
  EDUQAS_ALEVEL_DRAMA_A690QS: 'Drama',
  EDX_GCSE_SPAN_1SP1: 'Spanish',
  EDX_GCSE_FREN_1FR1: 'French',
  EDX_GCSE_GERM_1GN1: 'German',
  EDX_GCSE_ITAL_1IN0: 'Italian',
  EDX_GCSE_CHIN_1CN0: 'Chinese',
  EDX_GCSE_ARAB_1AA0: 'Arabic',
  EDX_GCSE_URDU_1UR0: 'Urdu',
  EDX_GCSE_ENGLANG_1EN0: 'English Language',
  EDX_GCSE_ENGLIT_1ET0: 'English Literature',
  EDUQAS_GCSE_FOOD_C560P1: 'Food Preparation and Nutrition',
  EDX_ALEVEL_POL_9PL0: 'Politics',
  OCR_ALEVEL_PSYCH_H567: 'Psychology',
  OCR_ALEVEL_SOC_H580: 'Sociology',
  OCR_GCSE_PSYCH_J203: 'Psychology',
  OCR_ALEVEL_FILM_H410: 'Film Studies',
  EDX_ALEVEL_DRAMA_9DR0: 'Drama',
  AQA_ALEVEL_DRAMA_7262: 'Drama',
  EDX_ALEVEL_SPAN_9SP0: 'Spanish',
  AQA_ALEVEL_SPAN_7692: 'Spanish',
  AQA_GCSE_RS_8062: 'Religious Studies',
  EDX_GCSE_BUS_1BS0: 'Business',
  AQA_GCSE_PSYCH_8182: 'Psychology',
  EDUQAS_ALEVEL_FILM_A670QS: 'Film Studies',
  AQA_GCSE_ENGLANG_8700: 'English Language',
  OCR_ALEVEL_PSYCH_H569: 'Psychology',
  OCR_ALEVEL_SOC_H583: 'Sociology',
  EDX_ALEVEL_GEOG_9GE0: 'Geography',
  AQA_ALEVEL_ART_7202: 'Fine Art',
  OCR_ALEVEL_ART_H601: 'Fine Art',
  AQA_GCSE_HIST_8145: 'History',
  EDX_GCSE_HIST_1HI0: 'History',
  EDX_GCSE_GEOG_1GA0: 'Geography A',
  EDX_GCSE_GEOG_1GB0: 'Geography B',
  AQA_GCSE_ENGLIT_8702: 'English Literature',
  EDUQAS_GCSE_ENGLANG_C700QS: 'English Language',
  AQA_GCSE_SPAN_8692: 'Spanish',
  EDUQAS_GCSE_RS_C120QS: 'Religious Studies',
  AQA_GCSE_DRAMA_8261: 'Drama',
  AQA_GCSE_FOOD_8585: 'Food Preparation and Nutrition',
};

// Some subjects offer more than one atomic set. The catalogue id suffix names
// the set so students can tell them apart.
const setVariants = {
  _Y1_APPLIED: ['Year 1 Statistics and Mechanics', 'Recall cards and worked explanations, grouped by chapter.'],
  _EVIDENCE: ['Exam evidence', 'Studies, findings and evidence for exam answers.'],
  _QUOTES: ['Key quotations', 'Short quotations and what they show.'],
  _CONTEXT: ['Context', 'Context and themes linked to the set texts.'],
  _CRITICS: ['Critics and interpretations', 'Critical views and ways to read the texts.'],
  _MARK: ['Exam technique', 'Model answers, marking points and common traps.'],
  _EXAM: ['Exam knowledge', 'One fact per card that you can use as evidence in an exam answer.'],
  _ARGUE: ['Exam arguments', 'One argument per card: evidence for or against likely questions, significance, causes and change.'],
  _BACK: ['Background knowledge', 'Context and detail that is not needed as exam evidence. No card is also in Exam knowledge.'],
  _FULL: ['Full set', 'Every exam knowledge card plus background knowledge.'],
  _CONTENT: ['Key content', 'Definitions, concepts, institutions and thinkers\' ideas from the specification.'],
  _EXAMPLES: ['Exam examples', 'Acts, cases, events and figures you can use as evidence. Updated every week.'],
  _SETTEXTS: ['Set texts', 'Plot, characters, context and original staging for your set texts.'],
  _TERMS: ['Key terminology', 'One drama term per card: character, voice, movement, rehearsal, staging, design and structure.'],
  _CASES: ['Case studies', 'Facts from widely taught case studies. Check they match the ones your class uses.'],
  _VOCAB: ['Vocabulary list', 'Every word on the official vocabulary list, grouped by word type and tier.'],
  _GRAMMAR: ['Grammar', 'Verb forms, tenses, pronouns and structures, one rule or form per card.'],
  _FORMULAE: ['Formulas and methods', 'Key formulas, rules and methods, one per card.'],
  _SETFILMS: ['Set films', 'Facts about each set film: makers, plot, characters, style and context, one per card.'],
  _AIC: ['An Inspector Calls characters', 'Each character from a performer\'s, director\'s and designer\'s point of view.'],
  _BACKGROUND: ['Background knowledge', 'Useful context, such as election winners and book titles. No card is also in Key content or Exam examples.'],
};
const setVariant = (id) => Object.entries(setVariants).find(([suffix]) => String(id).endsWith(suffix))?.[1] || null;

// The shared packages stay at their original download pages. Students can
// import those packages to a private deck using the same Anki workflow.
const sharedGcseDecks = [
  ['Biology', '377190157', 'EDX_GCSE_BIOL_1BI0'],
  ['Chemistry', '526813556', 'EDX_GCSE_CHEM_1CH0'],
  ['Physics', '642243480', 'EDX_GCSE_PHYS_1PH0'],
].map(([subject, id, subjectId]) => ({
  id: `ankiweb-${id}`,
  subject_id: subjectId,
  title: `GCSE ${subject} Triple Science`,
  subject,
  board: 'Edexcel',
  qualification: 'GCSE',
  deck_type: 'Shared deck',
  status: 'external',
  sourceUrl: `https://ankiweb.net/shared/info/${id}`,
  description: 'Paper 1 and Paper 2 from the original AnkiWeb author.',
}));

// Sets that are closed to new adds. Students who already added one keep it
// (its entry stays in the list so their copy still opens), but the catalogue
// no longer offers it.
const closedSets = new Set(['AQA_ALEVEL_PSYCH_7182_ATOMIC', 'AQA_ALEVEL_SOC_7192_ATOMIC']);

export async function listCatalogue() {
  if (!hasCloudAccount()) return { entries: sharedGcseDecks, schoolEligible: false };
  const catalogue = await (await connection()).rpc('flashcard_list_catalogue');
  return {
    ...catalogue,
    entries: [...catalogue.entries.filter((entry) => entry.status !== 'retired').map((entry) => ({
      ...entry,
      subject: subjectLabels[entry.subject_id] ?? entry.subject_id,
      board: entry.exam_board,
      deck_type: setVariant(entry.id)?.[0] || (entry.deck_type === 'atomic' ? 'Atomic' : 'Mark scheme'),
      available: entry.status === 'published',
      closed: closedSets.has(entry.id),
      description: setVariant(entry.id)?.[1] || (entry.deck_type === 'atomic' ? 'Short questions that test one idea at a time.' : 'Practise the wording and steps that earn marks.'),
    })), ...sharedGcseDecks],
  };
}

/** Remove a PurePastPapers set from the student's sets. Progress is kept for re-adding. */
export async function removeCatalogueDeck(id) {
  return (await connection()).rpc('flashcard_unsubscribe_catalogue', { p_catalogue_id: id });
}

export async function addCatalogueDeck(id) {
  if (closedSets.has(id)) throw new FlashcardError('This set is no longer available to add.');
  const result = await (await connection()).rpc('flashcard_add_catalogue_deck', { p_catalogue_id: id });
  if (result?.status !== 'added') throw new FlashcardError('This catalogue deck is unavailable for your account.');
  return result;
}
