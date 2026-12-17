import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { passesMarks } from '../js/examki/pass.js';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch {}

const subject = 'EXAMKI_SYNTHETIC';
const paper = 'EXAMKI_PAPER';
const reportUrl = 'https://example.test/examiner-report.pdf';
const question = (id, partLabel, text, extras = {}) => ({
  question_id: id, subject_id: subject, paper_id: paper, parent_question_id: 'original',
  question_number: 1, part_label: partLabel, source_type: 'real_past_paper',
  marks: 1, primary_spec_points: ['point'],
  content: { question_html: `<p>${text}</p>`, mark_scheme_html: `<p>Official grading for ${partLabel}</p>` },
  ...extras,
});
const questions = [
  question('prerequisite', '(a)', 'Find the starting value.'),
  question('anchor', '(b)', 'Use your answer to part (a).', { depends_on_question_ids: ['prerequisite'] }),
  question('unrelated', '(c)', 'An unrelated option.'),
  question('essay', '(d)', 'Write an extended answer.', { marks: 20 }),
];
const data = new Map([
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Synthetic', level: 'A-Level' }]],
  ['/data/packs/index.json', { packs: [] }],
  ['/data/reports/index.json', { papers: { [paper]: { file: 'test/EXAMKI_PAPER.json', source_url: reportUrl } } }],
  ['/data/reports/test/EXAMKI_PAPER.json', {
    format: 'examiner-report-text-v1', paper_id: paper, subject_id: subject, source_url: reportUrl,
    coverage_status: 'integrated', sections: [
      { heading: 'Question 1(b)', targets: [{ q: '1', part: '(b)' }], pages: [5], paras: [{ k: 'p', t: 'Exact report comment for part b.' }] },
      { heading: 'Question 1', targets: [{ q: '1' }], pages: [4], paras: [{ k: 'p', t: 'Whole-question report note.' }] },
      { heading: 'Question 1(c)', targets: [{ q: '1', part: '(c)' }], pages: [6], paras: [{ k: 'p', t: 'Unrelated report comment.' }] },
    ],
  }],
  [`/data/questions/${subject}.json`, questions],
  [`/data/papers/${subject}.json`, [{ paper_id: paper, subject_id: subject, paper_type: 'real_past_paper',
    title: 'Synthetic Paper', question_ids: questions.map(({ question_id }) => question_id) }]],
  [`/data/specs/${subject}.json`, { subject_id: subject, sections: [{ id: 'section', topics: [
    { id: 'topic', points: [{ id: 'point', code: 'P1', title: 'Hidden topic clue' }] },
  ] }] }],
]);

const authId = '6d5f79c4-29f9-4e08-9ee8-e603365a98e7';
const project = 'spjlnvjdstxdajcsljvq';
const headers = {
  'access-control-allow-origin': '*', 'access-control-allow-headers': '*',
  'access-control-allow-methods': 'GET,POST,OPTIONS',
};
const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
function session(id = authId) {
  const exp = Math.floor(Date.now() / 1000) + 3600;
  const user = {
    id, aud: 'authenticated', role: 'authenticated', email: 'examki-synthetic@example.test',
    email_confirmed_at: '2026-01-01T00:00:00Z', created_at: '2026-01-01T00:00:00Z',
    app_metadata: { provider: 'email' }, user_metadata: { display_name: 'Synthetic' }, identities: [{ provider: 'email' }],
  };
  return {
    access_token: `${encode({alg:'HS256', typ:'JWT'})}.${encode({sub:id, aud:'authenticated', role:'authenticated', exp})}.synthetic`,
    refresh_token: 'examki-synthetic-refresh', expires_at: exp, expires_in: 3600, token_type: 'bearer', user,
  };
}

async function fixture(context, base, { pilot, completion, ai = false, seen = true, id = authId, empty = false, cardIds = ['anchor', 'unrelated'] }) {
  const auth = session(id);
  const clock = Date.now();
  const cards = (empty ? [] : cardIds).map((question_id, index) => ({
    question_id, subject_id: subject, max_marks: questions.find((entry) => entry.question_id === question_id).marks, revision: 0, due_at: new Date(clock - 2000 + index * 1000).toISOString(),
  }));
  const state = { cards, retention: 75, queueCalls: 0, writes: [], aiCatalogueCalls: 0, aiRequests: [], failResponse: true, examDates: {}, examCalls: [],
    progress: { enrolled_subjects: [subject], preferences: { examkiWalkthroughSeen: seen } } };
  if (ai) state.failResponse = false;
  const reviewed = new Map();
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
    // Every network request is either local or fulfilled from this synthetic fixture.
    if (url.hostname !== `${project}.supabase.co`) return route.abort();
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (path === '/auth/v1/user') return reply(auth.user);
    if (path.endsWith('/privacy_acceptances')) return reply([{ policy_version: PRIVACY_POLICY_VERSION }]);
    if (path.endsWith('/preview_feature_enabled')) return reply(completion && (req.postDataJSON()?.p_feature !== 'mistakes')); // only the features this test is about
    if (path.endsWith('/user_progress')) {
      if (req.method() === 'GET') return reply([{ user_id: id, updated_at: new Date(clock).toISOString(), progress: state.progress }]);
      state.progress = req.postDataJSON().progress || state.progress;
      return reply([{ user_id: id }], 201);
    }
    if (path.endsWith('/ai-marking')) {
      const input = req.postDataJSON();
      if (input.action === 'catalogue') {
        state.aiCatalogueCalls++;
        return reply(ai ? {
          status: 'available', privacyUrl: '/privacy/ai-marking/', questions: [
            { id: 'anchor', requiresAnswerImage: false }, { id: 'prerequisite', requiresAnswerImage: true },
            { id: 'unrelated', requiresAnswerImage: false },
          ],
        } : { status: 'unavailable' });
      }
      state.aiRequests.push(input);
      assert.equal(req.headers().authorization, 'Bearer ' + auth.access_token);
      if (!ai) return reply({ status: 'unavailable' }, 403);
      if (state.failAi) {
        state.failAi = false;
        return reply({ status: 'failed' }, 503);
      }
      return reply({ status: 'marked', marks: 1, maxMarks: 1, points: [{ awarded: 1, feedback: 'Synthetic point.' }] });
    }
    if (path.endsWith('/examki_status')) return reply({ enabled: pilot, retention: pilot ? state.retention : null });
    if (path.endsWith('/examki_queue')) {
      state.queueCalls++;
      return pilot ? reply({ retention: state.retention, as_of: new Date(clock).toISOString(), exam_dates: state.examDates,
        cards: [...cards].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at)) }) : reply({}, 404);
    }
    if (path.endsWith('/examki_set_exam_dates')) {
      const { p_subject_id, p_dates } = req.postDataJSON();
      state.examCalls.push({ p_subject_id, p_dates });
      state.examDates = { ...state.examDates, [p_subject_id]: p_dates };
      return reply({ subject_id: p_subject_id, dates: p_dates, reshaped: 0 });
    }
    if (path.endsWith('/examki_set_retention')) {
      state.retention = req.postDataJSON().p_retention;
      return reply({ retention: state.retention });
    }
    if (path.endsWith('/examki-review')) {
      const body = req.postDataJSON();
      state.writes.push(body);
      if (!reviewed.has(body.requestId)) {
        const card = cards.find(({ question_id }) => question_id === body.questionId);
        const good = passesMarks(body.marks, card.max_marks) && body.unaided;
        card.revision++;
        card.due_at = new Date(clock + (good ? 3 : 1) * 60_000).toISOString();
        reviewed.set(body.requestId, { status: 'saved', rating: good ? 'Good' : body.marks * 2 >= card.max_marks ? 'Hard' : 'Again', due_at: card.due_at,
          revision: card.revision, marks: body.marks, max_marks: card.max_marks });
      }
      if (state.failResponse) {
        state.failResponse = false;
        return route.abort();
      }
      return reply(reviewed.get(body.requestId));
    }
    if (path.endsWith('/teacher_status')) return reply({ is_teacher: false });
    if (path.endsWith('/site_owner_status')) return reply(false);
    if (path.endsWith('/coin_league')) return reply(null);
    return reply([]);
  });
  return state;
}

test('Examki has a pilot-only navigation entry, isolates pilot access and grades a released card one question at a time', {
  skip: !playwright && 'Playwright is not installed', timeout: 45_000,
}, async () => {
  const { server, base } = await startTestServer();
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  let browser;
  try {
    browser = await playwright[engine].launch(executablePath ? { executablePath } : {});
    const desktop = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    const outsider = await browser.newContext();
    const [, state, denied] = await Promise.all([
      fixture(desktop, base, { pilot: true, completion: true }),
      fixture(phone, base, { pilot: true, completion: false }),
      fixture(outsider, base, { pilot: false, completion: true }),
    ]);
    const [road, page, blocked] = await Promise.all([desktop.newPage(), phone.newPage(), outsider.newPage()]);
    await Promise.all([
      road.goto(`${base}/#/complete`),
      page.goto(`${base}/#/complete/examki`),
      blocked.goto(`${base}/#/complete/examki`),
    ]);
    await road.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Examki', exact: true }).press('Enter');
    await road.getByRole('heading', { name: 'Today' }).waitFor();
    assert.equal(await road.getByRole('heading', { name: 'Answer the question' }).count(), 0, 'the home screen holds no question');
    await road.getByRole('link', { name: 'Start reviews' }).press('Enter');
    await road.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.match(road.url(), /#\/complete\/examki\/study$/);
    assert.equal(await road.getByText('Review settings', { exact: true }).count(), 0, 'settings stay on the home screen');
    await blocked.getByRole('heading', { name: 'Page not found' }).waitFor();
    assert.equal(denied.queueCalls, 0, 'a 100% member outside the pilot never loads Examki data');
    assert.equal(denied.aiCatalogueCalls, 0);
    await page.getByRole('heading', { name: 'Today' }).waitFor();
    assert.match(page.url(), /#\/complete\/examki$/);
    assert.equal(await page.locator('[data-completion-tab][href="#/complete"]').count(), 0);
    await page.locator('[data-menu] > summary').click();
    const menu = page.getByRole('navigation', { name: 'More' });
    assert.ok(await menu.getByRole('link', { name: 'Examki', exact: true }).isVisible());
    assert.equal(await menu.locator('[data-nav="/flashcards"] + [data-nav="/complete/examki"]').count(), 1);
    await page.keyboard.press('Escape');
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));

    await page.getByText('Review settings', { exact: true }).click();
    const slider = page.getByRole('slider', { name: /Target retention/ });
    assert.deepEqual([await slider.getAttribute('min'), await slider.getAttribute('max'), await slider.inputValue()], ['60', '90', '75']);
    await slider.press('End');
    await page.getByRole('button', { name: 'Save setting' }).click();
    await page.getByText('Saved', { exact: true }).waitFor();
    assert.equal(state.retention, 90);

    await page.getByRole('link', { name: 'Start reviews' }).click();
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.ok(await page.getByText('Use your answer to part (a).', { exact: true }).isVisible());
    assert.ok(await page.getByText('Find the starting value.', { exact: true }).isVisible());
    assert.equal(await page.getByText('An unrelated option.').count(), 0);
    assert.equal(await page.getByText('Hidden topic clue').count(), 0);
    assert.equal(await page.getByText('Official grading').count(), 0);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));

    // Focus mode hides site chrome and exits on Escape.
    await page.getByRole('button', { name: 'Focus mode' }).click();
    assert.equal(await page.evaluate(() => document.documentElement.classList.contains('ek-focus')), true);
    await page.keyboard.press('Escape');
    assert.equal(await page.evaluate(() => document.documentElement.classList.contains('ek-focus')), false);


    await page.getByRole('textbox').first().fill('My workings');
    await page.getByRole('button', { name: 'Show mark scheme' }).press('Enter');
    await page.getByRole('heading', { name: 'Mark your answer' }).waitFor();
    assert.ok(await page.getByText('Official grading for (b)').isVisible());
    assert.ok(await page.getByText('To pass, every part needs full marks (75% on a part worth 9 marks or more) and the first box ticked.', { exact: false }).isVisible());
    assert.ok(await page.getByText('My workings', { exact: true }).isVisible());
    assert.equal(await page.getByRole('button', { name: /with AI|for AI/ }).count(), 0);
    assert.equal(state.aiRequests.length, 0);
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    assert.ok(await page.getByText('Award marks for every part, including zero if needed.').isVisible());
    await page.getByRole('radio', { name: '0 out of 1' }).first().press('Enter');
    await page.getByRole('radio', { name: '1 out of 1' }).last().press('Enter');
    await page.getByRole('checkbox', { name: 'I worked out my answer' }).check();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByText('Could not save this review. Try again.').waitFor();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByRole('heading', { name: 'Hard' }).waitFor();
    assert.ok(await page.getByText('Part (a) was below the pass mark.', { exact: false }).isVisible(), 'the result says why a 1/1 still came back');
    assert.ok(await page.getByText('comes back tomorrow', { exact: false }).isVisible());
    assert.deepEqual(state.writes[0], state.writes[1], 'an uncertain response retries the same grading request');
    assert.equal(state.writes[0].marks, 1, 'only the enrolled anchor receives an Examki grade');
    assert.equal(state.writes[0].unaided, false, 'a missed required prerequisite keeps the linked review at Again');
    const examkiAttempts = () => (state.progress.question_attempts || []).filter(entry => entry.origin === 'examki');
    for (let tries = 0; tries < 50 && examkiAttempts().length < 1; tries++) await page.waitForTimeout(100);
    assert.deepEqual(examkiAttempts().map(({ question_id, marks_awarded, max_marks }) => ({ question_id, marks_awarded, max_marks })),
      [{ question_id: 'anchor', marks_awarded: 1, max_marks: 1 }],
      'the saved review is kept once as a practice attempt for its target part only, so the coin league counts it');

    await page.getByText('Specification points').click();
    assert.ok(await page.getByText('P1 Hidden topic clue').isVisible());
    await page.getByRole('button', { name: 'Next question' }).press('Enter');
    await page.getByText('An unrelated option.', { exact: true }).waitFor();
    assert.equal(await page.getByText('Use your answer to part (a).').count(), 0);
    await page.getByRole('button', { name: 'Show mark scheme' }).press('Enter');
    await page.getByRole('radio', { name: '1 out of 1' }).press('Enter');
    await page.getByRole('checkbox', { name: 'I worked out my answer' }).check();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByRole('heading', { name: 'Good' }).waitFor();
    assert.equal(state.writes.at(-1).unaided, true);
    assert.equal(await page.locator('[data-why]').count(), 0, 'a pass has nothing to explain');
    for (let tries = 0; tries < 50 && examkiAttempts().length < 2; tries++) await page.waitForTimeout(100);
    assert.deepEqual(examkiAttempts().map(entry => entry.question_id), ['anchor', 'unrelated']);
    await page.getByRole('button', { name: 'Next question' }).press('Enter');
    await page.getByRole('heading', { name: 'No reviews due' }).waitFor();
    assert.ok(await page.getByText('Next review', { exact: false }).isVisible());
  } finally {
    await browser?.close();
    server.kill();
  }
});

async function launchExamkiBrowser() {
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  return playwright[engine].launch(executablePath ? { executablePath } : {});
}

async function penStroke(canvas) {
  await canvas.evaluate(element => {
    const bounds = element.getBoundingClientRect();
    element.setPointerCapture = () => {};
    for (const [type, offset] of [['pointerdown', 0], ['pointermove', 35], ['pointerup', 55]]) {
      element.dispatchEvent(new PointerEvent(type, {
        bubbles: true, pointerType: 'pen', pointerId: 10, button: 0, isPrimary: true,
        buttons: type === 'pointerup' ? 0 : 1, pressure: 0.7,
        clientX: bounds.left + 30 + offset, clientY: bounds.top + 25,
      }));
    }
  });
}

test('Examki restores Pencil work, shows scoped examiner comments and keeps AI suggestions separate from review saves', {
  skip: !playwright && 'Playwright is not installed', timeout: 55_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchExamkiBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1194, height: 834 }, isMobile: true, hasTouch: true });
  const state = await fixture(context, base, { pilot: true, completion: false, ai: true });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  const waitForCatalogue = () => page.waitForResponse(response => response.url().endsWith('/ai-marking') &&
    response.request().method() === 'POST' && response.request().postDataJSON()?.action === 'catalogue');
  const firstCatalogue = waitForCatalogue();
  await page.goto(base + '/#/complete/examki/study');
  const first = page.locator('.examki__part').first();
  const second = page.locator('.examki__part').last();
  await second.locator('textarea').fill('Synthetic typed answer', { timeout: 7000 }).catch(async error => {
    const details = await page.locator('body').innerText();
    throw new Error(error.message + '\nURL: ' + page.url() + '\nBrowser errors: ' + errors.join('; ') + '\n' + details.slice(0, 4500));
  });
  await firstCatalogue;
  assert.equal(state.aiCatalogueCalls, 1);
  assert.equal(state.aiRequests.length, 0, 'warming availability during the answer never sends it');
  assert.equal(await page.locator('[data-er-fold], [data-examki-ai]').count(), 0);
  await first.getByRole('button', { name: 'Write with Pencil' }).click();
  await penStroke(first.locator('.ink-editor__canvas'));
  await first.getByText('Saved on this device', { exact: false }).waitFor();
  await page.getByRole('link', { name: 'Exit' }).click();
  const reopenedCatalogue = waitForCatalogue();
  await page.getByRole('link', { name: 'Start reviews' }).click();
  await first.locator('.ink-editor__canvas').waitFor();
  await first.getByText('Saved on this device', { exact: false }).waitFor();
  assert.equal(await second.locator('textarea').inputValue(), 'Synthetic typed answer');
  await reopenedCatalogue;
  const availabilityLookups = state.aiCatalogueCalls;
  await page.getByRole('button', { name: 'Show mark scheme' }).click();
  const fold = second.locator('[data-er-fold]');
  await fold.locator('summary').click();
  await fold.getByText('Exact report comment for part b.').waitFor();
  assert.ok(await fold.getByText('On the whole question', { exact: true }).isVisible());
  assert.equal(await fold.getByText('Unrelated report comment.').count(), 0);
  await fold.locator('summary').click();
  assert.equal(await fold.getAttribute('open'), null);
  await first.getByText('Handwritten answer', { exact: true }).click();

  state.failAi = true;
  await second.getByRole('button', { name: 'Mark typed answer with AI' }).click();
  await second.getByText('AI marking could not create a suggestion.', { exact: false }).waitFor();
  assert.equal(await second.locator('[data-examki-mark]').inputValue(), '');
  assert.equal(state.writes.length, 0);
  await second.getByRole('button', { name: 'Mark typed answer with AI' }).click();
  await second.getByText('Suggested mark: 1 out of 1').waitFor();
  assert.equal(await second.locator('[data-examki-mark]').inputValue(), '');
  await second.getByRole('button', { name: 'Use 1/1' }).click();
  assert.equal(await second.locator('[data-examki-mark]').inputValue(), '1');
  assert.equal(state.writes.length, 0);
  assert.equal(state.aiRequests.at(-1).answerText, 'Synthetic typed answer');

  const before = state.aiRequests.length;
  await first.getByRole('button', { name: 'Preview handwriting for AI' }).click();
  await first.getByRole('img', { name: 'Preview of the handwriting selected for marking' }).waitFor();
  assert.equal(state.aiRequests.length, before);
  await first.getByRole('button', { name: 'Mark handwriting' }).click();
  await first.getByRole('button', { name: 'Use 1/1' }).click();
  assert.equal(state.aiRequests.length, before + 1);
  assert.match(state.aiRequests.at(-1).image.dataUrl, /^data:image\/jpeg;base64,/);
  assert.equal(state.aiRequests.at(-1).questionId, 'prerequisite');
  assert.equal('answerText' in state.aiRequests.at(-1), false);
  assert.equal(state.writes.length, 0);
  assert.equal(await page.getByRole('checkbox', { name: 'I worked out my answer' }).isChecked(), false);
  await page.getByRole('checkbox', { name: 'I worked out my answer' }).check();
  await page.getByRole('button', { name: 'Save review' }).click();
  await page.getByRole('heading', { name: 'Good' }).waitFor();
  assert.equal(state.writes.length, 1);
  await page.getByRole('button', { name: 'Next question' }).click();
  await page.getByText('An unrelated option.').waitFor();
  const undo = page.getByRole('button', { name: 'Undo', exact: true });
  await undo.waitFor();
  assert.equal(await undo.isEnabled(), false, 'the next answer remembers Pencil mode and starts with a blank sheet');
  await page.getByRole('button', { name: 'Use keyboard' }).click();
  assert.equal(await page.locator('textarea').inputValue(), '');
  const submitted = state.aiRequests.length;
  await page.locator('textarea').fill('Synthetic next answer');
  await page.getByRole('button', { name: 'Show mark scheme' }).click();
  await page.getByRole('button', { name: 'Mark typed answer with AI' }).waitFor();
  assert.equal(state.aiCatalogueCalls, availabilityLookups, 'the next card reuses availability within the study view');
  assert.equal(state.aiRequests.length, submitted);
  assert.deepEqual(errors, []);
});

test('Examki opens the walkthrough once per pilot account and supports replay from the Home shortcut', {
  skip: !playwright && 'Playwright is not installed', timeout: 45_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchExamkiBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1450, height: 900 } });
  const state = await fixture(context, base, { pilot: true, completion: true, seen: false, empty: true });
  const page = await context.newPage();
  await page.goto(base + '/#/');
  const sections = page.getByRole('navigation', { name: 'Sections', exact: true });
  await sections.locator('a[href="#/flashcards"] + a[href="#/complete/examki"]').click();
  const help = page.getByRole('dialog', { name: 'How Examki works' });
  await help.waitFor();
  assert.ok(await help.getByText('If you drop marks', { exact: false }).isVisible());
  await help.locator('.modal__foot button:focus').waitFor();
  await page.keyboard.press('Escape');
  await help.waitFor({ state: 'detached' });
  await page.getByText('Mark your first eligible past-paper question', { exact: false }).waitFor();
  assert.ok(await page.getByRole('link', { name: 'Go to Practice' }).isVisible());
  await expectEventually(() => state.progress.preferences.examkiWalkthroughSeen === true);
  assert.equal(state.progress.preferences.examkiWalkthroughSeen, true);
  await page.reload();
  await page.getByRole('heading', { name: 'Today' }).waitFor();
  assert.equal(await help.count(), 0);
  await page.getByRole('button', { name: 'How it works' }).click();
  await help.getByRole('button', { name: 'Got it' }).click();
  await help.waitFor({ state: 'detached' });
  assert.equal(await page.evaluate(() => document.activeElement.textContent.trim()), 'How it works');

  const returning = await browser.newContext();
  const returningState = await fixture(returning, base, { pilot: true, completion: false, empty: true });
  returningState.progress.question_attempts = [{ question_id: 'anchor', subject_id: subject, marks_awarded: 1, max_marks: 1 }];
  const nextDevice = await returning.newPage();
  await nextDevice.goto(base + '/#/complete/examki');
  await nextDevice.getByText('You have no missed questions to review.', { exact: false }).waitFor();
  assert.equal(await nextDevice.getByRole('dialog').count(), 0);

  const account2 = await browser.newContext();
  await fixture(account2, base, { pilot: true, completion: false, seen: false, empty: true, id: '810002a4-060b-4056-a261-80fe207f01e0' });
  await account2.addInitScript(key => localStorage.setItem(key, '1'), 'ppp:examki-help:' + authId);
  const secondUser = await account2.newPage();
  await secondUser.goto(base + '/#/complete/examki');
  await secondUser.getByRole('dialog', { name: 'How Examki works' }).waitFor();
});

test('Examki saves topic test, mock and exam dates for a subject, shows the next one and lets the pupil clear them', {
  skip: !playwright && 'Playwright is not installed', timeout: 45_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchExamkiBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1450, height: 900 } });
  const state = await fixture(context, base, { pilot: true, completion: false });
  const page = await context.newPage();
  await page.goto(base + '/#/complete/examki');
  await page.getByRole('heading', { name: 'Today' }).waitFor();
  assert.equal(await page.getByText(/^(Topic test|Mock|Exam) (in|today|tomorrow)/).count(), 0, 'no dates, no date line');

  await page.getByText('Test and exam dates', { exact: true }).click();
  const dates = page.locator('[data-exam-date]');
  assert.equal(await dates.count(), 1, 'one empty row to start');
  const local = (days) => {
    const date = new Date(Date.now() + days * 86_400_000);
    return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
  };

  await dates.first().fill(local(-3));
  await page.getByRole('button', { name: 'Save dates' }).click();
  assert.equal(await dates.first().evaluate(element => element.validity.rangeUnderflow), true, 'the browser refuses a date in the past');
  assert.deepEqual(state.examCalls, [], 'a past date never reaches the server');

  await dates.first().fill(local(60));
  await page.locator('[data-exam-kind]').first().selectOption('exam');
  await page.getByRole('button', { name: 'Save dates' }).click();
  await page.locator('[data-exam-status]', { hasText: 'Saved' }).waitFor();
  assert.deepEqual(state.examCalls, [{ p_subject_id: subject, p_dates: [{ exam_on: local(60), kind: 'exam' }] }]);
  await page.getByText('Exam in 60 days').waitFor();
  assert.equal(await dates.count(), 2, 'a new empty row appears after a save');

  await dates.nth(1).fill(local(20));
  await page.locator('[data-exam-kind]').nth(1).selectOption('mock');
  await page.getByRole('button', { name: 'Save dates' }).click();
  await page.getByText('Mock in 20 days').waitFor();
  assert.deepEqual(state.examCalls.at(-1).p_dates, [{ exam_on: local(20), kind: 'mock' }, { exam_on: local(60), kind: 'exam' }], 'soonest first');
  assert.equal(await page.getByText('Exam in 60 days').count(), 0, 'the tile shows only the next date');
  assert.ok(await page.getByText('2 dates set').isVisible());

  await dates.nth(2).fill(local(5));
  await page.locator('[data-exam-kind]').nth(2).selectOption('test');
  await page.getByRole('button', { name: 'Save dates' }).click();
  await page.getByText('Topic test in 5 days').waitFor();
  assert.equal(state.examCalls.at(-1).p_dates.length, 3);

  // The same date twice is refused before it reaches the server.
  const calls = state.examCalls.length;
  await dates.nth(3).fill(local(5));
  await page.getByRole('button', { name: 'Save dates' }).click();
  await page.getByText('only be added once', { exact: false }).waitFor();
  assert.equal(state.examCalls.length, calls);

  await page.getByRole('button', { name: 'Save dates' }).click();
  assert.equal(state.examCalls.length, calls, 'nothing changed, nothing sent');

  // Clearing every box removes the dates.
  for (let index = 0; index < 4; index++) await dates.nth(index).fill('');
  await page.getByRole('button', { name: 'Save dates' }).click();
  await page.locator('[data-exam-status]', { hasText: 'Saved' }).waitFor();
  assert.deepEqual(state.examCalls.at(-1).p_dates, []);
  assert.equal(await page.getByText(/^(Topic test|Mock|Exam) in/).count(), 0);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
});

test('Examki shows a big question\'s last answer, waits for the pupil to read it, then opens it to improve; 75% passes', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchExamkiBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1450, height: 900 } });
  const state = await fixture(context, base, { pilot: true, completion: false, cardIds: ['essay', 'unrelated'] });
  state.failResponse = false; // this test is about the edit flow, not a dropped response
  state.progress.question_attempts = [{
    attempt_id: 'att-old', question_id: 'essay', subject_id: subject, source_type: 'real_past_paper', marks_awarded: 8, max_marks: 20,
    timestamp: '2026-12-01T10:00:00.000Z', answer: 'My first draft of the essay.',
  }];
  const page = await context.newPage();
  await page.clock.install();
  await page.goto(base + '/#/complete/examki/study');

  // 1. The last answer, read-only, with a reading bar and no answer box yet.
  await page.getByRole('heading', { name: 'Read your last answer' }).waitFor();
  assert.ok(await page.getByText('My first draft of the essay.', { exact: true }).isVisible());
  assert.equal(await page.getByRole('textbox').count(), 0, 'nothing to type in while reading');
  assert.equal(await page.getByRole('button', { name: 'Start editing' }).isDisabled(), true);
  assert.equal(await page.getByText(/minute|second/i).count(), 0, 'the reading bar shows no time');
  assert.ok(await page.getByRole('button', { name: 'Skip reading' }).isVisible());

  // 2. After the two minutes the box opens, already holding the last answer.
  await page.clock.fastForward('02:00');
  await page.getByRole('button', { name: 'Start editing' }).waitFor();
  assert.equal(await page.getByRole('button', { name: 'Start editing' }).isDisabled(), false);
  assert.equal(await page.getByRole('button', { name: 'Skip reading' }).count(), 0, 'nothing left to skip');
  await page.getByRole('button', { name: 'Start editing' }).click();
  await page.getByRole('heading', { name: 'Improve your answer' }).waitFor();
  const box = page.getByRole('textbox').first();
  assert.equal(await box.inputValue(), 'My first draft of the essay.');
  await box.fill('My first draft of the essay, now with a clear argument and evidence.');

  // 3. Mark it: 15 out of 20 is 75%, which passes a big question.
  await page.getByRole('button', { name: 'Show mark scheme' }).click();
  await page.getByRole('heading', { name: 'Mark your answer' }).waitFor();
  for (let mark = 0; mark < 15; mark++) await page.getByRole('button', { name: 'One mark more' }).click();
  await page.locator('[data-unaided]').check();
  await page.getByRole('button', { name: 'Save review' }).click();
  await page.getByRole('heading', { name: 'Good' }).waitFor();
  assert.equal(state.writes[0].marks, 15);
  assert.equal(state.writes[0].unaided, true);
  assert.equal(await page.locator('[data-why]').count(), 0);

  // 4. The improved answer is kept on the attempt, so the next round starts from it.
  const examkiAttempts = () => (state.progress.question_attempts || []).filter(entry => entry.origin === 'examki');
  for (let tries = 0; tries < 50 && !examkiAttempts().length; tries++) await page.waitForTimeout(100);
  assert.equal(examkiAttempts()[0].answer, 'My first draft of the essay, now with a clear argument and evidence.');
  assert.equal(examkiAttempts()[0].marks_awarded, 15);

  // 5. A small question has no reading step.
  await page.getByRole('button', { name: 'Next question' }).click();
  await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
  assert.equal(await page.getByRole('heading', { name: 'Read your last answer' }).count(), 0);
});

test('Examki lets a pupil skip reading and 14 out of 20 is Hard, not a pass, and says why', {
  skip: !playwright && 'Playwright is not installed', timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchExamkiBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 1450, height: 900 } });
  const state = await fixture(context, base, { pilot: true, completion: false, cardIds: ['essay'] });
  state.failResponse = false; // this test is about the edit flow, not a dropped response
  state.progress.question_attempts = [{
    attempt_id: 'att-old', question_id: 'essay', subject_id: subject, source_type: 'real_past_paper', marks_awarded: 8, max_marks: 20,
    timestamp: '2026-12-01T10:00:00.000Z', answer: 'An older answer.',
  }];
  const page = await context.newPage();
  await page.goto(base + '/#/complete/examki/study');
  await page.getByRole('heading', { name: 'Read your last answer' }).waitFor();
  await page.getByRole('button', { name: 'Skip reading' }).click();
  await page.getByRole('heading', { name: 'Improve your answer' }).waitFor();
  assert.equal(await page.getByRole('textbox').first().inputValue(), 'An older answer.');
  await page.getByRole('button', { name: 'Show mark scheme' }).click();
  await page.getByRole('heading', { name: 'Mark your answer' }).waitFor();
  for (let mark = 0; mark < 14; mark++) await page.getByRole('button', { name: 'One mark more' }).click();
  await page.locator('[data-unaided]').check();
  await page.getByRole('button', { name: 'Save review' }).click();
  await page.getByRole('heading', { name: 'Hard' }).waitFor();
  assert.ok(await page.getByText('You scored 14 out of 20 on this question. Questions worth 9 marks or more pass at 15.').isVisible());
  assert.ok(await page.getByText('comes back tomorrow', { exact: false }).isVisible());
});

async function expectEventually(check, timeout = 5000) {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    if (check()) return;
    await new Promise(resolve => setTimeout(resolve, 50));
  }
  assert.fail('The expected synthetic state was not saved.');
}

test('Home keeps all six Examki pilot shortcuts in complete rows at each breakpoint', {
  skip: !playwright && 'Playwright is not installed', timeout: 45_000,
}, async () => {
  const { server, base } = await startTestServer();
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  let browser;
  try {
    browser = await playwright[engine].launch(executablePath ? { executablePath } : {});
    const pilot = await browser.newContext({ viewport: { width: 1365, height: 820 } });
    const standard = await browser.newContext({ viewport: { width: 1365, height: 820 } });
    await Promise.all([
      fixture(pilot, base, { pilot: true, completion: true }),
      fixture(standard, base, { pilot: false, completion: false }),
    ]);
    const [page, standardPage] = await Promise.all([pilot.newPage(), standard.newPage()]);
    await Promise.all([page.goto(base), standardPage.goto(base)]);
    const shortcuts = (view) => view.getByRole('navigation', { name: 'Sections', exact: true }).getByRole('link');
    const titles = ['Past papers', 'Practice', 'Flashcards', 'Examki', 'Data Hub', 'My subjects'];
    const layout = (view) => shortcuts(view).evaluateAll((cards) => ({
      tracks: getComputedStyle(cards[0].parentElement).gridTemplateColumns.split(' ').length,
      rows: cards.map((card) => card.offsetTop),
      cardWidths: cards.map(card => card.offsetWidth),
      bounds: cards.map(card => {
        const { left, right } = card.getBoundingClientRect();
        return { left, right };
      }),
      titlesFit: cards.every(card => {
        const title = card.querySelector('h2');
        return title.scrollWidth <= title.clientWidth + 1;
      }),
      titles: cards.map((card) => card.querySelector('h2').textContent),
      width: document.documentElement.scrollWidth,
    }));
    await shortcuts(page).last().waitFor();
    await shortcuts(standardPage).last().waitFor();
    const other = await layout(standardPage);
    assert.equal(other.tracks, 5);
    assert.deepEqual(other.titles, titles.filter((title) => title !== 'Examki'));
    assert.equal(new Set(other.rows).size, 1);
    const breakpoints = [
      [1440, 6], [1365, 6], [1280, 6], [1200, 6],
      [1199, 3], [900, 3], [621, 3], [620, 2], [390, 2], [375, 2], [374, 1], [320, 1],
    ];
    for (const [width, tracks] of breakpoints) {
      await page.setViewportSize({ width, height: 820 });
      // The shared navigation adapts after ResizeObserver and font layout.
      await page.waitForFunction(() => document.documentElement.scrollWidth <= window.innerWidth);
      const result = await layout(page);
      assert.deepEqual(result.titles, titles);
      assert.equal(result.tracks, tracks, `grid tracks at ${width}px`);
      const rows = [...new Set(result.rows)].map(top => result.rows.filter(row => row === top).length);
      assert.deepEqual(rows, Array(titles.length / tracks).fill(tracks), `complete rows at ${width}px`);
      assert.ok(Math.max(...result.cardWidths) - Math.min(...result.cardWidths) <= 1, `equal tracks at ${width}px`);
      assert.ok(result.bounds.every(({ left, right }) => left >= -1 && right <= width + 1), `every card visible at ${width}px`);
      if (tracks === 1) assert.ok(result.titlesFit, `titles fit on narrow screens at ${width}px`);
      assert.ok(result.width <= width, `horizontal overflow at ${width}px: ${result.width}px`);
    }
    if (process.env.PPP_HOME_PREVIEW_DIR) {
      await page.setViewportSize({ width: 1365, height: 760 });
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: `${process.env.PPP_HOME_PREVIEW_DIR}/PPP-home-desktop.png`, clip: { x: 0, y: 0, width: 1365, height: 550 }, animations: 'disabled' });
      await page.setViewportSize({ width: 900, height: 920 });
      await page.screenshot({ path: `${process.env.PPP_HOME_PREVIEW_DIR}/PPP-home-tablet.png`, clip: { x: 0, y: 0, width: 900, height: 835 }, animations: 'disabled' });
    }
  } finally {
    await browser?.close();
    server.kill();
  }
});
