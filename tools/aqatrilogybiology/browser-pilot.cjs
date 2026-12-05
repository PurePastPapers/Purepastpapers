const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, pickMark, reveal } = require('../browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://127.0.0.1:5195';
const subject = 'AQA_GCSE_COMBSCI_8464';
const forms = [
  { component: 'B1F', marks: 57, part: '04_3', partMarks: 3, reportPage: 11 },
  { component: 'B1H', marks: 41, part: '03_1', partMarks: 1, reportPage: 10 },
  { component: 'B2F', marks: 42, part: '03_2', partMarks: 2, reportPage: 8 },
  { component: 'B2H', marks: 55, part: '03_5', partMarks: 2, reportPage: 11 },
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
  const pid = 'AQA_8464_2025_JUNE_' + component;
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
  assert((await card.innerText()).includes(`${part.replace('_', '.')} only · ${partMarks} ${partMarks === 1 ? 'mark' : 'marks'}`));
  await card.locator('[data-scheme]').click();
  await pixels(card.locator('.ms img'));
  assert.match(await card.locator('.ms img').getAttribute('data-math-image'), new RegExp(`Q${part}_scheme\\.webp$`));
  await card.locator('[data-report]').click();
  await card.locator(`[data-er-body] a[href$="#page=${reportPage}"]`).first().waitFor();
  if (component === 'B1F') {
    const plot = page.locator(`[data-card="${pid}_Q04_5"]`);
    await pixels(plot.locator('.question-selected-part img'));
    assert.match(await plot.getByRole('link', { name: /original graph grid/ }).getAttribute('href'), /#page=24$/);
    const fallback = page.locator(`[data-card="${pid}_Q04_6"]`);
    await fallback.locator('[data-report]').click();
    await fallback.getByText(/comments on the whole question/).waitFor();
    await fallback.locator('[data-er-body] a[href$="#page=11"]').first().waitFor();
  }
  if (component === 'B2F') {
    const group = page.locator('[data-group]').filter({ has: page.locator(`[data-answer="${pid}_Q03_6"]`) });
    await group.getByText('uses your answer to 03.5', { exact: true }).waitFor();
    assert.deepEqual(await group.locator('[data-answer]').evaluateAll(fields => fields.map(field => field.dataset.answer)),
      [pid + '_Q03_5', pid + '_Q03_6']);
  }
  for (const width of [390, 768]) {
    await page.setViewportSize({ width, height: 930 });
    await page.waitForFunction(value => document.documentElement.scrollWidth <= value, width, { timeout: 3500 });
  }
  await page.setViewportSize({ width: 1280, height: 930 });

  await page.goto(`${base}/#/paper/${subject}/${pid}`);
  await page.getByText(new RegExp(`only partly available here \\(${marks} of 70 marks\\)`)).waitFor();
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
  if (component === 'B2F') {
    assert(selected.indexOf(pid + '_Q03_5') >= 0);
    assert(selected.indexOf(pid + '_Q03_6') > selected.indexOf(pid + '_Q03_5'));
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
  console.log(`${component}: Individual Questions, official report link, ${marks}/70 partial without a sitting, Build a Test and saved self-marking passed`);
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
