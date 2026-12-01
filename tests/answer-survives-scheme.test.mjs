import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_32';
const question = paper + '_Q04_U01';
const other = paper + '_Q01_U01';

async function mockAccount(page) {
  await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: 'maths/' + paper + '.json', subject_id: subject }] },
  }));
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: 'qa', email: 'qa@example.test', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      let progress = JSON.parse(localStorage.getItem('qa-progress') || 'null') || { enrolled_subjects: ['${subject}'] };
      let stamp = '2026-11-30T10:00:00Z';
      export function createClient() {
        return {
          auth: {
            async getSession() { return { data: { session: { user } } }; },
            async getUser() { return { data: { user } }; },
            onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; },
          },
          from() {
            let update;
            const query = {
              select() { return query; }, eq() { return query; }, order() { return query; },
              limit() { return query; }, abortSignal() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve) {
                if (update) { progress = update.progress; stamp = update.updated_at; localStorage.setItem('qa-progress', JSON.stringify(progress)); }
                return Promise.resolve({ data: update ? [{ user_id: user.id }] : [] }).then(resolve);
              },
            };
            return query;
          },
          async rpc() { return { data: false }; },
          functions: { async invoke() { return { data: { status: 'unavailable' } }; } },
        };
      }`,
  }));
}

test('a typed answer survives opening the mark scheme and going back', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await mockAccount(page);

    // Practice: Show mark scheme, then Back to question.
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator(`[data-card="${question}"]`);
    await card.waitFor();
    if (!(await card.locator('textarea[data-answer]').isVisible())) await card.locator('[data-open]').click();
    await card.locator('textarea[data-answer]').click();
    await page.keyboard.type('my practice answer');
    await card.getByRole('button', { name: 'Show mark scheme' }).click();
    assert.equal(await card.locator('textarea[data-answer]').inputValue(), 'my practice answer', 'practice: scheme open');
    await card.getByRole('button', { name: 'Back to question' }).click();
    assert.equal(await card.locator('textarea[data-answer]').inputValue(), 'my practice answer', 'practice: back to question');

    // Test runner, mark as you go: Mark scheme, then Go back.
    await page.evaluate(async ({ subject, paper, question, other }) => {
      const { createSession } = await import('/js/data/sessions.js');
      const api = await import('/js/data/api.js');
      const session = createSession({ kind: 'custom_test', subject_id: subject, title: 'Scheme round trip', paper_id: paper,
        question_ids: [question, other], mark_mode: 'each', timer: 'off' });
      await api.saveSession(session, { silent: true });
      location.hash = '#/session/' + session.session_id;
    }, { subject, paper, question, other });
    const box = page.locator(`textarea[data-answer="${question}"]`);
    await box.waitFor();
    await box.click();
    await page.keyboard.type('my test answer');
    await page.locator(`[data-reveal="${question}"]`).click();
    assert.equal(await box.inputValue(), 'my test answer', 'runner: scheme open');
    await page.locator(`[data-unreveal="${question}"]`).click();
    assert.equal(await box.inputValue(), 'my test answer', 'runner: go back');

    // A question done before: an answer typed for a new go survives leaving the page (as when the
    // mark scheme PDF opens and the page reloads), and once marked the next visit starts empty.
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    await card.waitFor();
    await page.evaluate(async ({ question, paper }) => {
      const api = await import('/js/data/api.js');
      await api.saveQuestionMark({ question_id: question, paper_id: paper, marks: 3 }, 1, { reattempt: true, answer: 'first go' });
    }, { question, paper });
    await page.reload();
    await card.waitFor();
    const answer = card.locator('textarea[data-answer]');
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    await answer.fill('');
    await answer.click();
    await page.keyboard.type('second go');
    await card.getByRole('button', { name: 'Show mark scheme' }).click();
    await page.reload();
    await card.waitFor();
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    const back = card.getByRole('button', { name: 'Back to question' });
    if (await back.count()) await back.click();
    assert.equal(await answer.inputValue(), 'second go', 'practice: unsaved answer kept after reload');
    await card.getByRole('button', { name: 'Show mark scheme' }).click();
    await card.locator('[data-nudge="1"]').click();
    await card.locator('[data-nudge="1"]').click();
    await card.getByText('Saved 2/3').waitFor();
    await page.reload();
    await card.waitFor();
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    assert.equal(await answer.inputValue(), '', 'practice: a marked answer is not repeated on the next visit');
    const saved = await page.evaluate(async (question) => (await import('/js/data/api.js')).attemptsFor(question).map((attempt) => attempt.answer), question);
    assert.deepEqual(saved.sort(), ['first go', 'second go']);
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});
