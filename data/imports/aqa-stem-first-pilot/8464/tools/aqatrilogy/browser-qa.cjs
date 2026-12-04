// Run against tools/boards/preview.py --fragments data/imports/aqatrilogy.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { allTopics, reveal, pickMark } = require('../browser-results.cjs');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5484';
const subject = 'AQA_GCSE_COMBSCI_8464';
const reviewed = process.env.PPP_TRILOGY_REVIEWED === '1';

const go = (page, path) => page.goto(base + path);
const paper = form => 'AQA_8464_2025_JUNE_' + form;
const question = (form, part) => paper(form) + '_Q' + part.replace('.', '_');

async function image(locator) {
  await locator.scrollIntoViewIfNeeded();
  await locator.evaluate(async img => {
    const deadline = Date.now() + 10000;
    while (!img.complete || img.naturalWidth < 100 || !img.src.startsWith('blob:')) {
      if (Date.now() > deadline) throw new Error('Official crop unavailable');
      await new Promise(resolve => setTimeout(resolve, 60));
    }
  });
}

async function practice(page, form, science, tier, mode) {
  await go(page, '/#/practice?subject=' + subject + '&mode=' + mode + '&tier=' + tier);
  const choose = page.locator('[data-save-tier="' + tier + '"]');
  const tierButton = page.locator('[data-practice-tier="' + tier + '"]');
  await choose.or(tierButton).first().waitFor();
  if (await choose.count()) await choose.click();
  if (await tierButton.getAttribute('aria-checked') !== 'true') await tierButton.click();
  const button = page.locator('[data-practice-science="' + science + '"]');
  await button.click();
  assert.equal(await button.getAttribute('aria-checked'), 'true');
  assert.equal(await page.locator('[data-practice-tier="' + tier + '"]').getAttribute('aria-checked'), 'true');
  const paperFilter = await reveal(page, '[data-filter="paper"]');
  const candidates = await paperFilter.locator('option').evaluateAll(options => options.map(option => option.value).filter(Boolean));
  assert.ok(candidates.includes(paper(form)));
  assert.ok(candidates.every(id => id.startsWith('AQA_8464_2025_JUNE_' + form[0]) && id.endsWith(form.at(-1))));
  await paperFilter.selectOption(paper(form));
  await allTopics(page);
}

async function inspectCard(page, {form, science, tier, part, resource}) {
  await practice(page, form, science, tier, 'individual');
  const card = page.locator('[data-card="' + question(form, part) + '"]');
  await image(card.locator('.question-selected-part img').first());
  await card.locator('a[href*="#page="]').first().waitFor();
  if (resource) {
    const insert = card.getByRole('link', {name: resource});
    assert.match(await insert.getAttribute('href'), /^https:\/\/cdn\.sanity\.io\/.*\.pdf$/);
  }
  const context = card.locator('.question-context').first();
  await context.locator('summary').click();
  await image(context.locator('img').first());
  await card.locator('[data-scheme]').click();
  await image(card.locator('.ms img').first());
  await card.locator('[data-report]').click();
  const officialReport = card.locator('.er-sec a[href*="#page="]').first();
  await officialReport.waitFor();
  const url = await officialReport.getAttribute('href');
  assert.match(url, /\.pdf#page=\d+$/);
  for (const width of [390, 1360]) {
    await page.setViewportSize({width, height: 900});
    assert.ok(await card.locator('.question-selected-part img').evaluate(img =>
      img.getBoundingClientRect().right <= document.documentElement.clientWidth + 1));
  }
}

async function verifyTest(page) {
  await practice(page, 'C1F', 'Chemistry', 'Foundation', 'timed_test');
  await (await reveal(page, '[data-tree-bulk="none"]')).click();
  for (const code of ['5.1.1.4', '5.1.1.6']) {
    const point = '[data-point="' + subject + '_' + code + '"]';
    const search = page.locator('[data-tree-search]');
    if (await search.count()) await (await reveal(page, '[data-tree-search]')).fill(code);
    await (await reveal(page, point)).check();
  }
  await (await reveal(page, '[data-start-test]')).click();
  await page.waitForURL(/#\/session\//);
  const parts = ['01.4', '01.5'].map(label => question('C1F', label));
  const answers = page.locator('[data-answer]');
  await answers.first().waitFor();
  const actual = await answers.evaluateAll(boxes => boxes.map(box => box.dataset.answer));
  assert.equal(actual.length, new Set(actual).size, 'No duplicate assesses within a test');
  if (reviewed) {
    assert.deepEqual(actual.sort(), [...parts].sort());
    for (const [index, part] of parts.entries()) {
      const answer = page.locator('[data-answer="' + part + '"]');
      await answer.fill('Local QA answer ' + (index + 1));
    }
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    for (const [index, part] of parts.entries()) {
      const markBox = page.locator('[data-markbox="' + part + '"]');
      await markBox.waitFor();
      await pickMark(page, index + 1, markBox);
    }
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
    const marks = await page.locator('.review-card__marks').allTextContents();
    assert.deepEqual(marks.sort(), ['1/1', '2/3']);
    return;
  }
  const group = page.locator('article.qgroup').filter({has: page.locator('[data-answer="' + parts[1] + '"]')});
  assert.deepEqual(await group.locator('[data-answer]').evaluateAll(boxes => boxes.map(box => box.dataset.answer)), parts);
  await image(group.locator('img[data-math-image$="Q01_4.webp"]').first());
  await group.locator('[data-answer="' + parts[0] + '"]').fill('Local QA answer one');
  await group.locator('[data-answer="' + parts[1] + '"]').fill('Local QA answer two');
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
  await page.locator('[data-markbox="' + parts[0] + '"]').waitFor();
  for (const box of await page.locator('[data-markbox]').all()) {
    const id = await box.getAttribute('data-markbox');
    await pickMark(page, id === parts[0] ? 1 : id === parts[1] ? 2 : 0, box);
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();
  const review = page.locator('.review-card > details').filter({has: page.locator('img[data-math-image$="Q01_5_scheme.webp"]')}).first();
  await review.locator(':scope > summary').click();
  assert.equal(await review.locator('.review-card__marks').textContent(), '3/4');
  assert.deepEqual(await review.locator('.answer-text').allTextContents(), ['Local QA answer one', 'Local QA answer two']);
  await image(review.locator('img[data-math-image$="Q01_5_scheme.webp"]').first());
}

async function main() {
  const browser = await chromium.launch({headless: true, executablePath: process.env.CHROME_PATH || '/usr/bin/chromium'});
  try {
    const page = await browser.newPage({viewport: {width: 1360, height: 900}, serviceWorkers: 'block'});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', route => route.request().url().startsWith(base + '/') ? route.continue() : route.abort());
    await go(page, '/');
    await page.evaluate(async subject => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
    }, subject);
    await inspectCard(page, {form: 'C1F', science: 'Chemistry', tier: 'Foundation', part: '01.1', resource: /periodic table/});
    await inspectCard(page, {form: 'P1H', science: 'Physics', tier: 'Higher', part: '01.1', resource: /physics equations sheet/});
    if (reviewed) {
      await inspectCard(page, {form: 'C1F', science: 'Chemistry', tier: 'Foundation', part: '01.4', resource: /periodic table/});
      await inspectCard(page, {form: 'C1F', science: 'Chemistry', tier: 'Foundation', part: '01.5', resource: /periodic table/});
      const scope = await page.evaluate(async subject => {
        const {getBundle} = await import('/js/data/content-repository.js');
        const {aiMarkingCandidate} = await import('/js/data/ai-marking-evidence.js');
        const {practicePool} = await import('/js/ui/student.js');
        const bundle = await getBundle(subject);
        const active = practicePool(bundle);
        return {sourceRows: bundle.questions.length, poolRows: active.length,
          aiCandidates: active.filter(aiMarkingCandidate).length,
          dependencies: active.flatMap(question => question.depends_on_question_ids)};
      }, subject);
      assert.deepEqual(scope, {sourceRows: 4, poolRows: 4, aiCandidates: 0, dependencies: []});
    } else {
      await inspectCard(page, {form: 'B1F', science: 'Biology', tier: 'Foundation', part: '01.1'});
    }
    await go(page, '/#/paper/' + subject + '/' + paper(reviewed ? 'C1F' : 'B1F'));
    await page.locator('.paper-qs__count').waitFor();
    assert.match(await page.locator('.paper-qs__count').textContent(), reviewed ? /5 of 70 marks/ : /57 of 70 marks/);
    assert.equal(await page.locator('[data-start="timed"]').count(), 0);
    await verifyTest(page);
    assert.deepEqual(errors, []);
    console.log(reviewed
      ? 'Trilogy reviewed-only QA passed: four exact source units, both tiers, zero AI candidates, official sources, partial-paper hold and independent 1/1 plus 2/3 review.'
      : 'Trilogy candidate browser smoke passed. Prefer the independently scoped reviewed-only overlay for actual source QA.');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
