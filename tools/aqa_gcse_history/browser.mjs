import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { startTestServer } from '../../tests/helpers/server.mjs';
import { courseKey } from '../../js/data/courses.js';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const read = file => JSON.parse(readFileSync(new URL('../../data/' + file, import.meta.url)));
const fragment = file => read('imports/aqagcsehistory/' + file + '.json');
const subject = fragment('subject-registry-fragment');
const sid = subject.subject_id;
const paperId = 'AQA_8145_2025_JUNE_2AA';
const sample = paperId + '_Q04_U01';
const pack = read('packs/aqagcsehistory/' + paperId + '.json');
assert.equal(courseKey(subject), 'gcse-history');
assert.equal(courseKey(read('subjects.json').find(item => item.subject_id === 'OCR_GCSE_HIST_J411')), 'gcse-history');

const { server, base } = await startTestServer();
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  const context = await browser.newContext({ viewport: { width: 1280, height: 940 }, serviceWorkers: 'block' });
  const reportIndex = read('reports/index.json');
  const subjects = read('subjects.json');
  const packs = read('packs/index.json');
  const routes = {
    '/data/subjects.json': [...subjects.filter(row => row.subject_id !== sid), subject],
    '/data/packs/index.json': { ...packs, packs: [...packs.packs.filter(row => row.subject_id !== sid), ...fragment('pack-index-fragment')] },
    '/data/reports/index.json': { ...reportIndex, papers: { ...reportIndex.papers, ...fragment('report-index-fragment') } },
  };
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    if (Object.hasOwn(routes, url.pathname)) return route.fulfill({ json: routes[url.pathname] });
    return route.continue();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', item => { if (item.type() === 'warning') console.warn(item.text().split('\n')[0]); });
  await page.goto(base);
  await page.evaluate(async id => {
    const demo = await import('/js/data/demo.js');
    const api = await import('/js/data/api.js');
    await demo.enterDemoAccount();
    await api.setEnrolled(id, true);
    const repo = await import('/js/data/content-repository.js');
    const spec = await repo.ensureSpec(id);
    const points = spec.sections.filter(option => ['1AB', '1BA', '2AA', '2BC'].includes(option.code))
      .flatMap(option => option.topics.flatMap(topic => topic.points.map(point => point.id)));
    await api.setLearned(points, true);
  }, sid);
  const loadedImage = async selector => page.waitForFunction(selector => {
    const image = document.querySelector(selector);
    if (image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:')) return true;
    image?.scrollIntoView({ block: 'nearest' });
    return false;
  }, selector);
  await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
  await page.getByRole('button', { name: 'Choose modules' }).click();
  const dialog = page.getByRole('dialog');
  for (const [label, code] of [['Period study', '1AB'], ['Wider world depth study', '1BA'],
    ['Thematic study', '2AA'], ['British depth study', '2BC']]) {
    await dialog.getByLabel(label, { exact: true }).selectOption(code);
  }
  await dialog.getByRole('button', { name: 'Save modules' }).click();
  await page.waitForFunction(async id => {
    const api = await import('/js/data/api.js');
    return api.getProgress().preferences.moduleRoutes[id]?.routes?.['8145'] === '1AB+1BA+2AA+2BC';
  }, sid);
  await page.reload();
  await page.locator('[data-search]').fill('main factor in the development of public health');
  await loadedImage('.question-selected-part img');
  await page.locator('[data-scheme]').first().click();
  await loadedImage('.ms img');
  await page.locator(`[data-report="${sample}"]`).click();
  const reportPanel = page.locator(`[data-er-panel="${sample}"]`);
  const report = fragment('report-index-fragment')[paperId];
  const metadata = read('reports/' + report.file);
  const pageNumber = metadata.sections.find(section => section.targets[0].q === '4').pages[0];
  await reportPanel.locator(`a[href="${report.source_url}#page=${pageNumber}"]`).first().waitFor();
  assert.equal(metadata.sections.every(section => !section.paras.length), true);
  assert.equal(pack.questions.find(question => question.question_id === sample).marks, 20);
  for (const width of [390, 1280]) {
    await page.setViewportSize({ width, height: 940 });
    await page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth);
  }
  console.log('Individual Questions: option route persisted, prompt and scheme load, Q04 cap 20, per-question AQA report link');
  await page.getByRole('tab', { name: 'Build a test' }).click();
  await page.locator('[data-minutes="90"]').click();
  await page.getByRole('button', { name: 'Start test', exact: true }).click();
  const answers = page.locator('.runner textarea[data-answer]');
  await answers.first().fill('Synthetic written response for local self-marking.');
  await loadedImage('.runner img');
  const testId = new URL(page.url()).hash.split('/').at(-1);
  const testIds = await answers.evaluateAll(fields => fields.map(field => field.dataset.answer));
  assert.ok(testIds.length > 0);
  for (const id of testIds) assert.match(id, /^AQA_8145_\d{4}_(?:JUNE|NOVEMBER)_(?:1AB|1BA|2AA|2BC)_Q\d{2}_U01$/);
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const nudges = page.locator('[data-markbox] [data-nudge="1"]');
  await nudges.first().waitFor();
  for (const button of await nudges.all()) await button.click();
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  const saved = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id), testId);
  assert.equal(saved.kind, 'custom_test');
  assert.equal(Object.keys(saved.marks).length, testIds.length);
  assert.equal(saved.result.marks_awarded, testIds.length);
  console.log(`Build a Test: ${testIds.length} scoped prompts, self-marked and saved to Review`);
  await page.goto(`${base}/#/paper/${sid}/${paperId}`);
  await page.getByText(/only partly available here/).waitFor();
  assert.equal(await page.locator('[data-start]').count(), 0);
  for (const url of [pack.papers[0].full_paper_pdf_url, pack.papers[0].full_mark_scheme_pdf_url, pack.papers[0].resource_booklet_pdf_url]) {
    await page.locator(`a[href="${url}"]`).first().waitFor();
  }
  assert.deepEqual(errors, []);
  console.log('Option booklet: 36 of 44 available, official paper, scheme and source booklet linked, full sitting disabled');
} finally {
  await browser?.close();
  server.kill();
}
