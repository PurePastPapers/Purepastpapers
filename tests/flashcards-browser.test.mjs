// Browser regressions for Flashcards (#/flashcards): home deck list, studying a card,
// revealing the answer, submitting an FSRS rating and reaching "All caught up"
// across desktop and 390px phone viewports.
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
const userId = '66666666-6666-4666-8666-666666666666';
const subjectId = 'EDX_ALEVEL_MATH_9MA0';
const deckId = '11111111-2222-4333-8444-555555555555';
const cardId = 'aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee';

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

async function openFlashcardsPage(mobile) {
  const viewport = mobile ? { width: 390, height: 844 } : { width: 1280, height: 800 };
  const page = await browser.newPage(mobile ? { viewport, isMobile: true, hasTouch: true } : { viewport });
  const errors = [];
  const reviewPayloads = [];
  let reviewed = false;
  page.on('pageerror', (error) => errors.push(error.message));

  const now = Math.floor(Date.now() / 1000);
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode({ sub: userId, aud: 'authenticated', role: 'authenticated', iat: now, exp: now + 3600 })}.synthetic`;
  const user = {
    id: userId,
    aud: 'authenticated',
    role: 'authenticated',
    email: 'learner@example.test',
    created_at: '2026-01-01T00:00:00Z',
    identities: [{ provider: 'email' }],
    user_metadata: { display_name: 'Sam', privacy_version: PRIVACY_POLICY_VERSION },
  };
  const session = { user, access_token: jwt, refresh_token: 'fixture-refresh', token_type: 'bearer', expires_at: now + 3600 };

  await page.addInitScript(({ key, session }) => {
    localStorage.setItem('ppp:welcome-seen', '1');
    localStorage.setItem(key, JSON.stringify(session));
  }, { key: sessionKey, session });

  const nowIso = new Date().toISOString();
  const laterIso = new Date(Date.now() + 3 * 86400000).toISOString();

  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin === base) return route.continue();
    if (url.origin !== supabase.origin) return route.abort();
    const headers = {
      'access-control-allow-origin': '*',
      'access-control-allow-headers': '*',
      'access-control-allow-methods': 'GET,POST,PATCH,DELETE,OPTIONS',
    };
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    const json = (body) => route.fulfill({ headers, contentType: 'application/json', body: JSON.stringify(body) });

    if (url.pathname === '/auth/v1/user') return json(user);
    if (url.pathname === '/rest/v1/privacy_acceptances') return json([{ policy_version: PRIVACY_POLICY_VERSION }]);
    if (url.pathname === '/rest/v1/user_progress') return json([{ progress: { enrolled_subjects: [subjectId] }, updated_at: nowIso }]);
    if (url.pathname === '/rest/v1/rpc/is_site_owner') return json(false);
    if (url.pathname === '/rest/v1/rpc/teacher_status') return json({ is_teacher: false });
    if (url.pathname === '/rest/v1/rpc/teacher_my_classes') return json([]);
    if (url.pathname === '/rest/v1/rpc/preview_feature') return json(false);
    if (url.pathname === '/rest/v1/rpc/notifications_summary') return json({ unread: 0 });
    if (url.pathname === '/rest/v1/rpc/notifications_list') return json([]);
    if (url.pathname === '/rest/v1/rpc/notification_prefs') return json({});

    if (url.pathname === '/rest/v1/rpc/flashcard_open_decks' || url.pathname === '/rest/v1/rpc/flashcard_list_decks') {
      return json([{
        id: deckId,
        title: 'Differentiation rules',
        parent_id: null,
        catalogue_id: null,
        subject_id: subjectId,
        card_count: 2,
        studied_count: reviewed ? 2 : 1,
        known_count: reviewed ? 2 : 1,
        due_count: reviewed ? 0 : 1,
        new_count: 0,
        learning_count: 0,
        new_limit: 20,
        new_today: 0,
        retention: 0.9,
      }]);
    }
    if (url.pathname === '/rest/v1/rpc/flashcard_list_catalogue') {
      return json({
        schoolEligible: true,
        entries: [{
          id: 'EDX_ALEVEL_MATH_9MA0_FORMULAE',
          subject_id: subjectId,
          exam_board: 'Edexcel',
          qualification: 'A-Level',
          deck_type: 'atomic',
          status: 'published',
          card_count: 40,
        }],
      });
    }
    if (url.pathname === '/rest/v1/rpc/flashcard_study_queue') {
      return json({
        cards: reviewed ? [] : [{
          id: cardId,
          note_id: 'note-1',
          deck_id: deckId,
          variant: 'forward',
          type: 'basic',
          front: 'What is the derivative of sin(x)?',
          back: 'cos(x)',
          tags: [],
          revision: 1,
          state: 'review',
          due_at: nowIso,
        }],
        nextDue: reviewed ? laterIso : null,
        serverNow: nowIso,
        newToday: 0,
        newLimit: 20,
        newWaiting: 0,
        newLimitReached: false,
      });
    }
    if (url.pathname === '/functions/v1/flashcard-review') {
      const payload = route.request().postDataJSON();
      reviewPayloads.push(payload);
      reviewed = true;
      return json({ status: 'saved', nextDue: laterIso, card: { id: cardId, state: 'review' } });
    }
    return route.abort();
  });

  return { page, errors, reviewPayloads };
}

for (const mobile of [false, true]) {
  const label = mobile ? '390px phone' : 'desktop';
  test(`Flashcards home lists decks, studies a card and saves an FSRS review (${label})`, {
    skip,
    timeout: 45_000,
  }, async () => {
    const { page, errors, reviewPayloads } = await openFlashcardsPage(mobile);
    try {
      await page.goto(`${base}/#/flashcards`);
      await page.getByRole('heading', { name: 'Differentiation rules' }).waitFor();

      const homeOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(homeOverflow <= 2, `no horizontal overflow on Flashcards home (${homeOverflow}px)`);

      // Start studying the deck.
      await page.locator(`button.btn[data-action="study"][data-id="${deckId}"]`).first().click();
      await page.getByText('What is the derivative of sin(x)?').waitFor();
      assert.equal(await page.getByText('cos(x)').count(), 0, 'answer stays hidden before Show answer');

      // Reveal the answer and rate Good (grade 3).
      await page.locator('[data-action="show-answer"]').click();
      await page.getByText('cos(x)').waitFor();
      await page.locator('[data-action="grade"][data-grade="3"]').click();

      // Reaches "All caught up" and records the review payload.
      await page.locator('[data-study-end]').waitFor();
      assert.match(await page.locator('[data-study-end]').textContent(), /All caught up/);
      assert.equal(reviewPayloads.length, 1);
      assert.equal(reviewPayloads[0].cardId, cardId);
      assert.equal(reviewPayloads[0].grade, 3);

      const studyOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(studyOverflow <= 2, `no horizontal overflow on Flashcards study (${studyOverflow}px)`);

      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  });
}
