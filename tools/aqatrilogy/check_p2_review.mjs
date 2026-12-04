import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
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
const baseline = path => JSON.parse(execFileSync('git', [
  'show', `1324ac562fc56cac66fb6d0a0d14e728ea9e1160:${path}`,
], { cwd: root }));
const group = resolve(process.argv[2] || 'data/imports/aqa-trilogy-8464-june-2025-p2');
const form = process.argv[3];
const layouts = {
  P2F: {
    tier: 'Foundation', partCount: 37, assetCount: 98, held: 6,
    levelPart: '07.2', graphPart: '02.5', graphSearch: 'Properties of electromagnetic waves',
  },
  P2H: {
    tier: 'Higher', partCount: 21, assetCount: 63, held: 1,
    levelPart: '02.2', graphPart: '06.2', graphSearch: 'Work done and energy transfer',
  },
};
assert(Object.hasOwn(layouts, form), 'Pass P2F or P2H as the form');
const { tier, partCount, assetCount, held, levelPart, graphPart, graphSearch } = layouts[form];
const candidate = resolve(group, form);
const [subject] = baseline('data/imports/aqatrilogy/catalogue-fragment.json');
const full = read(`${candidate}/coverage.json`);
const pid = full.paper_id;
const sid = full.subject_id;
const [paperFile, reportFile] = [full.integration.pack.file, full.integration.report.file];
const pack = read(`${candidate}/data/packs/${paperFile}`);
const assetFile = `aqatrilogy-assets/${pid}.json`;
const assets = read(`${candidate}/data/${assetFile}`).assets;
const report = read(`${candidate}/data/reports/${reportFile}`);
const [paper] = pack.papers;
const questions = pack.questions;
const specData = baseline(`data/specs/${sid}.json`);
const spec = createSpecIndex();
spec.add(specData);
const questionsById = new Map(questions.map(question => [question.question_id, question]));
const papersById = new Map([[pid, paper]]);
const digest = data => createHash('sha256').update(data).digest('hex');

for (const [path, expected] of Object.entries(read(`${group}/digests.json`))) {
  assert.equal(digest(readFileSync(`${group}/${path}`)), expected);
}
assert.equal(paper.coverage_status, 'partial');
assert(!isCompletePaper(paper));
assert.equal(paper.total_marks, 70);
assert.equal(full.held.question_number, held);
assert.equal(full.held.marks, 9);
assert.equal(full.held.printed_parts.length, 6);
assert.equal(questions.length, partCount);
assert.equal(paper.available_marks, 61);
assert.equal(questions.reduce((total, question) => total + question.marks, 0), 61);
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
  assert(question.provenance.source_regions.every(region => !full.held.question_pages.includes(region.page)));
  assert(question.provenance.full_question_regions.every(region => !full.held.question_pages.includes(region.page)));
  assert(question.provenance.full_scheme_regions.every(region => !full.held.scheme_pages.includes(region.page)));
  assert(question.provenance.context_regions.every(region => !full.held.question_pages.includes(region.page)));
  assert(question.provenance.scheme_regions.every(region => !full.held.scheme_pages.includes(region.page)));
  assert.deepEqual(question.depends_on_question_ids, []);
  assert.equal(question.context.official_resources[0].url, paper.data_sheet_url);
  assert.equal(question.provenance.reviewer_type, 'model');
  assert(question.provenance.topic_review);
  assert(sectionsFor(question, report).matches.some(match => match.relation === 'own'));
}
assert.equal(seenAssets.size, assetCount);
assert.equal(Object.keys(assets).length, assetCount);
assert(report.sections.every(section => !section.paras.length));
const pool = testPool(questions, papersById);
const built = buildTest(testEntries(pool, pool, questionsById), { minutes: 180, seed: 1 });
assert.equal(built.total_marks, 61);
assert.equal(new Set(built.question_ids).size, partCount);
console.log(`Static ${form}: ${partCount} parts, 61 attainable marks, ${assetCount} verified crops, ${partCount} part links, 0 schema errors, 1 expected coverage warning`);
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
  const overlays = Object.keys(layouts).map(key => [key, read(`${group}/${key}/coverage.json`)]);
  const overrides = new Map([
    ['/data/subjects.json', [...read('data/subjects.json').filter(item => item.subject_id !== sid), subject]],
    ['/data/packs/index.json', {
      packs: [...read('data/packs/index.json').packs.filter(item => item.subject_id !== sid),
        ...overlays.map(([, manifest]) => manifest.integration.pack)],
    }],
    ['/data/reports/index.json', {
      papers: Object.fromEntries(overlays.map(([, manifest]) => [manifest.paper_id, manifest.integration.report])),
    }],
    [`/data/specs/${sid}.json`, specData],
    [`/data/papers/${sid}.json`, []],
    [`/data/questions/${sid}.json`, []],
  ]);
  for (const [key, manifest] of overlays) {
    for (const path of [`/data/packs/${manifest.integration.pack.file}`,
      `/data/reports/${manifest.integration.report.file}`, `/data/aqatrilogy-assets/${manifest.paper_id}.json`]) {
      overrides.set(path, read(`${group}/${key}${path}`));
    }
  }
  await context.route('**/*', route => {
    const { origin, pathname } = new URL(route.request().url());
    if (origin !== base) return route.abort();
    return overrides.has(pathname) ? route.fulfill({ json: overrides.get(pathname) }) : route.continue();
  });
  const page = await context.newPage({ viewport: { width: 1280, height: 900 } });
  page.setDefaultTimeout(15_000);
  await page.goto(base);
  await page.evaluate(async () => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    await (await import('/js/data/api.js')).setEnrolled('EDX_GCSE_COMBSCI_1SC0', false);
  });
  await page.goto(`${base}/#/subjects?level=gcse`);
  await page.locator('[data-search]').fill('Combined Science');
  await page.locator('.catalogue-card').filter({
    has: page.getByRole('heading', { name: 'Combined Science', exact: true }),
  }).locator('[data-enrol]').click();
  let dialog = page.locator('dialog[open]');
  await dialog.locator('.board-pick').filter({ hasText: '8464' }).click();
  await dialog.locator('[data-board-loading]').waitFor({ state: 'hidden' });
  assert(await dialog.locator(`input[name="board"][value="${sid}"]`).isChecked());
  await dialog.locator(`input[name="tier"][value="${tier}"]`).check({ force: true });
  await dialog.locator('input[name=learned][value=all]').check({ force: true });
  await dialog.getByRole('button', { name: 'Add Combined Science', exact: false }).click();
  try {
    await dialog.waitFor({ state: 'hidden' });
  } catch (cause) {
    throw new Error(
      `${form}: board and tier enrolment did not close: ${await dialog.locator('.modal__error').textContent()}`,
      { cause },
    );
  }

  const routeMode = mode => `${base}/#/practice?subject=${sid}&mode=${mode}`;
  const paperSelect = page.locator('select[data-filter="paper"]');
  await page.goto(routeMode('individual'));
  await page.locator('[data-tier-bar] [aria-checked="true"]').getByText(tier).waitFor();
  const physics = page.locator('[data-practice-science="Physics"]');
  if (await physics.getAttribute('aria-checked') !== 'true') await physics.click();
  await page.locator('[data-section="fpop-more"] summary').click();
  await paperSelect.selectOption(pid);
  await page.waitForFunction(count => {
    const status = document.querySelector('[data-output] [role="status"]')?.textContent;
    return status?.includes(String(count));
  }, partCount);
  const search = page.locator('[data-search]');
  const cropSelector = assetPath => `img[data-math-image="${assetPath}"]`;
  const loadImage = async (scope, assetPath) => {
    const selector = `${scope} ${cropSelector(assetPath)}`;
    try {
      await page.waitForFunction(target => {
        // Search updates replace cards. Resolve the current image on every poll.
        const image = document.querySelector(target);
        if (!image?.isConnected || image.closest('details:not([open])')) return false;
        const box = image.getBoundingClientRect();
        if (box.top >= innerHeight || box.bottom < 0) image.scrollIntoView({ block: 'nearest' });
        return image.isConnected && image.currentSrc.startsWith('blob:')
          && image.currentSrc === image.src && image.parentElement?.href === image.currentSrc
          && image.complete && image.naturalWidth > 0 && image.naturalHeight > 0;
      }, selector);
    } catch (cause) {
      throw new Error(`${pid}: did not load the attached official crop ${assetPath} in ${scope}`, { cause });
    }
  };
  for (const [label, searchText] of [
    [levelPart, "Newton's Second Law"],
    [graphPart, graphSearch],
  ]) {
    await search.fill(searchText);
    await search.press('Enter');
    const question = questionsById.get(`${pid}_Q${label.replace('.', '_')}`);
    const cardScope = `[data-card="${question.question_id}"]`;
    const card = page.locator(cardScope);
    await loadImage(`${cardScope} .question-selected-part`, question.content.question_image_url);
    if (label === graphPart) {
      await loadImage(`${cardScope} .question-resources`, question.context.stem_image_url);
      const contextScope = `${cardScope} [data-question-context]`;
      await page.locator(`${contextScope} summary`).click();
      await loadImage(contextScope, question.context.full_question_image_url);
    }
    assert.equal(await card.getByRole('link', { name: /AQA physics equations sheet/ }).getAttribute('href'), paper.data_sheet_url);
    await card.locator('button[data-scheme]').click();
    await loadImage(`${cardScope} .ms`, question.content.mark_scheme_image_url);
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
  console.log(`Individual Questions ${form}: ${partCount} ${tier} parts and official level, diagram, scheme, report and equations-sheet access`);

  await page.goto(routeMode('timed_test'));
  await page.locator('[data-minutes-input]').waitFor();
  if (await physics.getAttribute('aria-checked') !== 'true') await physics.click();
  if (!(await paperSelect.isVisible())) await page.locator('details.filter-details summary').getByText('Paper filters').click();
  await paperSelect.selectOption(pid);
  const minutes = page.locator('[data-minutes-input]');
  await minutes.fill('180');
  await minutes.press('Tab');
  await page.waitForFunction(count => document.querySelectorAll('[data-test-preview]').length === count, partCount);
  const preview = page.locator('.testpreview .glance > div');
  assert.equal(await preview.nth(1).innerText(), '61\nmarks');
  await page.locator('[data-start-test]').click();
  await page.waitForURL('**/#/session/**');
  await page.locator('button[data-finish]').first().click();
  dialog = page.locator('dialog[open]');
  await dialog.getByRole('button', { name: 'Finish', exact: true }).click();
  const markBox = page.locator('[data-markbox]').first();
  const markedQuestion = questionsById.get(await markBox.getAttribute('data-markbox'));
  await markBox.locator('[data-pick="0"]').click();
  const markedScheme = markedQuestion.content.mark_scheme_image_url;
  await loadImage('.ms', markedScheme);
  await page.locator('[data-save-results]').click();
  await page.locator('dialog[open]').getByRole('button', { name: 'Save results', exact: true }).click();
  const review = page.locator('.review-card');
  await review.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  const reviewItem = review.locator(':scope > details').filter({
    has: page.locator(cropSelector(markedScheme)),
  });
  await reviewItem.locator(':scope > summary').click();
  await loadImage('.review-card .ms', markedScheme);
  console.log(`Build a Test ${form}: ${partCount} unique selected parts, 61 marks, start, self-mark and completed review`);

  await page.goto(`${base}/#/paper/${sid}/${pid}`);
  await page.getByText(/partly available here.*61 of 70 marks/).waitFor();
  await page.getByText(`Question ${held} (9 marks)`, { exact: false }).waitFor();
  assert.equal(await page.locator('button[data-start]').count(), 0);
  console.log(`Past Papers ${form}: 61 of 70 marks available, Question ${held} held, interactive full sitting disabled`);
} finally {
  await browser?.close();
  server.kill();
}
