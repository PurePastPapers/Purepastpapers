import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { rateExamkiCard } from '../js/examki/scheduler.js';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch {}

const subject = 'EXAMKI_PLAN';
const otherSubject = 'EXAMKI_OTHER';
const paper = 'EXAMKI_PLAN_PAPER';
const otherPaper = 'EXAMKI_OTHER_PAPER';
const otherQuestion = {
  question_id: 'other-card', subject_id: otherSubject, paper_id: otherPaper, question_number: '1',
  source_type: 'real_past_paper', marks: 1,
  content: { question_html: '<p>A missed question in the other subject.</p>', mark_scheme_html: '<p>One mark.</p>' },
};
const question = (id, point, marks, text) => ({
  question_id: id, subject_id: subject, paper_id: paper, question_number: id, source_type: 'real_past_paper',
  year: 2024, series: 'June', marks, estimated_minutes: 3, difficulty: 'medium', primary_spec_points: [point],
  content: { question_html: `<p>${text}</p>`, mark_scheme_html: `<p>Scheme for ${id}</p>` },
});
const questions = [
  question('card-q', 'A1', 2, 'A question you missed before.'),
  question('a1-q1', 'A1', 2, 'Fresh algebra question.'),
  question('a2-q1', 'A2', 1, 'Second algebra point.'),
  question('b1-q1', 'B1', 3, 'A geometry question.'),
  question('b1-q2', 'B1', 2, 'Another geometry question.'),
];
const data = new Map([
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Planner Maths', level: 'A-Level' },
    { subject_id: otherSubject, subject: 'Other subject', level: 'A-Level' }]],
  ['/data/packs/index.json', { packs: [] }],
  [`/data/questions/${otherSubject}.json`, [otherQuestion]],
  [`/data/papers/${otherSubject}.json`, [{ paper_id: otherPaper, subject_id: otherSubject, paper_type: 'real_past_paper',
    year: 2024, series: 'June', title: 'Other Paper', question_ids: [otherQuestion.question_id] }]],
  [`/data/specs/${otherSubject}.json`, { subject_id: otherSubject, sections: [] }],
  [`/data/questions/${subject}.json`, questions],
  [`/data/papers/${subject}.json`, [{ paper_id: paper, subject_id: subject, paper_type: 'real_past_paper', year: 2024,
    series: 'June', title: 'Planner Paper', question_ids: questions.map(({ question_id }) => question_id) }]],
  [`/data/specs/${subject}.json`, { subject_id: subject, sections: [{ id: 'S', title: 'Pure', topics: [
    { id: 'TA', title: 'Algebra', points: [{ id: 'A1', code: 'A1', title: 'Algebra skills' }, { id: 'A2', code: 'A2', title: 'Indices' }] },
    { id: 'TB', title: 'Geometry', points: [{ id: 'B1', code: 'B1', title: 'Circle geometry' }] },
  ] }] }],
]);

const authId = '7e6f80d5-30fa-4f19-8ff9-f714476b09f8';
const project = 'spjlnvjdstxdajcsljvq';
const headers = {
  'access-control-allow-origin': '*', 'access-control-allow-headers': '*',
  'access-control-allow-methods': 'GET,POST,PATCH,OPTIONS',
};
const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
function session() {
  const exp = Math.floor(Date.now() / 1000) + 3600;
  const user = {
    id: authId, aud: 'authenticated', role: 'authenticated', email: 'examki-plan@example.test',
    email_confirmed_at: '2026-01-01T00:00:00Z', created_at: '2026-01-01T00:00:00Z',
    app_metadata: { provider: 'email' }, user_metadata: { display_name: 'Planner' }, identities: [{ provider: 'email' }],
  };
  return {
    access_token: `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: authId, aud: 'authenticated', role: 'authenticated', exp })}.synthetic`,
    refresh_token: 'examki-plan-refresh', expires_at: exp, expires_in: 3600, token_type: 'bearer', user,
  };
}

async function fixture(context, base) {
  const auth = session();
  const now = Date.now();
  const day = 86_400_000;
  const state = {
    now, retention: 75,
    reviews: [],
    cards: [{ question_id: 'card-q', subject_id: subject, max_marks: 2, revision: 0, due_at: new Date(now - day).toISOString(),
      enrolled_at: new Date(now - 2 * day).toISOString(), phase: null, stability: null, reps: null, lapses: null, last_review: null }],
    row: {
      user_id: authId, updated_at: new Date(now - day).toISOString(),
      progress: {
        enrolled_subjects: [subject, otherSubject],
        preferences: { examki: { dailyMinutes: 5 }, examkiWalkthroughSeen: true },
        question_attempts: [{ attempt_id: 'history', question_id: 'card-q', subject_id: subject, source_type: 'real_past_paper',
          marks_awarded: 1, max_marks: 2, timestamp: new Date(now).toISOString() }],
      },
    },
  };
  await context.addInitScript(({ auth, project }) => {
    localStorage.setItem(`sb-${project}-auth-token`, JSON.stringify(auth));
  }, { auth, project });
  await context.route('**/*', async (route) => {
    const req = route.request();
    const url = new URL(req.url());
    const path = url.pathname;
    const reply = (json, status = 200) => route.fulfill({ status, headers, json });
    if (url.origin === base) {
      if (path === '/data/cache-manifest.json') return reply(null, 404);
      if (data.has(path)) return reply(data.get(path));
      return route.continue();
    }
    if (url.hostname !== `${project}.supabase.co`) return route.abort();
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (path === '/auth/v1/user') return reply(auth.user);
    if (path.endsWith('/privacy_acceptances')) return reply([{ policy_version: PRIVACY_POLICY_VERSION }]);
    if (path.endsWith('/preview_feature_enabled')) return reply(true);
    if (path.endsWith('/user_progress')) {
      if (req.method() === 'GET') return reply(state.row ? [state.row] : []);
      const body = req.postDataJSON();
      state.row = { ...state.row, ...body, user_id: authId };
      return reply([{ user_id: authId }], req.method() === 'POST' ? 201 : 200);
    }
    if (path.endsWith('/examki_status')) return reply({ enabled: true, retention: state.retention });
    if (path.endsWith('/examki_queue')) {
      return reply({ retention: state.retention, as_of: new Date(state.now).toISOString(), cards: state.cards, reviews: state.reviews });
    }
    if (path.endsWith('/examki_set_retention')) return reply({ retention: state.retention });
    if (path.endsWith('/examki-review')) {
      const body = req.postDataJSON();
      const card = state.cards.find(({ question_id }) => question_id === body.questionId);
      const { card: scheduled, log } = rateExamkiCard({
        state: card.state, marksAwarded: body.marks, maxMarks: card.max_marks, unaided: body.unaided,
        reviewedAt: state.now, retention: state.retention,
      });
      assert.equal(body.revision, card.revision);
      assert.ok(Date.parse(card.due_at) <= state.now);
      card.revision += 1;
      card.state = scheduled;
      card.due_at = scheduled.due;
      state.reviews.push({ question_id: card.question_id, marks: body.marks, max_marks: card.max_marks,
        rating: log.rating, unaided: body.unaided, reviewed_at: log.review });
      return reply({ status: 'saved', rating: log.rating, due_at: card.due_at, revision: card.revision,
        marks: body.marks, max_marks: card.max_marks });
    }
    if (path.endsWith('/teacher_status')) return reply({ is_teacher: false });
    if (path.endsWith('/site_owner_status')) return reply(false);
    if (path.endsWith('/coin_league')) return reply(null);
    return reply([]);
  });
  return state;
}

test('Examki shows only due mistakes and keeps the original scheduling and progress', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  const browser = await playwright[engine].launch(executablePath ? { executablePath } : {});
  t.after(() => browser.close());
  const mobile = engine === 'webkit';
  const context = await browser.newContext({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    isMobile: mobile, hasTouch: mobile,
  });
  const state = await fixture(context, base);
  const initialCards = state.cards.splice(0);
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(base + '/#/');
  await page.getByRole('navigation', { name: 'Sections', exact: true }).getByRole('link', { name: /Examki/ }).click();
  await page.getByRole('heading', { name: 'Due reviews' }).waitFor();
  const tabs = page.getByRole('navigation', { name: 'Examki by subject' });
  const all = tabs.getByRole('link', { name: 'All subjects' });
  const maths = tabs.getByRole('link', { name: 'A-Level Planner Maths' });
  const other = tabs.getByRole('link', { name: 'A-Level Other subject' });
  const start = page.getByRole('link', { name: 'Start reviews' });
  assert.equal(await all.getAttribute('aria-current'), 'page');
  assert.equal(await page.getByRole('heading', { name: 'Study one subject' }).count(), 0);
  assert.equal(await page.locator('.examki-subjects, .examki-subject__go').count(), 0);
  assert.ok(await page.getByText('Review settings', { exact: true }).isVisible());
  assert.ok(await page.getByRole('button', { name: 'How it works' }).isVisible());
  assert.ok(await page.getByText('No reviews due.').isVisible());
  assert.equal(await page.locator('[data-start], progress').count(), 0);
  assert.doesNotMatch(await page.locator('.examki').innerText(), /minutes|fresh questions|untouched topics/i);

  await maths.click();
  await page.getByRole('heading', { name: 'Examki · A-Level Planner Maths' }).waitFor();
  assert.ok(await page.getByText('No reviews due.').isVisible());
  assert.equal(await start.count(), 0);

  // A newly enrolled miss is ready immediately on the subject's tab.
  initialCards[0].due_at = new Date(state.now).toISOString();
  state.cards.push(...initialCards);
  await all.click();
  await page.getByText('1 review ready.', { exact: true }).waitFor();
  await maths.click();
  await page.getByRole('heading', { name: 'Examki · A-Level Planner Maths' }).waitFor();
  await page.getByText('1 review ready.', { exact: true }).waitFor();
  assert.equal(await maths.getAttribute('aria-current'), 'page');
  assert.equal(await start.getAttribute('href'), '#/complete/examki/study?subject=' + subject);
  await start.click();
  await page.getByText('A-Level Planner Maths only', { exact: true }).waitFor();
  await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
  assert.ok(await page.getByText('A question you missed before.').isVisible());
  assert.equal(await page.getByText('Algebra skills').count(), 0);
  assert.equal(await page.getByText('Fresh algebra question.').count(), 0);
  assert.doesNotMatch(await page.locator('.examki').innerText(), /minutes|fresh questions|untouched topics/i);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));

  const begin = () => page.getByRole('button', { name: 'Show mark scheme' }).click();
  const next = () => page.getByRole('button', { name: 'Next question' }).click();
  const save = () => page.getByRole('button', { name: 'Save review' }).click();
  const more = () => page.getByRole('button', { name: 'One mark more' }).click();
  await begin();
  await more();
  await page.getByRole('checkbox').check();
  await save();
  await page.getByRole('heading', { name: 'Again' }).waitFor();
  assert.equal(state.reviews[0].marks, 1);
  assert.equal(Date.parse(state.cards[0].due_at) - state.now, 60_000);
  assert.equal(await page.locator('.examki__next-due time').getAttribute('datetime'), state.cards[0].due_at);
  await next();
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();

  // The authoritative due timestamp makes the same missed card reviewable on this visit.
  state.now += 59_000;
  await page.getByRole('button', { name: 'Check for reviews' }).click();
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
  state.now += 1_000;
  await page.getByRole('button', { name: 'Check for reviews' }).click();
  await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
  assert.ok(await page.getByText('A question you missed before.').isVisible());
  await begin();
  await more();
  await more();
  await page.getByRole('checkbox').check();
  await save();
  await page.getByRole('heading', { name: 'Good' }).waitFor();
  assert.equal(state.reviews.length, 2);
  assert.equal(state.cards.length, 1);
  assert.equal(state.cards[0].revision, 2);
  assert.ok(Date.parse(state.cards[0].due_at) > state.now + 60_000);
  assert.equal(state.row.progress.question_attempts.length, 1);
  assert.equal(state.row.progress.preferences.examki.dailyMinutes, 5, 'legacy preference does not drive or mutate the session');
  await next();
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
  assert.equal(await page.getByText('Another geometry question.').count(), 0);

  // A different enrolled subject must not borrow this card even when it becomes due again.
  state.now = Date.parse(state.cards[0].due_at);
  await page.goto(base + '/#/complete/examki/study?subject=' + otherSubject);
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
  assert.ok(await page.getByText('A-Level Other subject only').isVisible());
  await page.getByRole('link', { name: 'Study all subjects' }).click();
  await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
  assert.ok(await page.getByText('A question you missed before.').isVisible());
  const lapseAt = state.now;
  await begin();
  await more();
  await save();
  await page.getByRole('heading', { name: 'Again' }).waitFor();
  assert.equal(Date.parse(state.cards[0].due_at) - lapseAt, 300_000);
  await next();
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
  state.now += 299_000;
  await page.getByRole('button', { name: 'Check for reviews' }).click();
  await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
  state.now += 1_000;
  await page.getByRole('button', { name: 'Check for reviews' }).click();
  await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
  await page.getByRole('link', { name: 'Exit' }).click();
  await other.click();
  await page.getByRole('heading', { name: 'Examki · A-Level Other subject' }).waitFor();
  assert.ok(await page.getByText('No reviews due.').isVisible());
  assert.equal(await start.count(), 0);

  // An older Maths miss would be served first if the Other subject chip failed to scope study.
  state.cards.push({ question_id: otherQuestion.question_id, subject_id: otherSubject, max_marks: 1,
    revision: 0, due_at: new Date(state.now).toISOString() });
  state.cards[0].due_at = new Date(state.now - 1000).toISOString();
  await all.click();
  await page.getByText('2 reviews ready.', { exact: true }).waitFor();
  assert.equal(await start.getAttribute('href'), '#/complete/examki/study');
  await other.click();
  await page.getByText('1 review ready.', { exact: true }).waitFor();
  assert.equal(await other.getAttribute('aria-current'), 'page');
  await start.click();
  await page.getByText('A missed question in the other subject.').waitFor();
  assert.ok(await page.getByText('A-Level Other subject only', { exact: true }).isVisible());
  assert.equal(await page.getByText('A question you missed before.').count(), 0);
  await page.getByRole('link', { name: 'Exit' }).click();
  await all.click();
  await page.getByText('2 reviews ready.', { exact: true }).waitFor();
  await start.click();
  await page.getByText('A question you missed before.').waitFor();
  assert.equal(await page.locator('.examki-focus').count(), 0);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
  assert.deepEqual(errors, []);
});

test('Examki keeps a daily goal in questions, lets a pupil do more and saves the goal', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await playwright.chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? { executablePath: process.env.PPP_CHROMIUM_EXECUTABLE } : {});
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1180, height: 820 } });
  const state = await fixture(context, base);
  const day = 86_400_000;
  state.cards = questions.map(({ question_id, marks }) => ({ question_id, subject_id: subject, max_marks: marks, revision: 0,
    due_at: new Date(state.now - day).toISOString(), enrolled_at: new Date(state.now - 2 * day).toISOString(),
    phase: null, stability: null, reps: null, lapses: null, last_review: null }));
  // Five different questions already reviewed today, two of them twice: the default goal of 5 is met.
  const earlier = Date.now() - 1_000;
  state.reviews = ['x1', 'x2', 'x3', 'x4', 'x5', 'x1', 'x2'].map((question_id, n) => ({ question_id, marks: 0, max_marks: 2,
    rating: 'Again', unaided: false, reviewed_at: new Date(earlier - n).toISOString() }));
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(base + '/#/complete/examki');
  await page.getByRole('heading', { name: 'Due reviews' }).waitFor();
  assert.ok(await page.getByText('5 of 5 questions', { exact: false }).isVisible(), 'retries count once');
  assert.ok(await page.getByText('Daily goal done. 5 more reviews are due', { exact: false }).isVisible());
  assert.equal(await page.locator('[data-start]').count(), 0);

  await page.getByRole('button', { name: 'Do 5 more' }).click();
  await page.getByRole('link', { name: 'Continue reviews' }).waitFor();
  assert.ok(await page.getByText('5 of 10 questions', { exact: false }).isVisible());
  assert.ok(await page.getByText('5 reviews ready.').isVisible());

  await page.locator('[data-goal-settings] summary').click();
  await page.getByLabel('Questions a day').selectOption('8');
  await page.getByRole('button', { name: 'Save goal' }).click();
  await page.locator('[data-goal-status]', { hasText: 'Saved' }).waitFor();
  assert.equal(examkiPreferences(state).dailyQuestions, 8);
  assert.ok(await page.getByText('5 of 13 questions', { exact: false }).isVisible(), 'the saved goal plus today’s extra 5');
  assert.deepEqual(errors, []);
});

const examkiPreferences = (state) => state.row.progress.preferences.examki;
