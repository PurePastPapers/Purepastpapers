import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { SUPABASE_URL } from '../js/config/supabase.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const supabase = new URL(SUPABASE_URL);
const sessionKey = `sb-${supabase.hostname.split('.')[0]}-auth-token`;
const owner = { id: '11111111-1111-4111-8111-111111111111', staff: true, owner: true, hide: true };
const teacher = { id: '22222222-2222-4222-8222-222222222222', staff: true, owner: false };
const pupil = { id: '33333333-3333-4333-8333-333333333333', staff: false, owner: false };
const visibleOwner = { id: '44444444-4444-4444-8444-444444444444', staff: true, owner: true };
const maths = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_01';

async function accountPage(browser, base, account, mobile = false) {
  const page = await browser.newPage(mobile ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }
    : { viewport: { width: 1280, height: 800 } });
  const requests = [];
  const { id, staff, hide } = account;
  const now = Math.floor(Date.now() / 1000);
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: id, aud: 'authenticated', role: 'authenticated', iat: now, exp: now + 3600 })}.synthetic`;
  const user = {
    id, aud: 'authenticated', role: 'authenticated', email: 'learner@example.test',
    created_at: '2026-01-01T00:00:00Z', identities: [{ provider: 'email' }],
    app_metadata: hide ? { hide_teacher_terminal: true } : {},
    user_metadata: { display_name: 'Fixture account', hide_teacher_terminal: true },
  };
  const session = { user, access_token: jwt, refresh_token: 'fixture-refresh', token_type: 'bearer', expires_at: now + 3600 };
  await page.addInitScript(({ key, session, staff }) => {
    localStorage.setItem(key, JSON.stringify(session));
    if (staff) localStorage.setItem(`ppp.staff.${session.user.id}`, '1');
    window.sawTeacherTab = false;
    new MutationObserver((records) => {
      window.sawTeacherTab ||= records.some((record) => [...record.addedNodes].some((node) => node.nodeType === 1
        && (node.matches('[data-staff-tab]') || node.querySelector('[data-staff-tab]'))));
    }).observe(document, { subtree: true, childList: true });
  }, { key: sessionKey, session, staff });

  const notices = [
    { id: 1, kind: 'homework_set', data: { homework_id: 'fixture-task' } },
    ...(staff ? [
      { id: 2, kind: 'handed_in', data: { homework_id: 'fixture-task', student_id: 'fixture-pupil' } },
      { id: 3, kind: 'teacher_approved' },
    ] : []),
    ...(account.owner ? [{ id: 4, kind: 'teacher_request' }] : []),
  ].map(notice => ({ ...notice, created_at: new Date().toISOString() }));

  const responses = new Map([
    ['/auth/v1/user', user],
    ['/rest/v1/privacy_acceptances', [{ policy_version: PRIVACY_POLICY_VERSION }]],
    ['/rest/v1/user_progress', [{ progress: {} }]],
    ['/rest/v1/rpc/is_site_owner', account.owner],
    ['/rest/v1/rpc/teacher_status', { is_teacher: staff }],
    ['/rest/v1/rpc/owner_teacher_requests', []],
    ['/rest/v1/rpc/teacher_my_classes', account === pupil ? [{ id: 'class-1' }] : []],
    ['/rest/v1/rpc/teacher_my_subjects', { subjects: [] }],
    ['/rest/v1/rpc/class_teachers', []],
    ['/rest/v1/rpc/teacher_classes', []],
    ['/rest/v1/rpc/teacher_invites', []],
    ['/rest/v1/rpc/my_school', null],
    ['/rest/v1/rpc/preview_feature', false],
    ['/rest/v1/rpc/notifications_summary', { unread: 0 }],
    ['/rest/v1/rpc/notifications_list', notices],
    ['/rest/v1/rpc/notification_prefs', {}],
  ]);
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin === base) return route.continue();
    // Block all nonfixture requests, including any unexpected Supabase writes.
    if (url.origin !== supabase.origin) return route.abort();
    const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': 'GET,POST,OPTIONS' };
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    requests.push(url.pathname);
    if (!responses.has(url.pathname)) return route.abort();
    return route.fulfill({ headers, contentType: 'application/json', body: JSON.stringify(responses.get(url.pathname)) });
  });
  await page.goto(`${base}/#/account`);
  await page.getByRole('heading', { name: 'Account', exact: true }).waitFor();
  return { page, requests };
}

test('teacher terminal presentation can be hidden for one account without changing access', {
  skip: !chromium && 'Playwright is not installed', timeout: 60000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
      executablePath: process.env.PPP_CHROMIUM_EXECUTABLE, args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
    } : {});
    for (const mobile of [false, true]) {
      const { page, requests } = await accountPage(browser, base, owner, mobile);
      await page.getByLabel('Account menu for Fixture account').click();
      await page.getByRole('link', { name: 'Teacher requests', exact: true }).waitFor();
      assert.equal(await page.locator('[data-staff-tab], [data-teacher-subjects], [data-teacher-signup]').count(), 0);
      assert.equal(await page.evaluate(() => window.sawTeacherTab), false, 'cached teacher status never flashes the tab');
      assert.ok(!requests.includes('/rest/v1/rpc/teacher_status'));
      assert.ok(!requests.includes('/rest/v1/rpc/teacher_my_subjects'));
      await page.getByRole('link', { name: 'Open the Content Studio' }).click();
      await page.getByRole('heading', { name: 'Content Studio', exact: true }).waitFor();
      await page.goto(`${base}/#/teacher`);
      await page.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
      assert.ok(requests.includes('/rest/v1/rpc/teacher_status'), 'direct route still checks staff permission');
      await page.close();
    }

    const regular = (await accountPage(browser, base, teacher, true)).page;
    await regular.getByLabel('Account menu for Fixture account').click();
    await regular.locator('.menu__tabs [data-staff-tab]').waitFor();
    assert.equal(await regular.locator('[data-staff-tab]').count(), 2);
    await regular.getByRole('heading', { name: 'Subjects I teach' }).waitFor();
    await regular.locator('.menu__tabs [data-staff-tab]').click();
    await regular.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    await regular.close();

    const learner = (await accountPage(browser, base, pupil)).page;
    await learner.getByLabel('Account menu for Fixture account').click();
    await learner.getByRole('link', { name: 'I’m a teacher' }).waitFor();
    const homework = learner.locator('.topnav__tabs [data-homework-tab]');
    await homework.waitFor({ state: 'attached' });
    assert.equal(await homework.getAttribute('href'), '#/homework');
    assert.equal(await learner.locator('[data-staff-tab]').count(), 0);
    assert.equal(await learner.getByRole('heading', { name: 'Subjects I teach' }).count(), 0);
    await learner.goto(`${base}/#/teacher`);
    await learner.getByRole('heading', { name: 'That page does not exist' }).waitFor();
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('the personal teacher visibility preference hides teacher actions on learner pages', {
  skip: !chromium && 'Playwright is not installed', timeout: 90000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
      executablePath: process.env.PPP_CHROMIUM_EXECUTABLE, args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
    } : {});
    for (const mobile of [false, true]) {
      for (const account of [owner, visibleOwner, teacher, pupil]) {
        const { page } = await accountPage(browser, base, account, mobile);
        const showTeacher = account.staff && !account.hide;
        const canPractise = account !== teacher;
        const paperPath = `/paper/${maths}/${paper}`;
        const practicePath = `/practice?subject=${maths}`;
        try {
          await page.goto(`${base}/#/papers?subject=${maths}`);
          const card = page.locator('.paper-card').filter({ has: page.locator(`a[href="#${paperPath}"]`) });
          await card.waitFor();
          assert.equal(await card.getByRole('button', { name: 'Set as homework' }).count(), Number(showTeacher));
          if (!showTeacher) assert.equal(await page.locator('.paper-card [data-hw-paper]').count(), 0);
          assert.equal(await card.getByRole('link', { name: 'Sit paper', exact: true }).count(), Number(canPractise));

          await page.goto(`${base}/#${paperPath}`);
          await page.locator('.paper-facts').waitFor();
          assert.equal(await page.locator('[data-hw-paper]').count(), Number(showTeacher));
          assert.equal(await page.locator('[data-start="timed"]').count(), Number(canPractise));

          await page.goto(`${base}/#${practicePath}&mode=individual`);
          await page.locator('[data-select]').first().check();
          const selection = page.locator('.selectbar');
          await selection.waitFor();
          assert.equal(await selection.locator('[data-hw-draft="pick"]').count(), Number(showTeacher));
          assert.equal(await selection.locator('[data-start-set]').count(), Number(canPractise));

          await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
          const testPreview = page.locator('.testpreview');
          await testPreview.waitFor();
          assert.equal(await testPreview.locator('[data-hw-draft="test"]').count(), Number(showTeacher));
          assert.equal(await testPreview.locator('[data-start-test]').count(), Number(canPractise));

          await page.goto(`${base}/#/notifications`);
          const pageNotices = page.locator('.nlist--page');
          await pageNotices.getByRole('link', { name: 'Open homework' }).waitFor();
          const bell = page.locator('[data-bell]');
          await bell.locator('summary').click();
          await bell.getByRole('link', { name: 'Open homework' }).waitFor();
          for (const list of [pageNotices, bell]) {
            assert.equal(await list.locator('a[href^="#/teacher/"], a[href="#/teacher-signup"]').count(), showTeacher ? 2 : 0);
            assert.equal(await list.getByRole('link', { name: 'Review request', exact: true }).count(), Number(account.owner));
          }
        } finally {
          await page.close();
        }
      }
    }
  } finally {
    await browser?.close();
    server.kill();
  }
});
