// Browser regressions for the Teacher terminal home shelf, open class book, mark book
// and settings using realistic Supabase RPC shapes (notably teacher_classes() returning
// no members, so each class fetches teacher_class() for its pupil list).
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
const teacherId = '22222222-2222-4222-8222-222222222222';
const classId = 'class-maths-13a';
const subjectId = 'EDX_ALEVEL_MATH_9MA0';
const homeworkId = 'hw-pure-p1';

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

async function openTeacherPage(mobile) {
  const viewport = mobile ? { width: 390, height: 844 } : { width: 1280, height: 800 };
  const page = await browser.newPage(mobile ? { viewport, isMobile: true, hasTouch: true } : { viewport });
  const errors = [];
  const rpcCalls = [];
  page.on('pageerror', (error) => errors.push(error.message));

  const now = Math.floor(Date.now() / 1000);
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: teacherId, aud: 'authenticated', role: 'authenticated', iat: now, exp: now + 3600 })}.synthetic`;
  const user = {
    id: teacherId,
    aud: 'authenticated',
    role: 'authenticated',
    email: 'khan@reachfree.co.uk',
    created_at: '2026-01-01T00:00:00Z',
    identities: [{ provider: 'email' }],
    app_metadata: {},
    user_metadata: { display_name: 'Ms Khan' },
  };
  const session = { user, access_token: jwt, refresh_token: 'fixture-refresh', token_type: 'bearer', expires_at: now + 3600 };

  await page.addInitScript(({ key, session }) => {
    localStorage.setItem('ppp:welcome-seen', '1');
    localStorage.setItem(key, JSON.stringify(session));
    localStorage.setItem(`ppp.staff.${session.user.id}`, '1');
  }, { key: sessionKey, session });

  const dueSoon = new Date(Date.now() + 2 * 86400000).toISOString();
  const submittedAt = new Date(Date.now() - 3600000).toISOString();

  // Realistic RPC shapes: teacher_classes() intentionally omits `members`.
  const classSummary = {
    id: classId,
    name: '13A Maths',
    subject_id: subjectId,
    join_code: 'MATH13',
    archived: false,
    my_role: 'owner',
    joining_open: true,
    ai_enabled: false,
    default_marking: 'self',
    default_scheme_visibility: 'each',
    accept_late: true,
    show_class_average: false,
  };
  const classFull = {
    ...classSummary,
    members: [
      { student_id: 'stu-1', display_name: 'Maya Patel', sharing: true },
      { student_id: 'stu-2', display_name: 'Noah Grant', sharing: false },
    ],
  };

  const responses = new Map([
    ['/auth/v1/user', user],
    ['/rest/v1/privacy_acceptances', [{ policy_version: PRIVACY_POLICY_VERSION }]],
    ['/rest/v1/user_progress', [{ progress: {} }]],
    ['/rest/v1/rpc/is_site_owner', false],
    ['/rest/v1/rpc/teacher_status', { is_teacher: true }],
    ['/rest/v1/rpc/teacher_classes', [classSummary]],
    ['/rest/v1/rpc/teacher_class', classFull],
    ['/rest/v1/rpc/teacher_class_extra_time', { 'stu-1': 25 }],
    ['/rest/v1/rpc/teacher_class_overview', {
      homework: [{
        homework_id: homeworkId,
        title: 'Pure Paper 1',
        kind: 'paper',
        subject_id: subjectId,
        due_at: dueSoon,
        recipients: 2,
        submitted: 1,
        started: 1,
        to_review: 1,
        average_pct: 80,
      }],
    }],
    ['/rest/v1/rpc/teacher_homework_overview', []],
    ['/rest/v1/rpc/teacher_class_hub_summary', { average_pct: 80, weakest: 'Differentiation' }],
    ['/rest/v1/rpc/teacher_homework_results', {
      snapshot: { groups: [{ parts: [{ question_id: 'q1', maxMarks: 10 }] }] },
      students: [
        { student_id: 'stu-1', submitted_at: submittedAt, answers: [{ question_id: 'q1', mark: 8, max_marks: 10 }] },
        { student_id: 'stu-2', submitted_at: null, started_at: submittedAt, answers: [] },
      ],
    }],
    ['/rest/v1/rpc/teacher_homework_review_grades', []],
    ['/rest/v1/rpc/class_teachers', [{
      class_id: classId,
      teachers: [{ teacher_id: teacherId, display_name: 'Ms Khan', email: 'khan@reachfree.co.uk', role: 'owner', is_me: true }],
    }]],
    ['/rest/v1/rpc/teacher_invites', []],
    ['/rest/v1/rpc/teacher_my_subjects', { subjects: [subjectId] }],
    ['/rest/v1/rpc/teacher_my_classes', []],
    ['/rest/v1/rpc/my_school', { school_id: 'sch-1', school: 'The Reach Free School', role: 'teacher', is_admin: false }],
    ['/rest/v1/rpc/school_courses', []],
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
    if (url.pathname.startsWith('/rest/v1/rpc/')) rpcCalls.push(url.pathname.slice('/rest/v1/rpc/'.length));
    if (!responses.has(url.pathname)) return route.abort();
    return route.fulfill({ headers, contentType: 'application/json', body: JSON.stringify(responses.get(url.pathname)) });
  });

  return { page, errors, rpcCalls };
}

for (const mobile of [false, true]) {
  const label = mobile ? '390px phone' : 'desktop';
  test(`Teacher terminal shelf, class book and settings work when teacher_classes() omits members (${label})`, {
    skip,
    timeout: 45_000,
  }, async () => {
    const { page, errors, rpcCalls } = await openTeacherPage(mobile);
    try {
      await page.goto(`${base}/#/teacher`);
      await page.getByRole('heading', { name: 'Teacher terminal', exact: true }).waitFor();

      const book = page.locator('.tb-book').filter({ hasText: '13A Maths' });
      await book.waitFor();
      assert.match(await book.textContent(), /2 pupils/, 'shelf fetches pupil count via teacher_class()');
      assert.match(await book.textContent(), /1 to mark/, 'shelf shows unreviewed homework count');
      assert.ok(rpcCalls.includes('teacher_classes'), 'called teacher_classes()');
      assert.ok(rpcCalls.includes('teacher_class'), 'fell back to teacher_class() when teacher_classes() omitted members');
      await page.getByRole('heading', { name: 'This week’s hand-ins' }).waitFor();

      const shelfOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(shelfOverflow <= 2, `no horizontal overflow on shelf (${shelfOverflow}px)`);

      // Open the class book and check Overview + Mark book.
      await book.click();
      await page.getByRole('heading', { name: 'Overview', exact: true }).waitFor();
      assert.equal(await page.locator('[data-join-code]').textContent(), 'MATH13');
      const markbook = page.locator('[data-markbook]');
      await markbook.waitFor();
      assert.match(await markbook.textContent(), /Maya Patel/);
      assert.match(await markbook.textContent(), /8\/10/);
      assert.match(await markbook.textContent(), /Noah Grant/);
      assert.match(await markbook.textContent(), /private/);

      const classOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(classOverflow <= 2, `no horizontal overflow on class book (${classOverflow}px)`);

      // Open Settings and check join code + extra time.
      await page.getByRole('link', { name: 'Settings' }).click();
      await page.getByRole('heading', { name: 'Classroom settings', exact: true }).waitFor();
      assert.equal(await page.locator('[data-extra-time="stu-1"]').inputValue(), '25');
      const settingsOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(settingsOverflow <= 2, `no horizontal overflow on settings (${settingsOverflow}px)`);

      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  });
}
