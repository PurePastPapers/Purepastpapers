// Run against a local archive build with a disposable demo profile.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { reveal } = require('./browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://localhost:5173';
const physics = 'OCR_ALEVEL_PHYS_H556';
const biology = 'OCR_ALEVEL_BIO_H420';
const cases = [
  [physics, 'OCR_H556_2018_JUNE_03', 28],
  [physics, 'OCR_H556_2019_JUNE_03', 29],
  [physics, 'OCR_H556_2020_NOVEMBER_03', 27],
  [biology, 'OCR_H420_2017_JUNE_01', 49],
  [biology, 'OCR_H420_2020_NOVEMBER_03', 37],
];
const partial = 'OCR_H420_2018_JUNE_01';

async function choosePaper(page, subject, id, mode) {
  await page.goto(`${base}/#/practice?subject=${subject}&mode=${mode}`);
  await page.locator('select[data-filter="paper"]').first().waitFor({state: 'attached'});
  const filter = await reveal(page, 'select[data-filter="paper"]');
  await filter.selectOption(id);
}

async function loaded(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async img => {
    const deadline = Date.now() + 10000;
    while (!(img.complete && img.naturalWidth && img.src.startsWith('blob:'))) {
      if (Date.now() > deadline) throw new Error('Source crop did not load');
      await new Promise(resolve => setTimeout(resolve, 80));
    }
  });
}

async function selfMark(box, marks) {
  const button = box.locator(`[data-pick="${marks}"]`);
  if (await button.count()) await button.click();
  else await box.locator('[data-pick-range]').fill(String(marks));
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}),
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1360, height: 900 } });
    page.setDefaultTimeout(16000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(base);
    await page.evaluate(async ids => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      for (const id of ids) await api.setEnrolled(id, true);
    }, [physics, biology]);
    for (const [subject, id, count] of cases) {
      await choosePaper(page, subject, id, 'individual');
      const list = page.locator('.qlist');
      await loaded(list.locator(`img[data-math-image*="/${id}/"]`).first());
      await page.goto(`${base}/#/paper/${subject}/${id}`);
      const original = page.locator('a[href$=".pdf"]').first();
      await original.waitFor();
      assert.match(await page.locator('.paper-qs__count').textContent(), count === 49 ? /100 of 100 marks/ : /70 of 70 marks/);
      await page.locator('[data-start="timed"]').click();
      await page.waitForURL(/#\/session\//);
      await page.waitForFunction(count => document.querySelectorAll('[data-answer]').length === count, count);
      await loaded(page.locator(`img[data-math-image*="/${id}/"]`).first());
      console.log(`${id}: Practice crop, original PDF link and timed session with ${count} answers`);
    }

    await choosePaper(page, biology, partial, 'individual');
    await loaded(page.locator(`.qlist img[data-math-image*="/${partial}/"]`).first());
    await page.goto(`${base}/#/paper/${biology}/${partial}`);
    await page.locator('.paper-qs__count').waitFor();
    assert.equal(await page.locator('[data-start="timed"]').count(), 0);

    const id = 'OCR_H556_2020_NOVEMBER_03';
    await choosePaper(page, physics, id, 'timed_test');
    await page.locator('[data-tree-bulk=none]').click();
    for (const point of ['1.1.3', '2.2.1', '6.1.1']) {
      await page.locator('[data-tree-search]').fill(point);
      await page.locator(`[data-point="OCR_H556_${point}"]`).check();
    }
    await page.locator('[data-topic-coverage=strict]').check();
    await page.locator('.testlist li').filter({ hasText: /2 linked parts.*6 marks/s }).waitFor();
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    const [first, second] = ['ii', 'iii'].map(part => `${id}_Q02_b_${part}`);
    const group = page.locator('article.qgroup').filter({ has: page.locator(`[data-answer="${second}"]`) });
    assert.deepEqual(await group.locator('[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer)), [first, second]);
    await loaded(group.locator('img[data-math-image$="Q02_b_ii.webp"]').first());
    assert.ok(await group.locator('a[href$="#page=6"]').count());
    await group.locator(`[data-answer="${first}"]`).fill('Capacitance');
    await group.locator(`[data-answer="${second}"]`).fill('Worst-fit uncertainty');
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    await page.locator(`[data-markbox="${first}"]`).waitFor();
    for (const box of await page.locator('[data-markbox]').all()) await selfMark(box, 0);
    await selfMark(page.locator(`[data-markbox="${first}"]`), 2);
    await selfMark(page.locator(`[data-markbox="${second}"]`), 3);
    await page.locator('[data-save-results]').click();
    const review = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="MS_Q02_b_iii.webp"]')});
    await review.locator(':scope > summary').click();
    assert.equal(await review.locator('.review-card__marks').textContent(), '5/6');
    assert.deepEqual(await review.locator('.answer-text').allTextContents(), ['Capacitance', 'Worst-fit uncertainty']);
    assert.deepEqual(errors, []);
    console.log('Partial Biology remains Practice only. Physics Build a Test preserved graph, marks and saved review.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
