// Browser regressions for Login UI, Practice self-marking and Build a test
// across desktop and 390px phone viewports.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { after, before, test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium = null;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }
const skip = chromium ? false : 'Playwright is not installed';

const subjectId = 'EDX_ALEVEL_MATH_9MA0';
const paperId = 'EDX_9MA0_2025_JUNE_32';

let server;
let base;
let browser;

before(async () => {
  if (skip) return;
  ({ server, base } = await startTestServer());
  browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
    executablePath: process.env.PPP_CHROMIUM_EXECUTABLE,
    args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
  } : {});
});

after(async () => {
  await browser?.close();
  server?.kill();
});

const FAKE_LOGIN_SUPABASE = `
const listeners = [];
window.__fakeSession = null;
export function createClient() {
  let progress = { enrolled_subjects: ['${subjectId}'], question_attempts: [], paper_attempts: [], saved_answers: [] };
  let stamp = '2026-12-01T10:00:00Z';
  return {
    auth: {
      async getSession() { return { data: { session: window.__fakeSession }, error: null }; },
      async getUser() { return { data: { user: window.__fakeSession?.user || null }, error: null }; },
      async signInWithPassword({ email, password }) {
        if (password !== 'correct-pass-1') {
          return { data: {}, error: { code: 'invalid_credentials', message: 'Invalid login credentials' } };
        }
        window.__fakeSession = {
          user: {
            id: 'u-login',
            email,
            email_confirmed_at: new Date().toISOString(),
            user_metadata: { display_name: 'Sam', privacy_version: '${PRIVACY_POLICY_VERSION}' },
          },
        };
        for (const fn of listeners) fn('SIGNED_IN', window.__fakeSession);
        return { data: { user: window.__fakeSession.user, session: window.__fakeSession }, error: null };
      },
      onAuthStateChange(fn) { listeners.push(fn); return { data: { subscription: { unsubscribe() {} } } }; },
      async signOut() { window.__fakeSession = null; return { error: null }; },
    },
    from(table) {
      if (table === 'privacy_acceptances') {
        return { select: async () => ({ data: [{ policy_version: '${PRIVACY_POLICY_VERSION}' }], error: null }), upsert: async () => ({ error: null }) };
      }
      let update;
      const query = {
        select() { return query; }, eq() { return query; }, order() { return query; },
        limit() { return query; }, abortSignal() { return query; },
        update(value) { update = value; return query; },
        async maybeSingle() { return { data: { progress, updated_at: stamp }, error: null }; },
        then(resolve) {
          if (update) { progress = update.progress; stamp = update.updated_at; }
          return Promise.resolve({ data: update ? [{ user_id: 'u-login' }] : [], error: null }).then(resolve);
        },
      };
      return query;
    },
    async rpc() { return { data: false, error: null }; },
  };
}`;

for (const mobile of [false, true]) {
  const label = mobile ? '390px phone' : 'desktop';
  test(`Login UI handles linkused notice, password toggle, wrong password and successful login (${label})`, {
    skip,
    timeout: 30_000,
  }, async () => {
    const viewport = mobile ? { width: 390, height: 844 } : { width: 1280, height: 800 };
    const page = await browser.newPage(mobile ? { viewport, isMobile: true, hasTouch: true } : { viewport });
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    try {
      await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
      await page.route('**/js/vendor/supabase/supabase-js-*.mjs', (route) => route.fulfill({
        contentType: 'application/javascript',
        body: FAKE_LOGIN_SUPABASE,
      }));
      await page.goto(`${base}/#/login?linkused=1`);
      await page.locator('[data-form]').waitFor();

      // Notice for used email link is shown cleanly.
      assert.match(await page.locator('.auth-notice').textContent(), /already been used/);

      // Password show/hide toggle switches input type and aria-pressed.
      const passwordInput = page.locator('input[name=password]');
      const showBtn = page.locator('[data-show]');
      assert.equal(await passwordInput.getAttribute('type'), 'password');
      await showBtn.click();
      assert.equal(await passwordInput.getAttribute('type'), 'text');
      assert.equal(await showBtn.getAttribute('aria-pressed'), 'true');
      await showBtn.click();
      assert.equal(await passwordInput.getAttribute('type'), 'password');

      // Wrong password maps to friendly error.
      await page.fill('input[name=email]', 'sam@example.com');
      await page.fill('input[name=password]', 'wrong-pass');
      await page.locator('[data-form] button[type=submit]').click();
      await page.locator('[data-error]:not([hidden])').waitFor();
      assert.match(await page.locator('[data-error]').textContent(), /email and password don’t match/i);

      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(overflow <= 2, `no horizontal overflow on login (${overflow}px)`);

      // Valid password logs in and leaves #/login.
      await page.fill('input[name=password]', 'correct-pass-1');
      await page.locator('[data-form] button[type=submit]').click();
      await page.waitForFunction(() => !location.hash.startsWith('#/login'));

      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  });
}

test('Practice self-marking and Build a test start cleanly on a 390px phone', {
  skip,
  timeout: 45_000,
}, async () => {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  try {
    await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
    await page.route('**/data/packs/index.json', (route) => route.fulfill({
      json: { packs: [{ file: `maths/${paperId}.json`, subject_id: subjectId }] },
    }));

    // Practice: open a question, type an answer, reveal mark scheme, and check layout.
    await page.goto(`${base}/#/practice?subject=${subjectId}&mode=individual`);
    const card = page.locator('[data-card]').first();
    await card.waitFor();
    if (!(await card.locator('textarea[data-answer]').first().isVisible())) {
      await card.locator('[data-open]').click();
    }
    const answerBox = card.locator('textarea[data-answer]').first();
    await answerBox.fill('Phone practice working');
    await card.getByRole('button', { name: /Show mark scheme/ }).click();
    await card.locator('.qcompare__scheme').waitFor();
    assert.equal(await answerBox.inputValue(), 'Phone practice working');
    const practiceOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    assert.ok(practiceOverflow <= 2, `no horizontal overflow on 390px Practice (${practiceOverflow}px)`);

    // Build a test: switch to Build a test tab and start a test on 390px phone.
    await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
    const startBtn = page.locator('[data-start-test]');
    await startBtn.waitFor();
    const builderOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    assert.ok(builderOverflow <= 2, `no horizontal overflow on 390px Build a test (${builderOverflow}px)`);

    await startBtn.click();
    await page.waitForFunction(() => location.hash.startsWith('#/session/'));
    await page.locator('textarea[data-answer]').first().waitFor();
    const sessionOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    assert.ok(sessionOverflow <= 2, `no horizontal overflow on 390px test session (${sessionOverflow}px)`);

    assert.deepEqual(errors, []);
  } finally {
    await page.close();
  }
});
