import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { SUPABASE_URL } from '../js/config/supabase.config.js';
import { PREVIEW_SAVE_MESSAGE } from '../js/teacher/preview-data.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const supabase = new URL(SUPABASE_URL);
const sessionKey = `sb-${supabase.hostname.split('.')[0]}-auth-token`;
const id = '33333333-3333-4333-8333-333333333333';

// A signed-in pupil (not a teacher) opens the preview. Only account-level calls are answered;
// any terminal call that reached Supabase would show up in `unexpected`.
async function pupilPage(browser, base) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const unexpected = [];
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const now = Math.floor(Date.now() / 1000);
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: id, aud: 'authenticated', role: 'authenticated', iat: now, exp: now + 3600 })}.synthetic`;
  const user = { id, aud: 'authenticated', role: 'authenticated', email: 'pupil@example.test', created_at: '2026-01-01T00:00:00Z',
    identities: [{ provider: 'email' }], app_metadata: {}, user_metadata: { display_name: 'Fixture pupil' } };
  await page.addInitScript(({ key, session }) => localStorage.setItem(key, JSON.stringify(session)),
    { key: sessionKey, session: { user, access_token: jwt, refresh_token: 'r', token_type: 'bearer', expires_at: now + 3600 } });
  const responses = new Map([
    ['/auth/v1/user', user],
    ['/rest/v1/privacy_acceptances', [{ policy_version: PRIVACY_POLICY_VERSION }]],
    ['/rest/v1/user_progress', [{ progress: {} }]],
    ['/rest/v1/rpc/is_site_owner', false],
    ['/rest/v1/rpc/teacher_status', { is_teacher: false }],
    ['/rest/v1/rpc/teacher_my_classes', []],
    ['/rest/v1/rpc/teacher_application_status', null],
    ['/rest/v1/rpc/preview_feature_enabled', false],
    ['/rest/v1/rpc/notifications_summary', { unread: 0, homework_todo: 0, homework_late: 0 }],
    ['/rest/v1/rpc/notifications_list', []],
    ['/rest/v1/rpc/private_study_summary', null],
  ]);
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin === base) return route.continue();
    if (url.origin !== supabase.origin) return route.abort();
    const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': 'GET,POST,OPTIONS' };
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (!responses.has(url.pathname)) { unexpected.push(url.pathname); return route.abort(); }
    return route.fulfill({ headers, contentType: 'application/json', body: JSON.stringify(responses.get(url.pathname)) });
  });
  return { page, unexpected, errors };
}

test('the Teacher terminal preview opens every terminal page with the example class', {
  skip: !chromium && 'Playwright is not installed', timeout: 120000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
      executablePath: process.env.PPP_CHROMIUM_EXECUTABLE, args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
    } : {});
    const { page, unexpected, errors } = await pupilPage(browser, base);
    await page.goto(`${base}/#/account`);
    await page.getByRole('heading', { name: 'Account', exact: true }).waitFor();
    await page.evaluate(() => { location.hash = '#/teacher-preview'; });
    await page.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    await page.locator('#teacher-preview-bar').waitFor();
    await page.getByText('A-Level Psychology', { exact: false }).first().waitFor();

    const go = async (hash, heading) => {
      await page.evaluate((h) => { location.hash = h; }, hash);
      await page.getByRole('heading', { name: heading, exact: true }).first().waitFor({ timeout: 20000 });
      assert.equal(await page.getByText('Something went wrong loading this page').count(), 0, `${hash} renders`);
    };
    await go('#/teacher/class/preview-class', 'Example: Year 13 Psychology');
    await page.getByText('Amelia Hart').first().waitFor();
    await go('#/teacher/class/preview-class/settings', 'Classroom settings');
    await go('#/teacher/class/preview-class/hub', 'Class data hub');
    await page.getByText('Pupils with marks').waitFor();
    await go('#/teacher/class/preview-class/pupil/p1', 'Amelia Hart');
    await go('#/teacher/class/preview-class/pupil/p2', 'Ben Okafor');
    await go('#/teacher/results/preview-hw', 'Example: memory check');
    await page.getByText('Whole class (4 pupils)').waitFor();
    await go('#/teacher/review/preview-hw/p2', 'Review homework');
    await go('#/teacher/mark/preview-hw/1', 'Question 1 of 3');
    await go('#/teacher/class/preview-class/homework', 'Set homework');

    // Saving is refused with the preview message, not a database error.
    await go('#/teacher/class/preview-class/settings', 'Classroom settings');
    await page.getByRole('button', { name: 'Save', exact: true }).click();
    await page.getByText(PREVIEW_SAVE_MESSAGE).first().waitFor();

    // The sign-up page is not part of the terminal, so it ends the preview.
    await page.evaluate(() => { location.hash = '#/teacher-signup'; });
    await page.getByRole('heading', { name: 'I’m a teacher', exact: true }).waitFor();
    assert.equal(await page.locator('#teacher-preview-bar').count(), 0, 'leaving the terminal ends the preview');

    assert.deepEqual(errors, []);
    assert.deepEqual(unexpected, [], 'no terminal call reaches the database during the preview');
  } finally {
    await browser?.close();
    server.kill();
  }
});
