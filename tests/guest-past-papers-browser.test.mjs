import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { SUPABASE_URL } from '../js/config/supabase.config.js';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const maths = 'EDX_ALEVEL_MATH_9MA0';
const mathsPaper = 'EDX_9MA0_2025_JUNE_01';
const media = 'OCR_ALEVEL_MEDIA_H409';
const mediaPaper = 'OCR_H409_2023_JUNE_02';
const externalOrigin = process.env.PPP_PAPERS_TEST_ORIGIN;
const skip = !chromium && 'Playwright is not installed';

async function openSite(t, { mobile = false, signedIn = false } = {}) {
  const { server, base } = externalOrigin ? { base: externalOrigin } : await startTestServer();
  t.after(() => server?.kill());
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  const browser = await chromium.launch({
    executablePath: process.env.PPP_CHROMIUM_EXECUTABLE,
    args: ['--disable-dev-shm-usage'],
    ...(externalOrigin && proxy ? { proxy: { server: proxy } } : {}),
  });
  t.after(() => browser.close());
  const page = await browser.newPage({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1280, height: 900 },
    isMobile: mobile,
    hasTouch: mobile,
    ignoreHTTPSErrors: Boolean(externalOrigin && proxy),
  });

  page.setDefaultTimeout(externalOrigin ? 25000 : 8000);

  const supabase = new URL(SUPABASE_URL);
  const authRequests = [];
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  let user;
  if (signedIn) {
    const id = '33333333-3333-4333-8333-333333333333';
    const iat = Math.floor(Date.now() / 1000);
    const exp = iat + 3600;
    const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
    const jwt = [encode({ alg: 'HS256', typ: 'JWT' }), encode({ sub: id, aud: 'authenticated', role: 'authenticated', iat, exp }), 'synthetic'].join('.');
    user = { id, aud: 'authenticated', role: 'authenticated', email: 'fixture@example.test',
      user_metadata: { display_name: 'Fixture pupil' }, app_metadata: { provider: 'email' },
      created_at: new Date().toISOString(), identities: [{ provider: 'email' }] };
    const session = { user, access_token: jwt, refresh_token: 'synthetic', expires_at: exp, token_type: 'bearer' };
    await page.addInitScript(({ key, session }) => {
      localStorage.setItem(key, JSON.stringify(session));
    }, { key: 'sb-' + supabase.hostname.split('.')[0] + '-auth-token', session });
  }

  await page.route('**/*', route => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.origin === base) {
      if (!['GET', 'HEAD'].includes(request.method())) return route.abort();
      if (!externalOrigin && url.pathname === '/data/packs/index.json') {
        return route.fulfill({ json: { packs: [{ file: 'maths/' + mathsPaper + '.json', subject_id: maths }] } });
      }
      return route.continue();
    }
    if (url.origin !== supabase.origin) return route.abort();
    authRequests.push(url.pathname);
    if (!signedIn) return route.abort();
    const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': 'GET,POST,OPTIONS' };
    if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    const fixture = {
      '/auth/v1/user': user,
      '/rest/v1/user_progress': [{ progress: { enrolled_subjects: [maths], preferences: { lastSubject: maths } } }],
      '/rest/v1/privacy_acceptances': [{ policy_version: PRIVACY_POLICY_VERSION }],
      '/rest/v1/rpc/teacher_status': { is_teacher: false },
      '/rest/v1/rpc/teacher_my_classes': [],
      '/rest/v1/rpc/notifications_summary': { unread: 0 },
      '/rest/v1/rpc/is_site_owner': false,
      '/rest/v1/rpc/preview_feature': false,
    };
    return url.pathname in fixture ? route.fulfill({ headers, json: fixture[url.pathname] }) : route.abort();
  });
  assert.deepEqual(await page.context().storageState(), { cookies: [], origins: [] });
  await page.goto(base + '/');
  await page.locator('.topnav').waitFor();
  if (signedIn) await page.getByLabel('Account menu for Fixture pupil').click();
  else if (mobile) await page.getByLabel('Navigation and appearance').click();
  const nav = signedIn ? '.menu__links' : mobile ? '.guest-menu' : '.topnav__tabs';
  await page.locator(nav).getByRole('link', { name: 'Past papers', exact: true }).click();
  return { page, authRequests, errors };
}

async function choosePaperList(page, level, subject, specification) {
  await page.getByLabel('Qualification level', { exact: true }).selectOption(level);
  await page.getByRole('combobox', { name: 'Subject', exact: true }).selectOption(subject);
  await page.getByRole('link', { name: 'View ' + specification + ' papers', exact: true }).click();
}

const paperCard = (page, subject, paper) => page.locator('.paper-card').filter({
  has: page.locator('a[href="#/paper/' + subject + '/' + paper + '"]'),
});

function assertMobileWidth(page) {
  return page.evaluate(() => document.documentElement.scrollWidth - innerWidth).then(width => assert.ok(width <= 2, 'horizontal overflow ' + width));
}

for (const mobile of [false, true]) {
  test('guest opens Past Papers from the ' + (mobile ? 'mobile menu' : 'desktop nav') + ', sits, marks and reviews', {
    skip, timeout: 90000,
  }, async t => {
    const { page, authRequests, errors } = await openSite(t, { mobile });
    await page.getByRole('heading', { name: 'Past papers', exact: true }).waitFor();
    const qualification = page.getByLabel('Qualification level', { exact: true });
    const subject = page.getByRole('combobox', { name: 'Subject', exact: true });
    await qualification.selectOption('International GCSE');
    await subject.selectOption('English Literature');
    await page.getByRole('link', { name: 'View Edexcel 4ET1 papers', exact: true }).waitFor();
    await page.getByRole('link', { name: 'View Edexcel 4XET1 papers', exact: true }).waitFor();
    assert.equal(await page.getByRole('link', { name: 'View Edexcel 1ET0 papers', exact: true }).count(), 0);
    await qualification.selectOption('GCSE');
    await subject.selectOption('English Literature');
    await page.getByRole('link', { name: 'View Edexcel 1ET0 papers', exact: true }).waitFor();
    assert.equal(await page.getByRole('link', { name: 'View Edexcel 4ET1 papers', exact: true }).count(), 0);
    await choosePaperList(page, 'A-Level', 'Mathematics', 'Edexcel 9MA0');
    await page.getByRole('link', { name: 'Choose another subject or board' }).click();
    const family = page.getByRole('combobox', { name: 'Subject', exact: true });
    assert.equal(await family.inputValue(), 'Mathematics');
    await page.getByRole('link', { name: 'View Edexcel 9MA0 papers', exact: true }).click();
    await paperCard(page, maths, mathsPaper).getByRole('link', { name: 'Sit paper', exact: true }).click();
    const scheme = page.getByRole('link', { name: 'Mark scheme (PDF)', exact: true });
    assert.match(await scheme.getAttribute('href'), /^https:.*\.pdf$/i);
    if (mobile) await assertMobileWidth(page);

    await page.getByRole('button', { name: /^Sit timed/ }).click();
    await page.getByLabel('Time remaining').waitFor();
    const answer = page.locator('textarea[data-answer]').first();
    await answer.fill('Guest working for question 1');
    await page.locator('[data-exit]').click();
    await page.getByRole('link', { name: 'Resume paper' }).click();
    await page.getByRole('button', { name: 'Resume', exact: true }).click();
    assert.equal(await answer.inputValue(), 'Guest working for question 1');

    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const picks = page.locator('[data-markpick]');
    await picks.first().waitFor();
    for (const [i, picker] of (await picks.all()).entries()) {
      const direct = picker.locator('[data-pick="' + (i === 0 ? 1 : 0) + '"]');
      if (await direct.count()) await direct.click();
      else await picker.locator('[data-nudge="' + (i === 0 ? 1 : -1) + '"]').click();
    }
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    assert.equal(await page.locator('.result-hero__value').textContent(), '1');
    const paperPath = '/paper/' + maths + '/' + mathsPaper;
    await page.evaluate(path => { location.hash = path; }, paperPath);
    await page.getByRole('link', { name: 'Review', exact: true }).first().click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    assert.equal(await page.locator('.result-hero__value').textContent(), '1');
    if (mobile) await assertMobileWidth(page);
    assert.deepEqual(authRequests, []);
    assert.deepEqual(errors, []);
  });
}

test('guest can open a public link-only paper and scheme without a sitting being offered', {
  skip, timeout: 45000,
}, async t => {
  const { page, authRequests } = await openSite(t);
  await choosePaperList(page, 'A-Level', 'Media Studies', 'OCR H409');
  await paperCard(page, media, mediaPaper).getByRole('link', { name: 'View resources' }).click();
  await page.getByRole('heading', { name: 'Official links' }).waitFor();
  assert.match(await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).getAttribute('href'),
    /^https:\/\/www\.ocr\.org\.uk\/Images\/.+\.pdf$/);
  assert.match(await page.getByRole('link', { name: 'Mark scheme (PDF)', exact: true }).getAttribute('href'),
    /^https:\/\/www\.ocr\.org\.uk\/Images\/.+\.pdf$/);
  assert.equal(await page.locator('[data-start]').count(), 0);
  assert.deepEqual(authRequests, []);
});

test('signed-in navigation still opens the enrolled specification and its paper deep links', {
  skip, timeout: 45000,
}, async t => {
  const { page, errors } = await openSite(t, { signedIn: true });
  await paperCard(page, maths, mathsPaper).getByRole('link', { name: 'Sit paper', exact: true }).click();
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).waitFor();
  assert.equal(await page.getByLabel('Qualification level', { exact: true }).count(), 0);
  await page.reload();
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).waitFor();
  assert.match(page.url(), new RegExp('/paper/' + maths + '/' + mathsPaper + '$'));
  assert.deepEqual(errors, []);
});
