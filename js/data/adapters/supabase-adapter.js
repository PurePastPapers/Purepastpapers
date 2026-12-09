// Supabase Auth + a row-level-security protected user_progress document.
// The app is a static site with no bundler; the pinned browser SDK is self-hosted.
import { APP, LIMITS } from '../../config/app.config.js';
import { SUPABASE_PUBLISHABLE_KEY, SUPABASE_URL } from '../../config/supabase.config.js';
import { PRIVACY_POLICY_VERSION } from '../../config/privacy.config.js';
import { deleteInkOwnerData } from '../ink.js';

import { adoptGuestInk } from '../ink.js';
import { retainOfflineProgress } from '../offline-progress.js';

const namespace = APP.storageNamespace;
const pendingKey = (email) => `${namespace}:pending-signup:${String(email || '').trim().toLowerCase()}`;
const recoverySessionKey = `${namespace}:password-recovery`;
let clientPromise;
let writeQueue = Promise.resolve();

export async function getClient() {
  if (!SUPABASE_URL || !SUPABASE_PUBLISHABLE_KEY) {
    throw new Error('Cloud accounts are not configured yet.');
  }
  clientPromise ??= (async () => {
    const { createClient } = await import('../../vendor/supabase/supabase-js-2.119.2.mjs');
    return createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
      auth: { autoRefreshToken: true, persistSession: true, detectSessionInUrl: true },
    });
  })();
  return clientPromise;
}

function publicUser(user) {
  if (!user) return null;
  return {
    user_id: user.id,
    email: user.email || '',
    // display_name is what the student chose here; a Google sign-in supplies full_name / name.
    display_name: String(user.user_metadata?.display_name || user.user_metadata?.full_name || user.user_metadata?.name || user.email?.split('@')[0] || 'Student'),
    created_at: user.created_at || new Date().toISOString(),
    is_demo: false,
    // A presentation preference only. Terminal and owner access are still checked by their RPCs.
    hide_teacher_terminal: user.app_metadata?.hide_teacher_terminal === true,
    // False only for an account that has never had an email + password identity (a Google-only
    // account). When Supabase omits the identities list, assume a password exists.
    has_password: Array.isArray(user.identities) ? user.identities.some((identity) => identity.provider === 'email') : true,
    // The policy version ticked on the email sign-up form, recorded once the account is confirmed.
    privacy_signup_version: user.user_metadata?.privacy_version || null,
  };
}

/** Saves that the signed-in account agreed to the current privacy policy. Repeats are ignored. */
async function recordPrivacyAgreement(client, userId, method) {
  const { error } = await client.from('privacy_acceptances').upsert(
    { user_id: userId, policy_version: PRIVACY_POLICY_VERSION, age_confirmed: true, method },
    { onConflict: 'user_id,policy_version', ignoreDuplicates: true },
  );
  if (error) throw new Error(`Could not save that you agreed to the privacy policy: ${error.message}`);
}

// A Google sign-in leaves the site and comes back to auth-callback.html. This marker (same tab,
// same origin) lets the callback tell it from an email link and remembers where to go next.
const oauthKey = `${namespace}:oauth-return`;
function readOAuthReturn() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(oauthKey) || 'null');
    return saved && Date.now() - Number(saved.at) < 15 * 60 * 1000 ? saved : null;
  } catch { return null; }
}
function clearOAuthReturn() {
  try { sessionStorage.removeItem(oauthKey); } catch {}
}

/**
 * Turns a Supabase Auth error into one a student can act on. The returned Error keeps
 * Supabase's code (e.g. email_not_confirmed) in `code`, and `wait` holds the seconds left
 * when an email was asked for too soon.
 */
export function friendlyAuthError(error) {
  const raw = String(error?.message || '');
  const code = error?.code || error?.error_code || '';
  const wait = Number(/(\d+)\s*seconds?/.exec(raw)?.[1]) || 0;
  const make = (message, kind = code) => Object.assign(new Error(message), { code: kind, wait, raw });
  if (code === 'email_not_confirmed' || /email not confirmed/i.test(raw)) {
    return make('You haven’t confirmed your email yet.', 'email_not_confirmed');
  }
  if (code === 'user_already_exists' || code === 'email_exists' || /already registered|already exists/i.test(raw)) {
    return make('You already have an account with this email.', 'account_exists');
  }
  if (code === 'over_email_send_rate_limit' || wait) {
    return make(wait ? `Please wait ${wait} seconds before asking for another email.` : 'Too many emails were sent. Wait a few minutes and try again.', 'rate_limited');
  }
  if (code === 'over_request_rate_limit' || /rate limit/i.test(raw)) {
    return make('Too many tries in a row. Wait a few minutes and try again.', 'rate_limited');
  }
  if (code === 'invalid_credentials' || /invalid login credentials/i.test(raw)) {
    return make('That email and password don’t match. Check them, or reset your password.', 'invalid_credentials');
  }
  if (code === 'otp_expired' || /token has expired|invalid or has expired|otp/i.test(raw)) {
    return make('That code isn’t right or has expired. Check the newest email, or send a new code. If you’ve already confirmed this email, just log in.', 'bad_code');
  }
  if (code === 'weak_password') return make(raw || 'Choose a stronger password.');
  if (code === 'email_address_invalid') return make('That email address can’t be used. Check it for typos.');
  return make(raw || 'Something went wrong. Try again.');
}

function validEmail(email) {
  const address = String(email || '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(address)) throw new Error('Enter a valid email address.');
  return address;
}

function validatePassword(password) {
  if (String(password || '').length < LIMITS.minPasswordLength) {
    throw new Error(`Choose a password with at least ${LIMITS.minPasswordLength} characters.`);
  }
}

function hasRecoverySession(userId = null) {
  try {
    const record = JSON.parse(sessionStorage.getItem(recoverySessionKey) || 'null');
    const age = Date.now() - record?.at;
    return Boolean(record && (!userId || record.userId === userId) && age >= 0 && age < 30 * 60 * 1000);
  } catch {
    return false;
  }
}

function clearRecoverySession() {
  try { sessionStorage.removeItem(recoverySessionKey); } catch {}
}

function isNewAccount(user) {
  const created = Date.parse(user.created_at);
  const last = Date.parse(user.last_sign_in_at);
  return Number.isFinite(created) && Number.isFinite(last) && Math.abs(last - created) < 60 * 1000;
}

function callbackUrl() {
  // Keep the callback on the same origin so its staged signup snapshot is available.
  // Apex, www, and localhost callback URLs are each allow-listed in Supabase.
  return new URL('/auth-callback.html', location.origin).href;
}

function copyGuestPracticeDrafts(userId) {
  try {
    const prefix = `${namespace}:practice:guest:`;
    const drafts = [];
    for (const storage of [sessionStorage, localStorage]) {
      for (let index = 0; index < storage.length; index++) {
        const key = storage.key(index);
        if (key?.startsWith(prefix)) drafts.push([storage, key, storage.getItem(key)]);
      }
    }
    for (const [storage, key, value] of drafts) {
      localStorage.setItem(`${namespace}:practice:${userId}:${key.slice(prefix.length)}`, value);
      if (storage === sessionStorage) sessionStorage.removeItem(key);
    }
  } catch {
    // Progress still syncs if this browser blocks localStorage.
  }
}

async function restorePendingSignup(email, userId) {
  const key = pendingKey(email);
  let raw;
  try { raw = localStorage.getItem(key); } catch { return null; }
  if (!raw) return null;

  let pending;
  try { pending = JSON.parse(raw); } catch { return null; }
  return importPending(pending, userId, () => { try { localStorage.removeItem(key); } catch {} });
}

/** Guest work staged in this tab before leaving for Google (sessionStorage, so it never reaches another tab or learner). */
const oauthGuestKey = `${namespace}:oauth-guest`;
function readOAuthGuest() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(oauthGuestKey) || 'null');
    return saved && Date.now() - Number(saved.at) < 15 * 60 * 1000 ? saved : null;
  } catch { return null; }
}
function clearOAuthGuest() {
  try { sessionStorage.removeItem(oauthGuestKey); } catch {}
}

async function importPending(pending, userId, onImported = () => {}) {
  const guestProgress = pending?.progress || pending;

  // A different device can save between checking for progress and restoring it.
  // Insert only if the account still has no row when the database receives the request.
  const client = await getClient();
  const { data: inserted, error } = await client.from('user_progress').upsert({
    user_id: userId,
    progress: { ...guestProgress, user_id: userId },
  }, { onConflict: 'user_id', ignoreDuplicates: true }).select('user_id');
  if (error) throw new Error(`Could not save your progress: ${error.message}`);
  if (inserted?.length) {
    copyGuestPracticeDrafts(userId);
    await adoptGuestInk(userId, pending?.inkReferences).catch(() => {});
    onImported();
    return { imported: true, nextRoute: pending?.nextRoute || null };
  }

  return { imported: false, nextRoute: pending?.nextRoute || null };
}

async function applyPendingSignup(session) {
  return restorePendingSignup(session.user.email, session.user.id);
}

export const supabaseAdapter = {
  id: 'supabase',
  label: 'Your account',
  syncsAcrossDevices: true,

  async currentUser() {
    const client = await getClient();
    const { data, error } = await client.auth.getSession();
    if (error) throw new Error(error.message);
    return publicUser(data.session?.user || null);
  },

  async signUp({ email, password, displayName, redirectTo }) {
    const client = await getClient();
    const address = validEmail(email);
    validatePassword(password);
    const { data, error } = await client.auth.signUp({
      email: address,
      password,
      options: {
        data: { display_name: String(displayName || '').trim(), privacy_version: PRIVACY_POLICY_VERSION, privacy_age_confirmed: true },
        emailRedirectTo: callbackUrl(),
      },
    });
    if (error) throw friendlyAuthError(error);
    // With email confirmation on, Supabase answers a sign-up for an email that already has a
    // confirmed account with a stand-in user that has no identities, and sends no email.
    if (!data.session && Array.isArray(data.user?.identities) && data.user.identities.length === 0) {
      throw friendlyAuthError({ code: 'user_already_exists' });
    }
    if (!data.session) return { pendingConfirmation: true, email: address };
    return publicUser(data.session.user);
  },

  async resendConfirmation(email) {
    const client = await getClient();
    const { error } = await client.auth.resend({
      type: 'signup',
      email: validEmail(email),
      options: { emailRedirectTo: callbackUrl() },
    });
    if (error) throw friendlyAuthError(error);
  },

  /** Confirms a new account with the code from the confirmation email. */
  async verifySignupCode(email, code) {
    const client = await getClient();
    const token = String(code || '').replace(/\D/g, '');
    if (token.length < 6) throw new Error('Enter the code from the email.');
    const { data, error } = await client.auth.verifyOtp({ email: validEmail(email), token, type: 'signup' });
    if (error) throw friendlyAuthError(error);
    if (!data.session?.user) throw new Error('That code didn’t work. Try the link in the email instead.');
    return publicUser(data.session.user);
  },

  /**
   * Calls onConfirmed(user) once this browser has a confirmed session for `email`, for example
   * after the confirmation link was opened in another tab. Returns a function that stops watching.
   */
  watchConfirmation(email, onConfirmed) {
    const address = String(email || '').trim().toLowerCase();
    let stopped = false;
    let subscription = null;
    const check = async () => {
      if (stopped) return;
      try {
        const client = await getClient();
        const { data } = await client.auth.getSession();
        const found = data.session?.user;
        if (stopped || !found || String(found.email || '').toLowerCase() !== address || !found.email_confirmed_at) return;
        stop();
        onConfirmed(publicUser(found));
      } catch {
        // Keep waiting; the next check may succeed.
      }
    };
    const onVisible = () => { if (document.visibilityState === 'visible') check(); };
    const timer = setInterval(check, 4000);
    window.addEventListener('storage', check);
    window.addEventListener('focus', check);
    document.addEventListener('visibilitychange', onVisible);
    getClient().then((client) => {
      if (stopped) return;
      // Supabase tells other tabs about a new session; check outside its callback to avoid a lock.
      subscription = client.auth.onAuthStateChange((event, session) => { if (session?.user) setTimeout(check, 0); }).data.subscription;
    }).catch(() => {});
    function stop() {
      stopped = true;
      clearInterval(timer);
      window.removeEventListener('storage', check);
      window.removeEventListener('focus', check);
      document.removeEventListener('visibilitychange', onVisible);
      subscription?.unsubscribe();
    }
    return stop;
  },

  async signIn({ email, password }) {
    const client = await getClient();
    const { data, error } = await client.auth.signInWithPassword({ email: validEmail(email), password });
    if (error) throw friendlyAuthError(error);
    return publicUser(data.user);
  },

  /** Sends the browser to Google. `next` is a local route to open afterwards. Never returns normally. */
  async signInWithGoogle({ next = null, guest = null, privacyAgreed = false } = {}) {
    const client = await getClient();
    const privacy = privacyAgreed ? PRIVACY_POLICY_VERSION : null;
    try { sessionStorage.setItem(oauthKey, JSON.stringify({ next: next && next.startsWith('/') && !next.startsWith('//') ? next : null, privacy, at: Date.now() })); } catch {}
    clearOAuthGuest();
    if (guest?.progress) {
      try { sessionStorage.setItem(oauthGuestKey, JSON.stringify({ ...guest, at: Date.now() })); } catch { /* too large or blocked: sign-in still works */ }
    }
    const { error } = await client.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: callbackUrl() } });
    if (error) {
      clearOAuthReturn();
      clearOAuthGuest();
      throw friendlyAuthError(error);
    }
  },

  /** True when this page load is the return from a Google sign-in started in this tab. */
  isOAuthReturn() {
    return Boolean(readOAuthReturn());
  },

  discardOAuthReturn() {
    clearOAuthReturn();
    clearOAuthGuest();
  },

  async signOut() {
    const client = await getClient();
    const { error } = await client.auth.signOut({ scope: 'local' });
    if (error) throw new Error(error.message);
    clearRecoverySession();
  },

  async updateUser(userId, patch) {
    const client = await getClient();
    const updates = {};
    if (patch.display_name != null) {
      const name = String(patch.display_name).trim();
      if (!name) throw new Error('Enter a display name.');
      updates.data = { display_name: name };
    }
    if (patch.email != null) updates.email = validEmail(patch.email);
    const { data, error } = await client.auth.updateUser(updates);
    if (error) throw new Error(error.message);
    return publicUser(data.user);
  },

  async changePassword(userId, currentPassword, newPassword) {
    const client = await getClient();
    validatePassword(newPassword);
    const { data: sessionData, error: sessionError } = await client.auth.getSession();
    if (sessionError) throw new Error(sessionError.message);
    const email = sessionData.session?.user?.email;
    if (!email) throw new Error('Your session has expired. Log in again and retry.');
    const { error: verifyError } = await client.auth.signInWithPassword({ email, password: currentPassword });
    if (verifyError) throw new Error('Your current password is not correct.');
    const { error } = await client.auth.updateUser({ password: newPassword });
    if (error) throw new Error(error.message);
  },

  async requestPasswordReset(email) {
    const client = await getClient();
    const { error } = await client.auth.resetPasswordForEmail(validEmail(email), {
      redirectTo: callbackUrl(),
    });
    if (error) throw new Error(error.message);
  },

  hasPasswordRecoverySession(userId) {
    return hasRecoverySession(userId);
  },

  async setNewPassword(password) {
    const client = await getClient();
    validatePassword(password);
    const { data, error: sessionError } = await client.auth.getSession();
    if (sessionError) throw new Error(sessionError.message);
    const userId = data.session?.user?.id;
    if (!userId || !hasRecoverySession(userId)) {
      throw new Error('Open the password reset link from your email first.');
    }
    const { error } = await client.auth.updateUser({ password });
    if (error) throw new Error(error.message);
    clearRecoverySession();
  },

  async deleteUser(userId, email) {
    const client = await getClient();
    const { error } = await client.functions.invoke('delete-account', { method: 'POST' });
    if (error) throw new Error(error.message || 'The account could not be deleted. Try again.');
    try {
      await client.auth.signOut({ scope: 'local' });
    } catch (signOutError) {
      // The account is already deleted server-side; local session cleanup must not block UI logout.
      console.warn('Could not clear the deleted account session immediately:', signOutError);
    }
    clearRecoverySession();
    try { localStorage.removeItem(pendingKey(email)); } catch {}
    try {
      const prefix = `${namespace}:practice:${userId}:`;
      for (const storage of [localStorage, sessionStorage]) {
        const keys = [];
        for (let index = 0; index < storage.length; index++) {
          const key = storage.key(index);
          if (key?.startsWith(prefix)) keys.push(key);
        }
        for (const key of keys) storage.removeItem(key);
      }
    } catch {
      // Server-side account and progress have been deleted; browser storage may be blocked.
    }
    try { await deleteInkOwnerData(userId); } catch {
      // Server-side records are removed by the auth.users cascade if local storage is unavailable.
    }
  },

  /** The privacy policy versions the signed-in account has agreed to. */
  async privacyAgreements() {
    const client = await getClient();
    const { data, error } = await client.from('privacy_acceptances').select('policy_version');
    if (error) throw new Error(`Could not check your privacy agreement: ${error.message}`);
    return (data || []).map((row) => row.policy_version);
  },

  /** `method` is 'signup', 'google' or 'prompt' (the sign-in question). */
  async recordPrivacyAgreement(userId, method) {
    return recordPrivacyAgreement(await getClient(), userId, method);
  },

  /** Whether the signed-in account is listed in public.site_owners (checked by row-level security). */
  async isSiteOwner() {
    const client = await getClient();
    const { data, error } = await client.rpc('is_site_owner');
    if (error) throw new Error(`Could not check owner access: ${error.message}`);
    return data === true;
  },

  async loadProgress(userId) {
    const client = await getClient();
    const { data, error } = await client.from('user_progress')
      .select('progress')
      .eq('user_id', userId)
      .maybeSingle();
    if (error) throw new Error(`Could not load your saved progress: ${error.message}`);
    return data?.progress ?? null;
  },

  async saveProgress(userId, document, { replace = false } = {}) {
    const snapshot = structuredClone(document);
    return this.updateProgress(userId, remote => replace ? snapshot : retainOfflineProgress(snapshot, remote));
  },

  /** Compare-and-swap one owner document; rerun the caller's merge on contention. */
  updateProgress(userId, update) {
    const save = writeQueue.catch(() => {}).then(async () => {
      const client = await getClient();
      for (let retry = 0; retry < 6; retry += 1) {
        await requireInkOwner(client, userId);
        const { data: row, error: readError } = await client.from('user_progress')
          .select('progress,updated_at').eq('user_id', userId).maybeSingle();
        if (readError) throw new Error(`Could not read your saved progress: ${readError.message}`);
        await requireInkOwner(client, userId);
        const document = update(row?.progress ?? null);
        const stamp = new Date(Math.max(Date.now(), Date.parse(row?.updated_at || 0) + (row ? 1 : 0))).toISOString();
        const changes = { progress: document, updated_at: stamp };
        const request = row
          ? client.from('user_progress').update(changes).eq('user_id', userId).eq('updated_at', row.updated_at)
          : client.from('user_progress').insert({ user_id: userId, ...changes });
        const { data, error } = await request.select('user_id');
        if (!row && error?.code === '23505') continue;
        if (error) throw new Error(`Could not save your progress: ${error.message}`);
        if (data?.length === 1) return document;
      }
      throw new Error('Your progress changed on another device. Please try again.');
    });
    writeQueue = save;
    return save;
  },

  async stagePendingSignup(email, progress, nextRoute, inkReferences = []) {
    try {
      localStorage.setItem(pendingKey(email), JSON.stringify({ progress, nextRoute, inkReferences }));
    } catch {
      throw new Error('Your browser could not prepare progress for the confirmation link. Free up browser storage and try again.');
    }
  },

  async clearPendingSignup(email) {
    try { localStorage.removeItem(pendingKey(email)); } catch {}
  },

  async restorePendingSignup(email, userId) {
    return restorePendingSignup(email, userId);
  },

  async completeAuthRedirect() {
    // Read the fragment before loading Supabase Auth; it consumes the token hash while
    // creating the session and may clear location.hash.
    const hashParams = new URLSearchParams(location.hash.replace(/^#/, ''));
    const recovery = hashParams.get('type') === 'recovery';
    const client = await getClient();
    const { data, error } = await client.auth.getSession();
    if (error) throw new Error(error.message);
    if (!data.session?.user) throw new Error('This link is invalid or has expired. Return to the site and try again.');
    const oauth = recovery ? null : readOAuthReturn();
    clearOAuthReturn();
    const oauthGuest = oauth ? readOAuthGuest() : null;
    clearOAuthGuest();
    // The student ticked the privacy agreement before pressing Continue with Google.
    // Record it before anything is saved to the account. Without it, the site asks first.
    // An email sign-up ticked it on the form, which is kept with the account until confirmed.
    const agreedBy = oauth?.privacy === PRIVACY_POLICY_VERSION ? 'google'
      : !recovery && data.session.user.user_metadata?.privacy_version === PRIVACY_POLICY_VERSION ? 'signup' : null;
    if (agreedBy) await recordPrivacyAgreement(client, data.session.user.id, agreedBy).catch((recordError) => console.warn(recordError));
    let pendingSignup = recovery ? null : await applyPendingSignup(data.session);
    // A first Google sign-in keeps the guest work from before the redirect. Only a brand-new
    // account takes it, and only while it has no saved progress yet (the insert skips an existing
    // row), so a returning learner never inherits what someone else did as a guest in this tab.
    if (!pendingSignup?.imported && oauthGuest && agreedBy === 'google' && isNewAccount(data.session.user)) {
      const imported = await importPending(oauthGuest, data.session.user.id).catch(() => null);
      if (imported?.imported) pendingSignup = { ...imported, nextRoute: pendingSignup?.nextRoute || null };
    }
    if (recovery) {
      try { sessionStorage.setItem(recoverySessionKey, JSON.stringify({ userId: data.session.user.id, at: Date.now() })); } catch {}
    } else {
      clearRecoverySession();
    }
    return {
      user: publicUser(data.session.user),
      importedGuestProgress: Boolean(pendingSignup?.imported),
      // A first Google sign-in is a new account (welcome tour); a returning one opens the dashboard.
      nextRoute: pendingSignup?.nextRoute || (oauth ? oauth.next || (isNewAccount(data.session.user) ? '/subjects?welcome=1' : '/') : null),
      recovery,
    };
  },
};

async function requireInkOwner(client, userId) {
  // Prevent a queued request from using a different browser account. The
  // database independently authorizes every operation with the request token.
  const { data, error } = await client.auth.getSession();
  if (error) throw new Error(`Could not read the signed-in session for handwriting sync: ${error.message}`);
  if (!userId || data.session?.user?.id !== userId) throw new Error('Handwriting can only sync to the signed-in account.');
}

/** Loads saved handwriting and unresolved concurrent edits for the signed-in owner. */
export async function loadInkResponses(userId, responseId = null, signal = null) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  let query = client.from('ink_responses').select('response_id,part_id,revision,record,updated_at').eq('user_id', userId);
  let conflictsQuery = client.from('ink_response_conflicts').select('conflict_id,response_id,part_id,revision,record,created_at').eq('user_id', userId);
  if (responseId) {
    query = query.eq('response_id', responseId);
    conflictsQuery = conflictsQuery.eq('response_id', responseId);
  }
  if (signal) {
    query = query.abortSignal(signal);
    conflictsQuery = conflictsQuery.abortSignal(signal);
  }
  const [{ data: records, error: recordsError }, { data: conflicts, error: conflictsError }] = await Promise.all([query, conflictsQuery]);
  if (recordsError) throw new Error(`Could not load synced handwriting: ${recordsError.message}`);
  if (conflictsError) throw new Error(`Could not load handwriting conflicts: ${conflictsError.message}`);
  return [
    ...(records || []).map(({ record, revision, updated_at }) => ({ ...record, revision, cloudRevision: revision, syncedAt: updated_at })),
    ...(conflicts || []).map(({ record, revision, conflict_id, created_at }) => ({ ...record, revision, cloudRevision: revision, conflictId: conflict_id, conflict: true, createdAt: created_at })),
  ];
}

/** The cloud's current revision of one answer, and which browser wrote it, without its strokes. */
export async function loadInkHead(userId, responseId, partId) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.from('ink_responses')
    .select('revision,deviceId:record->>deviceId,updatedAt:record->>updatedAt')
    .eq('user_id', userId).eq('response_id', responseId).eq('part_id', partId).maybeSingle();
  if (error) throw new Error(`Could not check synced handwriting: ${error.message}`);
  return data || null;
}

/** Saves one bounded response with a database-side revision check that preserves divergent edits. */
export async function saveInkResponse(userId, record, expectedRevision = null) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const cloudRecord = { ...record, ownerId: userId };
  const controller = new AbortController();
  // Long answers take a while to upload and check; giving up too early left the cloud a version
  // ahead of what this page knew, so every later save looked like a conflict.
  const timeout = setTimeout(() => controller.abort(), 30000 + Math.round(JSON.stringify(cloudRecord).length / 100)); // + 10 s per MB
  try {
    const { data, error } = await client.rpc('save_ink_response', {
      p_response_id: cloudRecord.responseId,
      p_part_id: cloudRecord.partId,
      p_expected_revision: expectedRevision,
      p_revision: cloudRecord.revision,
      p_record: cloudRecord,
    }).abortSignal(controller.signal);
    if (error) throw new Error(`Could not sync handwriting: ${error.message}`);
    return data;
  } finally { clearTimeout(timeout); }
}

/** Removes the response and its saved divergent edits for the signed-in owner. */
export async function deleteInkResponse(userId, responseId, partId) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.rpc('delete_ink_response', { p_response_id: responseId, p_part_id: partId });
  if (error) throw new Error(`Could not delete synced handwriting: ${error.message}`);
  return data === true;
}

/** Deletes one explicitly resolved conflict while retaining every other copy. */
export async function deleteInkConflict(userId, conflictId) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.rpc('delete_ink_response_conflict', { p_conflict_id: conflictId });
  if (error) throw new Error(`Could not resolve the handwriting conflict: ${error.message}`);
  return data === true;
}

/** Recent drafts for the same canonical part help students resume writing on another device. */
export async function listInkDraftsForPart(userId, partId) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.from('ink_responses')
    .select('response_id,updated_at')
    .eq('user_id', userId).eq('part_id', partId)
    .order('updated_at', { ascending: false }).limit(8);
  if (error) throw new Error(`Could not find synced handwriting drafts: ${error.message}`);
  return (data || []).map(row => ({ responseId: row.response_id, updatedAt: row.updated_at }));
}

/** Account-saved unfinished answers whose key starts with the prefix. */
export async function loadAnswerDrafts(userId, prefix) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.from('answer_drafts')
    .select('draft_key,payload,saved_at')
    .eq('user_id', userId)
    .like('draft_key', `${prefix.replace(/[\\%_]/g, (c) => `\\${c}`)}%`)
    .limit(2000);
  if (error) throw new Error(`Could not load your unfinished answers: ${error.message}`);
  return (data || []).map(row => ({ key: row.draft_key, payload: row.payload, savedAt: row.saved_at }));
}

/** Saves one draft unless the account already holds a newer one. Returns false when a newer one won. */
export async function saveAnswerDraft(userId, key, payload, savedAt) {
  const client = await getClient();
  await requireInkOwner(client, userId);
  const { data, error } = await client.rpc('save_answer_draft', { p_draft_key: key, p_payload: payload, p_saved_at: savedAt });
  if (error) throw new Error(`Could not save your unfinished answer: ${error.message}`);
  return data === true;
}

/** Removes drafts that have become attempts (or were finished) on any device. */
export async function deleteAnswerDrafts(userId, keys, { olderThan = null } = {}) {
  if (!keys.length) return;
  const client = await getClient();
  await requireInkOwner(client, userId);
  let query = client.from('answer_drafts').delete().eq('user_id', userId).in('draft_key', keys);
  if (olderThan) query = query.lte('saved_at', olderThan);
  const { error } = await query;
  if (error) throw new Error(`Could not tidy your unfinished answers: ${error.message}`);
}
