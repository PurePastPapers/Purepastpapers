// Real browser smoke for the AQA 7042 pack with the integration fragments applied in this browser only.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { startTestServer } from '../tests/helpers/server.mjs';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const read = path => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url)));
const subject = read('imports/aqahist/subject-registry-fragment.json');
const packs = read('imports/aqahist/pack-index-fragment.json');
const reports = read('imports/aqahist/report-index-fragment.json');
const sid = subject.subject_id;
const paperId = 'AQA_7042_2025_JUNE_1A';
const partialId = 'AQA_7042_2025_JUNE_1C';
const { server, base } = await startTestServer();
let browser;

try {
  browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  const page = await browser.newPage({ viewport: { width: 1280, height: 940 }, acceptDownloads: true });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/data/subjects.json', async route => {
    const response = await route.fetch();
    const subjects = await response.json();
    await route.fulfill({ response, json: [...subjects.filter(row => row.subject_id !== sid), subject] });
  });
  await page.route('**/data/packs/index.json', route => route.fulfill({ json: packs }));
  await page.route('**/data/reports/index.json', route => route.fulfill({ json: reports }));
  await page.goto(base);
  await page.evaluate(async id => {
    const demo = await import('/js/data/demo.js');
    const api = await import('/js/data/api.js');
    await demo.enterDemoAccount();
    await api.setEnrolled(id, true);
  }, sid);
  const practice = `${base}/#/practice?subject=${sid}&mode=individual`;
  await page.goto(practice);
  await page.locator('[data-module-routes]').click();
  const routeDialog = page.getByRole('dialog');
  await routeDialog.locator('input[name="route-level"][value="7042"]').check();
  assert.equal(await routeDialog.locator('input[name="route-7042"][value="1C+2C"]').count(), 0);
  assert.equal(await routeDialog.locator('input[name="route-7042"][value="1D+2F"]').count(), 0);
  const routeCard = routeDialog.locator('label.tier-pick').filter({
    has: page.locator('input[name="route-7042"][value="1A+2A"]'),
  });
  await routeCard.locator('.tier-pick__card').click();
  await routeDialog.getByRole('button', { name: 'Save modules' }).click();
  await page.waitForFunction(async id => {
    const api = await import('/js/data/api.js');
    return api.getProgress().preferences.moduleRoutes[id]?.routes?.['7042'] === '1A+2A';
  }, sid);
  await page.evaluate(async id => {
    const api = await import('/js/data/api.js');
    const repo = await import('/js/data/content-repository.js');
    const spec = await repo.ensureSpec(id);
    const points = spec.sections.filter(option => ['1A', '2A'].includes(option.code))
      .flatMap(option => option.topics.flatMap(topic => topic.points.map(point => point.id)));
    await api.setLearned(points, true);
  }, sid);
  await page.reload();


  const loaded = async selector => {
    await page.waitForFunction(selector => {
      const image = document.querySelector(selector);
      if (!image) return false;
      if (image.complete && image.naturalWidth && image.src.startsWith('blob:')) return true;
      image.scrollIntoView({ block: 'nearest' });
      return false;
    }, selector);
    await page.waitForFunction(selector => {
      const image = document.querySelector(selector);
      return image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:');
    }, selector);
  };

  await page.locator('[data-search]').waitFor();
  await page.locator('[data-search]').fill('Papacy’s reasons for the calling');
  await loaded(`[data-question-resources="${paperId}_Q01_U01"] img`);
  await loaded('.question-selected-part img');
  await page.locator('[data-scheme]').first().click();
  await loaded('.ms img');
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 940 });
    await page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth);
  }
  const reportQuestion = 'AQA_7042_2024_JUNE_2A_Q02_U01';
  await page.locator('[data-search]').fill(reportQuestion.slice(0, -8));
  await page.locator(`button[data-report="${reportQuestion}"]`).click();
  await page.locator(`[data-er-panel="${reportQuestion}"]`).getByRole('link', { name: 'Page 4', exact: true }).waitFor();
  console.log('Individual Questions: route-scoped source material, scheme, and examiner feedback loaded across four widths');

  await page.getByRole('tab', { name: 'Build a test' }).click();
  await page.locator('[data-minutes="90"]').click();
  await page.getByRole('button', { name: 'Export PDF', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Prepare PDF', exact: true }).click();
  const savePdf = page.getByRole('link', { name: 'Download question paper', exact: true });
  await savePdf.waitFor();
  const download = page.waitForEvent('download', { timeout: 15000 });
  await savePdf.click();
  assert.match((await download).suggestedFilename(), /\.pdf$/i);
  await page.getByRole('dialog').getByRole('button', { name: 'Not yet', exact: true }).click();
  await page.getByRole('button', { name: 'Start test', exact: true }).click();
  const answers = page.locator('.runner textarea[data-answer]');
  await answers.first().fill('History test answer for local self-marking');
  const testId = new URL(page.url()).hash.split('/').at(-1);
  const testIds = await answers.evaluateAll(fields => fields.map(field => field.dataset.answer));
  assert.ok(testIds.length > 0);
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const zeroes = page.locator('[data-markbox] [data-nudge="-1"]');
  await zeroes.first().waitFor();
  for (const button of await zeroes.all()) await button.click();
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  const saved = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id), testId);
  assert.equal(saved.kind, 'custom_test');
  assert.equal(Object.keys(saved.marks).length, testIds.length);
  assert.equal(saved.result.marks_awarded, 0);
  console.log('Build a Test: PDF export, answer entry, explicit zero marking, and saved review');

  await page.goto(`${base}/#/paper/${sid}/${paperId}`);
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
  const choice = page.getByRole('dialog');
  await choice.getByText('Section B · Choose 2', { exact: true }).waitFor();
  await choice.getByLabel('Question 02', { exact: true }).check();
  await choice.getByLabel('Question 04', { exact: true }).check();
  await choice.getByRole('button', { name: 'Continue', exact: true }).click();
  await answers.first().waitFor();
  assert.deepEqual(await answers.evaluateAll(fields => fields.map(field => field.dataset.answer)),
    ['01', '02', '04'].map(n => `${paperId}_Q${n}_U01`));
  assert.match(await page.locator('.runner__paper-instructions').textContent(), /two of Questions 02–04/);
  assert.match(await page.locator('.runner__paper-instructions a').first().getAttribute('href'), /^https:\/\/cdn\.sanity\.io/);
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const nudges = page.locator('[data-nudge="1"]');
  await nudges.first().waitFor();
  for (const button of await nudges.all()) await button.click();
  assert.match(await page.locator('[data-markbar]').textContent(), /3 of 3 marked · 3\/80 so far/);
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  assert.match(await page.locator('.result-hero__max').textContent(), /\/ 80/);
  await page.goto(`${base}/#/paper/${sid}/${partialId}`);
  await page.getByText(/only partly available here/).waitFor();
  assert.equal(await page.locator('[data-start]').count(), 0);
  assert.deepEqual(errors, []);
  console.log('Full papers: choose two essays, save out of 80, and view an official partial PDF');
} finally {
  await browser?.close();
  server.kill();
}
