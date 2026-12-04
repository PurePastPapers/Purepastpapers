import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { startTestServer } from '../../tests/helpers/server.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const read = path => JSON.parse(readFileSync(new URL(`../../data/${path}`, import.meta.url)));
const { subject, packs, report_entries } = read('imports/aqagcsechem/integration-fragments.json');
const id = subject.subject_id;
const overrides = {
  '/data/subjects.json': [...read('subjects.json'), subject],
  '/data/packs/index.json': { packs: [...read('packs/index.json').packs, ...packs] },
  '/data/reports/index.json': { papers: report_entries },
};
const launch = { headless: true };
if (process.env.PPP_CHROME_MODULE) {
  const runtime = require(resolve(process.env.PPP_CHROME_MODULE));
  launch.executablePath = await runtime.executablePath();
  launch.args = runtime.args;
} else if (process.env.PPP_CHROME_PATH) {
  launch.executablePath = process.env.PPP_CHROME_PATH;
}

const { base, server } = await startTestServer();
let browser;
try {
  browser = await chromium.launch(launch);
  const context = await browser.newContext({ serviceWorkers: 'block' });
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    if (overrides[url.pathname]) return route.fulfill({ json: overrides[url.pathname] });
    return route.continue();
  });
  const page = await context.newPage({ viewport: { width: 1280, height: 900 } });
  page.setDefaultTimeout(12_000);
  await page.goto(base);
  await page.evaluate(async () => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    await (await import('/js/data/api.js')).setEnrolled('EDX_GCSE_CHEM_1CH0', false);
  });
  await page.goto(base + '/#/subjects?level=gcse');
  await page.locator('[data-search]').fill('Chemistry');
  await page.locator('.catalogue-card').filter({ has: page.getByRole('heading', { name: 'Chemistry', exact: true }) }).locator('[data-enrol]').click();
  let dialog = page.locator('dialog[open]');
  await dialog.locator('.board-pick').filter({ hasText: '8462' }).click();
  await dialog.locator('.tier-pick').filter({ hasText: 'Foundation' }).click();
  await dialog.locator('input[name=learned][value=all]').check({ force: true });
  await dialog.getByRole('button', { name: 'Add Chemistry', exact: false }).click();
  await dialog.waitFor({ state: 'hidden' });

  const mode = type => page.goto(`${base}/#/practice?subject=${id}&mode=${type}`);
  await mode('individual');
  const selectedTier = page.locator('[data-tier-bar] [aria-checked="true"]');
  assert.equal(await selectedTier.innerText(), 'Foundation');
  const result = page.locator('[data-output] [role="status"]').first();
  assert.match(await result.innerText(), /\b11\b/);
  const parts = ['1F_Q01_1', '1F_Q01_2', '2F_Q01_2', '2F_Q01_7'];
  let inspected = 0;
  for (const part of parts) {
    const card = page.locator(`[data-card="AQA_8462_2025_JUNE_${part}"]`);
    if (!(await card.count())) continue;
    inspected++;
    const crop = card.locator('.question-selected-part img').first();
    await crop.scrollIntoViewIfNeeded();
    await page.waitForFunction(el => el.complete && el.naturalWidth > 0, await crop.elementHandle());
    assert.equal(await card.getByRole('link', { name: 'Official periodic table (PDF)' }).count(), 1);
    await card.locator('button[data-scheme]').click();
    const scheme = card.locator('.ms img').first();
    await scheme.scrollIntoViewIfNeeded();
    await page.waitForFunction(el => el.complete && el.naturalWidth > 0, await scheme.elementHandle());
    await card.locator('button[data-report]').click();
    const report = card.locator('[data-er-body] a[href*="#page="]').first();
    assert.match(await report.getAttribute('href'), /#page=[34]$/);
  }
  assert(inspected >= 2);
  await page.locator('[data-practice-tier="Higher"]').click();
  assert.equal(await selectedTier.innerText(), 'Higher');
  assert.match(await result.innerText(), /\b13\b/);
  console.log('Individual Questions: Foundation 11, Higher 13, official crops, insert and report page links');

  await mode('timed_test');
  await page.locator('[data-practice-tier="Foundation"]').click();
  assert.equal(await selectedTier.innerText(), 'Foundation');
  const testPapers = await page.locator('select[data-filter="paper"] option').allTextContents();
  assert.equal(testPapers.length, 3);
  assert(testPapers.slice(1).every(title => title.includes('Foundation')));
  await page.locator('[data-start-test]').click();
  await page.waitForURL('**/#/session/**');
  await page.locator('button[data-finish]').first().click();
  dialog = page.locator('dialog[open]');
  await dialog.getByRole('button', { name: 'Finish', exact: true }).click();
  await page.locator('[data-markbox] [data-pick="0"]').first().click();
  const testScheme = page.locator('.ms img').first();
  await testScheme.scrollIntoViewIfNeeded();
  await page.waitForFunction(el => el.complete && el.naturalWidth > 0, await testScheme.elementHandle());
  await page.locator('[data-save-results]').click();
  dialog = page.locator('dialog[open]');
  await dialog.getByRole('button', { name: 'Save results', exact: true }).click();
  await page.waitForFunction(() => !document.querySelector('[data-save-results]'));
  const review = page.locator('.review-card');
  await review.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await review.locator('summary').first().click();
  const reviewScheme = review.locator('.ms img, img[alt*="Mark scheme"]').first();
  await reviewScheme.scrollIntoViewIfNeeded();
  await page.waitForFunction(el => el.complete && el.naturalWidth > 0, await reviewScheme.elementHandle());
  console.log('Build a Test: matching Foundation sources, test start, self-marking and local results');

  await page.goto(`${base}/#/paper/${id}/AQA_8462_2025_JUNE_2F`);
  await page.getByText(/partly available here.*10 of 100 marks/).waitFor();
  assert.equal(await page.locator('button[data-start]').count(), 0);
  console.log('Past Papers: partial coverage disclosed');
} finally {
  await browser?.close();
  server.kill();
}
