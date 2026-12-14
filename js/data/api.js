// The single doorway between the UI and stored user data (PRD 8.1).
// Views call these functions and never touch localStorage or a database directly, so the
// backend can change by swapping the adapter below without rewriting any UI.

import { APP, LIMITS } from '../config/app.config.js';
import { createBus } from '../core/bus.js';
import { uid } from '../core/utils.js';
import { latestByQuestion } from '../engine/analytics.js';
import { localAdapter } from './adapters/local-adapter.js?v=exported-tests-2';
import { getClient, deleteInkConflict, deleteInkResponse, listInkDraftsForPart, loadInkHead, loadInkResponses, saveInkResponse, supabaseAdapter } from './adapters/supabase-adapter.js';
import * as ink from './ink.js';
import { SUPABASE_CONFIGURED } from '../config/supabase.config.js';
import { PRIVACY_POLICY_VERSION, PRIVACY_REQUIRED_FROM } from '../config/privacy.config.js';
import { LEGACY_SPEC_IDS } from '../config/spec-id-migrations.js';
import { mergeProgressDocuments, paperAttemptKey } from './progress-merge.js';
import { isExportedTest, isOfflineSession, isStoredTestExport, putExport, putOfflineAttempt, removeOfflinePart, removeTestExport } from './offline-progress.js';

const guestExportsKey = `${APP.storageNamespace}:guest-pdf-tests`;

function guestProgress() {
  const doc = emptyProgress('guest');
  try {
    const saved = JSON.parse(sessionStorage.getItem(guestExportsKey) || 'null');
    if (saved) Object.assign(doc, saved);
  } catch {}
  return normalise(doc, 'guest');
}

/** The cloud adapter is the default when configured; the disposable demo account runs on the browser-only adapter. */
const backendAdapter = SUPABASE_CONFIGURED ? supabaseAdapter : localAdapter;
const legacyModeKey = `${APP.storageNamespace}:legacy-mode`;
let activeAdapter = backendAdapter;

function setLegacyMode(enabled) {
  try {
    if (enabled) localStorage.setItem(legacyModeKey, '1');
    else localStorage.removeItem(legacyModeKey);
  } catch {}
}

function isLegacyMode() {
  try { return localStorage.getItem(legacyModeKey) === '1'; } catch { return false; }
}

/** Emits 'auth' (user | null) and 'progress' (the progress document). */
export const events = createBus();

let user = null;
let progress = null;
let learnedCache = null;
let progressBase = null;
let progressViewBase = null;
let progressWrites = Promise.resolve();

/** PRD 8.4 user_progress document, plus sessions, custom tests and preferences. */
const emptyProgress = (userId) => ({
  user_id: userId,
  schema_version: 1,
  enrolled_subjects: [],
  learned_spec_points: [],
  learned_textbook_sections: [],
  question_attempts: [],
  paper_attempts: [],
  saved_answers: [], // goes saved to mark later: { attempt_id, question_id, subject_id, answer, timestamp, updated_at, session_id?, group_attempt_id? }
  custom_tests: [],
  sessions: [],
  mistakes: [], // the mistake log (js/engine/mistakes.js), only for accounts with the 'mistakes' preview
  preferences: {},
});

function normalise(document, userId) {
  const base = emptyProgress(userId);
  const merged = { ...base, ...(document || {}), user_id: userId };
  for (const key of ['enrolled_subjects', 'learned_spec_points', 'learned_textbook_sections', 'question_attempts', 'paper_attempts', 'saved_answers', 'custom_tests', 'sessions', 'mistakes']) {
    if (!Array.isArray(merged[key])) merged[key] = [];
  }
  if (!merged.preferences || typeof merged.preferences !== 'object') merged.preferences = {};
  // Every go at a question has an id, so any one of them can be changed later.
  // Older records get a stable id from their question and date, so it is the same on every load.
  for (const entry of [...merged.question_attempts, ...merged.saved_answers]) entry.attempt_id ||= `att_${entry.question_id}_${entry.timestamp}`;
  merged.learned_spec_points = migrateLearnedIds(merged.learned_spec_points);
  return merged;
}

/** Expand retired runtime skill ids into the official statements that replaced them. */
export function migrateLearnedIds(ids) {
  return [...new Set(ids.flatMap((id) => LEGACY_SPEC_IDS[id] || [id]))];
}

function requireProgress() {
  if (!progress) throw new Error('You need to be logged in to do that.');
  return progress;
}

// Serialise all account document changes, including exported-test and ink saves.
// The preceding local snapshot lets queued edits be rebased onto the document
// that actually committed, including independent changes from another device.
function queueProgressWrite(update = null) {
  const owner = user.user_id, adapter = activeAdapter, doc = progress;
  const snapshot = structuredClone(doc);
  const submissionBase = structuredClone(progressViewBase || progressBase || emptyProgress(owner));
  progressViewBase = structuredClone(snapshot);
  const previous = progressWrites;
  const write = previous.catch(() => null).then(async prior => {
    if (user?.user_id !== owner || activeAdapter !== adapter || progress !== doc) throw new Error('Your account changed. Please sign in again.');
    const same = prior?.owner === owner && prior.doc === doc;
    const base = same ? prior.fresh : structuredClone(progressBase || emptyProgress(owner));
    const desired = same ? mergeProgressDocuments(submissionBase, snapshot, base) : snapshot;
    let value;
    const fresh = normalise(await adapter.updateProgress(owner, remote => {
      const merged = mergeProgressDocuments(base, desired, normalise(remote, owner));
      if (update) value = update(merged);
      return merged;
    }), owner);
    if (user?.user_id !== owner || activeAdapter !== adapter || progress !== doc) throw new Error('Your account changed. Please sign in again.');
    try {
      // Rebase both the visible document and the most recently submitted local
      // image. A later edit may have observed a remote addition since submission.
      const view = mergeProgressDocuments(desired, progressViewBase, fresh);
      const visible = mergeProgressDocuments(desired, doc, fresh);
      progressBase = structuredClone(fresh);
      progressViewBase = view;
      Object.assign(doc, visible);
    } catch { /* A pending edit is retained locally and its own save will report a conflict. */ }
    learnedCache = null;
    // Every committed cloud write, silent or not: the mistake log looks for new low marks here.
    queueMicrotask(() => events.emit('saved', doc));
    return { owner, doc, snapshot, fresh, value };
  });
  progressWrites = write;
  return write;
}

async function persist({ silent = false } = {}) {
  if (user) await queueProgressWrite();
  if (!silent) events.emit('progress', progress);
}

// ─────────────────────────────── privacy policy ───────────────────────────────
// A cloud account must have agreed to the current privacy policy before anything is loaded or
// saved for it. Until it has, the site stays in guest mode and the app asks (event 'privacy').

let privacyPending = null; // { user, agreedBefore, isNew } while the app is asking

/** True when this account has agreed to the current version, recording an agreement it gave at sign-up. */
async function hasCurrentPrivacyAgreement(authUser) {
  // Ticked on the email sign-up form: Supabase Auth keeps that with the account. Copy it into the
  // agreements table too (the callback page usually has already; a repeat is ignored).
  if (authUser.privacy_signup_version === PRIVACY_POLICY_VERSION) {
    supabaseAdapter.recordPrivacyAgreement(authUser.user_id, 'signup').catch((error) => console.warn(error));
    return { agreed: true, agreedBefore: true };
  }
  const versions = await supabaseAdapter.privacyAgreements();
  if (versions.includes(PRIVACY_POLICY_VERSION)) return { agreed: true, agreedBefore: true };
  return { agreed: false, agreedBefore: versions.length > 0 };
}

function holdForPrivacy(authUser, agreedBefore, guestDoc = null) {
  const created = Date.parse(authUser.created_at);
  privacyPending = {
    user: authUser,
    agreedBefore,
    // Made after online agreement began and never agreed: declining removes the account.
    isNew: !agreedBefore && Number.isFinite(created) && created >= Date.parse(PRIVACY_REQUIRED_FROM),
  };
  user = null;
  activeAdapter = backendAdapter;
  progress = guestDoc || guestProgress();
  progressBase = null;
  progressViewBase = null;
  learnedCache = null;
}

/** { name, email, agreedBefore, isNew } while the site is waiting for an answer, else null. */
export function privacyQuestion() {
  if (!privacyPending) return null;
  const { user: pendingUser, agreedBefore, isNew } = privacyPending;
  return { name: pendingUser.display_name, email: pendingUser.email, agreedBefore, isNew };
}

/** The student agreed (and confirmed they are 13+ or a parent agreed): record it and open the account. */
export async function acceptPrivacy() {
  if (!privacyPending) return user;
  await supabaseAdapter.recordPrivacyAgreement(privacyPending.user.user_id, 'prompt');
  privacyPending = null;
  await init();
  events.emit('auth', user);
  return user;
}

/**
 * The student declined. An existing account is signed out and kept (they can agree next time);
 * a new account that never agreed is deleted. Either way the site carries on in guest mode.
 * Returns { deleted }.
 */
export async function declinePrivacy() {
  if (!privacyPending) return { deleted: false };
  const { user: pendingUser, isNew } = privacyPending;
  privacyPending = null;
  try {
    if (isNew) {
      await supabaseAdapter.deleteUser(pendingUser.user_id, pendingUser.email);
      if (globalThis.indexedDB) await ink.deleteInkOwnerData(pendingUser.user_id).catch(() => {});
    } else {
      await supabaseAdapter.signOut();
    }
  } catch (error) {
    // Never leave the account signed in after a refusal.
    await supabaseAdapter.signOut().catch(() => {});
    if (isNew) throw error;
  }
  user = null;
  activeAdapter = backendAdapter;
  progress = guestProgress();
  learnedCache = null;
  events.emit('auth', null);
  return { deleted: isNew };
}

// ───────────────────────────────── accounts ─────────────────────────────────

/** Restores the logged-in user (if any). Call once at start-up. */
export async function init() {
  activeAdapter = backendAdapter;
  privacyPending = null;
  try {
    user = await activeAdapter.currentUser();
  } catch (error) {
    // Keep public browsing available if Auth or the network is temporarily unavailable.
    console.warn('Supabase session could not be restored:', error);
    user = null;
  }
  if (!user && SUPABASE_CONFIGURED && isLegacyMode()) {
    try {
      user = await localAdapter.currentUser();
      if (user) activeAdapter = localAdapter;
      else setLegacyMode(false);
    } catch (error) {
      console.warn('Legacy browser account could not be restored:', error);
      user = null;
      setLegacyMode(false);
    }
  }
  // A confirmed session means nothing is waiting any more (for example the email link was
  // opened in another tab), so the sign-up form must not stay paused for this browser.
  if (user) setAwaitingConfirmation(null);
  if (user && activeAdapter === supabaseAdapter) {
    try {
      const { agreed, agreedBefore } = await hasCurrentPrivacyAgreement(user);
      if (!agreed) {
        holdForPrivacy(user, agreedBefore);
        return null;
      }
    } catch (error) {
      // Without knowing, nothing may be loaded or saved: carry on as a guest.
      console.warn('Privacy agreement could not be checked; continuing with public browsing:', error);
      user = null;
      progress = guestProgress();
      learnedCache = null;
      return null;
    }
  }
  if (user) {
    try {
      let saved = await activeAdapter.loadProgress(user.user_id);
      if (!saved && activeAdapter === supabaseAdapter) {
        await supabaseAdapter.restorePendingSignup(user.email, user.user_id);
        saved = await activeAdapter.loadProgress(user.user_id);
      }
      progress = normalise(saved, user.user_id);
      progressBase = structuredClone(progress);
      progressViewBase = structuredClone(progress);
    } catch (error) {
      // Never replace a cloud snapshot with an empty guest document after a read failure.
      console.warn('Saved progress could not be restored; continuing with public browsing:', error);
      user = null;
      activeAdapter = backendAdapter;
      progress = guestProgress();
    }
  } else {
    progress = guestProgress();
  }
  learnedCache = null;
  if (user) syncInk().catch(() => {});
  return user;
}

export const currentUser = () => user;
export const isSignedIn = () => Boolean(user);
export const cloudAccountId = () => activeAdapter === supabaseAdapter ? user?.user_id ?? null : null;
const inkOwner = () => user?.user_id || 'guest';
const inkCloud = { deleteInkConflict, deleteInkResponse, loadInkHead, loadInkResponses, saveInkResponse };
const inkAdapter = () => user && activeAdapter === supabaseAdapter ? inkCloud : null;
export const inkRepository = () => ink.createInkRepository(inkOwner());
export async function loadInkState(responseId, partId, { waitForCloudMs } = {}) {
  const owner = inkOwner();
  const adapter = inkAdapter();
  const repository = ink.createInkRepository(owner);
  if (adapter && globalThis.navigator?.onLine !== false) {
    const controller = waitForCloudMs === undefined ? null : new AbortController();
    let timer;
    try {
      const synced = ink.loadSyncedInk(owner, responseId, partId, adapter, { signal: controller?.signal });
      if (!controller) return await synced;
      const deadline = new Promise((resolve, reject) => {
        timer = setTimeout(() => {
          controller.abort();
          reject(controller.signal.reason);
        }, waitForCloudMs);
      });
      return await Promise.race([synced, deadline]);
    }
    catch { /* local handwriting remains usable offline */ }
    finally { clearTimeout(timer); }
  }
  const records = (await repository.listByResponse(responseId)).filter(record => record.partId === partId);
  return { record: records.find(record => !record.conflict) || null, conflicts: records.filter(record => record.conflict) };
}
globalThis.addEventListener?.('online', () => syncInk().catch(() => {}));
globalThis.document?.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') syncInk().catch(() => {});
});
export const loadInk = async (responseId, partId) => (await loadInkState(responseId, partId)).record;
export async function listInkForPart(partId) {
  if (!inkAdapter() || globalThis.navigator?.onLine === false) return [];
  return listInkDraftsForPart(inkOwner(), partId);
}
const syncingInk = new Map();
export async function syncInk(response = null) {
  const adapter = inkAdapter();
  if (!adapter || !globalThis.indexedDB || globalThis.navigator?.onLine === false) return false;
  const owner = inkOwner();
  const done = (syncingInk.get(owner) || Promise.resolve()).catch(() => {}).then(() =>
    inkOwner() === owner ? ink.syncInkOutbox(owner, adapter, response) : { failed: 0, conflicts: 0 });
  syncingInk.set(owner, done);
  try {
    const { failed, conflicts } = await done;
    if (failed) throw new Error('Some handwriting could not be synced. Try again when you’re online.');
    return inkOwner() === owner && !conflicts;
  } finally {
    if (syncingInk.get(owner) === done) syncingInk.delete(owner);
  }
}

export function resolveInkConflict(responseId, partId, conflict, options) {
  return ink.resolveInkConflict(inkOwner(), responseId, partId, conflict, options, inkAdapter());
}

function guestInkReferences(doc) {
  const refs = new Map();
  for (const attempt of [...doc.question_attempts, ...doc.saved_answers]) {
    if (attempt.has_ink) refs.set(attempt.attempt_id, attempt.question_id);
  }
  try {
    const prefix = `${APP.storageNamespace}:practice:guest:`;
    for (let i = 0; i < sessionStorage.length; i++) {
      const key = sessionStorage.key(i);
      if (!key?.startsWith(prefix)) continue;
      const drafts = JSON.parse(sessionStorage.getItem(key) || '{}').inkAttempts;
      for (const parts of Object.values(drafts || {})) {
        for (const [partId, responseId] of Object.entries(parts)) if (typeof responseId === 'string') refs.set(responseId, partId);
      }
    }
  } catch {}
  return [...refs].slice(0, 1000);
}

async function deleteAttemptInk(attempt) {
  if (!attempt?.has_ink) return;
  const owner = inkOwner();
  const adapter = inkAdapter();
  if (adapter?.deleteInkResponse) await adapter.deleteInkResponse(owner, attempt.attempt_id, attempt.question_id);
  await ink.createInkRepository(owner).remove(attempt.attempt_id, attempt.question_id);
}
export const backendInfo = () => ({ id: activeAdapter.id, label: activeAdapter.label, syncsAcrossDevices: activeAdapter.syncsAcrossDevices, cloudConfigured: SUPABASE_CONFIGURED });

/** Starts "Continue with Google" (cloud accounts only). The browser leaves for Google and returns to auth-callback.html. */
/** `privacyAgreed` must be true: the student ticked the privacy agreement first. */
export async function signInWithGoogle(options = {}) {
  if (!SUPABASE_CONFIGURED) throw new Error('Google sign-in needs cloud accounts, which are not configured.');
  // Guest practice lives in memory and would be lost when the browser leaves for Google. Stage it in
  // this tab; the callback copies it into the account only if that account is brand new (see the adapter).
  const guest = !user && progress ? { progress, inkReferences: guestInkReferences(progress) } : null;
  return supabaseAdapter.signInWithGoogle({ ...options, guest });
}

/** `initialProgress` (optional) pre-fills the new account — used by the demo account. */
export async function signUp({ initialProgress = null, redirectTo = null, ...details }) {
  const chosenAdapter = details.isDemo ? localAdapter : backendAdapter;
  const guestProgress = !user ? progress : null;
  const guestInk = guestProgress ? guestInkReferences(guestProgress) : [];
  activeAdapter = chosenAdapter;
  if (chosenAdapter === supabaseAdapter) setLegacyMode(false);
  else if (SUPABASE_CONFIGURED && details.isDemo) setLegacyMode(true);
  if (chosenAdapter === supabaseAdapter && guestProgress) {
    await supabaseAdapter.stagePendingSignup(details.email, guestProgress, redirectTo, guestInk);
  }
  let created;
  try {
    created = await chosenAdapter.signUp({ ...details, redirectTo });
  } catch (error) {
    activeAdapter = backendAdapter;
    throw error;
  }
  if (created?.pendingConfirmation) {
    user = null;
    progress = guestProgress || emptyProgress('guest');
    learnedCache = null;
    return null;
  }
  user = created;
  if (chosenAdapter === supabaseAdapter) await supabaseAdapter.recordPrivacyAgreement(user.user_id, 'signup').catch((error) => console.warn(error));
  // Carry a guest's browser search and unsaved question draft into the new account.
  if (guestProgress && typeof sessionStorage !== 'undefined') {
    const prefix = `${APP.storageNamespace}:practice:guest:`;
    try {
      const drafts = [];
      for (let i = 0; i < sessionStorage.length; i++) {
        const key = sessionStorage.key(i);
        if (key?.startsWith(prefix)) drafts.push([key, sessionStorage.getItem(key)]);
      }
      for (const [key, value] of drafts) {
        const accountKey = `${APP.storageNamespace}:practice:${user.user_id}:${key.slice(prefix.length)}`;
        localStorage.setItem(accountKey, value);
        sessionStorage.removeItem(key);
      }
    } catch { /* storage may be unavailable; progress remains intact */ }
  }
  progress = normalise(initialProgress || guestProgress, user.user_id);
  progressBase = structuredClone(progress);
  progressViewBase = structuredClone(progress);
  learnedCache = null;
  try {
    await activeAdapter.saveProgress(user.user_id, progress);
    await ink.adoptGuestInk(user.user_id, guestInk).catch(() => {});
    if (chosenAdapter === supabaseAdapter) await supabaseAdapter.clearPendingSignup(details.email);
  } catch (error) {
    user = null;
    activeAdapter = backendAdapter;
    throw error;
  }
  events.emit('auth', user);
  return user;
}

/** Sends the sign-up confirmation email again (cloud accounts only). */
export async function resendConfirmation(email) {
  if (!backendAdapter.resendConfirmation) throw new Error('Confirmation emails are not used for this account type.');
  return backendAdapter.resendConfirmation(email);
}

/** Confirms a new cloud account with the code from its confirmation email. */
export async function verifySignupCode(email, code) {
  if (!backendAdapter.verifySignupCode) throw new Error('Confirmation codes are not used for this account type.');
  return backendAdapter.verifySignupCode(email, code);
}

// The email this browser is waiting to see confirmed, so the sign-up form can pause instead of
// sending another email (a new email cancels the code and link in the previous one).
const awaitingKey = `${APP.storageNamespace}:awaiting-confirmation`;
// Codes and links last an hour, so after that the form stops waiting.
const AWAIT_FOR = 60 * 60 * 1000;

/** { email, name, sentAt } while a sign-up confirmation is pending in this browser, else null. */
export function awaitingConfirmation() {
  try {
    const record = JSON.parse(localStorage.getItem(awaitingKey) || 'null');
    if (record?.email && Date.now() - record.sentAt < AWAIT_FOR) return record;
  } catch { /* storage blocked or bad JSON */ }
  return null;
}

export function setAwaitingConfirmation(record) {
  try {
    if (record) localStorage.setItem(awaitingKey, JSON.stringify({ ...record, sentAt: record.sentAt || Date.now() }));
    else localStorage.removeItem(awaitingKey);
  } catch { /* the form still works, it just can't pause after a reload */ }
}

/** Watches for the confirmation link being opened in this browser. Returns a stop function. */
export function watchConfirmation(email, onConfirmed) {
  return backendAdapter.watchConfirmation?.(email, onConfirmed) || (() => {});
}

/** Loads the newly confirmed account and its progress, then tells the app it is signed in. */
export async function finishConfirmedSignup() {
  setAwaitingConfirmation(null);
  await init();
  if (privacyPending) events.emit('privacy', privacyQuestion());
  else events.emit('auth', user);
  return user;
}

/** Deletes a leftover demo profile (for example from a tab closed without leaving the demo). */
export async function discardDemo(details) {
  try {
    const leftover = await localAdapter.signIn(details);
    if (leftover.is_demo) await localAdapter.deleteUser(leftover.user_id);
    else await localAdapter.signOut();
  } catch {
    // no demo profile in this browser yet
  }
}

export async function signIn(details) {
  const previousUser = user;
  const previousAdapter = activeAdapter;
  const previousProgress = progress || emptyProgress('guest');
  const previousLearnedCache = learnedCache;
  const previousProgressBase = progressBase;
  const previousProgressViewBase = progressViewBase;
  activeAdapter = backendAdapter;
  try {
    user = await activeAdapter.signIn(details);
    setAwaitingConfirmation(null);
    setLegacyMode(false);
    if (activeAdapter === supabaseAdapter) {
      // Nothing may load for this account until its privacy agreement is known.
      const { agreed, agreedBefore } = await hasCurrentPrivacyAgreement(user).catch(async (error) => {
        await supabaseAdapter.signOut().catch(() => {});
        throw error;
      });
      if (!agreed) {
        holdForPrivacy(user, agreedBefore, previousUser ? null : previousProgress);
        events.emit('privacy', privacyQuestion());
        return null;
      }
    }
    let saved = await activeAdapter.loadProgress(user.user_id);
    if (!saved && activeAdapter === supabaseAdapter) {
      await supabaseAdapter.restorePendingSignup(user.email, user.user_id);
      saved = await activeAdapter.loadProgress(user.user_id);
    }
    progress = normalise(saved, user.user_id);
    progressBase = structuredClone(progress);
    progressViewBase = structuredClone(progress);
    learnedCache = null;
    events.emit('auth', user);
    return user;
  } catch (error) {
    // Restore the prior guest/account state on a failed login or progress read.
    user = previousUser;
    activeAdapter = previousAdapter;
    progress = previousProgress;
    learnedCache = previousLearnedCache;
    progressBase = previousProgressBase;
    progressViewBase = previousProgressViewBase;
    throw error;
  }
}

/**
 * Whether the signed-in account may open the Content Studio. Owners are listed in the
 * Supabase table public.site_owners; browser-only and demo accounts are never owners.
 * The answer is cached per account for this visit.
 */
let ownerCheck = null;
export function isSiteOwner() {
  if (!user || user.is_demo || activeAdapter !== supabaseAdapter) return Promise.resolve(false);
  if (ownerCheck?.userId !== user.user_id) {
    const userId = user.user_id;
    const promise = supabaseAdapter.isSiteOwner().catch((error) => {
      console.warn(error);
      if (ownerCheck?.promise === promise) ownerCheck = null; // try again next time
      return false;
    });
    ownerCheck = { userId, promise };
  }
  return ownerCheck.promise;
}

/**
 * Whether a feature that is still being tried out (for example 'completion', the 100% page)
 * is switched on for the signed-in account. The early-access list is the Supabase table
 * ppp_preview_private.member, read only through public.preview_feature_enabled. Browser-only
 * and demo accounts are never on it. The answer is cached per account and feature for this visit.
 */
const previewChecks = new Map();
export function previewFeature(feature) {
  if (!user || user.is_demo || activeAdapter !== supabaseAdapter) return Promise.resolve(false);
  const key = `${user.user_id}:${feature}`;
  if (!previewChecks.has(key)) {
    const promise = (async () => {
      const client = await getClient();
      const { data, error } = await client.rpc('preview_feature_enabled', { p_feature: feature });
      if (error) throw error;
      return data === true;
    })().catch((error) => {
      console.warn(error);
      if (previewChecks.get(key) === promise) previewChecks.delete(key); // try again next time
      return false;
    });
    previewChecks.set(key, promise);
  }
  return previewChecks.get(key);
}

/**
 * The coin league on the 100% page (supabase/migrations/20261209180000_coin_league.sql):
 * null unless an administrator has invited this account. Other members' marks per day come
 * back only once this account has joined. Browser-only and demo accounts never have one.
 */
async function leagueCall(name, args) {
  if (!user || user.is_demo || activeAdapter !== supabaseAdapter) return null;
  const client = await getClient();
  const { data, error } = await client.rpc(name, args);
  if (error) throw error;
  return data ?? null;
}
export const coinLeague = () => leagueCall('coin_league');
export const joinCoinLeague = ({ ticker, icon }) => leagueCall('coin_league_join', { p_ticker: ticker, p_icon: icon });
export const leaveCoinLeague = () => leagueCall('coin_league_leave');

export const requestPasswordReset = (email) => backendAdapter.requestPasswordReset(email);
export const setNewPassword = (password) => backendAdapter.setNewPassword(password);
export const isPasswordRecoverySession = () => activeAdapter === supabaseAdapter && supabaseAdapter.hasPasswordRecoverySession(user?.user_id);

export async function signOut() {
  // The demo account is thrown away when you leave it, so the next visitor gets it back
  // exactly as it was built (owner request, 2026-11-13). enterDemoAccount() rebuilds it.
  if (user?.is_demo) await activeAdapter.deleteUser(user.user_id);
  else await activeAdapter.signOut();
  user = null;
  setLegacyMode(false);
  activeAdapter = backendAdapter;
  progress = guestProgress();
  learnedCache = null;
  events.emit('auth', null);
}

export async function updateProfile(patch) {
  user = await activeAdapter.updateUser(user.user_id, patch);
  events.emit('auth', user);
  return user;
}

export const changePassword = (currentPassword, newPassword) => activeAdapter.changePassword(user.user_id, currentPassword, newPassword);

export async function deleteAccount() {
  const owner = user.user_id;
  await activeAdapter.deleteUser(owner, user.email);
  if (globalThis.indexedDB) await import('./homework-drafts.js').then(store => store.clearOwner(owner)).catch(() => {});
  if (globalThis.indexedDB) await ink.deleteInkOwnerData(owner).catch(() => {});
  user = null;
  setLegacyMode(false);
  activeAdapter = backendAdapter;
  progress = guestProgress();
  learnedCache = null;
  events.emit('auth', null);
}

// ───────────────────────────────── progress ─────────────────────────────────

/** The live user_progress document. Treat it as read-only; change it through the functions below. */
export const getProgress = () => requireProgress();

export async function setEnrolled(subjectId, enrolled) {
  const doc = requireProgress();
  const set = new Set(doc.enrolled_subjects);
  if (enrolled) set.add(subjectId);
  else set.delete(subjectId);
  doc.enrolled_subjects = [...set];
  await persist();
}

/** The student's learned spec points as a Set (the input to the filtering engine). */
export function learnedSet() {
  learnedCache ??= new Set([...requireProgress().learned_spec_points, ...requireProgress().learned_textbook_sections]);
  return learnedCache;
}

export async function setLearned(specPointIds, learned) {
  const doc = requireProgress();
  const set = new Set(doc.learned_spec_points);
  for (const id of specPointIds) {
    if (learned) set.add(id);
    else set.delete(id);
  }
  doc.learned_spec_points = [...set];
  learnedCache = new Set([...set, ...doc.learned_textbook_sections]);
  await persist();
}

/** Book subsections never imply that an entire broad official skill is learned. */
export async function setTextbookLearned(sectionIds, learned) {
  const doc = requireProgress();
  const selected = new Set(doc.learned_textbook_sections);
  for (const id of sectionIds) {
    if (typeof id !== 'string' || !/^TB_[A-Z0-9_]+_\d+\.\d+$/.test(id)) throw new TypeError('Invalid textbook subsection.');
    if (learned) selected.add(id); else selected.delete(id);
  }
  doc.learned_textbook_sections = [...selected];
  learnedCache = new Set([...doc.learned_spec_points, ...selected]);
  await persist();
}

/** Change the mistake log in place and save it. mutate(list) may edit, push to or return a new list. */
export async function updateMistakes(mutate) {
  const doc = requireProgress();
  const list = Array.isArray(doc.mistakes) ? doc.mistakes : [];
  const result = mutate(list);
  doc.mistakes = Array.isArray(result) ? result : list;
  await persist({ silent: true });
  events.emit('mistakes', doc.mistakes);
}

export async function setPreference(key, value) {
  requireProgress().preferences[key] = value;
  await persist({ silent: true });
}

// ───────────────────────────────── sessions ─────────────────────────────────

export const getSession = (sessionId) => requireProgress().sessions.find((session) => session.session_id === sessionId) || null;

/** Unfinished sessions worth resuming (single-question sessions only once something was entered). */
export function resumableSessions() {
  return requireProgress()
    .sessions.filter((session) => session.status !== 'completed' && !isOfflineSession(session))
    .filter((session) => session.kind !== 'single' || Object.keys(session.marks || {}).length > 0)
    .sort((a, b) => (a.started_at < b.started_at ? 1 : -1));
}

function upsertSession(session) {
  const doc = requireProgress();
  const index = doc.sessions.findIndex((candidate) => candidate.session_id === session.session_id);
  if (index >= 0) doc.sessions[index] = session;
  else doc.sessions.push(session);
  // Keep storage bounded: old completed sessions go, their attempts stay in the history.
  const completed = doc.sessions.filter((candidate) => candidate.status === 'completed' && !isOfflineSession(candidate));
  if (completed.length > LIMITS.keptCompletedSessions) {
    const drop = new Set(
      completed
        .sort((a, b) => (a.completed_at < b.completed_at ? -1 : 1))
        .slice(0, completed.length - LIMITS.keptCompletedSessions)
        .map((candidate) => candidate.session_id),
    );
    doc.sessions = doc.sessions.filter((candidate) => !drop.has(candidate.session_id));
  }
}

/** `silent` skips the change event — used for frequent saves such as typing or timer ticks. */
export async function saveSession(session, { silent = false } = {}) {
  upsertSession(session);
  await persist({ silent });
}

export async function deleteSession(sessionId) {
  const doc = requireProgress();
  doc.sessions = doc.sessions.filter((session) => session.session_id !== sessionId);
  await persist();
}

/** Stores a finished session and logs its results in one write (PRD 4.4). */
export async function commitSessionResult(session, questionAttempts = [], paperAttempt = null, unmarkedAnswers = []) {
  const doc = requireProgress();
  for (const attempt of questionAttempts) {
    attempt.attempt_id ||= `${session.session_id}:${attempt.question_id}`;
    absorbWaiting(doc, attempt);
  }
  for (const attempt of questionAttempts) {
    if (!doc.question_attempts.some(candidate => candidate.attempt_id === attempt.attempt_id)) doc.question_attempts.push(attempt);
  }
  for (const entry of unmarkedAnswers) keepWaiting(doc, {
    ...entry, attempt_id: entry.attempt_id || `${session.session_id}:${entry.question_id}`,
  });
  if (paperAttempt && !doc.paper_attempts.some(candidate => candidate.session_id === session.session_id)) doc.paper_attempts.push(paperAttempt);
  upsertSession(session);
  await persist();
}

// ───────────────────────────── attempts at a question ─────────────────────────────
// Every go at a question is kept, with its answer. A marked go lives in question_attempts;
// a go saved to mark later lives in saved_answers until it is marked, keeping its attempt_id.
// A student can have any number of each, and can change any answer or mark afterwards.

const hasText = (answer) => typeof answer === 'string' && answer.trim() !== '';
const validMark = (marks, max) => Number.isInteger(marks) && marks >= 0 && marks <= max;
const waitingIndex = (doc, attemptId) => (attemptId ? doc.saved_answers.findIndex((entry) => entry.attempt_id === attemptId) : -1);
const markedAttempt = (doc, attemptId) => (attemptId ? doc.question_attempts.find((entry) => entry.attempt_id === attemptId) : null);

/** Adds a go saved to mark later, or updates one when its attempt_id is already waiting. */
function keepWaiting(doc, { attempt_id = null, question_id, subject_id, answer = '', session_id = null, group_attempt_id = null, has_ink = undefined, has_paper = undefined }, now = new Date().toISOString()) {
  const index = waitingIndex(doc, attempt_id);
  if (index >= 0) {
    Object.assign(doc.saved_answers[index], { answer, updated_at: now }, session_id ? { session_id } : {},
      has_ink === undefined ? {} : { has_ink }, has_paper === undefined ? {} : { has_paper });
    return doc.saved_answers[index];
  }
  const entry = { attempt_id: attempt_id || uid('att'), question_id, subject_id, answer, timestamp: now, updated_at: now };
  if (session_id) entry.session_id = session_id;
  if (group_attempt_id) entry.group_attempt_id = group_attempt_id;
  if (has_ink) entry.has_ink = true;
  if (has_paper) entry.has_paper = true;
  doc.saved_answers.push(entry);
  return entry;
}

/** A waiting go that gets its mark leaves the waiting list; its answer and date move onto the attempt. */
function absorbWaiting(doc, attempt) {
  const index = waitingIndex(doc, attempt.attempt_id);
  if (index < 0) return;
  const [entry] = doc.saved_answers.splice(index, 1);
  if (hasText(entry.answer) && !hasText(attempt.answer)) attempt.answer = entry.answer;
  attempt.answered_at = entry.timestamp;
  if (entry.has_ink && attempt.has_ink === undefined) attempt.has_ink = true;
  if (entry.has_paper && attempt.has_paper === undefined) attempt.has_paper = true;
  if (entry.group_attempt_id && !attempt.group_attempt_id) attempt.group_attempt_id = entry.group_attempt_id;
  if (attempt.inline) attempt.saved_answer = entry;
}

/** Every go at a question, newest first: { ...entry, waiting } (waiting = saved, not marked yet). */
export function attemptsFor(questionId) {
  const doc = progress;
  if (!doc) return [];
  const when = (entry) => entry.answered_at || entry.timestamp;
  return [
    ...doc.question_attempts.filter((entry) => entry.question_id === questionId && hasValidMarkLike(entry)).map((entry) => ({ ...entry, waiting: false })),
    ...doc.saved_answers.filter((entry) => entry.question_id === questionId).map((entry) => ({ ...entry, waiting: true })),
  ].sort((a, b) => (when(a) < when(b) ? 1 : -1));
}
const hasValidMarkLike = (entry) => Number.isFinite(entry.marks_awarded) && Number.isFinite(entry.max_marks);

/** question_id → that question's newest go saved to mark later (shown as "Answered, not marked"). */
export function savedAnswers() {
  const map = new Map();
  for (const entry of progress?.saved_answers || []) {
    const current = map.get(entry.question_id);
    if (!current || entry.updated_at >= current.updated_at) map.set(entry.question_id, entry);
  }
  return map;
}

/** The answer text of the newest go at a question (waiting or marked). */
export function answerFor(questionId) {
  return attemptsFor(questionId).find((entry) => hasText(entry.answer))?.answer || '';
}

/**
 * Save an answer without a mark. With an attemptId it changes that go's answer (a marked
 * go keeps its mark); without one it starts a new go that waits to be marked.
 */
// Apply one answer's change to the current account document. An old Practice
// tab may otherwise overwrite answers saved on another device.
export async function saveAnswerUnmarked(question, answer = '', { attemptId = null, groupAttemptId = null, hasInk = undefined, hasPaper = undefined } = {}) {
  const doc = requireProgress();
  const text = String(answer || '');
  const id = attemptId || uid('att');
  const now = new Date().toISOString();
  const change = (target) => {
    const marked = markedAttempt(target, id);
    if (marked) {
      if (marked.question_id !== question.question_id) throw new Error('This answer belongs to another question.');
      marked.answer = text;
      if (hasInk !== undefined) marked.has_ink = hasInk;
      if (hasPaper !== undefined) marked.has_paper = hasPaper;
      marked.answer_edited_at = now;
      return { ...marked, waiting: false };
    }
    if ((hasInk === false || hasPaper === false) && !hasText(text)) {
      const index = waitingIndex(target, id);
      const entry = index >= 0 ? target.saved_answers[index] : null;
      // Keep the go while it still has handwriting or paper pages.
      const stillHas = entry && ((hasInk === false ? false : entry.has_ink) || (hasPaper === false ? false : entry.has_paper));
      if (entry && entry.question_id === question.question_id && !stillHas) {
        target.saved_answers.splice(index, 1);
        return null;
      }
      if (!entry) return null;
    }
    const entry = keepWaiting(target, { attempt_id: id, question_id: question.question_id, subject_id: question.subject_id,
      answer: text, group_attempt_id: groupAttemptId, has_ink: hasInk, has_paper: hasPaper }, now);
    return { ...entry, waiting: true };
  };
  if (user && activeAdapter === supabaseAdapter && (hasInk !== undefined || hasPaper !== undefined)) {
    const { value } = await queueProgressWrite(change);
    events.emit('progress', doc);
    return value;
  }
  const hadWaiting = waitingIndex(doc, id) >= 0;
  const result = change(doc);
  if (result || hadWaiting) await persist();
  return result;
}

/**
 * Save a mark. attemptId picks the go: a marked one has its mark changed (edits can be undone),
 * a waiting one is marked. With no attemptId, `reattempt` starts a new go; otherwise the latest
 * marked go is changed (kept for older callers).
 */
export async function saveQuestionMark(question, marks, { reattempt = false, answer = null, attemptId = null, groupAttemptId = null, hasInk = undefined, hasPaper = undefined, markedBy = 'self', aiFeedback = null, origin = null } = {}) {
  if (!validMark(marks, question.marks)) throw new Error('Enter a whole number within the available marks.');
  const doc = requireProgress();
  const target = markedAttempt(doc, attemptId) || (!attemptId && !reattempt ? latestByQuestion(doc.question_attempts).get(question.question_id) : null);
  const provenance = markedBy === 'ai-suggested' ? markedBy : 'self';
  if (target) {
    if (target.question_id !== question.question_id) throw new Error('This answer belongs to another question.');
    if (hasInk !== undefined) target.has_ink = hasInk;
    // Feedback describes one answer: a different answer, or a self-marked save, drops it.
    if (hasText(answer) && answer !== target.answer) delete target.ai_feedback;
    if (hasPaper !== undefined) target.has_paper = hasPaper;
    if (hasText(answer)) target.answer = answer;
    if (markedBy === 'ai-suggested' && aiFeedback) target.ai_feedback = aiFeedback;
    if (target.marks_awarded !== marks) {
      target.mark_edits = [...(target.mark_edits || []), { marks_awarded: target.marks_awarded, max_marks: target.max_marks, marked_by: target.marked_by || 'self' }];
      target.marks_awarded = marks;
      target.marked_by = provenance;
      target.max_marks = question.marks;
      target.edited_at = new Date().toISOString();
    } else if (markedBy === 'ai-suggested') {
      target.marked_by = provenance;
    }
    await persist();
    return target;
  }
  const attempt = { attempt_id: attemptId || uid('att'), question_id: question.question_id, subject_id: question.subject_id, source_type: question.source_type,
    difficulty: question.difficulty, marks_awarded: marks, max_marks: question.marks, timestamp: new Date().toISOString(), marked_by: provenance, inline: true };
  if (provenance === 'ai-suggested' && aiFeedback) attempt.ai_feedback = aiFeedback;
  // Preserve the source on attempts that include it, including older Examki attempts.
  if (origin === 'examki') attempt.origin = origin;
  if (hasText(answer)) attempt.answer = answer;
  if (groupAttemptId) attempt.group_attempt_id = groupAttemptId;
  if (hasInk !== undefined) attempt.has_ink = hasInk;
  if (hasPaper !== undefined) attempt.has_paper = hasPaper;
  absorbWaiting(doc, attempt);
  doc.question_attempts.push(attempt);
  await persist();
  return attempt;
}

/** Change the mark on any marked go (by attempt_id), or on the latest go at a question. */
export async function changeQuestionMark(attemptOrQuestionId, marks) {
  const doc = requireProgress();
  const attempt = markedAttempt(doc, attemptOrQuestionId) || latestByQuestion(doc.question_attempts).get(attemptOrQuestionId);
  if (!attempt) throw new Error('There is no mark to change yet.');
  if (attempt.session_id?.startsWith('paper_')) throw new Error('Change these marks from the exported test review.');
  if (!validMark(marks, attempt.max_marks)) throw new Error('Enter a whole number within the available marks.');
  if (attempt.marks_awarded === marks) return attempt;
  attempt.mark_edits = [...(attempt.mark_edits || []), { marks_awarded: attempt.marks_awarded, max_marks: attempt.max_marks, marked_by: attempt.marked_by || 'self' }];
  attempt.marks_awarded = marks;
  attempt.marked_by = 'self';
  attempt.edited_at = new Date().toISOString();
  await persist();
  return attempt;
}

/** Undo the most recent mark change on a go (by attempt_id, else the latest go at the question). */
export async function undoQuestionMark(questionId, { attemptId = null } = {}) {
  const doc = requireProgress();
  const attempt = markedAttempt(doc, attemptId) || latestByQuestion(doc.question_attempts).get(questionId);
  const index = doc.question_attempts.indexOf(attempt);
  if (index < 0) return;
  const previous = attempt.mark_edits?.pop();
  if (previous) Object.assign(attempt, previous);
  else if (attempt.inline) {
    doc.question_attempts.splice(index, 1);
    // Marking a go saved for later is undone by putting it back, still unmarked.
    if (attempt.saved_answer) doc.saved_answers.push(attempt.saved_answer);
  } else return;
  await persist();
}

/** Delete one go at a question, marked or waiting: its answer and mark are gone for good. */
export async function removeAttempt(attemptId) {
  const doc = requireProgress();
  const attempt = markedAttempt(doc, attemptId) || doc.saved_answers[waitingIndex(doc, attemptId)];
  if (attempt?.session_id?.startsWith('paper_')) {
    // Exported test marks are kept with the test itself, so they are removed there.
    await deleteAttemptInk(attempt);
    return writeOffline(offline => removeOfflinePart(offline, attemptId));
  }
  await deleteAttemptInk(attempt);
  const before = doc.question_attempts.length + doc.saved_answers.length;
  doc.question_attempts = doc.question_attempts.filter((entry) => entry.attempt_id !== attemptId);
  doc.saved_answers = doc.saved_answers.filter((entry) => entry.attempt_id !== attemptId);
  if (doc.question_attempts.length + doc.saved_answers.length === before) return false;
  await persist();
  return true;
}

/** Remove a go saved to mark later. */
export async function removeSavedAnswer(attemptId) {
  const doc = requireProgress();
  const index = waitingIndex(doc, attemptId);
  if (index < 0) return;
  await deleteAttemptInk(doc.saved_answers[index]);
  doc.saved_answers.splice(index, 1);
  await persist();
}

/** Logs a paper score entered by hand (a paper sat on paper). */
export async function addPaperAttempt(paperAttempt) {
  paperAttempt.attempt_id ||= uid('paperatt');
  const attempts = requireProgress().paper_attempts;
  const key = paperAttemptKey(paperAttempt);
  const index = attempts.findIndex(candidate => paperAttemptKey(candidate) === key);
  if (index < 0) attempts.push(paperAttempt);
  else attempts[index] = paperAttempt;
  await persist();
}

export async function deletePaperAttempt(paperAttempt) {
  const doc = requireProgress();
  const key = paperAttemptKey(paperAttempt);
  doc.paper_attempts = doc.paper_attempts.filter(candidate => paperAttemptKey(candidate) !== key);
  await persist();
}

// ───────────────────────────── custom tests (PRD 8.3: user_custom_test) ─────────────────────────────

export const getCustomTest = (paperId) => requireProgress().custom_tests.find((paper) => paper.paper_id === paperId && !paper.export_deleted) || null;

export async function saveCustomTest(paper) {
  const doc = requireProgress();
  const exports = doc.custom_tests.filter(isStoredTestExport);
  const ordinary = doc.custom_tests.filter(candidate => !isStoredTestExport(candidate) && candidate.paper_id !== paper.paper_id);
  doc.custom_tests = [...exports, ...[...ordinary, paper].slice(-60)];
  await persist({ silent: true });
}

export const exportedTests = () => requireProgress().custom_tests.filter(isExportedTest);
export const offlineAttempts = (paperId) => requireProgress().sessions.filter(session => isOfflineSession(session) && session.paper_id === paperId);

let offlineWrites = Promise.resolve();
function writeOffline(update) {
  const accountId = user?.user_id ?? null;
  const doc = requireProgress();
  if (accountId) return queueProgressWrite(update).then(result => result.value);
  const promise = offlineWrites.catch(() => {}).then(async () => {
    if (user || progress !== doc) throw new Error('Your account changed. Open the test again.');
    const copy = structuredClone(doc);
    const value = update(copy);
    try {
      sessionStorage.setItem(guestExportsKey, JSON.stringify({
        custom_tests: copy.custom_tests.filter(isStoredTestExport),
        sessions: copy.sessions.filter(isOfflineSession),
        question_attempts: copy.question_attempts.filter(attempt => attempt.session_id?.startsWith('paper_')),
        paper_attempts: copy.paper_attempts.filter(attempt => attempt.session_kind === 'offline_test'),
      }));
    } catch {
      throw new Error('This browser could not save the exported test. Free up browser storage and try again.');
    }
    Object.assign(doc, copy);
    return value;
  });
  offlineWrites = promise;
  return promise;
}

export const saveExportedTest = snapshot => writeOffline(doc => putExport(doc, snapshot));
export const deleteExportedTest = (paperId, createdAt) => writeOffline(doc => removeTestExport(doc, paperId, createdAt));
export const saveOfflineAttempt = (paperId, options = {}) => writeOffline(doc => {
  const paper = doc.custom_tests.find(test => test.paper_id === paperId && isExportedTest(test));
  if (!paper) throw new Error('This exported test is unavailable in your account.');
  return putOfflineAttempt(doc, paper, options);
});

// ───────────────────────────── bulk writes, export, import, reset ─────────────────────────────

/** Replaces several parts of the progress document at once (used by the demo account seeder). */
export async function mergeProgress(patch) {
  Object.assign(requireProgress(), patch);
  learnedCache = null;
  await persist();
}

export function exportData() {
  return { app: 'onspec', exported_at: new Date().toISOString(), user: { ...user }, progress: structuredClone(requireProgress()) };
}

export async function exportDataWithInk() {
  const owner = inkOwner();
  const data = exportData();
  if (globalThis.indexedDB) data.ink = await ink.exportInkOwnerData(owner);
  if (inkAdapter()?.loadInkResponses) {
    const remote = await inkAdapter().loadInkResponses(owner);
    if (remote.length && !data.ink) data.ink = { schemaVersion: 1, ownerId: owner, records: [] };
    const seen = new Set(data.ink?.records.map(record => JSON.stringify([record.responseId, record.partId, record.sections])));
    for (const record of remote) {
      const key = JSON.stringify([record.responseId, record.partId, record.sections]);
      if (!seen.has(key)) { data.ink.records.push(record); seen.add(key); }
    }
  }
  if (inkOwner() !== owner) throw new Error('Your account changed. Open the account page again.');
  return data;
}

async function replaceProgress(replacement) {
  const account = user;
  const adapter = activeAdapter;
  const doc = progress;
  // Place replacement in the same queue. Edits queued against the old document
  // fail their ownership/document check before they can reach the adapter.
  const write = progressWrites.catch(() => {}).then(async () => {
    if (user?.user_id !== account.user_id || activeAdapter !== adapter || progress !== doc) throw new Error('Your account changed. Open the account page again.');
    await adapter.saveProgress(account.user_id, replacement, { replace: true });
    if (user?.user_id !== account.user_id || activeAdapter !== adapter || progress !== doc) throw new Error('Your account changed. Open the account page again.');
    progress = replacement;
    progressBase = structuredClone(replacement);
    progressViewBase = structuredClone(replacement);
    learnedCache = null;
    events.emit('progress', progress);
  });
  progressWrites = write;
  await write;
}

export async function importData(data) {
  const incoming = data?.progress ?? data;
  if (!incoming || !Array.isArray(incoming.question_attempts) || !Array.isArray(incoming.learned_spec_points)) {
    throw new Error('That file is not a PPP progress export.');
  }
  const owner = user.user_id;
  if (data?.ink) await ink.importInkOwnerData(owner, data.ink);
  if (inkOwner() !== owner) throw new Error('Your account changed. Open the account page again.');
  await replaceProgress(normalise(incoming, owner));
  if (data?.ink) syncInk().catch(() => {});
}

export async function resetProgress() {
  await replaceProgress(emptyProgress(user.user_id));
}

// Homework uses the current cloud identity. Discard responses if the account
// changed while a request was in flight, including responses containing pupil data.
// The Teacher terminal preview (js/teacher/preview.js) answers every terminal call itself.
let teacherPreview = null;
export function setTeacherPreview(handler) { teacherPreview = handler; }
export const inTeacherPreview = () => Boolean(teacherPreview);

async function terminalRpc(name, params = {}) {
  if (teacherPreview) return teacherPreview(name, params);
  const owner = cloudAccountId();
  if (!owner) throw new Error('Sign in with a cloud account to open this page.');
  const client = await getClient();
  if (cloudAccountId() !== owner) throw new Error('Your account changed.');
  const { data, error } = await client.rpc(name, params);
  if (cloudAccountId() !== owner) throw new Error('Your account changed.');
  if (error) throw new Error(error.message);
  return data;
}

export const isTeacher = async () => Boolean((teacherPreview || cloudAccountId()) && (await terminalRpc('teacher_status')).is_teacher);
export const teacherClasses = () => terminalRpc('teacher_classes');
// Subjects a teacher teaches (Account page). Returns { subjects: [subject_id], applied: their teacher request's free text }.
export const teacherMySubjects = () => terminalRpc('teacher_my_subjects');
export const teacherSetSubjects = ids => terminalRpc('teacher_set_subjects', { p_subjects: ids });
export const teacherCreateClass = (name, subjectId) => terminalRpc('teacher_create_class', { p_name: name, p_subject_id: subjectId });
export const teacherUpdateClass = (id, fields) => terminalRpc('teacher_update_class', { p_class_id: id, ...fields });
export const teacherSetAi = (id, enabled) => terminalRpc('teacher_set_ai', { p_class_id: id, p_enabled: enabled });
export const teacherNewJoinCode = id => terminalRpc('teacher_new_join_code', { p_class_id: id });
export const teacherArchiveClass = (id, archived) => terminalRpc('teacher_archive_class', { p_class_id: id, p_archived: archived });
export const teacherDeleteClass = id => terminalRpc('teacher_delete_class', { p_class_id: id });
// Shared classes: more than one teacher can teach a class. The owner is the teacher who made it (or was handed it).
export const classTeachers = () => terminalRpc('class_teachers');
export const teacherInvites = () => terminalRpc('teacher_invites');
export const teacherAddTeacher = (id, email) => terminalRpc('teacher_add_teacher', { p_class_id: id, p_email: email });
export const teacherCancelInvite = (id, email) => terminalRpc('teacher_cancel_invite', { p_class_id: id, p_email: email });
export const teacherAnswerInvite = (id, accept) => terminalRpc('teacher_answer_invite', { p_class_id: id, p_accept: accept });
export const teacherRemoveTeacher = (id, teacherId) => terminalRpc('teacher_remove_teacher', { p_class_id: id, p_teacher_id: teacherId });
export const teacherMakeOwner = (id, teacherId) => terminalRpc('teacher_make_owner', { p_class_id: id, p_teacher_id: teacherId });
export const teacherStopTeaching = id => terminalRpc('teacher_stop_teaching', { p_class_id: id });
export const teacherClassOverview = id => terminalRpc('teacher_class_overview', { p_class_id: id });
/** The class, with each member's extra time (0 if the extra-time functions are not deployed yet). */
export async function teacherClass({ class_id }) {
  const [klass, extra] = await Promise.all([
    terminalRpc('teacher_class', { p_class_id: class_id }),
    terminalRpc('teacher_class_extra_time', { p_class_id: class_id }).catch(() => ({})),
  ]);
  for (const member of klass?.members || []) member.extra_time_pct = Number(extra?.[member.student_id]) || 0;
  return klass;
}
export const teacherSetExtraTime = (classId, student, pct) => terminalRpc('teacher_set_extra_time', { p_class_id: classId, p_student_id: student, p_pct: pct });
export const teacherSetHomeworkTimeLimit = (homeworkId, minutes) => terminalRpc('teacher_set_homework_time_limit', { p_homework_id: homeworkId, p_minutes: minutes });
/** Time limit and extra time for one homework; null when it has none or the functions are not deployed. */
export const homeworkTiming = homeworkId => terminalRpc('homework_timing', { p_homework_id: homeworkId }).catch(() => null);
// Teacher sign-up (#/teacher-signup) and the owners' approval list (#/teacher-requests).
export const teacherApplicationStatus = () => terminalRpc('teacher_application_status');
export const teacherApply = details => terminalRpc('teacher_apply', { p_details: details });
export const teacherWithdrawApplication = () => terminalRpc('teacher_withdraw_application');
export const ownerTeacherRequests = () => terminalRpc('owner_teacher_requests');
export const ownerDecideTeacherRequest = (id, decision, reason = '') => terminalRpc('owner_decide_teacher_request', { p_id: id, p_decision: decision, p_reason: reason });
export const ownerTeachers = () => terminalRpc('owner_teachers');
export const ownerRemoveTeacher = (userId, note = '') => terminalRpc('owner_remove_teacher', { p_user: userId, p_note: note });
export const ownerSetStaffRole = (userId, role) => terminalRpc('owner_set_staff_role', { p_user: userId, p_role: role });
// Schools (#/teacher/school): the caller's school and role, and its exam board choices.
export const mySchool = () => terminalRpc('my_school');
export const schoolCourses = (school = null) => terminalRpc('school_courses', school ? { p_school: school } : {});
export const sltSetCourse = (course, subjectIds, school = null) =>
  terminalRpc('slt_set_course', { p_course: course, p_subject_ids: subjectIds, ...(school ? { p_school: school } : {}) });
// Whole-school progress (#/teacher/school/progress), SLT and site owners only. Marks only.
export const sltSchoolSummary = (school = null) => terminalRpc('slt_school_summary', school ? { p_school: school } : {});
export const sltSchoolSubject = (subjectId, school = null) =>
  terminalRpc('slt_school_subject', { p_subject: subjectId, ...(school ? { p_school: school } : {}) });
// School tools for senior leaders: staff and classes, teacher requests, one pupil's marks.
export const sltSchoolStaff = (school = null) => terminalRpc('slt_school_staff', school ? { p_school: school } : {});
export const sltDecideTeacherRequest = (id, decision, reason = '') => terminalRpc('slt_decide_teacher_request', { p_id: id, p_decision: decision, p_reason: reason });
export const sltPupil = (studentId, school = null) => terminalRpc('slt_pupil', { p_student: studentId, ...(school ? { p_school: school } : {}) });
// Senior leaders manage staff at their own school (never themselves or an administrator).
export const sltSetStaffRole = (userId, role) => terminalRpc('slt_set_staff_role', { p_user: userId, p_role: role });
export const sltRemoveTeacher = (userId, note = '') => terminalRpc('slt_remove_teacher', { p_user: userId, p_note: note });
// Site owners add a school by name and staff email domain; returns the new school list.
export const ownerAddSchool = (name, domain) => terminalRpc('owner_add_school', { p_name: name, p_domain: domain });
/** Partner schools [{ id, name, domain }] for the teacher sign-up form. Works signed out. Null when unavailable. */
export async function partnerSchools() {
  if (!SUPABASE_CONFIGURED) return null;
  try {
    const client = await getClient();
    const { data, error } = await client.rpc('partner_schools');
    return error || !Array.isArray(data) ? null : data;
  } catch { return null; }
}
export const studentClassAverage = id => terminalRpc('student_class_average', { p_homework_id: id });
export const myClasses = () => terminalRpc('teacher_my_classes');
export const joinClass = code => terminalRpc('teacher_join_class', { p_code: code });

// Joining a class. The preview works signed out, so the invitation can show the class, its
// teacher and what the teacher will see before the pupil has an account.
async function joinRpc(name, params) {
  const client = await getClient();
  const { data, error } = await client.rpc(name, params);
  if (error) throw new Error(error.message);
  return data;
}
export const classJoinPreview = code => joinRpc('class_join_preview', { p_code: code });

/** Joins with the sharing choice made on the invitation page. */
export async function joinClassWithChoice(code, sharing) {
  const joined = await joinClass(code);
  if (sharing && !joined.sharing) await setClassSharing(joined.id, true);
  return { ...joined, sharing: Boolean(sharing || joined.sharing) };
}

/**
 * Pupils signing up from a class invitation: the class-signup Edge Function checks the join code,
 * makes an already-confirmed account and adds it to the class, so no confirmation email is sent
 * (a whole class signing up in one lesson would hit the email limits). Then we log in as normal.
 */
async function classSignupFunction(body) {
  const client = await getClient();
  const { data, error } = await client.functions.invoke('class-signup', { body });
  if (error) {
    const detail = await error.context?.json?.().catch(() => null);
    const failure = new Error(detail?.message || 'Could not make your account. Try again.');
    failure.code = detail?.code;
    throw failure;
  }
  return data;
}
export async function signUpWithClassCode({ code, displayName, email, password, sharing }) {
  const made = await classSignupFunction({ code, display_name: displayName, email, password, sharing: Boolean(sharing), privacy_agreed: true, privacy_version: PRIVACY_POLICY_VERSION });
  await signIn({ email, password });
  return made;
}
export const setClassSharing = (id, enabled) => terminalRpc('teacher_set_sharing', { p_class_id: id, p_enabled: enabled });
export const leaveClass = id => terminalRpc('teacher_leave_class', { p_class_id: id });
export const removeClassMember = (id, student) => terminalRpc('teacher_remove_member', { p_class_id: id, p_student_id: student });
export const teacherPupilProgress = params => terminalRpc('teacher_pupil_progress', params);
export const sharedStudySummary = (id, student) => terminalRpc('teacher_student_summary', { p_class_id: id, p_student_id: student });

export const teacherCreateHomework = params => terminalRpc('teacher_create_homework', params);
export async function teacherListHomework(params) {
  const [fixed, personalised] = await Promise.all([terminalRpc('teacher_list_homework', params), teacherListPersonalisedHomework(params)]);
  return [...fixed, ...personalised].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
}
export const studentListFixedHomework = () => terminalRpc('student_list_homework');
export async function studentListHomework() {
  const [fixed, personalised] = await Promise.all([studentListFixedHomework(), studentListPersonalisedHomework()]);
  return [...fixed, ...personalised].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
}
export const studentStartHomework = params => terminalRpc('student_start_homework', params);
export const studentRevealHomeworkAnswer = params => terminalRpc('student_reveal_homework_answer', params);
export const studentSubmitHomework = params => terminalRpc('student_submit_homework', params);
export const teacherHomeworkResults = params => terminalRpc('teacher_homework_results', params);

async function homeworkDraft(operation, id, value) {
  const owner = cloudAccountId();
  if (!owner) throw new Error('Your cloud account is required for this draft.');
  const store = await import('./homework-drafts.js');
  if (owner !== cloudAccountId()) throw new Error('Your account changed.');
  const result = await store[operation](owner, id, value);
  if (owner !== cloudAccountId()) throw new Error('Your account changed.');
  return result;
}

export const homeworkDraftLoad = id => homeworkDraft('load', id);
export const homeworkDraftSave = (id, value) => homeworkDraft('save', id, value);
export const homeworkDraftClear = id => homeworkDraft('clear', id);

export const teacherCreatePersonalisedHomework = params => terminalRpc('teacher_create_personalised_homework', params);
// Managing homework after it is set: scheduling, late joiners, edit, extend and delete.
export const teacherCreateHomeworkScheduled = params => terminalRpc('teacher_create_homework_scheduled', params);
export const teacherCreatePersonalisedHomeworkScheduled = params => terminalRpc('teacher_create_personalised_homework_scheduled', params);
export const teacherHomeworkManageInfo = (id, personalised) => terminalRpc('teacher_homework_manage_info', { p_homework_id: id, p_personalised: Boolean(personalised) });
export const teacherHomeworkOverview = classId => terminalRpc('teacher_homework_overview', { p_class_id: classId });
export const teacherUpdateHomework = params => terminalRpc('teacher_update_homework', params);
export const teacherExtendHomework = (id, personalised, students, dueAt) => terminalRpc('teacher_extend_homework', {
  p_homework_id: id, p_personalised: Boolean(personalised), p_students: students, p_due_at: dueAt,
});
export const teacherDeleteHomework = (id, personalised) => terminalRpc('teacher_delete_homework', { p_homework_id: id, p_personalised: Boolean(personalised) });
export const teacherListPersonalisedHomework = params => terminalRpc('teacher_list_personalised_homework', params);
export const teacherPersonalisedResults = params => terminalRpc('teacher_personalised_results', params);
export const studentListPersonalisedHomework = () => terminalRpc('student_list_personalised_homework');
export const studentPinPersonalisedHomework = params => terminalRpc('student_pin_personalised_homework', params);
export const studentRevealPersonalisedAnswer = params => terminalRpc('student_reveal_personalised_answer', params);
export const studentSubmitPersonalisedHomework = params => terminalRpc('student_submit_personalised_homework', params);

export const teacherReviewHomework = (id, student) => terminalRpc('teacher_review_homework', { p_homework_id: id, p_student_id: student });
export const teacherSaveHomeworkReview = (id, student, question, mark, feedback) => terminalRpc('teacher_save_homework_review', {
  p_homework_id: id, p_student_id: student, p_question_id: question, p_mark: mark, p_feedback: feedback,
});
export const studentHomeworkReviews = params => terminalRpc('student_homework_reviews', params);
/** The pupil's own marked homework answers, for their Data Hub. Cloud accounts only; [] otherwise. */
export async function studentHomeworkRecords() {
  if (!cloudAccountId()) return [];
  try { return (await terminalRpc('student_homework_records')) || []; } catch { return []; }
}
export const teacherHomeworkReviewGrades = params => terminalRpc('teacher_homework_review_grades', params);

// On-site notifications (the bell), the pupil homework badge and teacher reminders.
// Only cloud accounts have notifications; callers check cloudAccountId() first.
export const notificationsSummary = () => terminalRpc('notifications_summary');
export const notificationsList = (limit = 30, beforeId = null) => terminalRpc('notifications_list', { p_limit: limit, p_before_id: beforeId });
export const markNotificationsRead = (ids = null) => terminalRpc('notifications_mark_read', { p_ids: ids });
export const notificationPrefs = () => terminalRpc('notification_prefs');
export const setNotificationPref = (kind, enabled) => terminalRpc('notification_set_pref', { p_kind: kind, p_enabled: enabled });
export const homeworkChase = (homeworkId, personalised = false) => terminalRpc('teacher_homework_chase', { p_homework_id: homeworkId, p_personalised: personalised });
export const remindHomework = (homeworkId, personalised = false, studentIds = null) =>
  terminalRpc('teacher_remind_homework', { p_homework_id: homeworkId, p_personalised: personalised, p_student_ids: studentIds });

export const teacherClassHub = classId => terminalRpc('teacher_class_hub', { p_class_id: classId });
export const teacherClassHubSummary = classId => terminalRpc('teacher_class_hub_summary', { p_class_id: classId });
/** AI summary of common mistakes in a class's typed homework answers. Resolves to { status, ... }. */
export async function teacherClassMistakes(classId, questions) {
  try {
    const client = await getClient();
    const { data, error } = await client.functions.invoke('class-mistakes', { body: { classId, questions } });
    if (!error) return data || { status: 'unavailable' };
    return await error.context.json();
  } catch {
    return { status: 'unavailable' };
  }
}
