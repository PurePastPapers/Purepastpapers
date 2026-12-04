// Exercised against the normal learner app with the isolated board fragments only.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, pickMark, reveal } = require('../browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://127.0.0.1:5193';
const subject = 'AQA_GCSE_BIOL_8461';
const paper = 'AQA_8461_2025_JUNE_1H';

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
    await api.setPreference('tiers', { ...api.getProgress().preferences.tiers, [id]: 'Higher' });
  }, subject);
  async function practice(mode) {
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode);
    await page.locator('[data-reset-filters]').first().click();
    await allTopics(page);
    const paperFilter = await reveal(page, 'select[data-filter="paper"]');
    await paperFilter.selectOption(paper);
  }

  await practice('individual');
  const rate = page.locator('[data-card="' + paper + '_Q04_2"]');
  await waitForPixels(rate.locator('.question-selected-part img'));
  await waitForPixels(rate.locator('.question-resources img'));
  assert.match(await rate.innerText(), /04\.2 only · 4 marks/);
  await rate.locator('[data-scheme]').click();
  await waitForPixels(rate.locator('.ms img'));
  assert.match(await rate.locator('.ms img').getAttribute('data-math-image'), /Q04_2_scheme\.webp$/);
  await rate.locator('[data-report]').click();
  await rate.locator('[data-er-body] a[href$="#page=8"]').first().waitFor();
  const heart = page.locator('[data-card="' + paper + '_Q05_3"]');
  await waitForPixels(heart.locator('.question-selected-part img'));
  await waitForPixels(heart.locator('.question-resources img'));
  assert.match(await heart.innerText(), /05\.3 only · 2 marks/);
  const exercise = page.locator('[data-card="' + paper + '_Q05_7"]');
  await waitForPixels(exercise.locator('.question-resources img'));
  await exercise.locator('[data-report]').click();
  await exercise.locator('[data-er-body] a[href$="#page=11"]').first().waitFor();
  assert.equal(await page.locator('[data-card^="' + paper + '_Q06_"]').count(), 0);
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.waitForFunction(w => document.documentElement.scrollWidth <= w, width, { timeout: 2500 });
  }
  console.log('Individual Questions: verified source and scheme pixels, exact report links, rate table, heart and exercise graphics, and four viewports');

  await page.goto(base + '/#/paper/' + subject + '/' + paper);
  await page.getByText(/only partly available here \(32 of 100 marks\)/).waitFor();
  assert.equal(await page.locator('[data-start="timed"], [data-start="untimed"]').count(), 0);
  console.log('Paper detail: displays 32 of 100 marks and offers neither full-sitting action');

  await practice('timed_test');
  const minutes = page.locator('[data-minutes-input]');
  await minutes.fill('120');
  await minutes.press('Tab');
  await page.waitForFunction(() => document.querySelectorAll('.testpreview .glance b')[1]?.textContent === '32');
  await page.locator('[data-start-test]').click();
  await page.waitForURL(/#\/session\//);
  const answer = page.locator('[data-answer="' + paper + '_Q05_2"]');
  const id = await answer.getAttribute('data-answer');
  assert.match(id, /^AQA_8461_2025_JUNE_1H_Q\d+_\d+$/);
  const selected = await page.locator('[data-answer]').evaluateAll(inputs => inputs.map(input => input.getAttribute('data-answer')));
  assert(!selected.some(question => question.includes('_Q06_')));
  assert(selected.includes(paper + '_Q05_2'));
  assert(selected.includes(paper + '_Q04_2'));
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
