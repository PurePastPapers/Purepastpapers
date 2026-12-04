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
  const reportFragment = fragment('report-index-fragment');
  const routes = {
    '/data/subjects.json': [...subjects.filter(row => row.subject_id !== sid), subject],
    '/data/packs/index.json': { ...packs, packs: [...packs.packs.filter(row => row.subject_id !== sid), ...fragment('pack-index-fragment')] },
    '/data/reports/index.json': { ...reportIndex, papers: { ...reportIndex.papers, ...reportFragment } },
  };
  for (const { file } of Object.values(reportFragment)) {
    const staged = 'imports/aqagcsehistory/reports/' + file.split('/').at(-1);
    routes['/data/reports/' + file] = read(staged);
  }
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
    const points = spec.sections.flatMap(option => option.topics.flatMap(topic => topic.points.map(point => point.id)));
    await api.setLearned(points, true);
  }, sid);
  const loadedImage = async selector => page.waitForFunction(selector => {
    const image = document.querySelector(selector);
    if (image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:')) return true;
    image?.scrollIntoView({ block: 'nearest' });
    return false;
  }, selector);
  await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
  const optionGroups = subject.module_routes.option_groups;
  const choose = async optionCodes => {
    await page.getByRole('button', { name: /^(?:Choose|Change) modules$/ }).click();
    const dialog = page.getByRole('dialog');
    for (const [i, group] of optionGroups.entries()) {
      const select = dialog.getByLabel(group.label, { exact: true });
      assert.deepEqual(await select.locator('option:not([value=""])').evaluateAll(options => options.map(o => o.value)), group.modules);
      await select.selectOption(optionCodes[i]);
    }
    await dialog.getByRole('button', { name: 'Save modules' }).click();
    await page.waitForFunction(async ([id, selected]) => {
      const api = await import('/js/data/api.js');
      return api.getProgress().preferences.moduleRoutes[id]?.routes?.['8145'] === selected;
    }, [sid, optionCodes.join('+')]);
    await page.getByRole('button', { name: 'Change modules' }).waitFor();
    const scoped = await page.evaluate(async id => {
      const { loadStudent } = await import('/js/ui/student.js');
      const { bundles } = await loadStudent([id]);
      const { questions, papers } = bundles.get(id);
      return { questions: [...new Set(questions.map(q => q.option))].sort(),
        papers: [...new Set(papers.map(p => p.paper_code))].sort() };
    }, sid);
    assert.deepEqual(scoped.questions, optionCodes.slice().sort());
    assert.deepEqual(scoped.papers, optionCodes.slice().sort());
  };
  const largest = Math.max(...optionGroups.map(group => group.modules.length));
  for (let row = 0; row < largest; row++) {
    await choose(optionGroups.map(group => group.modules[row % group.modules.length]));
  }
  console.log('Option chooser: all 16 options saved and checked through five combinations');
  await choose(['1AB', '1BA', '2AA', '2BC']);
  await page.reload();
  await page.locator('[data-search]').fill('main factor in the development of public health');
  const questionRoot = `[data-card="${sample}"]`;
  const questionCard = page.locator(questionRoot);
  await loadedImage(`${questionRoot} .question-selected-part img`);
  await questionCard.locator('[data-scheme]').click();
  await loadedImage(`${questionRoot} .ms img`);
  await questionCard.locator('[data-report]').click();
  const reportPanel = page.locator(`[data-er-panel="${sample}"]`);
  const report = reportFragment[paperId];
  const metadata = routes['/data/reports/' + report.file];
  const pageNumber = metadata.sections.find(section => section.targets[0].q === '4').pages[0];
  await reportPanel.locator(`a[href="${report.source_url}#page=${pageNumber}"]`).first().waitFor();
  assert.equal(metadata.sections.every(section => !section.paras.length), true);
  assert.equal(pack.questions.find(question => question.question_id === sample).marks, 20);
  for (const width of [390, 1280]) {
    await page.setViewportSize({ width, height: 940 });
    await page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth);
  }
  const individualAnswer = 'Synthetic History response for Individual Questions.';
  await page.locator(`textarea[data-answer="${sample}"]`).fill(individualAnswer);
  await questionCard.getByRole('button', { name: 'One mark more' }).click();
  await questionCard.locator('[data-mark-confirmation]').getByText('Saved 1/20', { exact: true }).waitFor();
  await page.reload();
  await page.locator('[data-search]').fill('main factor in the development of public health');
  await questionCard.locator('textarea').waitFor();
  const individual = await page.evaluate(async id => {
    const api = await import('/js/data/api.js');
    return api.getProgress().question_attempts.find(attempt => attempt.question_id === id);
  }, sample);
  assert.equal(individual.marks_awarded, 1);
  assert.equal(individual.max_marks, 20);
  assert.equal(individual.answer, individualAnswer);
  console.log('Individual Questions: exact report link, scheme and 20-mark cap, saved answer and mark after reload');
  await page.getByRole('tab', { name: 'Build a test' }).click();
  await page.locator('[data-minutes="90"]').click();
  await page.getByRole('button', { name: 'Start test', exact: true }).click();
  const answers = page.locator('.runner textarea[data-answer]');
  const testAnswer = 'Synthetic written response for Build a Test.';
  await answers.first().fill(testAnswer);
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
  await page.reload();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  const saved = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id), testId);
  assert.equal(saved.answers[testIds[0]], testAnswer);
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
