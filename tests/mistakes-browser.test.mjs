import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_32';
const questionId = paper + '_Q02_U01';

async function mockAccount(page, { allowed, initial: seeded = null }) {
  await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: 'maths/' + paper + '.json', subject_id: subject }] },
  }));
  const initial = seeded || { enrolled_subjects: [subject], preferences: { mistakesSince: '2020-01-01T00:00:00.000Z' } };
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: 'mistake-qa', email: 'synthetic@reachfree.co.uk', email_confirmed_at: '2026-11-30', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      let progress = JSON.parse(sessionStorage.getItem('fixture-cloud-progress')) || ${JSON.stringify(initial)};
      let stamp = '2026-11-30T10:00:00Z';
      window.previewAsked = [];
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
              select() { return query; }, eq() { return query; }, order() { return query; }, limit() { return query; },
              abortSignal() { return query; }, upsert() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve) {
                if (update) { progress = update.progress; stamp = update.updated_at; sessionStorage.setItem('fixture-cloud-progress', JSON.stringify(progress)); }
                return Promise.resolve({ data: update ? [{ user_id: user.id }] : [] }).then(resolve);
              },
            };
            return query;
          },
          async rpc(name, args) {
            if (name === 'preview_feature_enabled') { window.previewAsked.push(args.p_feature); return { data: ${allowed} && args.p_feature === 'mistakes' }; }
            if (name === 'student_homework_records') return { data: [] };
            return { data: false };
          },
          functions: { async invoke() { return { data: { status: 'unavailable' } }; } },
        };
      }`,
  }));
}

const saved = page => page.evaluate(() => JSON.parse(sessionStorage.getItem('fixture-cloud-progress') || '{}').mistakes || []);

async function markZero(page) {
  await page.goto(page.url().split('#')[0] + '#/practice?subject=' + subject + '&mode=individual');
  const card = page.locator(`[data-card="${questionId}"]`);
  await card.waitFor();
  const answer = card.locator('textarea[data-answer]').first();
  if (!(await answer.isVisible())) await card.locator('[data-open]').click();
  await answer.fill('Synthetic wrong working');
  await card.getByRole('button', { name: /Show mark scheme/ }).click();
  await card.locator('[data-pick-range]').first().evaluate(range => {
    range.value = '1';
    range.dispatchEvent(new Event('input', { bubbles: true }));
    range.dispatchEvent(new Event('change', { bubbles: true }));
  });
  return card;
}

test('a mark under 75% asks what went wrong, cannot be skipped, and shows again until fixed', {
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
    await mockAccount(page, { allowed: true });
    await page.goto(base + '/#/');
    await markZero(page);

    const dialog = page.getByRole('dialog', { name: 'What went wrong?' });
    await dialog.waitFor();
    assert.equal(await dialog.getByRole('button', { name: 'Close' }).count(), 0, 'no close button');
    await page.keyboard.press('Escape');
    await page.mouse.click(5, 5);
    assert.equal(await dialog.isVisible(), true, 'Escape and a click outside do not close it');
    await dialog.getByRole('button', { name: 'Save' }).click();
    await dialog.getByText('Write a few words about what went wrong.').waitFor();
    await dialog.getByRole('textbox').fill('Synthetic: forgot to square the speed');
    await dialog.getByRole('checkbox').check();
    await dialog.getByRole('button', { name: 'Save' }).click();
    await dialog.waitFor({ state: 'detached' });
    await page.waitForFunction(() => (JSON.parse(sessionStorage.getItem('fixture-cloud-progress') || '{}').mistakes || []).some(entry => entry.status === 'open'));
    let log = await saved(page);
    assert.equal(log.length, 1);
    assert.equal(log[0].question_id, questionId);
    assert.equal(log[0].wider, true);
    assert.equal(log[0].marks_awarded, 1);

    // Next attempt at the same question shows the mistake.
    await page.reload();
    const card = page.locator(`[data-card="${questionId}"]`);
    await card.waitFor();
    if (!(await card.locator('textarea[data-answer]').first().isVisible())) await card.locator('[data-open]').click();
    const panel = card.locator('.mistake-panel');
    await panel.getByText('Synthetic: forgot to square the speed').waitFor();
    await panel.getByRole('button', { name: 'Made it again' }).click();
    await panel.getByText('made again 1 time').waitFor();

    // The Data Hub lists it under Open, and fixing it moves it to Fixed.
    await page.goto(base + '/#/hub?tab=mistakes');
    const tab = page.locator('[data-mistakes-tab]');
    await tab.getByText('Synthetic: forgot to square the speed').waitFor();
    await tab.getByText(/0 fixed of 1 written/).waitFor();
    await tab.getByRole('button', { name: 'I fixed this' }).click();
    await page.locator('[data-mistakes-tab]').getByText(/1 fixed of 1 written/).waitFor();
    log = await saved(page);
    assert.equal(log[0].status, 'fixed');
    assert.equal(log[0].repeats, 1);
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('accounts not on the preview list never see the mistake log', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    await mockAccount(page, { allowed: false });
    await page.goto(base + '/#/');
    const card = await markZero(page);
    await card.getByText(/Saved 1\/\d/).waitFor();
    await page.waitForTimeout(1000);
    assert.equal(await page.getByRole('dialog', { name: 'What went wrong?' }).count(), 0);
    assert.deepEqual(await saved(page), []);
    await page.goto(base + '/#/hub');
    await page.locator('.hub-tabs, [data-study-summary-link]').first().waitFor({ state: 'attached' });
    assert.equal(await page.getByRole('link', { name: 'Mistakes', exact: true }).count(), 0);
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('the Mistakes tab filters open and fixed mistakes by topic or spec point', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const entry = (id, part, note, status) => ({
      mistake_id: 'mis_' + id, source_id: id, source: 'practice', question_id: paper + part, subject_id: subject, spec_points: [],
      marks_awarded: 0, max_marks: 3, status, note, wider: false, repeats: 0, not_relevant: [],
      created_at: '2026-12-10T10:00:00.000Z', written_at: '2026-12-10T10:00:00.000Z', ...(status === 'fixed' ? { fixed_at: '2026-12-11T10:00:00.000Z' } : {}),
    });
    await mockAccount(page, { allowed: true, initial: {
      enrolled_subjects: [subject], preferences: { mistakesSince: '2020-01-01T00:00:00.000Z' },
      mistakes: [
        entry('k1', '_Q01_U01', 'Synthetic kinematics open', 'open'),   // EDX_MATH_MECH_KIN_7.3
        entry('f1', '_Q02_U01', 'Synthetic forces open', 'open'),       // EDX_MATH_MECH_FORCES_8.4
        entry('k2', '_Q01_U01', 'Synthetic kinematics fixed', 'fixed'),
      ],
    } });
    await page.goto(base + '/#/hub?tab=mistakes');
    const tab = page.locator('[data-mistakes-tab]');
    await tab.getByText('Showing 3 of 3').waitFor();
    const filter = tab.getByLabel('Topic or spec point');
    await filter.selectOption('point:EDX_MATH_MECH_KIN_7.3');
    await tab.getByText('Showing 2 of 3').waitFor();
    assert.equal(await tab.getByText('Synthetic kinematics open').isVisible(), true);
    assert.equal(await tab.getByText('Synthetic kinematics fixed').isVisible(), true);
    assert.equal(await tab.getByText('Synthetic forces open').isVisible(), false);
    await filter.selectOption('point:EDX_MATH_MECH_FORCES_8.4');
    await tab.getByText('Showing 1 of 3').waitFor();
    await tab.getByText('No fixed mistakes for that topic or spec point.').waitFor();
    assert.equal(await tab.getByText('Synthetic forces open').isVisible(), true);
    await filter.selectOption('');
    await tab.getByText('Showing 3 of 3').waitFor();
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});
