// Browser regressions for the Data Hub (#/hub): overview stats, tabs,
// "Test me on what I got wrong" modal, and responsive layout on desktop and 390px phone.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { after, before, test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { SUPABASE_URL } from '../js/config/supabase.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium = null;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }
const skip = chromium ? false : 'Playwright is not installed';

const supabase = new URL(SUPABASE_URL);
const sessionKey = `sb-${supabase.hostname.split('.')[0]}-auth-token`;
const userId = '55555555-5555-4555-8555-555555555555';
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

async function openHubPage(mobile) {
  const viewport = mobile ? { width: 390, height: 844 } : { width: 1280, height: 800 };
  const page = await browser.newPage(mobile ? { viewport, isMobile: true, hasTouch: true } : { viewport });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));

  const now = Math.floor(Date.now() / 1000);
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: userId, aud: 'authenticated', role: 'authenticated', iat: now, exp: now + 3600 })}.synthetic`;
  const user = {
    id: userId,
    aud: 'authenticated',
    role: 'authenticated',
    email: 'student@example.test',
    created_at: '2026-01-01T00:00:00Z',
    identities: [{ provider: 'email' }],
    user_metadata: { display_name: 'Sam', privacy_version: PRIVACY_POLICY_VERSION },
  };
  const session = { user, access_token: jwt, refresh_token: 'fixture-refresh', token_type: 'bearer', expires_at: now + 3600 };

  const progress = {
    enrolled_subjects: [subjectId],
    learned_spec_points: [],
    question_attempts: [
      {
        attempt_id: 'att-1',
        question_id: `${paperId}_Q01_U01`,
        subject_id: subjectId,
        marks_awarded: 6,
        max_marks: 6,
        timestamp: new Date(Date.now() - 86400000).toISOString(),
      },
      {
        attempt_id: 'att-2',
        question_id: `${paperId}_Q04_U01`,
        subject_id: subjectId,
        marks_awarded: 2,
        max_marks: 6,
        timestamp: new Date().toISOString(),
      },
    ],
    paper_attempts: [],
    saved_answers: [],
    preferences: { target_grades: { [subjectId]: 'A' } },
  };

  await page.addInitScript(({ key, session }) => {
    localStorage.setItem('ppp:welcome-seen', '1');
    localStorage.setItem(key, JSON.stringify(session));
  }, { key: sessionKey, session });

  const responses = new Map([
    ['/auth/v1/user', user],
    ['/rest/v1/privacy_acceptances', [{ policy_version: PRIVACY_POLICY_VERSION }]],
    ['/rest/v1/user_progress', [{ progress, updated_at: new Date().toISOString() }]],
    ['/rest/v1/rpc/is_site_owner', false],
    ['/rest/v1/rpc/teacher_status', { is_teacher: false }],
    ['/rest/v1/rpc/teacher_my_classes', []],
    ['/rest/v1/rpc/student_homework_records', []],
    ['/rest/v1/rpc/preview_feature', false],
    ['/rest/v1/rpc/notifications_summary', { unread: 0 }],
    ['/rest/v1/rpc/notifications_list', []],
    ['/rest/v1/rpc/notification_prefs', {}],
  ]);

  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin === base) return route.continue();
    if (url.origin !== supabase.origin) return route.abort();
    const headers = {
      'access-control-allow-origin': '*',
      'access-control-allow-headers': '*',
      'access-control-allow-methods': 'GET,POST,OPTIONS',
    };
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (!responses.has(url.pathname)) return route.abort();
    return route.fulfill({ headers, contentType: 'application/json', body: JSON.stringify(responses.get(url.pathname)) });
  });
  await page.route('**/data/packs/index.json', (route) => route.fulfill({
    json: { packs: [{ file: `maths/${paperId}.json`, subject_id: subjectId }] },
  }));

  return { page, errors };
}

for (const mobile of [false, true]) {
  const label = mobile ? '390px phone' : 'desktop';
  test(`Data Hub renders overview stats, tabs and wrong-questions modal (${label})`, {
    skip,
    timeout: 45_000,
  }, async () => {
    const { page, errors } = await openHubPage(mobile);
    try {
      await page.goto(`${base}/#/hub`);
      await page.getByRole('heading', { name: 'Data Hub', exact: true }).waitFor();

      // Overview stat cards reflect the 2 logged attempts (8/12 = 67%).
      const answeredStat = page.locator('.stat').filter({ hasText: 'Questions answered' });
      await answeredStat.waitFor();
      assert.equal(await answeredStat.locator('.stat__value').textContent(), '2');
      const avgStat = page.locator('.stat').filter({ hasText: 'Average score' });
      assert.match(await avgStat.textContent(), /67%/);

      // "Test me on what I got wrong" is enabled with 1 question and opens its modal.
      const wrongBtn = page.locator('[data-wrong-test]');
      assert.equal(await wrongBtn.isEnabled(), true);
      assert.match(await wrongBtn.textContent(), /1/);
      await wrongBtn.click();
      const dialog = page.getByRole('dialog', { name: 'Test me on what I got wrong' });
      await dialog.waitFor();
      assert.equal(await dialog.getByRole('button', { name: 'Start test' }).isEnabled(), true);
      await dialog.getByRole('button', { name: 'Cancel' }).click();

      const overviewOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(overviewOverflow <= 2, `no horizontal overflow on overview (${overviewOverflow}px)`);

      // Switch to Questions and Breakdown tabs.
      await page.getByRole('link', { name: 'Questions', exact: true }).click();
      await page.waitForFunction(() => location.hash.includes('tab=questions'));
      // A tab renders after the hub's Supabase reads finish, which can trail the hash change on a
      // slow runner. The active tab marker is drawn with the tab's content, so wait for it.
      await page.locator('a.seg__opt[aria-current="page"]', { hasText: 'Questions' }).waitFor();
      assert.ok((await page.locator('main').textContent()).includes('6/6') || (await page.locator('main').textContent()).includes('2/6'));

      await page.getByRole('link', { name: 'Breakdown', exact: true }).click();
      await page.waitForFunction(() => location.hash.includes('tab=topics'));
      await page.locator('a.seg__opt[aria-current="page"]', { hasText: 'Breakdown' }).waitFor();
      const breakdownOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(breakdownOverflow <= 2, `no horizontal overflow on breakdown (${breakdownOverflow}px)`);

      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  });
}
