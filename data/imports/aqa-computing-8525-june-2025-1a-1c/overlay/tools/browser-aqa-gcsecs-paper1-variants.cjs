// Native learner replay of the reviewed C# and VB.NET forms with the pinned Python and common Paper 2.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const native = path.resolve(__dirname, '..');
const runtime = path.resolve(process.env.AUDIT_RUNTIME_ROOT || native);
const { allTopics, reveal, pickMark, results } = require(path.join(runtime, 'tools/browser-results.cjs'));
const read = (name, root = native) => JSON.parse(readFileSync(path.join(root, 'data', name), 'utf8'));
const base = process.env.AUDIT_URL || 'http://localhost:5327';
const origin = new URL(base).origin;
const { packs, reports } = read('imports/aqagcsecs-paper1-variants/registration.json');
const control = ['imports/aqagcsecs/pilot-registration.json', 'imports/aqagcsecs-paper2/registration.json'].map(file => read(file, runtime));
const { subject } = control[0];
const reportIndex = JSON.parse(execFileSync('git', ['show', 'HEAD:data/reports/index.json'], { cwd: runtime, encoding: 'utf8' }));
const variants = [...packs, ...control.map(row => row.pack)].map(entry => read('packs/' + entry.file));
const imports = new Map(packs.flatMap(({ file }) => [
  ['/data/packs/' + file, read('packs/' + file)],
  ['/data/reports/' + file, read('reports/' + file)],
  ['/data/aqagcsecs-assets/' + file.split('/').at(-1), read('aqagcsecs-assets/' + file.split('/').at(-1))],
]));
const expectedOptions = variants.map(pack => pack.papers[0].paper_id).sort();

async function browserPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.setDefaultTimeout(15000);
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) return route.abort();
    if (imports.has(url.pathname)) return route.fulfill({ json: imports.get(url.pathname) });
    if (url.pathname === '/data/subjects.json') {
      const original = read('subjects.json', runtime).filter(row => row.subject_id !== subject.subject_id);
      return route.fulfill({ json: [...original, subject] });
    }
    if (url.pathname === '/data/packs/index.json') {
      const index = read('packs/index.json', runtime);
      const original = index.packs.filter(row => row.subject_id !== subject.subject_id);
      return route.fulfill({ json: { ...index, packs: [...original, ...packs, ...control.map(row => row.pack)] } });
    }
    if (url.pathname === '/data/reports/index.json') {
      return route.fulfill({ json: { ...reportIndex, papers: { ...reportIndex.papers, ...control[0].report, ...control[1].report, ...reports } } });
    }
    return route.continue();
  });
  await page.goto(base);
  await page.evaluate(async subjectId => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    await (await import('/js/data/api.js')).setEnrolled(subjectId, true);
  }, subject.subject_id);
  return { page, errors };
}

function assetFor(pack, unitName) {
  const file = 'aqagcsecs-assets/' + pack.papers[0].paper_id + '.json';
  return read(file).assets[unitName].sha256;
}

async function rendered(locator, expectedHash) {
  await locator.scrollIntoViewIfNeeded();
  const actual = await locator.evaluate(async image => {
    const deadline = Date.now() + 10000;
    const original = image.closest('a');
    while (!image.complete || !image.naturalWidth || !original?.href.startsWith('blob:')) {
      if (Date.now() > deadline) throw new Error('Did not render exact source image: ' + image.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 75));
    }
    const bytes = await (await fetch(original.href)).arrayBuffer();
    const hash = await crypto.subtle.digest('SHA-256', bytes);
    return Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, '0')).join('');
  });
  assert.equal(actual, expectedHash, await locator.getAttribute('data-math-image'));
}

async function selectPaper(page, paper, mode) {
  await page.goto(`${base}/#/practice?subject=${subject.subject_id}&mode=${mode}`);
  await page.locator(mode === 'individual' ? '[data-reset-filters]' : '[data-toggle-tree]').first().waitFor();
  if (mode === 'individual') await page.locator('[data-reset-filters]').first().click();
  await allTopics(page);
  const select = await reveal(page, 'select[data-filter="paper"]');
  const options = await select.locator('option').evaluateAll(rows => rows.filter(row => row.value).map(row => row.value).sort());
  assert.deepEqual(options, expectedOptions);
  if (paper.programming_language) {
    const choice = select.locator(`option[value="${paper.paper_id}"]`);
    assert((await choice.textContent()).includes(paper.programming_language));
  }
  await select.selectOption(paper.paper_id);
}

async function individual(page, pack) {
  const [paper] = pack.papers;
  await selectPaper(page, paper, 'individual');
  const status = page.locator('[data-output] [role=status]').first();
  assert.equal(Number((await status.textContent()).match(/\d+/)[0]), results(pack.questions));
  if (['1B', '2'].includes(paper.paper_code)) return;
  const unit = paper.paper_id + '_Q02_P1';
  await page.locator('[data-search]').fill('Complete the conditions and output');
  await page.waitForFunction(() => document.querySelector('[data-output] [role=status]')?.textContent.match(/\d+/)?.[0] === '1');
  const card = page.locator(`[data-card="${unit}"]`);
  await rendered(card.locator('.question-selected-part img'), assetFor(pack, 'Q02_P1.webp'));
  await rendered(card.locator('img[data-math-image$="Q02_stem.webp"]'), assetFor(pack, 'Q02_stem.webp'));
  await card.locator('[data-scheme]').click();
  await rendered(card.locator('.ms img'), assetFor(pack, 'Q02_P1_scheme.webp'));
  await card.locator('[data-report]').click();
  const reportLink = card.locator('[data-er-body] .erpanel__src a');
  await reportLink.waitFor();
  assert.equal(await reportLink.getAttribute('href'), paper.examiner_report_url + '#page=4');
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 1000 });
    await page.waitForFunction(w => document.documentElement.scrollWidth <= w, width);
  }
}

async function finish(page) {
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
}

async function customTest(page, pack) {
  const [paper] = pack.papers;
  await selectPaper(page, paper, 'timed_test');
  await page.locator('[data-tree-bulk=none]').click();
  await page.locator('[data-tree-search]').fill('3.2.1');
  await page.locator('[data-point="AQA_GCSE_CS_3.2.1"]').check();
  await page.locator('[data-topic-coverage=strict]').check();
  await page.locator('[data-difficulty=easy]').click();
  const preview = page.locator('.testlist li');
  await preview.first().waitFor();
  assert.equal(await preview.count(), 2);
  await page.locator('[data-start-test]').click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('.runner__list [data-answer]');
  await answers.first().waitFor();
  const ids = [1, 3].map(part => paper.paper_id + '_Q05_P' + part);
  assert.deepEqual(await answers.evaluateAll(inputs => inputs.map(input => input.dataset.answer)), ids);
  const written = ['The type of value a variable can store', paper.paper_code === '1A' ? 'double' : 'Double'];
  for (const [index, id] of ids.entries()) await page.locator(`[data-answer="${id}"]`).fill(written[index]);
  await finish(page);
  for (const id of ids) {
    const markbox = page.locator(`[data-markbox="${id}"]`);
    await markbox.waitFor();
    await pickMark(page, 1, markbox);
  }
  await page.locator('[data-save-results]').click();
  await page.locator('.result-hero__score').waitFor();
  assert.match(await page.locator('.result-hero__score').textContent(), /2\s*\/\s*2/);
  const crop = 'img[data-math-image$="Q05_P3_scheme.webp"]';
  const review = page.locator('.review-card > details').filter({ has: page.locator(crop) });
  await review.locator(':scope > summary').click();
  assert.equal(await review.locator('.answer-text').textContent(), written[1]);
  await rendered(review.locator(crop), assetFor(pack, 'Q05_P3_scheme.webp'));
  await page.reload();
  await page.locator('.result-hero__score').waitFor();
  assert.match(await page.locator('.result-hero__score').textContent(), /2\s*\/\s*2/);
}

async function fullSit(page, pack) {
  const [paper] = pack.papers;
  const assets = read('aqagcsecs-assets/' + paper.paper_id + '.json').assets;
  await page.goto(base + '/#/paper/' + subject.subject_id + '/' + paper.paper_id);
  await page.locator('.paper-qs__count').waitFor();
  assert.match(await page.locator('.paper-qs__count').textContent(), /90 marks/);
  for (const url of [paper.full_paper_pdf_url, paper.full_mark_scheme_pdf_url, paper.examiner_report_url, paper.assessment_resources[0].url]) {
    assert(await page.locator(`a[href="${url}"]`).count(), 'Publisher resource missing: ' + url);
  }
  await page.locator('[data-start=untimed]').first().click();
  await page.waitForURL(/#\/session\//);
  const answers = page.locator('.runner__list [data-answer]');
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(inputs => inputs.map(input => input.dataset.answer)), paper.question_ids);
  const shown = new Set();
  for (const crop of await page.locator('.runner__list img[data-math-image]').all()) {
    const link = await crop.getAttribute('data-math-image');
    assert(link.startsWith('assets/aqagcsecs/' + paper.paper_id + '/'));
    await rendered(crop, assets[path.basename(link)].sha256);
    shown.add(link);
  }
  assert.deepEqual(shown, new Set(pack.questions.flatMap(unit =>
    [unit.content.question_image_url, unit.context.stem_image_url].filter(Boolean))));
  await finish(page);
  const schemes = page.locator('.markcard img[data-math-image$="_scheme.webp"]');
  await schemes.first().waitFor();
  assert.deepEqual(await schemes.evaluateAll(nodes => nodes.map(node => node.dataset.mathImage)),
    pack.questions.map(unit => unit.content.mark_scheme_image_url));
  for (const crop of await schemes.all()) {
    const name = path.basename(await crop.getAttribute('data-math-image'));
    await rendered(crop, assets[name].sha256);
  }
  assert.match(await page.locator('[data-markbar]').textContent(), /0 of 37 marked · 0\/90/);
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}),
  });
  try {
    for (const pack of variants.slice(0, 2)) {
      const { page, errors } = await browserPage(browser);
      await individual(page, pack);
      await customTest(page, pack);
      await fullSit(page, pack);
      assert.deepEqual(errors, []);
      console.log(`${pack.papers[0].paper_code}: exact variant in both modes, saved 2/2, full 37-part sit and all 85 crops displayed with exact original links in Chromium`);
      await page.context().close();
    }
    const { page, errors } = await browserPage(browser);
    for (const controlPack of variants.slice(2)) await individual(page, controlPack);
    assert.deepEqual(errors, []);
    console.log('Pinned Python and common Paper 2 remain selectable with 37 and 44 practice entries');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
