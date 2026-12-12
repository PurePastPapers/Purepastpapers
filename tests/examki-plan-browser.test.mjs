import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch {}

const subject = 'EXAMKI_PLAN';
const paper = 'EXAMKI_PLAN_PAPER';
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
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Planner Maths', level: 'A-Level' }]],
  ['/data/packs/index.json', { packs: [] }],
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
    retention: 75,
    reviews: [],
    cards: [{ question_id: 'card-q', subject_id: subject, max_marks: 2, revision: 0, due_at: new Date(now - day).toISOString(),
      enrolled_at: new Date(now - 2 * day).toISOString(), phase: null, stability: null, reps: null, lapses: null, last_review: null }],
    row: {
      user_id: authId, updated_at: new Date(now - day).toISOString(),
      progress: {
        enrolled_subjects: [subject],
        preferences: { examki: { dailyMinutes: 5 } },
        question_attempts: [{ attempt_id: 'history', question_id: 'card-q', subject_id: subject, source_type: 'real_past_paper',
          marks_awarded: 1, max_marks: 2, timestamp: new Date(now - 2 * day).toISOString() }],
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
      return reply({ retention: state.retention, as_of: new Date().toISOString(), cards: state.cards, reviews: state.reviews });
    }
    if (path.endsWith('/examki_set_retention')) return reply({ retention: state.retention });
    if (path.endsWith('/examki-review')) {
      const body = req.postDataJSON();
      const card = state.cards.find(({ question_id }) => question_id === body.questionId);
      const good = body.marks === card.max_marks && body.unaided;
      const reviewedAt = new Date().toISOString();
      card.revision += 1;
      card.due_at = new Date(Date.now() + (good ? 3 : 1) * day).toISOString();
      card.last_review = reviewedAt;
      card.stability = good ? 2.3 : 0.2;
      card.phase = 'Review';
      state.reviews.push({ question_id: card.question_id, marks: body.marks, max_marks: card.max_marks,
        rating: good ? 'Good' : 'Again', unaided: body.unaided, reviewed_at: reviewedAt });
      return reply({ status: 'saved', rating: good ? 'Good' : 'Again', due_at: card.due_at, revision: card.revision,
        marks: body.marks, max_marks: card.max_marks });
    }
    if (path.endsWith('/teacher_status')) return reply({ is_teacher: false });
    if (path.endsWith('/site_owner_status')) return reply(false);
    if (path.endsWith('/coin_league')) return reply(null);
    return reply([]);
  });
  return state;
}

test('Examki plans a day: due review first, fresh questions saved to progress, a finish line and settings', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await playwright.chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? { executablePath: process.env.PPP_CHROMIUM_EXECUTABLE } : {});
    const desktop = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const state = await fixture(desktop, base);
    const page = await desktop.newPage();
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    await page.goto(`${base}/#/complete/examki`);

    // Home: the plan and settings, no question.
    await page.getByRole('heading', { name: 'Today’s plan' }).waitFor();
    assert.ok(await page.getByText('0 questions done', { exact: false }).isVisible());
    assert.ok(await page.getByRole('heading', { name: 'Up next' }).isVisible());
    assert.equal(await page.locator('.examki__review').count(), 0, 'the home screen holds no question');
    assert.equal(await page.getByText('Algebra skills').count(), 0, 'closed priorities name no topic');
    await page.getByRole('link', { name: 'Start today’s plan' }).click();

    // Study: progress, the question and an exit only.
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.match(page.url(), /#\/complete\/examki\/study$/);
    assert.ok(await page.getByRole('link', { name: 'Exit' }).isVisible());
    assert.ok(await page.getByText('0 questions done', { exact: false }).isVisible());
    for (const away of ['Today’s plan', 'Up next', 'Reviews due in the coming fortnight']) {
      assert.equal(await page.getByRole('heading', { name: away }).count(), 0, `${away} stays on the home screen`);
    }
    assert.equal(await page.getByText('Plan settings', { exact: true }).count(), 0);
    assert.equal(await page.locator('nav .sidebar, .sidebar:visible').count(), 0, 'the site navigation is hidden while studying');
    assert.equal(await page.locator('.examki__review .examki__kind').textContent(), 'Review', 'the due review comes first');
    assert.ok(await page.getByText('A question you missed before.').isVisible());
    assert.equal(await page.getByText('Algebra skills').count(), 0, 'no topic name sits beside an unanswered question');

    await page.getByRole('button', { name: 'Show mark scheme' }).click();
    await page.getByRole('button', { name: 'One mark more' }).click();
    await page.getByRole('button', { name: 'One mark more' }).click();
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Save review' }).click();
    await page.getByRole('heading', { name: 'Good' }).waitFor();
    assert.equal(await page.locator('.examki-dots li[data-full="true"]').count(), 1, 'the session shows one full-marks answer');
    assert.equal(await page.locator('.examki__question-head[data-tone="good"]').count(), 1);
    assert.ok(await page.locator('.examki__why').getByText('Algebra skills (A1)', { exact: false }).isVisible(),
      'the reason names the spec point once the answer is marked');

    await page.getByRole('button', { name: 'Next question' }).click();
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.ok(await page.getByText('1 question done', { exact: false }).isVisible(), 'the review counts towards today');
    const kind = await page.locator('.examki__review .examki__kind').textContent();
    assert.ok(['New topic', 'Weak spot', 'Fading', 'Keep fresh'].includes(kind), kind);
    const fresh = await page.locator('.examki__part').first().innerText();
    assert.ok(!fresh.includes('A question you missed before.'), 'a just-reviewed question is not served again');
    await page.getByRole('textbox').first().fill('My fresh working');
    await page.getByRole('button', { name: 'Show mark scheme' }).click();
    assert.equal(await page.getByRole('checkbox').count(), 0, 'fresh practice has no Examki grading attestation');
    for (const picker of await page.locator('[data-markpick]').all()) {
      // One-mark parts use radio buttons; larger tariffs use a slider with nudge buttons.
      if (await picker.getByRole('radio').count()) await picker.getByRole('radio', { name: /^0 out of/ }).click();
      else await picker.getByRole('button', { name: 'One mark fewer' }).click();
    }
    await page.getByRole('button', { name: 'Save marks' }).click();
    await page.getByRole('heading', { name: 'Marks dropped' }).waitFor();
    assert.ok(await page.getByText('It joins your Examki reviews from tomorrow.').isVisible());
    await expectEventually(() => state.row.progress.question_attempts.some((attempt) => attempt.origin === 'examki'),
      'fresh marks are saved to progress with the Examki origin');
    const saved = state.row.progress.question_attempts.filter((attempt) => attempt.origin === 'examki');
    assert.ok(saved.every((attempt) => attempt.marks_awarded === 0 && attempt.group_attempt_id));
    assert.equal(saved[0].answer, 'My fresh working');

    await page.getByRole('button', { name: 'Next question' }).click();
    await page.getByRole('heading', { name: 'Done for today' }).waitFor();
    await page.getByRole('button', { name: 'Do 10 more minutes' }).click();
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();

    await page.getByRole('link', { name: 'Exit' }).click();
    await page.getByRole('heading', { name: 'Today’s plan' }).waitFor();
    assert.match(page.url(), /#\/complete\/examki$/);
    assert.ok(await page.getByRole('link', { name: 'Continue today’s plan' }).isVisible());
    await page.getByText('Your revision priorities').click();
    await page.locator('.examki-priorities__list li').first().waitFor();
    assert.ok(await page.locator('.examki-priorities__list').getByText('Algebra skills (A1)').isVisible());
    assert.ok(await page.locator('.examki-forecast svg').count() > 0, 'the review now scheduled shows in the forecast');

    await page.getByText('Plan settings', { exact: true }).click();
    await page.getByRole('combobox', { name: 'Minutes a day' }).selectOption('30');
    await page.getByLabel('A-Level Planner Maths').fill('2027-06-01');
    await page.getByRole('button', { name: 'Save plan settings' }).click();
    await page.getByText('Plan saved').waitFor();
    await expectEventually(() => state.row.progress.preferences?.examki?.dailyMinutes === 30, 'the daily minutes are saved');
    assert.equal(state.row.progress.preferences.examki.examDates[subject], '2027-06-01');
    assert.equal(await page.getByRole('heading', { name: 'Study one subject' }).count(), 0, 'one subject needs no subject cards');

    await page.goto(`${base}/#/complete/examki/study?subject=${subject}`);
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.ok(await page.getByText('A-Level Planner Maths only', { exact: true }).isVisible(), 'the subject session is labelled');
    assert.ok(await page.evaluate(() => document.documentElement.hasAttribute('data-tint')), 'the page takes the subject colour');
    await page.goto(`${base}/#/complete/examki?subject=${subject}`);
    await page.getByRole('heading', { name: 'Examki: Planner Maths' }).waitFor();
    assert.match(await page.locator('[data-start], [data-extra]').first().getAttribute('href'), new RegExp(`study\\?subject=${subject}$`),
      'a subject home starts a subject session');
    await page.goto(`${base}/#/complete/examki/study?subject=NOT_MINE`);
    await page.getByText('That subject is not in your plan', { exact: false }).waitFor();
    assert.equal(await page.locator('.examki-focus').count(), 0);
    assert.deepEqual(errors, []);

    const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    await fixture(phone, base);
    const small = await phone.newPage();
    await small.goto(`${base}/#/complete/examki`);
    await small.getByRole('heading', { name: 'Today’s plan' }).waitFor();
    await small.getByText('Your revision priorities').click();
    await small.getByText('Plan settings', { exact: true }).click();
    await small.locator('.examki-priorities__list li').first().waitFor();
    assert.ok(await small.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), 'no sideways scroll on the phone home screen');
    await small.getByRole('link', { name: 'Start today’s plan' }).click();
    await small.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.ok(await small.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), 'no sideways scroll on the phone study screen');
  } finally {
    await browser?.close();
    server.kill();
  }
});

async function expectEventually(check, message, timeout = 5000) {
  const until = Date.now() + timeout;
  while (Date.now() < until) {
    if (check()) return;
    await new Promise((resolve) => setTimeout(resolve, 50));
  }
  assert.fail(message);
}
