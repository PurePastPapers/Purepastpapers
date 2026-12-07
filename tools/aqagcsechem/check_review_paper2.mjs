import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { startTestServer } from '../../tests/helpers/server.mjs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';
import { testPool, testEntries } from '../../js/engine/practice-modes.js';
import { buildTest } from '../../js/engine/test-builder.js';
import { isCompletePaper } from '../../js/engine/analytics.js';

const read = path => JSON.parse(readFileSync(path));
const root = process.cwd();
const pilot = resolve(process.env.PPP_CHEM_PILOT || resolve(root, 'data/imports/aqa-stem-first-pilot/8462/data'));
const group = resolve(process.argv[2] || 'data/imports/aqa-chemistry-8462-june-2025-paper2');
const form = process.argv[3];
const layouts = {
  '2F': {
    tier: 'Foundation', partCount: 57, assetCount: 152, priorParts: 7,
    held: 9, qpHeld: [28, 29, 30, 31], msHeld: [23, 24],
    levelPart: '10.1', extraPart: '05.1', extraSearch: 'Chromatography',
  },
  '2H': {
    tier: 'Higher', partCount: 44, assetCount: 119, priorParts: 6,
    held: 2, qpHeld: [4, 5, 6, 7], msHeld: [10, 11],
    levelPart: '03.1', extraPart: '08.3', extraSearch: 'Calculating rates of reactions',
  },
};
assert(Object.hasOwn(layouts, form), 'Pass 2F or 2H as the form');
const { tier, partCount, assetCount, priorParts, held, qpHeld, msHeld, levelPart, extraPart, extraSearch } = layouts[form];
const candidate = resolve(group, form);
const { subject, packs, report_entries } = read(`${pilot}/imports/aqagcsechem/integration-fragments.json`);
const full = read(`${candidate}/coverage.json`);
const pid = full.paper_id;
const sid = full.subject_id;
const paperFile = full.integration.pack.file;
const reportFile = full.integration.report.file;
const pack = read(`${candidate}/data/packs/${paperFile}`);
const former = read(`${pilot}/packs/${paperFile}`);
const assetFile = `aqagcsechem-assets/${pid}.json`;
const assets = read(`${candidate}/data/${assetFile}`).assets;
const formerAssets = read(`${pilot}/${assetFile}`).assets;
const report = read(`${candidate}/data/reports/${reportFile}`);
const [paper] = pack.papers;
const questions = pack.questions;
const spec = createSpecIndex();
spec.add(read(`${pilot}/specs/${sid}.json`));
const questionsById = new Map(questions.map(question => [question.question_id, question]));
const papersById = new Map([[pid, paper]]);
const digest = data => createHash('sha256').update(data).digest('hex');

for (const [path, expected] of Object.entries(read(`${group}/digests.json`))) {
  assert.equal(digest(readFileSync(`${group}/${path}`)), expected);
}
assert.equal(paper.coverage_status, 'partial');
assert(!isCompletePaper(paper));
assert.equal(paper.total_marks, 100);
assert.equal(full.held.question_number, held);
assert.equal(full.held.marks, 9);
assert.equal(full.held.printed_parts.length, 7);
assert.equal(questions.length, partCount);
assert.equal(paper.available_marks, 91);
assert.equal(questions.reduce((total, question) => total + question.marks, 0), 91);
assert.deepEqual(questions.slice(0, priorParts), former.questions);
for (const [name, item] of Object.entries(formerAssets)) assert.deepEqual(assets[name], item);
const issues = validateBundle({ subject, papers: [paper], questions, questionsById }, spec);
assert.equal(issues.length, 1);
assert.equal(issues[0].level, 'warning');
assert(issues[0].message.includes('partly extracted'));
for (const [path, item] of Object.entries(read(`${candidate}/digests.json`))) {
  const bytes = readFileSync(`${candidate}/${path}`);
  assert.equal(bytes.length, item.bytes);
  assert.equal(digest(bytes), item.sha256);
}
const seenAssets = new Set();
for (const question of questions) {
  for (const value of [...Object.values(question.content), ...Object.values(question.context)]) {
    if (typeof value !== 'string' || !value.startsWith('assets/')) continue;
    const name = value.split('/').at(-1);
    const raw = Buffer.from(assets[name].base64, 'base64');
    assert.equal(raw.toString('ascii', 8, 12), 'WEBP');
    assert.equal(digest(raw), assets[name].sha256);
    seenAssets.add(name);
  }
  assert.equal(question.tier, tier);
  assert.notEqual(Number(question.question_number), held);
  assert(question.provenance.source_regions.every(region => !qpHeld.includes(region.page)));
  assert(question.provenance.context_regions.every(region => !qpHeld.includes(region.page)));
  assert(question.provenance.scheme_regions.every(region => !msHeld.includes(region.page)));
  assert.deepEqual(question.depends_on_question_ids, []);
  assert.equal(question.context.official_resources[0].url, paper.insert_pdf_url);
  assert(sectionsFor(question, report).matches.some(match => match.relation === 'own'));
}
assert.equal(seenAssets.size, assetCount);
assert.equal(Object.keys(assets).length, assetCount);
assert(report.sections.every(section => !section.paras.length));
const pool = testPool(questions, papersById);
const built = buildTest(testEntries(pool, pool, questionsById), { minutes: 180, seed: 1 });
assert.equal(built.total_marks, 91);
assert.equal(new Set(built.question_ids).size, partCount);
console.log(`Static ${form}: ${partCount} parts, 91 attainable marks, ${assetCount} verified crops, ${partCount} part links, 0 schema errors, 1 expected coverage warning`);
if (process.env.PPP_SKIP_BROWSER === '1') process.exit(0);

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const launch = { headless: true };
if (process.env.PPP_CHROME_MODULE) {
  const runtime = require(resolve(process.env.PPP_CHROME_MODULE));
  launch.executablePath = await runtime.executablePath();
  launch.args = runtime.args;
} else if (process.env.PPP_CHROME_PATH) {
  launch.executablePath = process.env.PPP_CHROME_PATH;
}
const { base, server } = await startTestServer();
let browser;
try {
  browser = await chromium.launch(launch);
  const context = await browser.newContext({ serviceWorkers: 'block' });
  const overrides = new Map([
    ['/data/subjects.json', [...read('data/subjects.json').filter(item => item.subject_id !== sid), subject]],
    ['/data/packs/index.json', { packs: [...read('data/packs/index.json').packs.filter(item => item.subject_id !== sid), ...packs] }],
    ['/data/reports/index.json', { papers: { ...report_entries, [pid]: full.integration.report } }],
  ]);
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    const pathname = url.pathname;
    if (overrides.has(pathname)) return route.fulfill({ json: overrides.get(pathname) });
    if (pathname === `/data/packs/${paperFile}` || pathname === `/data/reports/${reportFile}` || pathname === `/data/${assetFile}`) {
      return route.fulfill({ json: read(`${candidate}${pathname}`) });
    }
    if ([`/data/specs/${sid}.json`, `/data/papers/${sid}.json`, `/data/questions/${sid}.json`].includes(pathname)
      || pathname.includes('/aqagcsechem/') || pathname.includes('/aqagcsechem-assets/')) {
      return route.fulfill({ json: read(`${pilot}/${pathname.slice(6)}`) });
    }
    return route.continue();
  });
  const page = await context.newPage({ viewport: { width: 1280, height: 900 } });
  page.setDefaultTimeout(15_000);
  await page.goto(base);
  await page.evaluate(async () => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    await (await import('/js/data/api.js')).setEnrolled('EDX_GCSE_CHEM_1CH0', false);
  });
  await page.goto(`${base}/#/subjects?level=gcse`);
  await page.locator('[data-search]').fill('Chemistry');
  await page.locator('.catalogue-card').filter({
    has: page.getByRole('heading', { name: 'Chemistry', exact: true }),
  }).locator('[data-enrol]').click();
  let dialog = page.locator('dialog[open]');
  await dialog.locator('.board-pick').filter({ hasText: '8462' }).click();
  await dialog.locator('.tier-pick').filter({ hasText: tier }).click();
  await dialog.locator('input[name=learned][value=all]').check({ force: true });
  await dialog.getByRole('button', { name: 'Add Chemistry', exact: false }).click();
  await dialog.waitFor({ state: 'hidden' });

  const routeMode = mode => `${base}/#/practice?subject=${sid}&mode=${mode}`;
  const paperSelect = page.locator('select[data-filter="paper"]');
  await page.goto(routeMode('individual'));
  await page.locator('[data-tier-bar] [aria-checked="true"]').getByText(tier).waitFor();
  await page.locator('[data-section="fpop-more"] summary').click();
  await paperSelect.selectOption(pid);
  await page.waitForFunction(count => {
    const status = document.querySelector('[data-output] [role="status"]')?.textContent;
    return status?.includes(String(count));
  }, partCount);
  const search = page.locator('[data-search]');
  const loadImage = async image => {
    await image.scrollIntoViewIfNeeded();
    await page.waitForFunction(el => el.complete && el.naturalWidth > 0, await image.elementHandle());
  };
  for (const [label, searchText] of [
    [levelPart, "Using the Earth's resources and sustainable development"],
    [extraPart, extraSearch],
  ]) {
    await search.fill(searchText);
    await search.press('Enter');
    const card = page.locator(`[data-card="${pid}_Q${label.replace('.', '_')}"]`);
    await card.waitFor();
    await loadImage(card.locator('.question-selected-part img').first());
    assert.equal(await card.getByRole('link', { name: 'Official periodic table (PDF)' }).getAttribute('href'), paper.insert_pdf_url);
    await card.locator('button[data-scheme]').click();
    await loadImage(card.locator('.ms img').first());
    await card.locator('button[data-report]').click();
    const reportPage = report.sections.find(section => section.id === `q-${label}`)?.pages[0];
    assert(Number.isInteger(reportPage), `${pid} ${label}: missing official report page in the staged bundle`);
    const expectedReportLink = `${report.source_url.split('#')[0]}#page=${reportPage}`;
    const reportBody = card.locator('[data-er-body]');
    try {
      await reportBody.locator(`a[href="${expectedReportLink}"]`).first().waitFor({ state: 'visible' });
    } catch (cause) {
      const foundLinks = await reportBody.locator('a').evaluateAll(anchors => anchors.map(anchor => anchor.href));
      throw new Error(
        `${pid} ${label}: expected visible report link ${expectedReportLink}; observed ${JSON.stringify(foundLinks)}`,
        { cause },
      );
    }
  }
  console.log(`Individual Questions ${form}: ${partCount} ${tier} parts and official level, diagram, scheme, report and periodic-table access`);

  await page.goto(routeMode('timed_test'));
  await page.locator('[data-minutes-input]').waitFor();
  if (!(await paperSelect.isVisible())) await page.locator('details.filter-details summary').getByText('Paper filters').click();
  await paperSelect.selectOption(pid);
  const minutes = page.locator('[data-minutes-input]');
  await minutes.fill('180');
  await minutes.press('Tab');
  await page.waitForFunction(count => document.querySelectorAll('[data-test-preview]').length === count, partCount);
  const preview = page.locator('.testpreview .glance > div');
  assert.equal(await preview.nth(1).innerText(), '91\nmarks');
  await page.locator('[data-start-test]').click();
  await page.waitForURL('**/#/session/**');
  await page.locator('button[data-finish]').first().click();
  dialog = page.locator('dialog[open]');
  await dialog.getByRole('button', { name: 'Finish', exact: true }).click();
  await page.locator('[data-markbox] [data-pick="0"]').first().click();
  await loadImage(page.locator('.ms img').first());
  await page.locator('[data-save-results]').click();
  await page.locator('dialog[open]').getByRole('button', { name: 'Save results', exact: true }).click();
  const review = page.locator('.review-card');
  await review.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await review.locator('summary').first().click();
  await loadImage(review.locator('.ms img, img[alt*="Mark scheme"]').first());
  console.log(`Build a Test ${form}: ${partCount} unique selected parts, 91 marks, start, self-mark and completed review`);

  await page.goto(`${base}/#/paper/${sid}/${pid}`);
  await page.getByText(/partly available here.*91 of 100 marks/).waitFor();
  await page.getByText(`Question ${held} (9 marks)`, { exact: false }).waitFor();
  assert.equal(await page.locator('button[data-start]').count(), 0);
  console.log(`Past Papers ${form}: 91 of 100 marks available, Question ${held} held, interactive full sitting disabled`);
} finally {
  await browser?.close();
  server.kill();
}
