// Exercised against the normal learner app with the isolated board fragments only.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, pickMark, reveal } = require('../browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://127.0.0.1:5192';
const subject = 'AQA_GCSE_BIOL_8461';
const paper = 'AQA_8461_2025_JUNE_1F';

async function waitForPixels(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async img => {
    const end = Date.now() + 10000;
    while (!img.complete || !img.naturalWidth || !img.src.startsWith('blob:')) {
      if (Date.now() >= end) throw Error('Official crop did not render');
      await new Promise(resolve => setTimeout(resolve, 75));
    }
  });
}

async function check(browser) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 930 } });
  page.setDefaultTimeout(13000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', request => {
    if (request.request().url().startsWith(base + '/')) return request.continue();
    return request.abort();
  });
  await page.goto(base);
  await page.evaluate(async id => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    const api = await import('/js/data/api.js');
    await api.setEnrolled(id, true);
    await api.setPreference('tiers', { ...api.getProgress().preferences.tiers, [id]: 'Foundation' });
  }, subject);
  async function practice(mode) {
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode);
    await page.locator('[data-reset-filters]').first().click();
    await allTopics(page);
    const paperFilter = await reveal(page, 'select[data-filter="paper"]');
    await paperFilter.selectOption(paper);
  }

  await practice('individual');
  const card = page.locator('[data-card="' + paper + '_Q01_6"]');
  await waitForPixels(card.locator('.question-selected-part img'));
  assert.match(await card.innerText(), /01\.6 only · 2 marks/);
  await card.locator('[data-scheme]').click();
  await waitForPixels(card.locator('.ms img'));
  assert.match(await card.locator('.ms img').getAttribute('data-math-image'), /Q01_6_scheme\.webp$/);
  await card.locator('[data-report]').click();
  await card.locator('[data-er-body] a[href$="#page=5"]').first().waitFor();
  const calculation = page.locator('[data-card="' + paper + '_Q02_4"]');
  await waitForPixels(calculation.locator('.question-selected-part img'));
  await waitForPixels(calculation.locator('.question-resources img'));
  assert.match(await calculation.innerText(), /02\.4 only · 3 marks/);
  const measurement = page.locator('[data-card="' + paper + '_Q03_2"]');
  await waitForPixels(measurement.locator('.question-selected-part img'));
  const measurementPdf = measurement.getByRole('link', { name: /print at actual size/ });
  assert.match(await measurementPdf.getAttribute('href'), /#page=12$/);
  const reportFallback = page.locator('[data-card="' + paper + '_Q04_5"]');
  await reportFallback.locator('[data-report]').click();
  const reportBody = reportFallback.locator('[data-er-body]');
  await reportBody.getByText(/comments on the whole question/).waitFor();
  await reportBody.locator('a[href$="#page=7"]').first().waitFor();
  await page.locator('[data-page="2"]').click();
  const plotting = page.locator('[data-card="' + paper + '_Q07_2"]');
  await waitForPixels(plotting.locator('.question-resources img'));
  assert.match(await plotting.getByRole('link', { name: /original graph grid/ }).getAttribute('href'), /#page=31$/);
  assert.equal(await page.locator('[data-card^="' + paper + '_Q05_"]').count(), 0);
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.waitForFunction(w => document.documentElement.scrollWidth <= w, width, { timeout: 2500 });
  }
  console.log('Individual Questions: verified source and scheme pixels, exact report page and Q04 fallback, 02.4 context, measurement and plotting PDFs, and four viewports');

  await practice('timed_test');
  const minutes = page.locator('[data-minutes-input]');
  await minutes.fill('120');
  await minutes.press('Tab');
  await page.waitForFunction(() => document.querySelectorAll('.testpreview .glance b')[1]?.textContent === '84');
  await page.locator('[data-start-test]').click();
  await page.waitForURL(/#\/session\//);
  const answer = page.locator('[data-answer="' + paper + '_Q03_2"]');
  const id = await answer.getAttribute('data-answer');
  assert.match(id, /^AQA_8461_2025_JUNE_1F_Q\d+_\d+$/);
  const selected = await page.locator('[data-answer]').evaluateAll(inputs => inputs.map(input => input.getAttribute('data-answer')));
  assert(!selected.some(question => question.includes('_Q05_')));
  assert(selected.includes(paper + '_Q03_2'));
  assert(selected.includes(paper + '_Q07_2'));
  await answer.fill('Local practice answer');
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const markBox = page.locator('[data-markbox="' + id + '"]');
  const markCard = page.locator('.markcard').filter({ has: markBox });
  await waitForPixels(markCard.locator('img[data-math-image$="_scheme.webp"]').first());
  for (const box of await page.locator('[data-markbox]').all()) await pickMark(page, 0, box);
  await pickMark(page, 1, markBox);
  await page.locator('[data-save-results]').click();
  await page.locator('.result-hero__score').waitFor();
  const review = page.locator('.review-card > details').filter({ hasText: 'Local practice answer' }).first();
  await review.locator(':scope > summary').click();
  assert.equal(await review.locator('.answer-text').first().textContent(), 'Local practice answer');
  assert.match(await review.locator('.review-card__marks').first().textContent(), /^1\/\d+$/);
  assert.deepEqual(errors, []);
  console.log('Build a Test: native runner, official scheme pixels, self-mark and saved review passed');
  await page.close();
}

(async () => {
  const browser = await chromium.launch({ headless: true, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
