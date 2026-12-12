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

test('right-sided questions toggle in Account Settings swaps side-by-side question and answer columns on desktop while keeping phones stacked', {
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

    // 1. Account Settings: toggle exists, defaults to off, persists across reloads.
    await page.goto(base + '/#/account');
    const toggle = page.locator('input[data-display="right-questions"]');
    await toggle.waitFor();
    assert.equal(await toggle.isChecked(), false, 'right-sided questions defaults to off');
    assert.equal(await page.evaluate(() => document.documentElement.hasAttribute('data-right-questions')), false);

    // 2. Practice on desktop with setting OFF: question on left, answer on right.
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator(`[data-card="${question}"]`);
    await card.waitFor();
    if (!(await card.locator('textarea[data-answer]').isVisible())) await card.locator('[data-open]').click();
    await card.locator('.qsplit').evaluate(el => { el.dataset.qlayout = 'beside'; });
    const mainOff = await card.locator('.qsplit__main').boundingBox();
    const sideOff = await card.locator('.qsplit__side').boundingBox();
    assert.ok(mainOff && sideOff, 'practice boxes visible when off');
    assert.ok(mainOff.x < sideOff.x, `expected question left of answer when off (${mainOff.x} < ${sideOff.x})`);

    // 3. Turn ON in Account Settings and reload to confirm pre-paint persistence.
    await page.goto(base + '/#/account');
    await page.locator('label.switch:has(input[data-display="right-questions"])').click();
    assert.equal(await page.locator('input[data-display="right-questions"]').isChecked(), true);
    assert.equal(await page.evaluate(() => localStorage.getItem('onspec:right-questions')), '1');
    assert.equal(await page.evaluate(() => document.documentElement.hasAttribute('data-right-questions')), true);

    await page.reload();
    await page.locator('input[data-display="right-questions"]').waitFor();
    assert.equal(await page.locator('input[data-display="right-questions"]').isChecked(), true, 'persisted after reload');
    assert.equal(await page.evaluate(() => document.documentElement.hasAttribute('data-right-questions')), true, 'attribute stamped before paint');

    // 4. Practice on desktop with setting ON: answer on left, question on right.
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const cardOn = page.locator(`[data-card="${question}"]`);
    await cardOn.waitFor();
    if (!(await cardOn.locator('textarea[data-answer]').isVisible())) await cardOn.locator('[data-open]').click();
    await cardOn.locator('.qsplit').evaluate(el => { el.dataset.qlayout = 'beside'; });
    const mainOn = await cardOn.locator('.qsplit__main').boundingBox();
    const sideOn = await cardOn.locator('.qsplit__side').boundingBox();
    assert.ok(mainOn && sideOn, 'practice boxes visible when on');
    assert.ok(sideOn.x < mainOn.x, `expected answer left of question when on (${sideOn.x} < ${mainOn.x})`);

    // 5. Timed/practice session on desktop with setting ON: answer on left, question on right.
    await page.evaluate(async ({ subject, paper, question, other }) => {
      const { createSession } = await import('/js/data/sessions.js');
      const api = await import('/js/data/api.js');
      const session = createSession({
        kind: 'custom_test', subject_id: subject, title: 'Right-sided check', paper_id: paper,
        question_ids: [question, other], mark_mode: 'each', timer: 'off',
      });
      await api.saveSession(session, { silent: true });
      location.hash = '#/session/' + session.session_id;
    }, { subject, paper, question, other });
    await page.locator('.runner__grid .qview').waitFor();
    await page.locator('.runner__grid').evaluate(el => { el.dataset.qlayout = 'beside'; });
    const qOn = await page.locator('.runner__grid .qview').boundingBox();
    const ansOn = await page.locator('.runner__grid .runner__side').boundingBox();
    assert.ok(qOn && ansOn, 'session boxes visible when on');
    assert.ok(ansOn.x < qOn.x, `expected session answer left of question when on (${ansOn.x} < ${qOn.x})`);

    // 6. Phone viewport (390px) with setting ON: question stays stacked above answer.
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.runner__grid').evaluate(el => { el.dataset.qlayout = 'below'; });
    const qPhone = await page.locator('.runner__grid .qview').boundingBox();
    const ansPhone = await page.locator('.runner__grid .runner__side').boundingBox();
    assert.ok(qPhone && ansPhone, 'session boxes visible on phone');
    assert.ok(qPhone.y < ansPhone.y, `expected question above answer on phone (${qPhone.y} < ${ansPhone.y})`);

    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});
