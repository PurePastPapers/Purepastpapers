// Verify the isolated June 2025 Trilogy C1F overlay through the native learner routes.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { allTopics, reveal, pickMark } = require('../browser-results.cjs');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5485';
const subject = 'AQA_GCSE_COMBSCI_8464';
const paper = 'AQA_8464_2025_JUNE_C1F';
const question = label => paper + '_Q' + label.replace('.', '_');

async function loaded(locator) {
  await locator.scrollIntoViewIfNeeded();
  await locator.evaluate(async img => {
    const end = Date.now() + 10000;
    while (!img.complete || img.naturalWidth < 100 || !img.src.startsWith('blob:')) {
      if (Date.now() > end) throw new Error('Official image unavailable: ' + img.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 60));
    }
  });
}

async function choosePaper(page, mode) {
  await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode + '&tier=Foundation');
  const firstChoice = page.locator('[data-save-tier="Foundation"]');
  const tier = page.locator('[data-practice-tier="Foundation"]');
  await firstChoice.or(tier).first().waitFor();
  if (await firstChoice.count()) await firstChoice.click();
  if (await tier.getAttribute('aria-checked') !== 'true') await tier.click();
  const science = page.locator('[data-practice-science="Chemistry"]');
  await science.click();
  assert.equal(await science.getAttribute('aria-checked'), 'true');
  assert.equal(await tier.getAttribute('aria-checked'), 'true');
  const filter = await reveal(page, '[data-filter="paper"]');
  assert.deepEqual(await filter.locator('option').evaluateAll(items => items.map(item => item.value).filter(Boolean)), [paper]);
  await filter.selectOption(paper);
  await allTopics(page);
}

async function inspectIndividual(page, expected) {
  await choosePaper(page, 'individual');
  const part = '01.6';
  const card = page.locator('[data-card="' + question(part) + '"]');
  await loaded(card.locator('.question-selected-part img').first());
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
    assert.ok(await card.locator('.question-selected-part img').evaluate(img =>
      img.getBoundingClientRect().right <= document.documentElement.clientWidth + 1));
  }
  console.log('Individual Questions: exact C1F electron-shell prompt, collapsed original context, scheme, report and periodic table.');
}

async function inspectTest(page) {
  await choosePaper(page, 'timed_test');
  await (await reveal(page, '[data-tree-bulk="none"]')).click();
  for (const code of ['5.1.1.4', '5.1.1.6']) {
    await (await reveal(page, '[data-tree-search]')).fill(code);
    await (await reveal(page, '[data-point="' + subject + '_' + code + '"]')).check();
  }
  await (await reveal(page, '[data-start-test]')).click();
  await page.waitForURL(/#\/session\//);
  const selected = ['01.3', '01.4', '01.5'].map(question);
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual((await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer))).sort(), [...selected].sort());
  for (const id of selected) await page.locator('[data-answer="' + id + '"]').fill('Local answer ' + id);
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
  const selfMarks = [1, 1, 2];
  for (const [index, id] of selected.entries()) {
    const markBox = page.locator('[data-markbox="' + id + '"]');
    await markBox.waitFor();
    await pickMark(page, selfMarks[index], markBox);
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
  assert.deepEqual((await page.locator('.review-card__marks').allTextContents()).sort(), ['1/1', '1/2', '2/3']);
  const isotope = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q01_5_scheme.webp"]')}).first();
  await isotope.locator(':scope > summary').click();
  assert.equal(await isotope.locator('.answer-text').textContent(), 'Local answer ' + question('01.5'));
  await loaded(isotope.locator('img[data-math-image$="Q01_5_scheme.webp"]').first());
  console.log('Build a Test: three independent parts from two exact topic filters, with individually persisted marks and answer review.');
}

async function inspectPaper(page, expected) {
  await page.goto(base + '/#/paper/' + subject + '/' + paper);
  await page.locator('.paper-qs__count').waitFor();
  assert.match(await page.locator('.paper-qs__count').textContent(), /70 of 70 marks/);
  assert.ok(await page.locator('a[href="' + expected.source + '"]').count());
  assert.ok(await page.locator('a[href="' + expected.scheme + '"]').count());
  await page.locator('[data-start="timed"]').click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer)), expected.ids);
  await loaded(page.locator('img[data-math-image$="Q06_2.webp"]').first());
  console.log('Full timed paper: official PDF links, all 46 ordered answer IDs, 70/70 marks and the original graph.');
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
    const expected = await page.evaluate(async ({subject, paper}) => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
      const {getBundle} = await import('/js/data/content-repository.js');
      const {practicePool} = await import('/js/ui/student.js');
      const {aiMarkingCandidate} = await import('/js/data/ai-marking-evidence.js');
      const bundle = await getBundle(subject);
      const exam = bundle.papers.find(row => row.paper_id === paper);
      const pool = practicePool(bundle);
      return {
        ids: exam.question_ids, source: exam.full_paper_pdf_url, scheme: exam.full_mark_scheme_pdf_url,
        report: exam.examiner_report_url, periodic: exam.data_sheet_url,
        duration: exam.duration_minutes, marks: exam.total_marks, pool: pool.length,
        ai: pool.filter(aiMarkingCandidate).length, deps: pool.flatMap(q => q.depends_on_question_ids)
      };
    }, {subject, paper});
    assert.equal(expected.ids.length, 46);
    assert.equal(new Set(expected.ids).size, 46);
    assert.deepEqual([expected.duration, expected.marks, expected.pool, expected.ai, expected.deps], [75, 70, 46, 0, []]);
    await inspectIndividual(page, expected);
    await inspectTest(page);
    await inspectPaper(page, expected);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
