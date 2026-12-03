/* Browser checks using the same declarative registry entries that integration will merge. */
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { startTestServer } = require('../../tests/helpers/server.mjs');
const { reveal, pickMark } = require('../browser-results.cjs');

const root = resolve(__dirname, '../..');
const read = file => JSON.parse(readFileSync(resolve(root, file), 'utf8'));
const imports = 'data/imports/edexcelpolitics/';
const subject = read(imports + 'catalogue-fragment.json');
const packIndex = read(imports + 'pack-index-fragment.json');
const reports = read(imports + 'reports-index-fragment.json');
const id = subject.subject_id;
const example = 'EDX_9PL0_2025_JUNE_01_Q01B_U01';
const comparisonPaper = 'EDX_9PL0_SAMPLE_3A';

async function waitForImage(locator) {
  await locator.scrollIntoViewIfNeeded();
  await locator.evaluate(el => el.decode());
  assert.ok(await locator.evaluate(el => el.naturalWidth > 0 && el.src.startsWith('blob:')));
}

(async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ headless: true, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
    const page = await browser.newPage({ viewport: { width: 1440, height: 950 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const registered = read('data/subjects.json').some(row => row.subject_id === id);
    if (!registered) {
      await page.route('**/data/subjects.json', route => route.fulfill({ json: [...read('data/subjects.json'), subject] }));
      await page.route('**/data/packs/index.json', route => route.fulfill({ json: {
        packs: [...read('data/packs/index.json').packs, ...packIndex.packs],
      } }));
      await page.route('**/data/reports/index.json', route => route.fulfill({ json: { format: 'examiner-report-index-v1', ...reports } }));
    }
    await page.goto(base);
    await page.evaluate(async subjectId => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subjectId, true);
    }, id);
    await page.goto(base + '/#/practice?subject=' + id + '&mode=individual');
    await page.locator('[data-output] [data-card]').first().waitFor();
    await (await reveal(page, '[data-filter="paper"]')).selectOption('EDX_9PL0_2025_JUNE_01');
    const card = page.locator('[data-card="' + example + '"]');
    await waitForImage(card.locator('.question-selected-part img').first());
    await card.locator('[data-scheme]').first().click();
    await waitForImage(card.locator('.ms img').first());
    await card.getByRole('button', { name: /examiner.s report/i }).first().click();
    await card.locator('.erpanel').getByRole('link', { name: 'Open page 16' }).waitFor();

    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 950 });
      await page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth + 1);
    }

    await page.getByRole('tab', { name: 'Build a test' }).click();
    const covered = page.locator('[data-covered]').first();
    if (await covered.count() && await covered.isChecked()) await covered.uncheck({ force: true });
    await page.getByRole('button', { name: 'Start test' }).waitFor();
    await page.getByRole('button', { name: 'Start test' }).click();
    await page.waitForURL('**/#/session/**');
    await waitForImage(page.locator('.question-selected-part img').first());
    const field = page.locator('textarea').first();
    await field.fill('Politics browser smoke test answer');
    await page.locator('[data-finish]:visible').first().click();
    const finishDialog = page.getByRole('dialog');
    if (await finishDialog.isVisible()) await finishDialog.getByRole('button', { name: /finish|continue/i }).last().click();
    await page.locator('[data-save-results]').waitFor();
    await waitForImage(page.locator('.markcard .ms img').first());
    await pickMark(page, 0);
    await page.locator('[data-save-results]').click();
    if (await finishDialog.isVisible()) await finishDialog.getByRole('button', { name: 'Save results', exact: true }).click();
    await page.waitForFunction(() => document.body.innerText.includes('0 out of') || document.body.innerText.match(/0\s*\/\s*(12|24|30|54|60|84)\b/));

    await page.goto(base + '/#/paper/' + id + '/' + comparisonPaper);
    const pdfLink = page.getByRole('link', { name: 'Question paper (PDF)', exact: true });
    await pdfLink.waitFor();
    const response = await page.request.get(new URL(await pdfLink.getAttribute('href'), base).href);
    assert.equal((await response.body()).subarray(0, 5).toString(), '%PDF-');
    await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
    await page.locator('input[name="paper-option-0"]').first().check();
    await page.locator('input[name="paper-option-1"]').nth(0).check();
    await page.locator('input[name="paper-option-1"]').nth(2).check();
    await page.getByRole('button', { name: 'Continue', exact: true }).click();
    await page.waitForURL('**/#/session/**');
    const session = await page.evaluate(async () => {
      const api = await import('/js/data/api.js');
      return api.getSession(location.hash.split('/').at(-1));
    });
    assert.equal(session.total_marks, 84);
    assert.deepEqual(session.question_ids.map(q => q.slice(comparisonPaper.length + 1)), ['Q01A_U01', 'Q02_U01', 'Q03A_U01', 'Q03C_U01']);
    await page.goto(base + '/#/practice?subject=' + id + '&mode=individual');
    await page.locator('[data-output] [data-card]').first().waitFor();
    await (await reveal(page, '[data-filter="paper"]')).selectOption('EDX_9PL0_2024_JUNE_3B');
    const globalEssay = page.locator('[data-card="EDX_9PL0_2024_JUNE_3B_Q03A_U01"]');
    await globalEssay.getByRole('button', { name: /examiner.s report/i }).first().click();
    const report = globalEssay.locator('.erpanel');
    await report.getByText('Question 3(a)(x)', { exact: true }).waitFor();
    assert.equal(await report.getByText('Question 3(a)(y)', { exact: true }).count(), 1);
    assert.equal(await report.getByText('Question 3(b)(x)', { exact: true }).count(), 0);
    const raster = report.locator('img').first();
    await raster.scrollIntoViewIfNeeded();
    await raster.evaluate(img => img.decode());
    assert.ok(await raster.evaluate(img => img.naturalWidth > 0));
    assert.deepEqual(errors, []);
    console.log('9PL0 Individual Questions, report scope, Build a Test marking, split PDF and 84-mark Paper 3A choices passed.');
  } finally {
    await browser?.close();
    server.kill();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
