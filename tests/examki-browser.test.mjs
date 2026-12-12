import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch {}

const subject = 'EXAMKI_SYNTHETIC';
const paper = 'EXAMKI_PAPER';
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
];
const data = new Map([
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Synthetic', level: 'A-Level' }]],
  ['/data/packs/index.json', { packs: [] }],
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
function session() {
  const exp = Math.floor(Date.now() / 1000) + 3600;
  const user = {
    id: authId, aud: 'authenticated', role: 'authenticated', email: 'examki-synthetic@example.test',
    email_confirmed_at: '2026-01-01T00:00:00Z', created_at: '2026-01-01T00:00:00Z',
    app_metadata: { provider: 'email' }, user_metadata: { display_name: 'Synthetic' }, identities: [{ provider: 'email' }],
  };
  return {
    access_token: `${encode({alg:'HS256', typ:'JWT'})}.${encode({sub:authId, aud:'authenticated', role:'authenticated', exp})}.synthetic`,
    refresh_token: 'examki-synthetic-refresh', expires_at: exp, expires_in: 3600, token_type: 'bearer', user,
  };
}

async function fixture(context, base, { pilot, completion }) {
  const auth = session();
  const clock = Date.now();
  const cards = ['anchor', 'unrelated'].map((question_id, index) => ({
    question_id, subject_id: subject, max_marks: 1, revision: 0, due_at: new Date(clock - 2000 + index * 1000).toISOString(),
  }));
  const state = { retention: 75, queueCalls: 0, writes: [], failResponse: true, withheld: new Set(), cards };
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
    if (path.endsWith('/preview_feature_enabled')) return reply(completion);
    if (path.endsWith('/examki_status')) return reply({ enabled: pilot, retention: pilot ? state.retention : null });
    if (path.endsWith('/examki_queue')) {
      state.queueCalls++;
      return pilot ? reply({ retention: state.retention, as_of: new Date(clock).toISOString(),
        cards: [...cards].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at)) }) : reply({}, 404);
    }
    if (path.endsWith('/examki_set_retention')) {
      state.retention = req.postDataJSON().p_retention;
      return reply({ retention: state.retention });
    }
    if (path.endsWith('/examki-review')) {
      const body = req.postDataJSON();
      state.writes.push(body);
      if (state.withheld.has(body.questionId)) return reply({ status: 'unavailable' }, 409);
      if (!reviewed.has(body.requestId)) {
        const card = cards.find(({ question_id }) => question_id === body.questionId);
        const good = body.marks === card.max_marks && body.unaided;
        card.revision++;
        card.due_at = new Date(clock + (good ? 3 : 1) * 60_000).toISOString();
        reviewed.set(body.requestId, { status: 'saved', rating: good ? 'Good' : 'Again', due_at: card.due_at,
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

test('Examki uses the 100% entry, isolates pilot access and grades a released card one question at a time', {
  skip: !playwright && 'Playwright is not installed', timeout: 45_000,
}, async () => {
  const { server, base } = await startTestServer();
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  let browser;
  try {
    browser = await playwright[engine].launch(executablePath ? { executablePath } : {});
    const desktop = await browser.newContext({ viewport: { width: 1280, height: 800 } });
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
      page.goto(`${base}/#/complete`),
      blocked.goto(`${base}/#/complete/examki`),
    ]);
    await road.getByRole('link', { name: 'Examki', exact: true }).press('Enter');
    await road.getByRole('heading', { name: 'Today’s plan' }).waitFor();
    assert.equal(await road.getByRole('heading', { name: 'Answer the question' }).count(), 0, 'the home screen holds no question');
    await road.getByRole('link', { name: 'Start today’s plan' }).press('Enter');
    await road.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.match(road.url(), /#\/complete\/examki\/study$/);
    assert.equal(await road.getByText('Review settings', { exact: true }).count(), 0, 'settings stay on the home screen');
    await blocked.getByRole('heading', { name: 'Page not found' }).waitFor();
    assert.equal(denied.queueCalls, 0, 'a 100% member outside the pilot never loads Examki data');
    await page.getByRole('heading', { name: 'Today’s plan' }).waitFor();
    assert.match(page.url(), /#\/complete\/examki$/);
    assert.equal(await page.locator('[data-completion-tab][href="#/complete"]').count(), 0);
    await page.locator('[data-completion-tab][href="#/complete/examki"]').first().waitFor({ state: 'attached' });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));

    await page.getByText('Review settings', { exact: true }).click();
    const slider = page.getByRole('slider', { name: /Target retention/ });
    assert.deepEqual([await slider.getAttribute('min'), await slider.getAttribute('max'), await slider.inputValue()], ['60', '90', '75']);
    await slider.press('End');
    await page.getByRole('button', { name: 'Save setting' }).click();
    await page.getByText('Saved', { exact: true }).waitFor();
    assert.equal(state.retention, 90);

    await page.getByRole('link', { name: 'Start today’s plan' }).click();
    await page.getByRole('heading', { name: 'Answer the question' }).waitFor();
    assert.ok(await page.getByText('Use your answer to part (a).', { exact: true }).isVisible());
    assert.ok(await page.getByText('Find the starting value.', { exact: true }).isVisible());
    assert.equal(await page.getByText('An unrelated option.').count(), 0);
    assert.equal(await page.getByText('Hidden topic clue').count(), 0);
    assert.equal(await page.getByText('Official grading').count(), 0);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));


    await page.getByRole('textbox').first().fill('My workings');
    await page.getByRole('button', { name: 'Show mark scheme' }).press('Enter');
    await page.getByRole('heading', { name: 'Mark your answer' }).waitFor();
    assert.ok(await page.getByText('Official grading for (b)').isVisible());
    assert.ok(await page.getByText('My workings', { exact: true }).isVisible());
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    assert.ok(await page.getByText('Award marks for every part, including zero if needed.').isVisible());
    await page.getByRole('radio', { name: '0 out of 1' }).first().press('Enter');
    await page.getByRole('radio', { name: '1 out of 1' }).last().press('Enter');
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByText('Could not save this review. Try again.').waitFor();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByRole('heading', { name: 'Again' }).waitFor();
    assert.deepEqual(state.writes[0], state.writes[1], 'an uncertain response retries the same grading request');
    assert.equal(state.writes[0].marks, 1, 'only the enrolled anchor receives an Examki grade');
    assert.equal(state.writes[0].unaided, false, 'a missed required prerequisite keeps the linked review at Again');

    await page.getByText('Specification points').click();
    assert.ok(await page.getByText('P1 Hidden topic clue').isVisible());
    await page.getByRole('button', { name: 'Next question' }).press('Enter');
    await page.getByText('An unrelated option.', { exact: true }).waitFor();
    assert.equal(await page.getByText('Use your answer to part (a).').count(), 0);
    await page.getByRole('button', { name: 'Show mark scheme' }).press('Enter');
    await page.getByRole('radio', { name: '1 out of 1' }).press('Enter');
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Save review' }).press('Enter');
    await page.getByRole('heading', { name: 'Good' }).waitFor();
    assert.equal(state.writes.at(-1).unaided, true);
    await page.getByRole('button', { name: 'Next question' }).press('Enter');
    await page.getByRole('heading', { name: 'You’re caught up' }).waitFor();
    assert.ok(await page.getByText('Next review', { exact: false }).isVisible());
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('a withheld review leaves the open card and continues with an available question', {
  skip: !playwright && 'Playwright is not installed', timeout: 30_000,
}, async () => {
  const { server, base } = await startTestServer();
  const engine = process.env.PPP_EXAMKI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
  const executablePath = process.env.PPP_EXAMKI_EXECUTABLE
    || (engine === 'chromium' ? process.env.PPP_CHROMIUM_EXECUTABLE : undefined);
  let browser;
  try {
    browser = await playwright[engine].launch(executablePath ? { executablePath } : {});
    const context = await browser.newContext();
    const state = await fixture(context, base, { pilot: true, completion: true });
    const page = await context.newPage();
    await page.goto(`${base}/#/complete/examki/study?subject=${subject}`);
    await page.getByText('Use your answer to part (a).', { exact: true }).waitFor();
    state.withheld.add('anchor');
    state.failResponse = false;
    await page.getByRole('button', { name: 'Show mark scheme' }).click();
    for (const pick of await page.getByRole('radio', { name: '1 out of 1' }).all()) await pick.click();
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Save review' }).click();
    await page.getByText('This question is currently unavailable and is still in your deck.').waitFor();
    await page.getByText('An unrelated option.', { exact: true }).waitFor();
    assert.equal(await page.getByText('Use your answer to part (a).').count(), 0);
    assert.equal(state.cards.find(card => card.question_id === 'anchor').revision, 0);
    assert.deepEqual(state.writes.map(write => write.questionId), ['anchor']);

    await page.getByRole('button', { name: 'Show mark scheme' }).click();
    await page.getByRole('radio', { name: '1 out of 1' }).click();
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Save review' }).click();
    await page.getByRole('heading', { name: 'Good' }).waitFor();
    assert.deepEqual(state.writes.map(write => write.questionId), ['anchor', 'unrelated']);
  } finally {
    await browser?.close();
    server.kill();
  }
});
