// Native pupil-route replay for the complete common AQA GCSE Computer Science Paper 2.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {allTopics, reveal, pickMark, results} = require('./browser-results.cjs');

const base = process.env.AUDIT_URL || 'http://localhost:5319';
const origin = new URL(base).origin;
const read = name => JSON.parse(readFileSync(path.join(__dirname, '..', 'data', name), 'utf8'));
const {subject, pack, report} = read('imports/aqagcsecs-paper2/registration.json');
const booklet = read('packs/' + pack.file);
const [paper] = booklet.papers;
const ids = [1, 2].map(part => paper.paper_id + '_Q18_P' + part);

async function loaded(image) {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async node => {
    const deadline = Date.now() + 10000;
    while (!node.complete || !node.naturalWidth || !node.src.startsWith('blob:')) {
      if (Date.now() >= deadline) throw Error('Did not render source crop: ' + node.dataset.mathImage);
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
    page.setDefaultTimeout(13000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin !== origin) return route.abort();
      if (url.pathname === '/data/subjects.json') {
        const records = read('subjects.json').filter(row => row.subject_id !== subject.subject_id);
        return route.fulfill({json: [...records, subject]});
      }
      if (url.pathname === '/data/reports/index.json') return route.fulfill({json: {papers: report}});
      if (url.pathname === '/data/packs/index.json') {
        const index = read('packs/index.json');
        const entries = index.packs.filter(row => row.subject_id !== subject.subject_id);
        return route.fulfill({json: {...index, packs: [...entries, pack]}});
      }
      return route.continue();
    });
    await page.goto(base);
    await page.evaluate(async subjectId => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subjectId, true);
    }, subject.subject_id);

    const practice = base + '/#/practice?subject=' + subject.subject_id;
    await page.goto(practice + '&mode=individual');
    await page.locator('[data-reset-filters]').first().waitFor();
    await page.locator('[data-reset-filters]').first().click();
    await allTopics(page);
    await (await reveal(page, 'select[data-filter="paper"]')).selectOption(paper.paper_id);
    const status = page.locator('[data-output] [role=status]').first();
    assert.equal(Number((await status.textContent()).match(/\d+/)[0]), results(booklet.questions));
    assert.equal(results(booklet.questions), 44, 'one linked entry for two scored parts');

    await page.locator('[data-search]').fill('Trace a logic circuit to fill a truth table');
    const circuit = page.locator('[data-card="' + paper.paper_id + '_Q10_P3"]');
    await loaded(circuit.locator('.question-selected-part img'));
    await circuit.locator('[data-scheme]').click();
    await loaded(circuit.locator('.ms img'));
    await page.locator('[data-search]').fill('Write an SQL query that joins');
    const sql = page.locator('[data-card="' + paper.paper_id + '_Q20_P4"]');
    await loaded(sql.locator('img[data-math-image$="Q20_stem.webp"]'));
    await loaded(sql.locator('.question-selected-part img'));
    await sql.locator('[data-report]').click();
    const sqlReport = sql.locator('[data-er-body] .erpanel__src a');
    await sqlReport.waitFor();
    assert.equal(await sqlReport.getAttribute('href'), paper.examiner_report_url + '#page=10');

    await page.locator('[data-search]').fill('biometric');
    const group = page.locator('[data-group="LINKED_' + ids[0] + '"]');
    await group.waitFor();
    assert.equal(await group.locator('.marks-pill').textContent(), '2 marks');
    const promptImages = group.locator('img[data-math-image$="Q18_P1.webp"], img[data-math-image$="Q18_P2.webp"]');
    assert.deepEqual(await promptImages.evaluateAll(images => images.map(image => image.dataset.mathImage.split('/').at(-1))),
      ['Q18_P1.webp', 'Q18_P2.webp']);
    for (const image of await promptImages.all()) await loaded(image);
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({width, height: 1000});
      await page.waitForFunction(value => document.documentElement.scrollWidth <= value, width);
    }

    await page.goto(practice + '&mode=timed_test');
    await page.locator('[data-toggle-tree]').waitFor();
    await allTopics(page);
    await page.locator('[data-tree-bulk=none]').click();
    await page.locator('[data-tree-search]').fill('3.6.3');
    await page.locator('[data-point="AQA_GCSE_CS_3.6.3"]').check();
    await page.locator('[data-topic-coverage=strict]').check();
    await page.locator('[data-difficulty=easy]').click();
    const preview = page.locator('.testlist li');
    await preview.first().waitFor();
    assert.equal(await preview.count(), 1);
    assert.match(await preview.first().innerText(), /2 linked parts/);
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    const answers = page.locator('article.qgroup [data-answer]');
    await answers.first().waitFor();
    assert.deepEqual(await answers.evaluateAll(inputs => inputs.map(input => input.dataset.answer)), ids);
    const written = ['Fingerprint recognition', 'An injured finger may cause a false rejection'];
    for (const [index, id] of ids.entries()) await page.locator('[data-answer="' + id + '"]').fill(written[index]);
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    for (const id of ids) {
      const markbox = page.locator('[data-markbox="' + id + '"]');
      await markbox.waitFor();
      await pickMark(page, 1, markbox);
    }
    await page.locator('[data-save-results]').click();
    await page.locator('.result-hero__score').waitFor();
    const review = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q18_P2_scheme.webp"]')});
    await review.locator(':scope > summary').click();
    assert.equal(await review.locator('.review-card__marks').textContent(), '2/2');
    assert.deepEqual(await review.locator('.answer-text').allTextContents(), written);
    await loaded(review.locator('img[data-math-image$="Q18_P2_scheme.webp"]'));

    await page.goto(base + '/#/paper/' + subject.subject_id + '/' + paper.paper_id);
    await page.locator('.paper-qs__count').waitFor();
    assert.match(await page.locator('.paper-qs__count').textContent(), /90 marks/);
    await page.locator('[data-start=untimed]').first().waitFor();
    for (const url of [paper.full_paper_pdf_url, paper.full_mark_scheme_pdf_url, paper.examiner_report_url]) {
      assert(await page.locator('a[href="' + url + '"]').count(), 'Publisher link missing: ' + url);
    }
    await page.locator('[data-start=untimed]').first().click();
    await page.waitForURL(/#\/session\//);
    const fullAnswers = page.locator('.runner__list [data-answer]');
    await fullAnswers.first().waitFor();
    assert.deepEqual(await fullAnswers.evaluateAll(inputs => inputs.map(input => input.dataset.answer)), paper.question_ids);
    const fullPrompts = page.locator('.runner__list img[data-math-image]');
    const assetsSeen = new Set();
    for (const crop of await fullPrompts.all()) {
      assetsSeen.add(await crop.getAttribute('data-math-image'));
      await loaded(crop);
    }
    const expectedPrompts = new Set(booklet.questions.flatMap(unit =>
      [unit.content.question_image_url, unit.context.stem_image_url].filter(Boolean)));
    assert.deepEqual(assetsSeen, expectedPrompts);

    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    const schemes = page.locator('.markcard img[data-math-image$="_scheme.webp"]');
    await schemes.first().waitFor();
    assert.deepEqual(await schemes.evaluateAll(nodes => nodes.map(node => node.dataset.mathImage)),
      booklet.questions.map(unit => unit.content.mark_scheme_image_url));
    for (const crop of await schemes.all()) await loaded(crop);
    assert.match(await page.locator('[data-markbar]').textContent(), /0 of 45 marked · 0\/90/);
    assert.deepEqual(errors, []);
    console.log('AQA 8525/2: 45 units/90 marks; Individual Questions graphics and report; linked Build a Test and saved 2/2; full sit and all 94 crops loaded; four widths: PASS');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
