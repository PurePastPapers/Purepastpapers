const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, pickMark, reveal } = require('../browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://127.0.0.1:5194';
const subject = 'AQA_GCSE_BIOL_8461';
const forms = [
  { component: '1F', marks: 84, part: '01_6', partMarks: 2, reportPage: 5 },
  { component: '1H', marks: 85, part: '03_1', partMarks: 6, reportPage: 7 },
  { component: '2F', marks: 20, part: '02_3', partMarks: 3, reportPage: 5 },
  { component: '2H', marks: 22, part: '05_3', partMarks: 6, reportPage: 8 },
];

async function pixels(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async img => {
    const deadline = Date.now() + 10000;
    while (!img.complete || !img.naturalWidth || !img.src.startsWith('blob:')) {
      if (Date.now() >= deadline) throw Error('Official crop did not render');
      await new Promise(resolve => setTimeout(resolve, 75));
    }
  });
}

async function verify(browser, form) {
  const { component, marks, part, partMarks, reportPage } = form;
  const pid = 'AQA_8461_2025_JUNE_' + component;
  const id = pid + '_Q' + part;
  const page = await browser.newPage({ viewport: { width: 1280, height: 930 } });
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', request => request.request().url().startsWith(base + '/')
    ? request.continue() : request.abort());
  await page.goto(base);
  const tier = component.endsWith('F') ? 'Foundation' : 'Higher';
  await page.evaluate(async ({ subject, tier }) => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    const api = await import('/js/data/api.js');
    await api.setEnrolled(subject, true);
    await api.setPreference('tiers', { ...api.getProgress().preferences.tiers, [subject]: tier });
  }, { subject, tier });
  async function practice(mode) {
    await page.goto(`${base}/#/practice?subject=${subject}&mode=${mode}`);
    await page.locator('[data-reset-filters]').first().click();
    await allTopics(page);
    const paperFilter = await reveal(page, 'select[data-filter="paper"]');
    await paperFilter.selectOption(pid);
  }

  await practice('individual');
  const card = page.locator(`[data-card="${id}"]`);
  await pixels(card.locator('.question-selected-part img'));
  await pixels(card.locator('.question-resources img'));
  assert((await card.innerText()).includes(`${part.replace('_', '.')} only · ${partMarks} marks`));
  await card.locator('[data-scheme]').click();
  await pixels(card.locator('.ms img'));
  assert.match(await card.locator('.ms img').getAttribute('data-math-image'), new RegExp(`Q${part}_scheme\\.webp$`));
  await card.locator('[data-report]').click();
  await card.locator(`[data-er-body] a[href$="#page=${reportPage}"]`).first().waitFor();
  if (component === '1H') {
    await page.locator('[data-page="2"]').click();
    const fallback = page.locator(`[data-card="${pid}_Q07_7"]`);
    await fallback.locator('[data-report]').click();
    await fallback.getByText(/comments on the whole question/).waitFor();
    await fallback.locator('[data-er-body] a[href$="#page=13"]').first().waitFor();
  }
  if (component === '2H') {
    const group = page.locator('[data-group]').filter({ has: page.locator(`[data-answer="${pid}_Q03_4"]`) });
    assert.deepEqual(await group.locator('[data-answer]').evaluateAll(fields => fields.map(field => field.dataset.answer)),
      [pid + '_Q03_3', pid + '_Q03_4']);
    await group.getByText('uses your answer to 03.3', { exact: true }).waitFor();
  }
  for (const width of [390, 768]) {
    await page.setViewportSize({ width, height: 930 });
    await page.waitForFunction(value => document.documentElement.scrollWidth <= value, width, { timeout: 3500 });
  }
  await page.setViewportSize({ width: 1280, height: 930 });

  await page.goto(`${base}/#/paper/${subject}/${pid}`);
  await page.getByText(new RegExp(`only partly available here \\(${marks} of 100 marks\\)`)).waitFor();
  assert.equal(await page.locator('[data-start="timed"], [data-start="untimed"]').count(), 0);

  await practice('timed_test');
  const minutes = page.locator('[data-minutes-input]');
  await minutes.fill('120');
  await minutes.press('Tab');
  await page.waitForFunction(expected => Number(document.querySelectorAll('.testpreview .glance b')[1]?.textContent) === expected, marks);
  await page.locator('[data-start-test]').click();
  await page.waitForURL(/#\/session\//);
  const answer = page.locator(`[data-answer="${id}"]`);
  await answer.waitFor({ state: 'attached' });
  const selected = await page.locator('[data-answer]').evaluateAll(fields => fields.map(field => field.dataset.answer));
  assert(selected.includes(id));
  assert.equal(new Set(selected).size, selected.length);
  assert(selected.every(question => question.startsWith(pid + '_Q')));
  if (component === '2H') {
    assert(selected.indexOf(pid + '_Q03_3') >= 0);
    assert(selected.indexOf(pid + '_Q03_4') > selected.indexOf(pid + '_Q03_3'));
  }
  await answer.fill('Local practice answer');
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const box = page.locator(`[data-markbox="${id}"]`);
  const schemeCard = page.locator('.markcard').filter({ has: box });
  await pixels(schemeCard.locator(`img[data-math-image$="Q${part}_scheme.webp"]`));
  for (const field of await page.locator('[data-markbox]').all()) await pickMark(page, 0, field);
  await pickMark(page, 1, box);
  await page.locator('[data-save-results]').click();
  await page.locator('.result-hero__score').waitFor();
  const review = page.locator('.review-card > details').filter({ hasText: 'Local practice answer' }).first();
  await review.locator(':scope > summary').click();
  assert.equal(await review.locator('.answer-text').first().textContent(), 'Local practice answer');
  assert.equal(await review.locator('.review-card__marks').first().textContent(), `1/${partMarks}`);
  assert.deepEqual(errors, []);
  console.log(`${component}: Individual Questions, official report link, ${marks}/100 partial without a sitting, Build a Test and saved self-marking passed`);
  await page.close();
}

(async () => {
  const browser = await chromium.launch({ headless: true, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  try {
    for (const form of forms) await verify(browser, form);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
