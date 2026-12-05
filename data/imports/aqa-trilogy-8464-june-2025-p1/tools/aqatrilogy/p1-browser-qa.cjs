// Verify both Trilogy Physics Paper 1 forms with the four reviewed Chemistry controls.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { allTopics, reveal, pickMark } = require('../browser-results.cjs');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5488';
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
  const discipline = form.startsWith('P') ? 'Physics' : 'Chemistry';
  const science = page.locator('[data-practice-science="' + discipline + '"]');
  await science.click();
  assert.equal(await science.getAttribute('aria-checked'), 'true');
  assert.equal(await tierButton.getAttribute('aria-checked'), 'true');
  const filter = await reveal(page, '[data-filter="paper"]');
  const options = await filter.locator('option').evaluateAll(items => items.map(item => item.value).filter(Boolean));
  const papers = discipline === 'Physics' ? [paperId(form)] : ['C1', 'C2'].map(prefix => paperId(prefix + form.at(-1)));
  assert.deepEqual(options.sort(), papers);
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
  const resource = form.startsWith('P') ? /physics equations sheet/ : /periodic table/;
  assert.equal(await card.getByRole('link', {name: resource}).getAttribute('href'), meta.sheet);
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

async function inspectFoundationTest(page) {
  const form = 'P1F';
  await choosePaper(page, form, 'timed_test');
  await chooseTopics(page, ['6.4.2.3']);
  await (await reveal(page, '[data-topic-coverage="crossover"]')).check();
  await (await reveal(page, '[data-start-test]')).click();
  await page.waitForURL(/#\/session\//);
  const ids = ['01.4', '01.5', '01.6'].map(label => partId(form, label));
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  const recorded = await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer));
  assert.deepEqual([...recorded].sort(), [...ids].sort());
  assert.ok(recorded.indexOf(ids[0]) < recorded.indexOf(ids[1]));
  const group = page.locator('article.qgroup').filter({has: page.locator('[data-answer="' + ids[1] + '"]')});
  assert.deepEqual(await group.locator('[data-answer]').evaluateAll(boxes => boxes.map(box => box.dataset.answer)), ids.slice(0, 2));
  await loaded(group.locator('img[data-math-image$="Q01_4.webp"]').first());
  for (const id of ids) await page.locator('[data-answer="' + id + '"]').fill('Local review ' + id);
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
  for (const [index, id] of ids.entries()) {
    const box = page.locator('[data-markbox="' + id + '"]');
    await box.waitFor();
    await pickMark(page, index < 2 ? 1 : 0, box);
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
  assert.deepEqual((await page.locator('.review-card__marks').allTextContents()).sort(), ['0/1', '2/2']);
  const linked = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q01_5_scheme.webp"]')}).first();
  await linked.locator(':scope > summary').click();
  assert.deepEqual(await linked.locator('.answer-text').allTextContents(), ids.slice(0, 2).map(id => 'Local review ' + id));
  await loaded(linked.locator('img[data-math-image$="Q01_5_scheme.webp"]').first());
}

async function inspectFullPaper(page, form, meta) {
  await page.goto(base + '/#/paper/' + subject + '/' + paperId(form));
  await page.locator('.paper-qs__count').waitFor();
  assert.match(await page.locator('.paper-qs__count').textContent(), /70 of 70 marks/);
  assert.ok(await page.locator('a[href="' + meta.source + '"]').count());
  assert.ok(await page.locator('a[href="' + meta.scheme + '"]').count());
  await page.locator('[data-start="timed"]').click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer)), meta.ids);
  await loaded(page.locator('img[data-math-image$="Q04_2.webp"]').first());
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
    const forms = ['P1F', 'P1H', 'C1F', 'C1H', 'C2F', 'C2H'];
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
          report: p.examiner_report_url, sheet: p.data_sheet_url, duration: p.duration_minutes, marks: p.total_marks};
      });
      return {papers, pool: pool.length, ai: pool.filter(aiMarkingCandidate).length, deps: pool.flatMap(q => q.depends_on_question_ids)};
    }, {subject, ids: forms.map(paperId)});
    const [p1f, p1h, c1f, , , c2h] = result.papers;
    assert.deepEqual(result.papers.map(p => p.ids.length), [37, 28, 46, 36, 39, 36]);
    assert.ok(result.papers.every(p => p.duration === 75 && p.marks === 70));
    assert.equal(new Set(result.papers.flatMap(p => p.ids)).size, 222);
    assert.equal(new Set(result.papers.map(p => p.sheet)).size, 6);
    assert.deepEqual([result.pool, result.ai, result.deps], [222, 0, [partId('P1F', '01.4')]]);
    await inspectCard(page, 'C1F', '06.3', '5.4.3.1', c1f);
    await inspectCard(page, 'C2H', '05.6', '5.6.1.1', c2h);
    await inspectCard(page, 'P1F', '04.4', '6.2.4.1', p1f);
    await inspectCard(page, 'P1H', '01.1', '6.1.2.1', p1h);
    await inspectCard(page, 'P1H', '04.2', '6.4.2.2', p1h);
    console.log('Individual Questions: exact discipline and tier filters, equation inserts, both Physics reports, the Higher nuclear equation and the previous pilot part.');
    await inspectFoundationTest(page);
    await inspectTest(page, 'P1H', ['6.2.3.2', '6.3.1.1'], ['05.2', '06.1'], ['1/2', '3/4']);
    console.log('Build a Test and review: Foundation’s ordered ECF pair scored once, and Higher’s independent parts saved separate marks.');
    await inspectFullPaper(page, 'P1F', p1f);
    await inspectFullPaper(page, 'P1H', p1h);
    console.log('Full timed papers: 37 and 28 distinct printed answers at 70 marks each. No marking provider calls.');
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
