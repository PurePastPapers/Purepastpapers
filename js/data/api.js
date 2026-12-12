Warning: truncated output (original token count: 16910)
Total output lines: 1316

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
  preferences: {},
});

function normalise(document, userId) {
  const base = emptyProgress(userId);
  const merged = { ...base, ...(document || {}), user_id: userId };
  for (const key of ['enrolled_subjects', 'learned_spec_points', 'learned_textbook_sections', 'question_attempts', 'paper_attempts', 'saved_answers', 'custom_tests', 'sessions']) {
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
    activeAdapter = backendAdapter;…6910 tokens truncated…| progress !== doc) throw new Error('Your account changed. Open the test again.');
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
