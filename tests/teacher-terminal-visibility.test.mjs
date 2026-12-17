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

async function accountPage(browser, base, account, mobile = false, rpcFixture) {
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
    if (url.origin === base) {
      return ['GET', 'HEAD'].includes(route.request().method()) ? route.continue() : route.abort();
    }
    // Block all nonfixture requests, including any unexpected Supabase writes.
    if (url.origin !== supabase.origin) return route.abort();
    const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': 'GET,POST,OPTIONS' };
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    requests.push(url.pathname);
    if (rpcFixture && url.pathname.startsWith('/rest/v1/rpc/')) {
      const name = url.pathname.split('/').pop();
      const fixture = rpcFixture(name, route.request().postDataJSON() || {});
      if (fixture) {
        const { status = 200, body } = fixture;
        return route.fulfill({ status, headers, contentType: 'application/json', body: JSON.stringify(body) });
      }
    }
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
    await regular.locator('[data-staff-tab]:visible').waitFor();
    assert.equal(await regular.locator('[data-staff-tab]').count(), 2);
    await regular.getByRole('heading', { name: 'Subjects I teach' }).waitFor();
    await regular.locator('[data-staff-tab]:visible').click();
    await regular.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    await regular.close();

    const learner = (await accountPage(browser, base, pupil)).page;
    await learner.getByLabel('Account menu for Fixture account').click();
    await learner.getByRole('link', { name: 'I’m a teacher' }).waitFor();
    const classes = learner.locator('.topnav__tabs [data-classes-tab]');
    await classes.waitFor({ state: 'attached' });
    // A pupil's tabs fit a 1280px laptop, so they stay in the top bar (14 Dec complaint: they were all folded away).
    await learner.keyboard.press('Escape');
    await classes.waitFor({ state: 'visible' });
    assert.equal(await classes.getAttribute('href'), '#/classes');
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
        // Notifications are the account's own, so staff see their teacher links in either version.
        const showTeacher = account.staff && !account.hide;
        // Teacher actions on learner pages follow the version showing: teachers always,
        // administrators only in Teacher view. They start in Student view, which matches a
        // pupil's exactly (14 Dec: the view switch replaced "administrators get both buttons").
        const teacherView = showTeacher && !account.owner;
        const canPractise = account !== teacher;
        const paperPath = `/paper/${maths}/${paper}`;
        const practicePath = `/practice?subject=${maths}`;
        try {
          await page.goto(`${base}/#/papers?subject=${maths}`);
          const card = page.locator('.paper-card').filter({ has: page.locator(`a[href="#${paperPath}"]`) });
          await card.waitFor();
          assert.equal(await card.getByRole('button', { name: 'Set as homework' }).count(), Number(teacherView));
          if (!teacherView) assert.equal(await page.locator('.paper-card [data-hw-paper]').count(), 0);
          assert.equal(await card.getByRole('link', { name: 'Sit paper', exact: true }).count(), Number(canPractise));

          await page.goto(`${base}/#${paperPath}`);
          await page.locator('.paper-facts').waitFor();
          assert.equal(await page.locator('[data-hw-paper]').count(), Number(teacherView));
          assert.equal(await page.locator('[data-start="timed"]').count(), Number(canPractise));

          await page.goto(`${base}/#${practicePath}&mode=individual`);
          await page.locator('[data-select]').first().check();
          const selection = page.locator('.selectbar');
          await selection.waitFor();
          assert.equal(await selection.locator('[data-hw-draft="pick"]').count(), Number(teacherView));
          assert.equal(await selection.locator('[data-start-set]').count(), Number(canPractise));

          await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
          const testPreview = page.locator('.testpreview');
          await testPreview.waitFor();
          assert.equal(await testPreview.locator('[data-hw-draft="test"]').count(), Number(teacherView));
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

test('teachers get the short teacher version; administrators switch between student and teacher views', {
  skip: !chromium && 'Playwright is not installed', timeout: 90000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  const tabs = (page) => page.locator('.topnav__tabs a').allTextContents().then(list => list.map(text => text.trim()));
  try {
    browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
      executablePath: process.env.PPP_CHROMIUM_EXECUTABLE, args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
    } : {});
    // A teacher: three tabs, no student extras, Home opens their classes, no switch.
    const regular = (await accountPage(browser, base, teacher)).page;
    await regular.goto(`${base}/#/`);
    await regular.waitForURL(/#\/teacher$/);
    await regular.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    assert.deepEqual(await tabs(regular), ['Classes', 'Past papers', 'Build a test']);
    assert.equal(await regular.locator('[data-view-switch]').count(), 0);
    await regular.getByLabel('Account menu for Fixture account').click();
    const menu = (await regular.locator('.menu__links > a').allTextContents()).map(text => text.trim());
    assert.deepEqual(menu, ['Account and settings']);
    await regular.goto(`${base}/#/account`);
    await regular.getByRole('heading', { name: 'Subjects I teach' }).waitFor();
    for (const pupilOnly of ['Site roadmap', 'Extra time', 'Start again']) {
      assert.equal(await regular.getByRole('heading', { name: pupilOnly, exact: true }).count(), 0, pupilOnly);
    }
    assert.equal(await regular.getByText('I’m studying', { exact: true }).count(), 0);
    await regular.close();

    // A pupil: the student version, unchanged, and no switch.
    const learner = (await accountPage(browser, base, pupil)).page;
    await learner.goto(`${base}/#/`);
    await learner.getByRole('heading', { name: /^Hello,/ }).waitFor();
    assert.deepEqual((await tabs(learner)).slice(0, 5), ['Home', 'Past papers', 'Practice', 'Flashcards', 'Data Hub']);
    assert.equal(await learner.locator('[data-view-switch]').count(), 0);
    await learner.close();

    // An administrator: starts in Student view (exactly a pupil's tabs), switches both ways.
    const admin = (await accountPage(browser, base, visibleOwner)).page;
    await admin.goto(`${base}/#/`);
    const toTeacher = admin.locator('.view-switch--bar [data-view-switch="teacher"]');
    await toTeacher.waitFor();
    assert.equal(await admin.locator('.view-switch--bar [aria-checked="true"]').innerText(), 'Student');
    assert.equal(await admin.locator('[data-staff-tab]').count(), 0);
    assert.deepEqual((await tabs(admin)).slice(0, 5), ['Home', 'Past papers', 'Practice', 'Flashcards', 'Data Hub']);
    // With the view switch in the bar, the Student tabs still fit at 1280px (15 Dec: they folded away).
    await admin.locator('.topnav__tabs [data-nav="/flashcards"]').waitFor({ state: 'visible' });
    await toTeacher.click();
    await admin.waitForURL(/#\/teacher$/);
    await admin.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    assert.deepEqual(await tabs(admin), ['Classes', 'Past papers', 'Build a test']);
    assert.equal(await admin.locator('.view-switch--bar [aria-checked="true"]').innerText(), 'Teacher');
    await admin.getByLabel('Account menu for Fixture account').click();
    await admin.getByRole('link', { name: 'Teacher requests', exact: true }).waitFor();
    await admin.keyboard.press('Escape');
    // The choice is remembered on this device.
    await admin.reload();
    await admin.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();
    await admin.locator('.view-switch--bar [data-view-switch="student"]').click();
    await admin.getByRole('heading', { name: /^Hello,/ }).waitFor();
    assert.equal(await admin.locator('[data-staff-tab]').count(), 0);
    await admin.close();
  } finally {
    await browser?.close();
    server.kill();
  }
});

async function withSchoolBrowser(run) {
  const site = process.env.PPP_SCHOOL_TEST_ORIGIN;
  const { server, base } = site ? { base: site } : await startTestServer();
  let browser;
  try {
    const config = { args: ['--disable-dev-shm-usage'] };
    if (process.env.PPP_CHROMIUM_EXECUTABLE) config.executablePath = process.env.PPP_CHROMIUM_EXECUTABLE;
    if (site && process.env.HTTPS_PROXY) config.proxy = { server: process.env.HTTPS_PROXY };
    if (site && process.env.PPP_TEST_PROXY_SPKI) config.args.push('--ignore-certificate-errors-spki-list=' + process.env.PPP_TEST_PROXY_SPKI);
    browser = await chromium.launch(config);
    await run(browser, base);
  } finally {
    await browser?.close();
    server?.kill();
  }
}

const unavailable = { status: 503, body: { message: 'Fixture service unavailable' } };
const classFixture = { id: 'fixture-class', name: 'Fixture Maths', join_code: 'ABCDEF1234', sharing: false };
const task = (id, title, kind, daysAgo) => ({
  homework_id: id, class_id: classFixture.id, class_name: classFixture.name, title, kind,
  due_at: new Date(Date.now() - daysAgo * 86400000).toISOString(),
});

test('homework recovery preserves available assignments and hides false empty states', {
  skip: !chromium && 'Playwright is not installed', timeout: 60000,
}, async () => withSchoolBrowser(async (browser, base) => {
  let fixedFails = false;
  let personalisedFails = true;
  const fixed = task('fixed', 'Overdue worksheet', 'questions', 2);
  const personalised = task('personal', 'Personalised practice', 'topic', 1);
  const { page, requests } = await accountPage(browser, base, pupil, false, name => {
    if (name === 'teacher_my_classes') return { body: [classFixture] };
    if (name === 'student_list_homework') return fixedFails ? unavailable : { body: [fixed] };
    if (name === 'student_list_personalised_homework') return personalisedFails ? unavailable : { body: [personalised] };
  });
  const countFixed = () => requests.filter(path => path.endsWith('/student_list_homework')).length;
  const retry = page.getByRole('button', { name: 'Retry homework' });
  const main = page.locator('main');
  const classBook = page.getByRole('link', { name: /Fixture Maths/ });

  await page.getByLabel('Account menu for Fixture account').click();
  await page.locator('[data-classes-tab]:visible').click();
  await retry.waitFor();
  assert.match(await classBook.innerText(), /1 to do.*1 overdue/s);
  assert.doesNotMatch(await main.innerText(), /All done/);
  await classBook.click();
  await retry.waitFor();
  await page.getByText(fixed.title, { exact: true }).waitFor();
  assert.match(await main.innerText(), /Overdue/);
  assert.doesNotMatch(await main.innerText(), /Nothing to do|No homework yet|homework handed in/);

  const initialFixedLoads = countFixed();
  const personalisedLoads = () => requests.filter(path => path.endsWith('/student_list_personalised_homework')).length;
  const initialPersonalisedLoads = personalisedLoads();
  await retry.click();
  await page.waitForFunction(() => !document.querySelector('[data-retry-homework]')?.disabled);
  assert.equal(personalisedLoads(), initialPersonalisedLoads + 1);
  assert.equal(countFixed(), initialFixedLoads);
  await page.getByText(fixed.title, { exact: true }).waitFor();

  personalisedFails = false;
  await retry.click();
  await page.getByText(personalised.title, { exact: true }).waitFor();
  assert.equal(await retry.count(), 0);
  assert.equal(countFixed(), initialFixedLoads);
  assert.match(await main.innerText(), /0\/2 homework handed in/);

  fixedFails = true;
  personalisedFails = true;
  await page.goto(base + '/#/homework');
  await retry.waitFor();
  assert.match(await main.innerText(), /Homework is temporarily unavailable/);
  assert.doesNotMatch(await main.innerText(), /No homework yet|Nothing to do/);
  personalisedFails = false;
  await retry.click();
  await page.getByText(personalised.title, { exact: true }).waitFor();
  assert.match(await main.innerText(), /Standard homework is temporarily unavailable/);
  fixedFails = false;
  await retry.click();
  await page.getByText(fixed.title, { exact: true }).waitFor();
  assert.equal(await retry.count(), 0);
}));

test('mark book recovery keeps available marks and withholds incomplete averages', {
  skip: !chromium && 'Playwright is not installed', timeout: 60000,
}, async () => withSchoolBrowser(async (browser, base) => {
  let gradesFail = true;
  let resultsFail = true;
  const klass = { ...classFixture, members: [{ student_id: pupil.id, display_name: 'Fixture Pupil' }] };
  const ok = task('known', 'Available assignment', 'questions', 3);
  const reviewed = task('reviewed', 'Reviewed assignment', 'questions', 2);
  const notLoaded = task('result', 'Missing results', 'questions', 1);
  const homework = [ok, reviewed, notLoaded];
  const snapshot = { groups: [{ parts: [{ id: 'q1', maxMarks: 5 }] }] };
  const counts = new Map();
  const { page } = await accountPage(browser, base, teacher, false, (name, params) => {
    const id = params.p_homework_id;
    const key = name + '/' + id;
    counts.set(key, (counts.get(key) || 0) + 1);
    if (name === 'teacher_classes') return { body: [klass] };
    if (name === 'teacher_class') return { body: klass };
    if (name === 'teacher_class_overview') return { body: { homework } };
    if (name === 'teacher_homework_overview') return { body: [] };
    if (name === 'teacher_class_hub_summary') return { body: null };
    if (name === 'teacher_homework_results') {
      if (id === 'result' && resultsFail) return unavailable;
      return { body: { snapshot, students: [
        { student_id: pupil.id, submitted_at: new Date(Date.now() - 4 * 86400000).toISOString(), answers: [{ question_id: 'q1', mark: id === 'reviewed' ? 2 : 3 }] },
      ] } };
    }
    if (name === 'teacher_homework_review_grades') {
      if (id === 'reviewed' && gradesFail) return unavailable;
      return { body: id === 'reviewed' ? [{ student_id: pupil.id, question_id: 'q1', mark: 4 }] : [] };
    }
  });
  await page.getByLabel('Account menu for Fixture account').click();
  await page.locator('[data-staff-tab]:visible').click();
  // The class's exercise book, not a "This week's hand-ins" chip: those also name the class,
  // and appear whenever a fixture due date falls on a weekday of the current week.
  await page.getByRole('link', { name: /^Fixture Maths/ }).click();
  const retry = page.getByRole('button', { name: 'Retry marks' });
  await retry.waitFor();
  const row = page.getByRole('row', { name: /Fixture Pupil/ });
  const cells = row.getByRole('cell');
  const average = page.locator('[data-class-average]');
  assert.deepEqual((await cells.allTextContents()).slice(0, 4), ['3/5', 'Unavailable', 'Unavailable', '–Unavailable']);
  assert.equal(await average.innerText(), 'Unavailable');
  assert.equal(await page.getByText('Marks unavailable', { exact: true }).count(), 2);

  gradesFail = false;
  await retry.click();
  await row.getByRole('cell', { name: '4/5', exact: true }).waitFor();
  assert.deepEqual((await cells.allTextContents()).slice(0, 4), ['3/5', '4/5', 'Unavailable', '–Unavailable']);
  assert.equal(await average.innerText(), 'Unavailable');

  resultsFail = false;
  await retry.click();
  await page.waitForFunction(() => document.querySelector('[data-class-average]')?.textContent === '67%');
  assert.deepEqual((await cells.allTextContents()).slice(0, 4), ['3/5', '4/5', '3/5', '67%']);
  assert.equal(await retry.count(), 0);
  assert.equal(counts.get('teacher_homework_results/known'), 1);
  assert.equal(counts.get('teacher_homework_review_grades/known'), 1);
  assert.equal(counts.get('teacher_homework_results/reviewed'), 1);
  assert.equal(counts.get('teacher_homework_review_grades/reviewed'), 2);
  assert.equal(counts.get('teacher_homework_results/result'), 3);
  assert.equal(counts.get('teacher_homework_review_grades/result'), 1);
}));
