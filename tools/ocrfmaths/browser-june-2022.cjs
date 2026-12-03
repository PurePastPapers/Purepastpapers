// Run with the local site. Set OCR_REGISTERED=1 to replay the registered activation.
const assert = require('node:assert/strict');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { reveal, results, allTopics } = require('../browser-results.cjs');
const activation = require('../../data/imports/ocrfmaths/june-2022/activation.json');

const base = process.env.AUDIT_URL || 'http://127.0.0.1:5173';
const subject = 'OCR_ALEVEL_FMATH_H645';
const idFor = module => 'OCR_H645_2022_JUNE_' + module;
const packFor = module => require('../../data/packs/ocrfmaths/' + idFor(module) + '.json');
const modules = activation.pack_index_add.map(entry => entry.file.split('_').at(-1).replace('.json', ''));

async function pickPaper(page, module, mode) {
  await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode);
  const selector = 'select[data-filter="paper"]';
  await page.locator(selector).first().waitFor({state: 'attached'});
  await allTopics(page);
  await (await reveal(page, selector)).selectOption(idFor(module));
}

async function loaded(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async img => {
    const deadline = Date.now() + 10000;
    while (!(img.complete && img.naturalWidth && img.src.startsWith('blob:'))) {
      if (Date.now() > deadline) throw new Error('Source crop did not load: ' + img.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 80));
    }
  });
}

async function selectMark(box, marks) {
  const button = box.locator('[data-pick="' + marks + '"]');
  if (await button.count()) await button.click();
  else await box.locator('[data-pick-range]').fill(String(marks));
}

(async () => {
  const browser = await chromium.launch({
    headless: true, executablePath: process.env.CHROME_PATH,
  });
  try {
    const page = await browser.newPage({viewport: {width: 1400, height: 1000}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.setDefaultTimeout(18000);
    if (process.env.OCR_REGISTERED !== '1') {
      await page.route('**/data/packs/index.json', async route => {
        const response = await route.fetch();
        const index = await response.json();
        const files = new Set(index.packs.map(pack => pack.file));
        index.packs.push(...activation.pack_index_add.filter(pack => !files.has(pack.file)));
        await route.fulfill({response, json: index});
      });
      await page.route('**/data/reports/index.json', async route => {
        const response = await route.fetch();
        const index = await response.json();
        Object.assign(index.papers, activation.report_index_add);
        await route.fulfill({response, json: index});
      });
      for (const [runtime, source] of Object.entries(activation.report_runtime_copy)) {
        await page.route('**/' + runtime, route => route.fulfill({
          path: path.resolve(__dirname, '../..', source),
          contentType: 'application/json',
        }));
      }
    }
    await page.goto(base);
    await page.evaluate(async subject => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      await api.setEnrolled(subject, true);
      await api.setPreference('moduleRoutes', {
        [subject]: {levels: ['H645'], routes: {H645: 'Y422+Y431'}, extra: {}, showAll: true},
      });
    }, subject);
    for (const module of modules) {
      const id = idFor(module);
      const {papers: [paper], questions} = packFor(module);
      await pickPaper(page, module, 'individual');
      const list = page.locator('.qlist');
      await loaded(list.locator('img[data-math-image*="/' + id + '/"]:visible').first());
      const firstReport = list.locator('[data-report]').first();
      await firstReport.click();
      const feedback = list.locator('.er-sec').first();
      await feedback.waitFor();
      assert.match(await feedback.locator('a[href*="#page="]').first().getAttribute('href'), /^https:\/\/www\.ocr\.org\.uk\//);
      await list.locator('[data-scheme]').first().click();
      await loaded(list.locator('img[data-math-image$="_scheme.webp"]').first());
      await page.goto(base + '/#/paper/' + subject + '/' + id);
      assert.match(await page.locator('.paper-qs__count').textContent(), new RegExp(paper.total_marks + ' of ' + paper.total_marks + ' marks'));
      await page.locator('a[href="' + paper.full_paper_pdf_url + '"]').first().waitFor();
      await page.locator('a[href="' + paper.assessment_resources[0].url + '"]').first().waitFor();
      await page.locator('[data-start="timed"]').click();
      await page.waitForURL(/#\/session\//);
      await page.waitForFunction(count => document.querySelectorAll('[data-answer]').length === count, questions.length);
      await loaded(page.locator('img[data-math-image*="/' + id + '/"]:visible').first());
      console.log(module + ': ' + results(questions) + ' grouped items, report and scoped scheme, timed session with ' + questions.length + ' answers');
    }

    await page.evaluate(async subject => {
      const api = await import('/js/data/api.js');
      await api.setPreference('moduleRoutes', {
        [subject]: {levels: ['H645'], routes: {H645: 'Y422+Y431'}, extra: {}, showAll: false},
      });
    }, subject);
    await pickPaper(page, 'Y431', 'timed_test');
    const filter = page.locator('select[data-filter="paper"]');
    for (const module of ['Y420', 'Y422', 'Y431']) {
      assert.equal(await filter.locator('option[value="' + idFor(module) + '"]').count(), 1);
    }
    assert.equal(await filter.locator('option[value="' + idFor('Y432') + '"]').count(), 0);
    const [first, second] = packFor('Y431').questions.slice(0, 2);
    const [firstId, secondId] = [first.question_id, second.question_id];
    await page.locator('[data-tree-bulk=none]').click();
    for (const id of new Set([...first.primary_spec_points, ...second.primary_spec_points])) {
      await page.locator('[data-tree-search]').fill(id.split('_').at(-1));
      await page.locator('[data-point="' + id + '"]').check();
    }
    await page.locator('[data-topic-coverage=strict]').check();
    await page.locator('.testlist li').filter({hasText: /2 linked parts.*6 marks/s}).waitFor();
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    const group = page.locator('article.qgroup').filter({has: page.locator('[data-answer="' + secondId + '"]')});
    assert.deepEqual(await group.locator('[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer)), [firstId, secondId]);
    await group.locator('[data-answer="' + firstId + '"]').fill('Earlier result');
    await group.locator('[data-answer="' + secondId + '"]').fill('Using the earlier result');
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    await page.locator('[data-markbox="' + firstId + '"]').waitFor();
    for (const box of await page.locator('[data-markbox]').all()) await selectMark(box, 0);
    await selectMark(page.locator('[data-markbox="' + firstId + '"]'), 1);
    await selectMark(page.locator('[data-markbox="' + secondId + '"]'), 3);
    await page.locator('[data-save-results]').click();
    const review = page.locator('.review-card > details').filter({
      has: page.locator('img[data-math-image="' + second.content.mark_scheme_image_url + '"]'),
    });
    await review.locator(':scope > summary').click();
    assert.equal(await review.locator('.review-card__marks').textContent(), '4/6');
    assert.deepEqual(await review.locator('.answer-text').allTextContents(), ['Earlier result', 'Using the earlier result']);
    await loaded(review.locator('img[data-math-image="' + second.content.mark_scheme_image_url + '"]').first());
    assert.deepEqual(errors, []);
    console.log('Route B filter and Y431 Build a Test marking/saved review passed');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
