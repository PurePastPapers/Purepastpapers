// Unfinished answers saved to the student's account, so a draft typed on one
// device opens on another. The device copy (localStorage / IndexedDB) is still
// written first; this module copies it to the account a moment later, keeps an
// outbox for writes made offline, and reports a short status for the page.
//
// Keys look like `practice:<subject>:<part key>` or `homework:<homework id>`.
// Every payload carries saved_at; the newest copy wins on every device.

import * as api from './api.js';
import { deleteAnswerDrafts, loadAnswerDrafts, saveAnswerDraft } from './adapters/supabase-adapter.js';

const DELAY_MS = 1200;
const timers = new Map();
const listeners = new Set();
let status = { state: 'idle', at: null };

const outboxKey = owner => `ppp:draft-outbox:${owner}`;
function readOutbox(owner) {
  try { return JSON.parse(localStorage.getItem(outboxKey(owner)) || '{}'); } catch { return {}; }
}
function writeOutbox(owner, outbox) {
  try {
    if (Object.keys(outbox).length) localStorage.setItem(outboxKey(owner), JSON.stringify(outbox));
    else localStorage.removeItem(outboxKey(owner));
  } catch { /* the device copy is still saved by the page */ }
}

function setStatus(state) {
  status = { state, at: new Date() };
  for (const listener of listeners) { try { listener(status); } catch { /* one page's error must not stop others */ } }
}

/** Whether drafts go to an account (signed-in cloud accounts only; guests and demo accounts stay on the device). */
export const enabled = () => Boolean(api.cloudAccountId());

/** Follow the save status: { state: 'idle' | 'saving' | 'saved' | 'offline' | 'error', at }. Returns an unsubscribe. */
export function onStatus(listener) {
  listeners.add(listener);
  listener(status);
  return () => listeners.delete(listener);
}

/** Drafts on the account whose key starts with the prefix, as { key: { payload, savedAt } }. Empty when signed out or offline. */
export async function load(prefix) {
  const owner = api.cloudAccountId();
  if (!owner || (globalThis.navigator && navigator.onLine === false)) return {};
  void flush();
  const rows = await loadAnswerDrafts(owner, prefix).catch(() => []);
  if (api.cloudAccountId() !== owner) return {};
  // A write still waiting in this device's outbox is newer than what the account returned.
  const outbox = readOutbox(owner);
  const result = {};
  for (const row of rows) result[row.key] = { payload: row.payload, savedAt: row.savedAt };
  for (const [key, entry] of Object.entries(outbox)) {
    if (!key.startsWith(prefix) || entry.deleted) continue;
    if (!result[key] || entry.savedAt > result[key].savedAt) result[key] = { payload: entry.payload, savedAt: entry.savedAt };
  }
  return result;
}

/** Queue a draft for the account. payload must be JSON; savedAt defaults to now. */
export function save(key, payload, savedAt = new Date().toISOString()) {
  const owner = api.cloudAccountId();
  if (!owner) return;
  const outbox = readOutbox(owner);
  outbox[key] = { payload, savedAt };
  writeOutbox(owner, outbox);
  setStatus(navigator.onLine === false ? 'offline' : 'saving');
  clearTimeout(timers.get(key));
  timers.set(key, setTimeout(() => { timers.delete(key); void flush(); }, DELAY_MS));
}

/** Remove drafts from the account (they became attempts, or the homework was handed in). */
export function remove(keys, { olderThan = null } = {}) {
  const owner = api.cloudAccountId();
  if (!owner || !keys.length) return;
  const outbox = readOutbox(owner);
  for (const key of keys) {
    clearTimeout(timers.get(key));
    if (!olderThan || !outbox[key] || outbox[key].savedAt <= olderThan) outbox[key] = { deleted: true, olderThan, savedAt: new Date().toISOString() };
  }
  writeOutbox(owner, outbox);
  void flush();
}

let flushing = null;
/** Send everything waiting in the outbox. Safe to call often. */
export function flush() {
  if (flushing) return flushing.then(() => (Object.keys(readOutbox(api.cloudAccountId() || '')).length ? flush() : undefined));
  const owner = api.cloudAccountId();
  if (!owner) return Promise.resolve();
  flushing = (async () => {
    const outbox = readOutbox(owner);
    const entries = Object.entries(outbox);
    if (!entries.length) return;
    if (navigator.onLine === false) { setStatus('offline'); return; }
    setStatus('saving');
    let failed = false;
    for (const [key, entry] of entries) {
      try {
        if (entry.deleted) await deleteAnswerDrafts(owner, [key], { olderThan: entry.olderThan });
        else await saveAnswerDraft(owner, key, entry.payload, entry.savedAt);
        if (api.cloudAccountId() !== owner) return;
        const latest = readOutbox(owner);
        if (latest[key]?.savedAt === entry.savedAt) { delete latest[key]; writeOutbox(owner, latest); }
      } catch {
        failed = true;
      }
    }
    setStatus(failed ? (navigator.onLine === false ? 'offline' : 'error') : 'saved');
  })().finally(() => { flushing = null; });
  return flushing;
}

if (globalThis.addEventListener) {
  addEventListener('online', () => { void flush(); });
  addEventListener('offline', () => { if (status.state === 'saving' || status.state === 'saved') setStatus('offline'); });
  addEventListener('pagehide', () => { for (const timer of timers.values()) clearTimeout(timer); timers.clear(); void flush(); });
}

/** Words for the status line under an answer box. */
export function statusText({ state }) {
  switch (state) {
    case 'saving': return 'Saving to your account…';
    case 'saved': return 'Saved to your account';
    case 'offline': return 'Saved on this device. It goes to your account when you are back online.';
    case 'error': return 'Saved on this device. Could not reach your account, so it will try again.';
    default: return '';
  }
}
