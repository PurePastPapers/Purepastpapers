// Replay the actual pupil routes with only the staged catalogue items added in this browser.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';
import { linkGroups } from '../../js/engine/linked-parts.js';
import { canSitPaper, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
import { testEntries, testPool } from '../../js/engine/practice-modes.js';
import { questionsForTier } from '../../js/engine/tiers.js';
import { startTestServer } from '../../tests/helpers/server.mjs';
import browserResults from '../browser-results.cjs';

const read = path => JSON.parse(readFileSync(new URL('../../data/' + path, import.meta.url), 'utf8'));
const dir = 'imports/aqagcsephysics/';
const subject = read(dir + 'subject.json');
const specIndex = createSpecIndex();
specIndex.add(read('specs/' + subject.subject_id + '.json'));
const appendedPacks = read(dir + 'pack-index-fragment.json');
const reportIndex = read(dir + 'report-index-fragment.json');
const packs = appendedPacks.map(({ file }) => read('packs/' + file));
const papers = packs.flatMap(pack => pack.papers);
const questions = packs.flatMap(pack => pack.questions);
const questionsById = new Map(questions.map(q => [q.question_id, q]));
const papersById = new Map(papers.map(p => [p.paper_id, p]));
const issues = validateBundle({ subject, papers, questions, questionsById }, specIndex);
assert.deepEqual(issues, []);

const groups = linkGroups(questionsById, papersById);
const foundation = papers.find(paper => paper.tier === 'Foundation');
const higher = papers.find(paper => paper.tier === 'Higher');
const linkedIds = [foundation.paper_id + '_Q03_2', foundation.paper_id + '_Q03_3'];
const groupId = 'LINKED_' + linkedIds[0];
assert.deepEqual([...groups], [[groupId, linkedIds]]);
for (const paper of papers) {
  const isFoundation = paper.tier === 'Foundation';
  const pool = testPool(questionsForTier([...questionsById.values()], paper.tier, papersById), papersById);
  assert.deepEqual(pool.map(q => q.question_id), paper.question_ids);
  assert.equal(paper.coverage_status, 'complete');
  assert.equal(paper.available_marks, 100);
  assert.equal(paper.total_marks, 100);
  assert.equal(pool.length, isFoundation ? 58 : 39);
  assert.equal(testEntries(pool, pool, questionsById).length, isFoundation ? 57 : 39);
  assert.equal(canSitPaper(paper, { hasQuestions: true }), true);
  assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, questionsById), paper.question_ids);
  const report = read('reports/' + reportIndex.papers[paper.paper_id].file);
  assert.equal(report.source_pages, paper.tier === 'Foundation' ? 10 : 11);
  assert.equal(report.coverage_status, 'page_only');
  for (const question of pool) {
    const match = sectionsFor(question, report);
    assert.equal(match.scope, 'part');
    assert.equal(match.matches.length, 1);
    assert.deepEqual(match.matches[0].section.paras, []);
  }
  const assets = read('aqagcsephysics-assets/' + paper.paper_id + '.json').assets;
  const refs = [...new Set([...JSON.stringify(pool).matchAll(/assets\/aqagcsephysics\/[A-Z0-9_]+\/([A-Za-z0-9_]+\.webp)/g)]
    .map(match => match[1]))].sort();
  assert.deepEqual(Object.keys(assets).sort(), refs);
  for (const asset of Object.values(assets)) {
    const bytes = Buffer.from(asset.base64, 'base64');
    assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
    assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
  }
  console.log(paper.official_paper_code, paper.tier, pool.length, 'parts', paper.available_marks, 'marks', refs.length, 'verified crops');
}

if (process.argv.includes('--data-only')) process.exit(0);
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { base, server } = await startTestServer();
let browser;
try {
  const executablePath = process.env.PPP_TEST_CHROMIUM;
  browser = await chromium.launch(executablePath ? { executablePath } : {});
  const context = await browser.newContext({ viewport: { width: 1280, height: 960 }, serviceWorkers: 'block' });
  const overlays = new Map([
    ['/data/subjects.json', [...read('subjects.json'), subject]],
    ['/data/packs/index.json', { packs: [...read('packs/index.json').packs, ...appendedPacks] }],
    ['/data/reports/index.json', reportIndex],
  ]);
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    return overlays.has(url.pathname) ? route.fulfill({ json: overlays.get(url.pathname) }) : route.continue();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(10_000);
  await page.goto(base);
  await page.evaluate(async id => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    const api = await import('/js/data/api.js');
    await api.setEnrolled(id, true);
    await api.setPreference('tiers', { ...api.getProgress().preferences.tiers, [id]: 'Higher' });
  }, subject.subject_id);

  const route = mode => base + '/#/practice?subject=' + subject.subject_id + '&mode=' + mode;
  const second = higher.paper_id + '_Q03_3';
  const cardSelector = '[data-card="' + second + '"]';
  await page.goto(route('individual'));
  const initialTier = page.locator('[data-tier-prompt]').getByRole('button', { name: 'Higher', exact: true });
  await initialTier.or(page.locator('[data-reset-filters]').first()).first().waitFor();
  if (await initialTier.isVisible()) await initialTier.click();
  await page.locator('[data-tier-bar]').waitFor();
  const covered = page.locator('[data-covered]').first();
  if (await covered.isChecked()) await covered.click({ force: true });
  const card = page.locator(cardSelector);
  await card.waitFor();
  assert.equal(await page.locator('[data-card^="AQA_8463_2025_JUNE_1F_"]').count(), 0);
  await card.locator('.question-resources img').first().scrollIntoViewIfNeeded();
  await page.waitForFunction(selector => document.querySelector(selector + ' .question-resources img')?.naturalWidth > 0, cardSelector);
  await card.getByRole('link', { name: /Physics Equations Sheet/ }).waitFor();
  await card.locator('[data-scheme]').click();
  await card.locator('.ms img').first().scrollIntoViewIfNeeded();
  await page.waitForFunction(selector => document.querySelector(selector + ' .ms img')?.naturalWidth > 0, cardSelector);
  await card.locator('[data-report]').click();
  await card.locator('.er-sec a[href$="#page=5"]').waitFor();
  console.log('Browser Individual Questions opened Higher 03.3, earlier diagrams, insert, part scheme, and official page 5 report');

  const review = page.getByRole('heading', { name: 'Review', exact: true });
  const captured = async () => page.evaluate(async () => {
    const api = await import('/js/data/api.js');
    return api.getSession(location.hash.split('/').at(-1));
  });
  async function saveTrial(session, creditedId) {
    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    await page.getByRole('heading', { name: 'Mark your answers', exact: true }).waitFor();
    assert.equal(await page.locator('.markcard [data-markpick]').count(), session.question_ids.length);
    for (const questionId of session.question_ids) {
      const markbox = page.locator('[data-markbox="' + questionId + '"]');
      await browserResults.pickMark(page, Number(questionId === creditedId), markbox);
    }
    await page.locator('[data-save-results]').click();
    await review.waitFor();
    await page.reload();
    await review.waitFor();
    assert.equal(await page.locator('.result-hero__value').textContent(), '1');
    assert.match(await page.locator('.result-hero__max').textContent(), new RegExp('/\\s*' + session.total_marks + '$'));
  }


  async function buildAndReview(paper) {
    await page.goto(route('timed_test'));
    await page.locator('[data-practice-tier="' + paper.tier + '"][aria-checked="true"]').waitFor();
    await page.locator('[data-tree-bulk="all"]').click();
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    assert.equal(await page.locator('.ms').count(), 0);
    const built = await captured();
    assert.equal(built.kind, 'custom_test');
    assert(built.question_ids.length > 0 && built.question_ids.every(id => paper.question_ids.includes(id)));
    assert.equal(new Set(built.question_ids).size, built.question_ids.length);
    assert.equal(built.total_marks, built.question_ids.reduce((sum, id) => sum + questionsById.get(id).marks, 0));
    await saveTrial(built, built.question_ids[0]);
    console.log('Browser ' + paper.tier + ' Build a Test used only its own tier and reopened saved Review with the exact custom total');
  }

  async function sitAndReview(paper, lastPart, creditedId) {
    await page.goto(base + '/#/paper/' + subject.subject_id + '/' + paper.paper_id);
    await page.locator('a[href="' + paper.data_sheet_url + '"]').first().waitFor();
    await page.locator('[data-start="timed"]').click();
    await page.waitForURL(/#\/session\//);
    const full = await captured();
    assert.equal(full.kind, 'full_paper');
    assert.equal(full.total_marks, 100);
    assert.equal(full.time_limit_minutes, 105);
    assert.deepEqual(full.question_ids, paper.question_ids);
    await page.locator('textarea[data-answer="' + lastPart + '"]').waitFor();
    await saveTrial(full, creditedId);
    console.log('Browser full ' + paper.tier + ' Paper 1 reopened Review at 1/100 with ' + full.question_ids.length + ' official part IDs and 105 minutes');
  }

  await buildAndReview(higher);
  await sitAndReview(higher, higher.question_ids.at(-1), second);

  await page.goto(route('individual'));
  await page.locator('[data-practice-tier="Foundation"]').click();
  await page.locator('[data-practice-tier="Foundation"][aria-checked="true"]').waitFor();
  const foundationCard = page.locator('[data-card="' + foundation.paper_id + '_Q02_5"]');
  await foundationCard.waitFor();
  assert.equal(await page.locator('[data-card^="AQA_8463_2025_JUNE_1H_"]').count(), 0);
  await foundationCard.locator('[data-report]').click();
  await foundationCard.locator('.er-sec a[href$="#page=4"]').waitFor();
  const group = page.locator('[data-group="' + groupId + '"]');
  await group.waitFor();
  assert.deepEqual(await group.locator('[data-answer]').evaluateAll(nodes => nodes.map(n => n.dataset.answer)), linkedIds);
  assert.equal(await group.locator('img[data-math-image$="CTX_decay_graph.webp"]').count(), 1);
  await group.locator('[data-scheme]').click();
  await page.waitForFunction(id => {
    const images = [...document.querySelectorAll('[data-group="' + id + '"] .ms img')];
    return images.length === 2 && images.every(img => img.naturalWidth > 0);
  }, groupId);
  console.log('Browser Foundation Individual Questions showed the ordered 03.2/03.3 group, one graph, two schemes and exact report links');

  await page.evaluate(async id => {
    const api = await import('/js/data/api.js');
    await api.setPreference('tiers', { ...api.getProgress().preferences.tiers, [id]: 'Foundation' });
  }, subject.subject_id);
  await buildAndReview(foundation);
  await sitAndReview(foundation, linkedIds[1], linkedIds[0]);
} finally {
  await browser?.close();
  server.kill();
}
