import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';
import { recallAt } from '../js/examki/memory.js';
import { rateExamkiCard } from '../js/examki/scheduler.js';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch {}

const subject = 'EXAMKI_MEM_MATHS';
const other = 'EXAMKI_MEM_BIO';
const paper = 'EXAMKI_MEM_PAPER';
const otherPaper = 'EXAMKI_MEM_BIO_PAPER';
const question = (id, point, marks, text, subjectId = subject, paperId = paper) => ({
  question_id: id, subject_id: subjectId, paper_id: paperId, question_number: id, source_type: 'real_past_paper',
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
const bio = [
  question('bio-1', 'C1', 3, 'Cells question.', other, otherPaper),
  question('bio-2', 'C1', 2, 'Another cells question.', other, otherPaper),
];
const data = new Map([
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Memory Maths', level: 'A-Level' }, { subject_id: other, subject: 'Memory Biology', level: 'A-Level' }]],
  [`/data/questions/${other}.json`, bio],
  [`/data/papers/${other}.json`, [{ paper_id: otherPaper, subject_id: other, paper_type: 'real_past_paper', year: 2024,
    series: 'June', title: 'Biology Paper', question_ids: bio.map(({ question_id }) => question_id) }]],
  [`/data/specs/${other}.json`, { subject_id: other, sections: [{ id: 'S', title: 'Cells', topics: [
    { id: 'TC', title: 'Cells', points: [{ id: 'C1', code: 'C1', title: 'Cell structure' }] },
  ] }] }],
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
    cards: [],
    row: {
      user_id: authId, updated_at: new Date(now - day).toISOString(),
      progress: {
        enrolled_subjects: [subject, other],
        preferences: { examki: { dailyMinutes: 5 }, examkiWalkthroughSeen: true },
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
    if (path.endsWith('/preview_feature_enabled')) return reply((req.postDataJSON()?.p_feature !== 'mistakes')); // only the features this test is about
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
  // Real scheduler states: each card is reviewed on the listed days ago with the listed results.
  const history = [
    ['card-q', subject, 2, [[40, 2], [30, 2], [12, 2]]],
    ['a1-q1', subject, 2, [[20, 1], [19, 2], [9, 2]]],
    ['b1-q1', subject, 3, [[6, 3]]],
    ['b1-q2', subject, 2, [[3, 0]]],
    ['bio-1', other, 3, [[25, 3], [15, 3]]],
  ];
  for (const [questionId, subjectId, maxMarks, steps] of history) {
    let card = null;
    for (const [ago, marks] of steps) {
      const reviewedAt = new Date(now - ago * day);
      card = rateExamkiCard({ state: card, marksAwarded: marks, maxMarks, unaided: true, reviewedAt, retention: 75 }).card;
      state.reviews.push({ question_id: questionId, marks, max_marks: maxMarks, rating: marks === maxMarks ? 'Good' : 'Again',
        unaided: true, reviewed_at: reviewedAt.toISOString() });
    }
    state.cards.push({ question_id: questionId, subject_id: subjectId, max_marks: maxMarks, revision: steps.length, due_at: card.due,
      enrolled_at: new Date(now - 50 * day).toISOString(), phase: card.state, stability: card.stability, reps: card.reps,
      lapses: card.lapses, last_review: card.last_review });
  }
  state.cards.push({ question_id: 'a2-q1', subject_id: subject, max_marks: 1, revision: 0, due_at: new Date(now + day).toISOString(),
    enrolled_at: new Date(now - day).toISOString(), phase: null, stability: null, reps: null, lapses: null, last_review: null });
  return state;
}

test('Examki home shows per-subject memory from the scheduler’s real state, switchable by subject', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await playwright.chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? { executablePath: process.env.PPP_CHROMIUM_EXECUTABLE } : {});
    for (const viewport of [{ width: 1280, height: 900 }, { width: 390, height: 844 }]) {
      const context = await browser.newContext({ viewport });
      const state = await fixture(context, base);
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', (error) => errors.push(error.message));
      await page.goto(`${base}/#/complete/examki`);
      await page.getByRole('heading', { name: 'Today' }).waitFor();
      // Base screen stays clean with no memory graph; predicted recall appears on each subject tile.
      assert.equal(await page.locator('[data-memory]').count(), 0, 'base screen has no memory graph');

      // Open Memory Maths subject page to inspect its full FSRS memory charts.
      await page.locator(`a[href="#/complete/examki?subject=${subject}"]`).first().click();
      const section = page.locator('[data-memory]');
      await section.getByRole('heading', { name: 'How well you remember it' }).waitFor();
      assert.equal(await page.locator('[data-memory-subject]').count(), 0, 'no redundant subject picker on a subject page');

      const now = Date.now();
      const maths = state.cards.filter((card) => card.subject_id === subject && card.stability);
      // b1-q2 was last missed and not yet retried, so it counts as 0, not the 100% FSRS gives straight after a review.
      const missedLast = (card) => ['Again', 'Hard'].includes(state.reviews.filter((review) => review.question_id === card.question_id).at(-1)?.rating);
      assert.equal(maths.filter(missedLast).length, 1);
      const expected = Math.round(maths.reduce((total, card) => total + (missedLast(card) ? 0 : recallAt(card, now)), 0) / maths.length * 100);
      const shown = Number((await section.locator('.examki-memory__stat dd').first().textContent()).replace('%', ''));
      assert.ok(Math.abs(shown - expected) <= 1, `recall today ${shown}% matches the model's ${expected}%`);
      assert.equal(await section.locator('.examki-memory__stat dd').nth(1).textContent(), '5', 'every Maths card, reviewed or not');
      assert.equal(await section.locator('.examki-memory__band-count').first().textContent(), '1', 'one card not reviewed yet');
      assert.ok(await section.getByText('It is the scheduler’s prediction, not a measurement', { exact: false }).isVisible());
      assert.ok(await section.locator('[data-memory-curve] svg').isVisible(), 'the memory sawtooth is drawn');
      assert.equal(await section.locator('[data-memory-question] option').first().textContent(), 'Average of 4 reviewed questions');
      assert.ok(await section.locator('[data-memory-weekly] svg').isVisible(), 'the weekly reviews chart is drawn');
      const mathsReviews = state.reviews.filter((review) => maths.some((card) => card.question_id === review.question_id)
        && Date.parse(review.reviewed_at) > now - 49 * 86_400_000);
      const passed = mathsReviews.filter((review) => review.rating === 'Good').length;
      assert.equal(await section.locator('.examki-memory__stat dd').nth(3).textContent(), `${passed} of ${mathsReviews.length}`);
      if (viewport.width > 500) await page.screenshot({ path: process.env.PPP_MEMORY_SHOTS ? `${process.env.PPP_MEMORY_SHOTS}/memory-desktop.png` : undefined, fullPage: true });

      // One question: its own curve with a reset at each review and grey no-review lines.
      await page.locator('[data-memory-question]').selectOption({ index: 1 });
      await page.locator('[data-memory]').getByText('One question.', { exact: false }).waitFor();
      const chart = page.locator('[data-memory-curve]');
      assert.equal(await chart.getByText('First review').count(), 1, 'the first review is marked');
      assert.ok(await chart.getByText('Without that review').isVisible(), 'grey no-review lines are in the legend');
      assert.equal(await page.locator('[data-memory-question]').inputValue(), 'card-q', 'the most reviewed question is listed first');
      if (process.env.PPP_MEMORY_SHOTS) await page.locator('[data-memory]').screenshot({ path: `${process.env.PPP_MEMORY_SHOTS}/memory-question-${viewport.width}.png` });
      await page.locator('[data-memory-question]').selectOption({ index: 0 });
      await page.locator('[data-memory]').getByText('The average of your', { exact: false }).waitFor();

      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(overflow <= 1, `no sideways scroll at ${viewport.width}px`);

      // Navigate back to All subjects and open Memory Biology's own page.
      await page.getByRole('link', { name: '← All subjects' }).click();
      await page.getByRole('heading', { name: 'Today' }).waitFor();
      await page.locator(`a[href="#/complete/examki?subject=${other}"]`).first().click();
      await page.locator('[data-memory]').waitFor();
      assert.equal(await page.locator('[data-memory-subject]').count(), 0, 'no subject picker on a subject page');
      assert.equal(await page.locator('[data-memory] .examki-memory__stat dd').nth(1).textContent(), '1');
      assert.equal(await page.locator('[data-memory] .examki-memory__stat dd').nth(3).textContent(), '2 of 2');
      assert.deepEqual(errors, []);
      await context.close();
    }
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('Examki "Copy for Claude" copies every question with its model state, on Home and on a subject page', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await playwright.chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? { executablePath: process.env.PPP_CHROMIUM_EXECUTABLE } : {});
    const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const state = await fixture(context, base);
    await context.addInitScript(() => {
      window.__copied = [];
      Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async (text) => { window.__copied.push(text); } } });
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    await page.goto(`${base}/#/complete/examki`);
    await page.getByRole('heading', { name: 'Today' }).waitFor();

    await page.getByRole('button', { name: 'Copy for Claude' }).click();
    await page.locator('[data-copy-status]').getByText('Paste it into Claude.', { exact: false }).waitFor();
    const everything = await page.evaluate(() => window.__copied.at(-1));
    assert.match(everything, /^# My Examki data\n/);
    const deck = new Set(state.cards.map((card) => card.question_id));
    assert.equal((everything.match(/^### /gm) || []).length, deck.size, 'one block per card, across all subjects');
    assert.match(everything, /Reviews on record/);
    assert.match(everything, /predicted chance of full marks today: \d+%/);
    assert.match(everything, /not reviewed yet/);
    assert.doesNotMatch(everything, /—/);

    await page.locator(`a[href="#/complete/examki?subject=${other}"]`).first().click();
    await page.locator('[data-memory]').waitFor();
    await page.getByRole('button', { name: 'Copy for Claude' }).click();
    await page.locator('[data-copy-status]').getByText('Copied', { exact: false }).waitFor();
    const oneSubject = await page.evaluate(() => window.__copied.at(-1));
    assert.match(oneSubject, /^# My Examki data: /);
    const otherCards = state.cards.filter((card) => card.subject_id === other).length;
    assert.equal((oneSubject.match(/^### /gm) || []).length, otherCards, 'only that subject');
    assert.ok(oneSubject.length < everything.length);
    assert.deepEqual(errors, []);
    await context.close();
  } finally {
    await browser?.close();
    server.kill();
  }
});
