import assert from 'node:assert/strict';
import { test } from 'node:test';
import { chromium } from 'playwright';
import { startTestServer } from './helpers/server.mjs';

const subject = 'EDUQAS_GCSE_GEOG_C111QS';
const paper = 'EDUQAS_C111QS_2024_SUMMER_3';
const url = 'https://pastpapers.download.wjec.co.uk/S24/S24-C111U30-1A.pdf';

test('Geography reference material is available in practice and a custom test', { timeout: 90000 }, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(`${base}/#/practice?subject=${subject}&mode=individual`);
  await page.locator('[data-section="fpop-more"] summary').click();
  await page.locator('[data-filter="paper"]').selectOption(paper);
  const card = page.locator('[data-card], [data-group]').filter({ hasText: /2024/ }).first();
  await card.waitFor();
  // Opening a question exposes the paper's resource material.
  const open = card.locator('summary, [data-open]').first();
  await open.click();
  await card.locator(`a[href="${url}"]`).first().waitFor();
  const builder = await browser.newPage();
  builder.on('pageerror', error => errors.push(error.message));
  await builder.goto(`${base}/#/practice?subject=${subject}&mode=timed_test`);
  if (!await builder.locator('[data-filter="paper"]').isVisible()) await builder.getByText('Paper filters', { exact: true }).click();
  await builder.locator('[data-filter="paper"]').selectOption(paper);
  await builder.locator(`a[href="${url}"]`).first().waitFor();
  await builder.locator('[data-start-test]').click();
  await builder.locator(`a[href="${url}"]`).first().waitFor();
  await builder.locator('textarea[data-answer]').first().fill('Local test response');
  await builder.locator('[data-finish]').first().click();
  await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await builder.locator(`a[href="${url}"]`).first().waitFor();
  await builder.locator('[data-markbox]').first().locator('[data-pick="1"], [data-nudge="1"]').first().click();
  await builder.locator('[data-save-results]').click();
  await builder.getByRole('dialog').getByRole('button', { name: 'Save results', exact: true }).click();
  const review = builder.locator('.review-card');
  await review.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await review.locator(`a[href="${url}"]`).first().waitFor();
  assert.deepEqual(errors, []);
});
