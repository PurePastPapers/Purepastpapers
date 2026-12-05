// Exercise the Higher overlay and its exact Foundation control on a local native preview.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { allTopics, reveal, pickMark } = require('../browser-results.cjs');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5486';
const subject = 'AQA_GCSE_COMBSCI_8464';
const paperId = form => 'AQA_8464_2025_JUNE_' + form;
const partId = (form, label) => paperId(form) + '_Q' + label.replace('.', '_');

async function loaded(locator) {
  await locator.scrollIntoViewIfNeeded();
  await locator.evaluate(async img => {
    const deadline = Date.now() + 10000;
    while (!img.complete || img.naturalWidth < 100 || !img.src.startsWith('blob:')) {
      if (Date.now() > deadline) throw new Error('Official crop unavailable: ' + img.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 60));
    }
  });
}

async function choosePaper(page, form, tier, mode) {
  await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode + '&tier=' + tier);
  const firstChoice = page.locator('[data-save-tier="' + tier + '"]');
  const tierButton = page.locator('[data-practice-tier="' + tier + '"]');
  await firstChoice.or(tierButton).first().waitFor();
  if (await firstChoice.count()) await firstChoice.click();
  if (await tierButton.getAttribute('aria-checked') !== 'true') await tierButton.click();
  const science = page.locator('[data-practice-science="Chemistry"]');
  await science.click();
  assert.equal(await science.getAttribute('aria-checked'), 'true');
  assert.equal(await tierButton.getAttribute('aria-checked'), 'true');
  const filter = await reveal(page, '[data-filter="paper"]');
  assert.deepEqual(await filter.locator('option').evaluateAll(items => items.map(item => item.value).filter(Boolean)), [paperId(form)]);
  await filter.selectOption(paperId(form));
  await allTopics(page);
}

async function chooseTopics(page, codes) {
  await (await reveal(page, '[data-tree-bulk="none"]')).click();
  for (const code of codes) {
    await (await reveal(page, '[data-tree-search]')).fill(code);
    await (await reveal(page, '[data-point="' + subject + '_' + code + '"]')).check();
  }
}

async function inspectCard(page, form, tier, label, point, expected) {
  await choosePaper(page, form, tier, 'individual');
  // The full bank paginates before reaching the cross-tier control on page two.
  await chooseTopics(page, [point]);
  const card = page.locator('[data-card="' + partId(form, label) + '"]');
  const prompt = card.locator('.question-selected-part img').first();
  await loaded(prompt);
  const original = await card.locator('a[href*="#page="]').first().getAttribute('href');
  assert.equal(original.split('#')[0], expected.source);
  assert.equal(await card.getByRole('link', {name: /periodic table/}).getAttribute('href'), expected.periodic);
  const context = card.locator('.question-context').first();
  await context.locator('summary').click();
  await loaded(context.locator('img').first());
  await card.locator('[data-scheme]').click();
  await loaded(card.locator('.ms img').first());
  await card.locator('[data-report]').click();
  const report = card.locator('.er-sec a[href*="#page="]').first();
  await report.waitFor();
  assert.equal((await report.getAttribute('href')).split('#')[0], expected.report);
  for (const width of [390, 1360]) {
    await page.setViewportSize({width, height: 900});
    assert.ok(await prompt.evaluate(img => img.getBoundingClientRect().right <= document.documentElement.clientWidth + 1));
  }
}

async function inspectTest(page) {
  // Crossover eligibility still requires any companion topic to have been covered.
  await page.evaluate(async id => (await import('/js/data/api.js')).setLearned([id], true), subject + '_5.4.3.3');
  await choosePaper(page, 'C1H', 'Higher', 'timed_test');
  await chooseTopics(page, ['5.4.3.5', '5.5.1.3']);
  // The half-equation is also tagged to the extraction process.
  await (await reveal(page, '[data-topic-coverage="crossover"]')).check();
  await (await reveal(page, '[data-start-test]')).click();
  await page.waitForURL(/#\/session\//);
  const ids = ['04.3', '05.5'].map(label => partId('C1H', label));
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual((await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer))).sort(), ids);
  for (const id of ids) await page.locator('[data-answer="' + id + '"]').fill('Local ' + id);
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
  for (const id of ids) {
    const markBox = page.locator('[data-markbox="' + id + '"]');
    await markBox.waitFor();
    await pickMark(page, 2, markBox);
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
  assert.deepEqual((await page.locator('.review-card__marks').allTextContents()).sort(), ['2/2', '2/3']);
  const bondEnergy = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q05_5_scheme.webp"]')}).first();
  await bondEnergy.locator(':scope > summary').click();
  assert.equal(await bondEnergy.locator('.answer-text').textContent(), 'Local ' + ids[1]);
  await loaded(bondEnergy.locator('img[data-math-image$="Q05_5_scheme.webp"]').first());
}

async function inspectWholePaper(page, expected) {
  await page.goto(base + '/#/paper/' + subject + '/' + paperId('C1H'));
  await page.locator('.paper-qs__count').waitFor();
  assert.match(await page.locator('.paper-qs__count').textContent(), /36 questions.*70 of 70 marks/);
  assert.ok(await page.locator('a[href="' + expected.source + '"]').count());
  assert.ok(await page.locator('a[href="' + expected.scheme + '"]').count());
  await page.locator('[data-start="timed"]').click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer)), expected.ids);
  await loaded(page.locator('img[data-math-image$="Q06_4.webp"]').first());
}

async function main() {
  const browser = await chromium.launch({headless: true, executablePath: process.env.CHROME_PATH || '/usr/bin/chromium'});
  try {
    const page = await browser.newPage({viewport: {width: 1360, height: 900}, serviceWorkers: 'block'});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', route => route.request().url().startsWith(base + '/') ? route.continue() : route.abort());
    await page.goto(base);
    const expected = await page.evaluate(async ({subject, higher, foundation}) => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
      const {getBundle} = await import('/js/data/content-repository.js');
      const {practicePool} = await import('/js/ui/student.js');
      const {aiMarkingCandidate} = await import('/js/data/ai-marking-evidence.js');
      const bundle = await getBundle(subject);
      const pool = practicePool(bundle);
      const resultFor = id => {
        const exam = bundle.papers.find(row => row.paper_id === id);
        return {ids: exam.question_ids, source: exam.full_paper_pdf_url, scheme: exam.full_mark_scheme_pdf_url,
          report: exam.examiner_report_url, periodic: exam.data_sheet_url, duration: exam.duration_minutes,
          marks: exam.total_marks};
      };
      return {higher: resultFor(higher), foundation: resultFor(foundation),
        pool: pool.length, ai: pool.filter(aiMarkingCandidate).length, deps: pool.flatMap(q => q.depends_on_question_ids)};
    }, {subject, higher: paperId('C1H'), foundation: paperId('C1F')});
    assert.equal(expected.higher.ids.length, 36);
    assert.equal(expected.foundation.ids.length, 46);
    assert.equal(new Set([...expected.higher.ids, ...expected.foundation.ids]).size, 82);
    assert.notEqual(expected.higher.periodic, expected.foundation.periodic);
    assert.deepEqual([expected.higher.duration, expected.higher.marks, expected.pool, expected.ai, expected.deps], [75, 70, 82, 0, []]);
    await inspectCard(page, 'C1F', 'Foundation', '06.3', '5.4.3.1', expected.foundation);
    await inspectCard(page, 'C1H', 'Higher', '01.3', '5.4.3.1', expected.higher);
    await inspectCard(page, 'C1H', 'Higher', '05.3', '5.2.1.4', expected.higher);
    console.log('Individual Questions: distinct Foundation/Higher forms, exact Table 5/Table 1 roles, Higher shell diagram, both inserts, contexts and reports at mobile/desktop widths.');
    await inspectTest(page);
    console.log('Build a Test: selected exactly two Higher-only specification points, saved separate answers and 2/2 plus 2/3 self-marks.');
    await inspectWholePaper(page, expected.higher);
    console.log('Full Higher paper: 36 ordered native answer IDs, 70 marks and official PDFs. Both tiers returned zero AI candidates.');
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
