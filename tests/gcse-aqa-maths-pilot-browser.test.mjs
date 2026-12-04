import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* optional local browser */ }

const subjectId = 'AQA_GCSE_MATH_8300';

test('AQA GCSE Maths requires an explicit tier when browsing and adding the subject', {
  skip: !chromium,
  timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const errors = [];
  async function isolatedPage() {
    const page = await browser.newPage({ serviceWorkers: 'block' });
    await page.route('**/*', route => new URL(route.request().url()).origin === base ? route.continue() : route.abort());
    page.on('pageerror', error => errors.push(error.message));
    return page;
  }
  const searchMaths = page => page.getByRole('searchbox', { name: 'Search subjects' }).fill('Mathematics');

  const guest = await isolatedPage();
  await guest.goto(base + '/#/subjects?level=gcse&browse=1&mode=individual');
  await searchMaths(guest);
  const cards = guest.locator('.catalogue-card');
  await cards.filter({ hasText: 'Edexcel · 1MA1' }).getByRole('link', { name: 'Find questions' }).waitFor();
  await cards.filter({ hasText: 'AQA · 8300' }).getByRole('link', { name: 'Find questions' }).click();
  const picker = guest.locator('[data-tier-prompt]');
  await picker.getByRole('button', { name: 'Foundation', exact: true }).click();
  await guest.waitForFunction(() => document.querySelectorAll('[data-card]').length === 7);
  await guest.goto(base + '/#/practice?subject=' + subjectId + '&mode=individual&tier=Higher');
  await guest.waitForFunction(() => document.querySelectorAll('[data-card]').length === 3);

  await guest.evaluate(async () => (await import('/js/data/demo.js')).enterDemoAccount());
  await guest.goto(base + '/#/practice?subject=' + subjectId + '&mode=timed_test&tier=Higher');
  await guest.locator('[data-start-test]').click();
  await guest.locator('[data-finish]').first().click();
  await guest.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await guest.getByRole('heading', { name: 'Mark your answers' }).waitFor();
  const marks = guest.locator('[data-markbox]');
  const ids = await marks.evaluateAll(nodes => nodes.map(node => node.dataset.markbox));
  assert.equal(ids.length, 3);
  for (const id of ids) {
    const row = guest.locator('[data-markbox="' + id + '"]');
    if (await row.locator('[data-markpick][data-max="3"]').count()) {
      const slider = row.getByRole('slider');
      await slider.focus();
      await slider.press('ArrowRight');
      assert.equal(await row.locator('input[data-marks]').inputValue(), '1');
    } else {
      await row.getByRole('radio', { name: /^0 out of / }).click();
      assert.equal(await row.locator('input[data-marks]').inputValue(), '0');
    }
  }
  await guest.locator('[data-save-results]').click();
  await guest.locator('.review-card').first().waitFor();
  await guest.reload();
  await guest.locator('.review-card').first().waitFor();
  await guest.close();

  const pupil = await isolatedPage();
  await pupil.goto(base);
  await pupil.evaluate(async () => (await import('/js/data/demo.js')).enterDemoAccount());
  await pupil.goto(base + '/#/subjects?level=gcse');
  await searchMaths(pupil);
  const family = pupil.locator('.catalogue-card').filter({ has: pupil.getByRole('heading', { name: 'Mathematics', exact: true }) });
  await family.getByRole('button', { name: /Add subject/ }).click();
  const dialog = pupil.getByRole('dialog');
  await dialog.locator('.board-pick').filter({ hasText: 'AQA 8300' }).click();
  const tier = dialog.getByRole('radiogroup', { name: 'Tier' });
  await tier.waitFor();
  assert.equal(await tier.getAttribute('aria-required'), 'true');
  assert.equal(await tier.locator('input:checked').count(), 0);
  await dialog.getByRole('button', { name: 'Add Mathematics' }).click();
  await dialog.getByText('Choose Foundation or Higher for this subject.', { exact: true }).waitFor();
  await tier.locator('label').filter({ hasText: 'Foundation' }).click();
  await dialog.getByText('Skip for now', { exact: true }).click();
  await dialog.getByRole('button', { name: 'Add Mathematics' }).click();
  const edit = pupil.locator('[data-edit="' + subjectId + '"]');
  await edit.click();
  await dialog.locator('input[name="tier"][value="Foundation"]:checked').waitFor();
  await dialog.getByRole('radiogroup', { name: 'Tier' }).locator('label').filter({ hasText: 'Higher' }).click();
  await dialog.getByRole('button', { name: 'Save', exact: true }).click();
  await pupil.waitForFunction(async id =>
    (await import('/js/data/api.js')).getProgress().preferences.tiers[id] === 'Higher', subjectId);
  await pupil.reload();
  await edit.click();
  await dialog.locator('input[name="tier"][value="Higher"]:checked').waitFor();
  assert.deepEqual(errors, []);
});
