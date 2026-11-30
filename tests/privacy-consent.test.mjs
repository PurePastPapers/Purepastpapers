// Privacy policy agreement: the tick before signing up or continuing with Google, and the
// popup for a signed-in account that hasn't agreed to the current version.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { after, before, test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';
import { PRIVACY_POLICY_VERSION, PRIVACY_REQUIRED_FROM } from '../js/config/privacy.config.js';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }
const skip = chromium ? false : 'Playwright is not installed';
let BASE;
let server;
let browser;

const OLD = '2026-11-20T09:00:00Z';
const NEW = new Date(Date.parse(PRIVACY_REQUIRED_FROM) + 60 * 60 * 1000).toISOString();

// A stand-in for @supabase/supabase-js. window.__session is the signed-in user (or null),
// window.__agreed the policy versions on record, and window.__calls what the site asked for.
const FAKE_SUPABASE = `
window.__calls = [];
export function createClient() {
  const progress = { progress: { enrolled_subjects: [] } };
  return {
    auth: {
      async getSession() { return { data: { session: window.__session ? { user: window.__session } : null }, error: null }; },
      async getUser() { return { data: { user: window.__session }, error: null }; },
      async signUp(details) { window.__calls.push(['signUp', details.options?.data]); return { data: { user: { id: 'new', identities: [{}] }, session: null }, error: null }; },
      async signInWithPassword() { return { data: { user: window.__session }, error: null }; },
      async signInWithOAuth() { window.__calls.push(['google', JSON.parse(sessionStorage.getItem('onspec:oauth-return') || 'null')]); return { error: null }; },
      onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; },
      async signOut() { window.__calls.push(['signOut']); window.__session = null; return { error: null }; },
    },
    functions: {
      async invoke(name) { window.__calls.push(['function', name]); window.__session = null; return { error: null }; },
    },
    rpc() { return Promise.resolve({ data: null, error: null }); },
    from(table) {
      if (table === 'privacy_acceptances') return {
        async select() { return { data: window.__agreed.map((policy_version) => ({ policy_version })), error: null }; },
        async upsert(row) { window.__calls.push(['agree', row.policy_version, row.method]); window.__agreed.push(row.policy_version); return { error: null }; },
      };
      const query = {
        select() { return query; }, eq() { return query; }, order() { return query; }, limit() { return query; },
        abortSignal() { return query; }, in() { return query; },
        async maybeSingle() { return { data: progress, error: null }; },
        then(resolve) { return Promise.resolve({ data: [], error: null }).then(resolve); },
      };
      return query;
    },
  };
}`;

before(async () => {
  if (skip) return;
  const started = await startTestServer();
  server = started.server;
  BASE = `${started.base}/`;
  browser = await chromium.launch();
});
after(async () => {
  await browser?.close();
  server?.kill();
});

async function openPage(route, { session = null, agreed = [] } = {}) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 860 } });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.addInitScript(([user, versions]) => {
    localStorage.setItem('ppp:welcome-seen', '1');
    window.__session = user;
    window.__agreed = versions;
  }, [session, agreed]);
  await page.route('**/js/vendor/supabase/supabase-js-2.119.2.mjs', (route) => route.fulfill({ contentType: 'application/javascript', body: FAKE_SUPABASE }));
  await page.goto(`${BASE}#${route}`);
  return { page, errors };
}

const account = (created) => ({ id: 'u1', email: 'sam@example.com', created_at: created, last_sign_in_at: new Date().toISOString(), user_metadata: { display_name: 'Sam' }, identities: [{ provider: 'email' }] });
const calls = (page) => page.evaluate(() => window.__calls);
const signedIn = (page) => page.evaluate(async () => (await import('/js/data/api.js')).isSignedIn());

test('sign-up and Google need the privacy tick first, and send the agreement with them', { skip }, async () => {
  const { page, errors } = await openPage('/signup');
  await page.waitForSelector('[data-form]');
  await page.fill('input[name=displayName]', 'Sam');
  await page.fill('input[name=email]', 'sam@example.com');
  await page.fill('input[name=password]', 'a-long-password-1');
  await page.locator('[data-form] button[type=submit]').click();
  await page.waitForSelector('[data-error]:not([hidden])');
  assert.match(await page.locator('[data-error]').textContent(), /privacy policy/);
  await page.locator('[data-google]').click();
  assert.deepEqual(await calls(page), [], 'nothing starts without the tick');

  await page.check('[data-privacy-tick]');
  await page.locator('[data-google]').click();
  await page.waitForFunction(() => window.__calls.length > 0);
  const [[kind, marker]] = await calls(page);
  assert.equal(kind, 'google');
  assert.equal(marker.privacy, PRIVACY_POLICY_VERSION);
  assert.deepEqual(errors, []);
  await page.close();
});

test('the email sign-up keeps the agreed version with the new account', { skip }, async () => {
  const { page } = await openPage('/signup');
  await page.waitForSelector('[data-form]');
  await page.fill('input[name=displayName]', 'Sam');
  await page.fill('input[name=email]', 'sam@example.com');
  await page.fill('input[name=password]', 'a-long-password-1');
  await page.check('[data-privacy-tick]');
  await page.locator('[data-form] button[type=submit]').click();
  await page.waitForFunction(() => window.__calls.some(([kind]) => kind === 'signUp'));
  const [, data] = (await calls(page)).find(([kind]) => kind === 'signUp');
  assert.equal(data.privacy_version, PRIVACY_POLICY_VERSION);
  assert.equal(data.privacy_age_confirmed, true);
  await page.close();
});

test('an existing account must agree before it loads, and agreeing opens it', { skip }, async () => {
  const { page, errors } = await openPage('/', { session: account(OLD), agreed: [] });
  await page.waitForSelector('dialog.privacy-gate[open]');
  assert.equal(await signedIn(page), false, 'nothing loads while the question is open');
  assert.equal(await page.locator('[data-gate-accept]').isDisabled(), true);
  assert.match(await page.locator('[data-gate-decline]').textContent(), /sign me out/);
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('dialog.privacy-gate[open]').count(), 1, 'Escape does not dismiss it');
  await page.check('dialog.privacy-gate [data-privacy-tick]');
  await page.locator('[data-gate-accept]').click();
  await page.waitForSelector('dialog.privacy-gate', { state: 'detached' });
  assert.equal(await signedIn(page), true);
  assert.deepEqual((await calls(page)).filter(([kind]) => kind === 'agree'), [['agree', PRIVACY_POLICY_VERSION, 'prompt']]);
  assert.deepEqual(errors, []);
  await page.close();
});

test('an existing account that declines is signed out and kept', { skip }, async () => {
  const { page } = await openPage('/', { session: account(OLD), agreed: ['2020-01-01'] });
  await page.waitForSelector('dialog.privacy-gate[open]');
  assert.match(await page.locator('#privacy-gate-title').textContent(), /updated/);
  await page.locator('[data-gate-decline]').click();
  await page.waitForSelector('dialog.privacy-gate', { state: 'detached' });
  const log = await calls(page);
  assert.ok(log.some(([kind]) => kind === 'signOut'));
  assert.ok(!log.some(([kind]) => kind === 'function'), 'the account is not deleted');
  assert.equal(await signedIn(page), false);
  await page.close();
});

test('a new account that never agreed is deleted when it declines', { skip }, async () => {
  const { page } = await openPage('/', { session: account(NEW), agreed: [] });
  await page.waitForSelector('dialog.privacy-gate[open]');
  assert.match(await page.locator('[data-gate-decline]').textContent(), /delete my account/);
  await page.locator('[data-gate-decline]').click();
  await page.waitForSelector('dialog.privacy-gate', { state: 'detached' });
  assert.ok((await calls(page)).some(([kind, name]) => kind === 'function' && name === 'delete-account'));
  assert.equal(await signedIn(page), false);
  await page.close();
});

test('an account that already agreed to this version is not asked again', { skip }, async () => {
  const { page } = await openPage('/', { session: account(OLD), agreed: [PRIVACY_POLICY_VERSION] });
  await page.waitForFunction(async () => (await import('/js/data/api.js')).isSignedIn());
  assert.equal(await page.locator('dialog.privacy-gate').count(), 0);
  await page.close();
});

test('logging in with email asks an account that has not agreed', { skip }, async () => {
  const { page } = await openPage('/login');
  await page.waitForSelector('[data-form]');
  await page.evaluate((user) => { window.__session = user; }, account(OLD));
  await page.fill('input[name=email]', 'sam@example.com');
  await page.fill('input[name=password]', 'a-long-password-1');
  await page.locator('[data-form] button[type=submit]').click();
  await page.waitForSelector('dialog.privacy-gate[open]');
  assert.equal(await signedIn(page), false);
  await page.close();
});
