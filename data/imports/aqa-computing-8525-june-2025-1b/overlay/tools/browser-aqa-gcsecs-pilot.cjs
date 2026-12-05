// Exercise the real learner routes with the isolated AQA 8525 registration fragment.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {allTopics, reveal, pickMark} = require('./browser-results.cjs');
const base = process.env.AUDIT_URL || 'http://localhost:5317';
const origin = new URL(base).origin;
const read = name => JSON.parse(readFileSync(path.join(__dirname, '..', 'data', name), 'utf8'));
const {subject, pack, report} = read('imports/aqagcsecs/pilot-registration.json');
const booklet = read('packs/' + pack.file);
const [paper] = booklet.papers;
const languagePart = paper.paper_id + '_Q02_P2';

async function loaded(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async element => {
    const deadline = Date.now() + 10000;
    while (!element.complete || !element.naturalWidth || !element.src.startsWith('blob:')) {
      if (Date.now() >= deadline) throw Error('Source crop failed to render: ' + element.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 75));
    }
  });
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {}),
  });
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 1000}});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin !== origin) return route.abort();
      if (url.pathname === '/data/subjects.json') return route.fulfill({json: [...read('subjects.json'), subject]});
      if (url.pathname === '/data/reports/index.json') return route.fulfill({json: {papers: report}});
      if (url.pathname === '/data/packs/index.json') {
        const index = read('packs/index.json');
        return route.fulfill({json: {...index, packs: [...index.packs, pack]}});
      }
      return route.continue();
    });
    await page.goto(base);
    await page.evaluate(async id => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(id, true);
    }, subject.subject_id);

    await page.goto(base + '/#/practice?subject=' + subject.subject_id + '&mode=individual');
    await page.locator('[data-reset-filters]').first().waitFor();
    await page.locator('[data-reset-filters]').first().click();
    await allTopics(page);
    await (await reveal(page, 'select[data-filter="paper"]')).selectOption(paper.paper_id);
    const resultCount = page.locator('[data-output] [role="status"]').first();
    assert.match(await resultCount.textContent(), /37 questions/);
    const contextPart = page.locator('[data-card="' + paper.paper_id + '_Q02_P1"]');
    await loaded(contextPart.locator('img[data-math-image$="Q02_stem.webp"]'));
    await loaded(contextPart.locator('.question-selected-part img'));
    await contextPart.locator('[data-scheme]').click();
    await loaded(contextPart.locator('.ms img'));
    assert.equal(await contextPart.locator('.ms img').getAttribute('data-math-image'),
      'assets/aqagcsecs/' + paper.paper_id + '/Q02_P1_scheme.webp');
    await contextPart.locator('[data-report]').click();
    await contextPart.locator('[data-er-body] a[href="' + paper.examiner_report_url + '#page=4"]').first().waitFor();
    const tracedPart = page.locator('[data-card="' + paper.paper_id + '_Q01_P4"]');
    await tracedPart.locator('[data-report]').click();
    const traceReportSource = tracedPart.locator('[data-er-body] .erpanel__src a');
    await traceReportSource.waitFor();
    assert.equal(await traceReportSource.getAttribute('href'), paper.examiner_report_url + '#page=4');
    await page.locator('[data-search]').fill('Place pseudocode labels on a flowchart');
    const flowchartPart = page.locator('[data-card="' + paper.paper_id + '_Q04_P6"]');
    const flowchart = flowchartPart.locator('.question-selected-part img');
    await loaded(flowchart);
    assert(await flowchart.evaluate(img => img.naturalHeight > 1500), 'both source pages of the flowchart part must render');
    await flowchartPart.locator('[data-scheme]').click();
    await loaded(flowchartPart.locator('.ms img'));
    await page.locator('[data-search]').fill('Extend the starter code for a word-guessing game');
    const finalPart = page.locator('[data-card="' + paper.paper_id + '_Q11_P5"]');
    await loaded(finalPart.locator('img[data-math-image$="Q11_stem.webp"]'));
    await loaded(finalPart.locator('.question-selected-part img'));
    await finalPart.locator('[data-report]').click();
    await finalPart.locator('[data-er-body] a[href="' + paper.examiner_report_url + '#page=7"]').first().waitFor();
    await page.locator('[data-search]').fill('');
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({width, height: 1000});
      await page.waitForFunction(w => document.documentElement.scrollWidth <= w, width);
    }

    await page.goto(base + '/#/practice?subject=' + subject.subject_id + '&mode=timed_test');
    await page.locator('[data-toggle-tree]').waitFor();
    await allTopics(page);
    await page.locator('[data-tree-bulk=none]').click();
    for (const topic of ['3.2.3', '3.2.7']) {
      await page.locator('[data-tree-search]').fill(topic);
      await page.locator('[data-point="AQA_GCSE_CS_' + topic + '"]').check();
    }
    await page.locator('[data-topic-coverage=strict]').check();
    await page.locator('[data-difficulty=medium]').click();
    await page.locator('.testlist li').first().waitFor().catch(async error => {
      throw new Error((await page.locator('[data-output]').first().innerText()) + '\n' + (await page.locator('[data-tree-count]').first().innerText()), {cause: error});
    });
    assert.equal(await page.locator('.testlist li').count(), 1);
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    const answer = page.locator('[data-answer="' + languagePart + '"]');
    await answer.fill('Local self-marking test response');
    await loaded(page.locator('img[data-math-image$="Q02_P2.webp"]').first());
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    const markbox = page.locator('[data-markbox="' + languagePart + '"]');
    await markbox.waitFor();
    await pickMark(page, 3, markbox);
    await page.locator('[data-save-results]').click();
    await page.locator('.result-hero__score').waitFor();
    const review = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q02_P2_scheme.webp"]')});
    await review.locator(':scope > summary').click();
    assert.equal(await review.locator('.review-card__marks').textContent(), '3/4');
    assert.deepEqual(await review.locator('.answer-text').allTextContents(), ['Local self-marking test response']);
    await loaded(review.locator('img[data-math-image$="Q02_P2_scheme.webp"]'));

    await page.goto(base + '/#/paper/' + subject.subject_id + '/' + paper.paper_id);
    await page.locator('.paper-qs__count').waitFor();
    const paperCount = await page.locator('.paper-qs__count').textContent();
    assert.match(paperCount, /37 questions/);
    assert.match(paperCount, /90 marks/);
    await page.locator('[data-start=untimed]').first().waitFor();
    assert.equal(booklet.questions.reduce((sum, unit) => sum + unit.marks, 0), 90);
    for (const url of [paper.full_paper_pdf_url, paper.full_mark_scheme_pdf_url, paper.examiner_report_url]) {
      assert(await page.locator('a[href="' + url + '"]').count(), 'Publisher link missing: ' + url);
    }
    assert.deepEqual(errors, []);
    console.log('AQA 8525/1B: Individual Questions, multi-page flowchart and starter listing, 4 widths, Python scheme, Build a Test and saved review 3/4, complete 37-part paper and scoped publisher links: PASS');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
