// Verify both Chemistry Paper 2 forms with the previously verified Paper 1 controls.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { allTopics, reveal, pickMark } = require('../browser-results.cjs');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5487';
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

async function choosePaper(page, form, mode) {
  const tier = form.endsWith('F') ? 'Foundation' : 'Higher';
  await page.goto(base + '/#/practice?subject=' + subject + '&mode=' + mode + '&tier=' + tier);
  const firstChoice = page.locator('[data-save-tier="' + tier + '"]');
  const tierButton = page.locator('[data-practice-tier="' + tier + '"]');
  await firstChoice.or(tierButton).first().waitFor();
  if (await firstChoice.count()) await firstChoice.click();
  if (await tierButton.getAttribute('aria-checked') !== 'true') await tierButton.click();
  const chemistry = page.locator('[data-practice-science="Chemistry"]');
  await chemistry.click();
  assert.equal(await chemistry.getAttribute('aria-checked'), 'true');
  assert.equal(await tierButton.getAttribute('aria-checked'), 'true');
  const filter = await reveal(page, '[data-filter="paper"]');
  const options = await filter.locator('option').evaluateAll(items => items.map(item => item.value).filter(Boolean));
  assert.deepEqual(options.sort(), [paperId('C1' + form.at(-1)), paperId('C2' + form.at(-1))]);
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

async function inspectCard(page, form, label, point, meta) {
  await choosePaper(page, form, 'individual');
  await chooseTopics(page, [point]);
  const card = page.locator('[data-card="' + partId(form, label) + '"]');
  const prompt = card.locator('.question-selected-part img').first();
  await loaded(prompt);
  assert.equal((await card.locator('a[href*="#page="]').first().getAttribute('href')).split('#')[0], meta.source);
  assert.equal(await card.getByRole('link', {name: /periodic table/}).getAttribute('href'), meta.periodic);
  const context = card.locator('.question-context').first();
  await context.locator('summary').click();
  await loaded(context.locator('img').first());
  await card.locator('[data-scheme]').click();
  await loaded(card.locator('.ms img').first());
  await card.locator('[data-report]').click();
  const report = card.locator('.er-sec a[href*="#page="]').first();
  await report.waitFor();
  const link = await report.getAttribute('href');
  assert.equal(link.split('#')[0], meta.report);
  if (form === 'C2F') assert.equal(link.split('#')[1], 'page=7');
  if (form === 'C2H') assert.equal(link.split('#')[1], 'page=13');
  for (const width of [390, 1360]) {
    await page.setViewportSize({width, height: 900});
    assert.ok(await prompt.evaluate(img => img.getBoundingClientRect().right <= document.documentElement.clientWidth + 1));
  }
}

async function inspectTest(page, form, points, selected, marks) {
  await choosePaper(page, form, 'timed_test');
  await chooseTopics(page, points);
  await (await reveal(page, '[data-topic-coverage="crossover"]')).check();
  await (await reveal(page, '[data-start-test]')).click();
  await page.waitForURL(/#\/session\//);
  const ids = selected.map(label => partId(form, label));
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual((await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer))).sort(), [...ids].sort());
  for (const id of ids) await page.locator('[data-answer="' + id + '"]').fill('Local review ' + id);
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
  for (const [index, id] of ids.entries()) {
    const markBox = page.locator('[data-markbox="' + id + '"]');
    await markBox.waitFor();
    await pickMark(page, Number(marks[index].split('/')[0]), markBox);
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
  assert.deepEqual((await page.locator('.review-card__marks').allTextContents()).sort(), [...marks].sort());
  const scheme = 'Q' + selected.at(-1).replace('.', '_') + '_scheme.webp';
  const last = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="' + scheme + '"]')}).first();
  await last.locator(':scope > summary').click();
  assert.equal(await last.locator('.answer-text').textContent(), 'Local review ' + ids.at(-1));
  await loaded(last.locator('img[data-math-image$="' + scheme + '"]').first());
}

async function inspectFullPaper(page, form, meta) {
  await page.goto(base + '/#/paper/' + subject + '/' + paperId(form));
  await page.locator('.paper-qs__count').waitFor();
  assert.match(await page.locator('.paper-qs__count').textContent(), new RegExp(meta.ids.length + ' questions.*70 of 70 marks'));
  assert.ok(await page.locator('a[href="' + meta.source + '"]').count());
  assert.ok(await page.locator('a[href="' + meta.scheme + '"]').count());
  await page.locator('[data-start="timed"]').click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer)), meta.ids);
  const graph = form === 'C2F' ? 'Q01_5.webp' : 'Q05_6.webp';
  await loaded(page.locator('img[data-math-image$="' + graph + '"]').first());
}

async function main() {
  const browser = await chromium.launch({headless: true, executablePath: process.env.CHROME_PATH || '/usr/bin/chromium'});
  try {
    const page = await browser.newPage({viewport: {width: 1360, height: 900}, serviceWorkers: 'block'});
    page.setDefaultTimeout(15000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', route => route.request().url().startsWith(base + '/') ? route.continue() : route.abort());
    await page.goto(base);
    const forms = ['C1F', 'C1H', 'C2F', 'C2H'];
    const result = await page.evaluate(async ({subject, ids}) => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
      const {getBundle} = await import('/js/data/content-repository.js');
      const {practicePool} = await import('/js/ui/student.js');
      const {aiMarkingCandidate} = await import('/js/data/ai-marking-evidence.js');
      const bundle = await getBundle(subject);
      const pool = practicePool(bundle);
      const papers = ids.map(id => {
        const p = bundle.papers.find(row => row.paper_id === id);
        return {ids: p.question_ids, source: p.full_paper_pdf_url, scheme: p.full_mark_scheme_pdf_url,
          report: p.examiner_report_url, periodic: p.data_sheet_url, duration: p.duration_minutes, marks: p.total_marks};
      });
      return {papers, pool: pool.length, ai: pool.filter(aiMarkingCandidate).length, deps: pool.flatMap(q => q.depends_on_question_ids)};
    }, {subject, ids: forms.map(paperId)});
    const [c1f, c1h, c2f, c2h] = result.papers;
    assert.deepEqual(result.papers.map(p => p.ids.length), [46, 36, 39, 36]);
    assert.ok(result.papers.every(p => p.duration === 75 && p.marks === 70));
    assert.equal(new Set(result.papers.flatMap(p => p.ids)).size, 157);
    assert.equal(new Set(result.papers.map(p => p.periodic)).size, 4);
    assert.deepEqual([result.pool, result.ai, result.deps], [157, 0, []]);
    await inspectCard(page, 'C1F', '06.3', '5.4.3.1', c1f);
    await inspectCard(page, 'C1H', '01.3', '5.4.3.1', c1h);
    await inspectCard(page, 'C2F', '02.6', '5.6.1.1', c2f);
    await inspectCard(page, 'C2H', '05.6', '5.6.1.1', c2h);
    console.log('Individual Questions: separate 8464 paper and tier filters, four exact inserts, Foundation results table, Higher rate graph and both printed report anchors.');
    await inspectTest(page, 'C2F', ['5.10.1.2', '5.10.2.2'], ['04.1', '04.5'], ['1/1', '1/2']);
    await page.evaluate(async ids => (await import('/js/data/api.js')).setLearned(ids, true),
      ['5.6.2.4', '10.2.11'].map(code => subject + '_' + code));
    await inspectTest(page, 'C2H', ['5.6.2.7', '5.6.1.1'], ['04.6', '05.6'], ['2/3', '3/4']);
    console.log('Build a Test and saved self-marking review passed on both Chemistry Paper 2 tiers.');
    await inspectFullPaper(page, 'C2F', c2f);
    await inspectFullPaper(page, 'C2H', c2h);
    console.log('Full timed papers: all 39 Foundation and 36 Higher answer IDs once in printed order, 70 marks each, with their own links. Zero AI candidates.');
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
