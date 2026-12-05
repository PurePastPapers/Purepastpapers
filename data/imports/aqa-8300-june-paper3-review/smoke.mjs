import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [appArg, stageArg, baseArg] = process.argv.slice(2).filter(arg => arg !== '--static-only');
const app = resolve(appArg);
const stage = resolve(stageArg);
const paper1 = resolve(baseArg);
const sid = 'AQA_GCSE_MATH_8300';
const forms = [
  { code: '3F', tier: 'Foundation', count: 37, reportHeadings: 36, example: 'Q07_U02', linked: [['Q02_U01', 'Q02_U02'], ['Q03_U01', 'Q03_U02'], ['Q14_U01', 'Q14_U02']] },
  { code: '3H', tier: 'Higher', count: 32, reportHeadings: 32, example: 'Q06_U01', linked: [['Q13_U01', 'Q13_U02', 'Q13_U03']] },
];
const slug = 'aqagcsemaths';
const importApp = path => import(pathToFileURL(resolve(app, path)));
const read = (base, path) => JSON.parse(readFileSync(resolve(base, path)));
const { validatePaper, validateQuestion } = await importApp('js/data/schema.js');
const { createSpecIndex } = await importApp('js/engine/spec-index.js');
const { sectionsFor } = await importApp('js/engine/examiner-report.js');
const { paperSessionQuestionIds } = await importApp('js/engine/paper-choice.js');
const specPath = `data/specs/${sid}.json`;
const spec = read(stage, specPath);
const evidence = read(stage, 'review-evidence.json').papers;
const fragments = read(stage, 'index-fragment.json');
const source = read(new URL('.', import.meta.url).pathname, 'official-sources.json').records;
const specIndex = createSpecIndex();
specIndex.add(spec);
const contentResponses = { [`/${specPath}`]: spec };
let numberOfAssets = 0;

for (const form of forms) {
  const pid = form.pid = `AQA_8300_2025_JUNE_${form.code}`;
  const packPath = `data/packs/${slug}/${pid}.json`;
  const assetPath = `data/${slug}-assets/${pid}.json`;
  const reportPath = `data/reports/${slug}/${pid}.json`;
  const pack = read(stage, packPath);
  const { papers: [paper], questions } = pack;
  const assetCatalog = read(stage, assetPath);
  const report = read(stage, reportPath);
  const qById = new Map(questions.map(question => [question.question_id, question]));
  Object.assign(form, { paper, qById });
  contentResponses[`/${packPath}`] = pack;
  contentResponses[`/${assetPath}`] = assetCatalog;
  contentResponses[`/${reportPath}`] = report;

  assert.equal(paper.total_marks, 80);
  assert.equal(paper.available_marks, 80);
  assert.equal(paper.official_paper_code, `8300/${form.code}`);
  assert.equal(paper.calculator, true);
  assert.equal(questions.length, form.count);
  assert.equal(questions.reduce((sum, q) => sum + q.marks, 0), 80);
  assert.deepEqual(validatePaper(paper, { questionsById: qById, subjectId: sid }), []);
  assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, qById), paper.question_ids);
  assert.deepEqual(evidence[pid].units.map(unit => unit.question_id), paper.question_ids);
  const exact = kind => source.find(doc => doc.kind === kind && doc.file_name.includes(`8300${form.code}`)).url;
  assert.equal(paper.assessment_resources[0].url, exact('insert'));
  assert.equal(paper.full_paper_pdf_url, exact('question_paper'));
  assert.equal(paper.full_mark_scheme_pdf_url, exact('mark_scheme'));
  assert.equal(report.source_url, exact('examiner_report'));
  assert.equal(report.sections.length, form.reportHeadings);
  assert.ok(report.sections.every(section => section.paras.length === 0 && !section.img));

  for (const [index, question] of questions.entries()) {
    const check = evidence[pid].units[index];
    assert.deepEqual(validateQuestion(question, { specIndex, subjectId: sid, paperIds: new Set([pid]) }), []);
    assert.equal(question.tier, form.tier);
    assert.equal(question.marks, check.printed_marks);
    assert.equal(question.part_label, question.scheme_part);
    assert.ok(check.scheme_method_caps.every(cap => cap === question.marks));
    const pages = sectionsFor(question, report).matches.flatMap(({ section }) => section.pages);
    assert.deepEqual([...new Set(pages)], check.report_pages);
    for (const dependency of question.depends_on_question_ids || []) {
      const previous = paper.question_ids.indexOf(dependency);
      assert.ok(previous >= 0 && previous < index);
    }
  }
  for (const asset of Object.values(assetCatalog.assets)) {
    const binary = Buffer.from(asset.base64, 'base64');
    assert.equal(binary.subarray(8, 12).toString(), 'WEBP');
    assert.equal(createHash('sha256').update(binary).digest('hex'), asset.sha256);
    numberOfAssets++;
  }
}
const [foundation, higher] = forms;
for (const [form, part, pages] of [[foundation, '18', [20, 21]], [higher, '5', [7, 8]], [higher, '21', [22, 23]]]) {
  assert.deepEqual(evidence[form.pid].units.find(unit => unit.question_part === part).scheme_pages, pages);
}
const foundationReport = contentResponses[`/data/reports/${slug}/${foundation.pid}.json`];
assert.deepEqual(foundationReport.sections.find(section => section.heading === 'Question 14a+b').targets,
  [{ q: '14', part: '(a)' }, { q: '14', part: '(b)' }]);
for (const entry of read(stage, 'generated-digests.json').files) {
  const bytes = readFileSync(resolve(stage, entry.path));
  assert.equal(bytes.length, entry.bytes);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), entry.sha256);
}
console.log(`Static verified both 80-mark caps, 69 unit schemas and tariffs, 68 official report headings and ${numberOfAssets} decoded WebP checksums.`);
if (process.argv.includes('--static-only')) process.exit(0);

const require = createRequire(pathToFileURL(resolve(app, 'tools/serve.mjs')));
const { chromium } = require('playwright');
const { pickMark, reveal } = require('./browser-results.cjs');
const { startTestServer } = await importApp('tests/helpers/server.mjs');
const { base, server } = await startTestServer();
const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM || undefined, headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 930 }, serviceWorkers: 'block' });
  page.setDefaultTimeout(11000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  const subject = read(paper1, `data/imports/${slug}/catalogue-fragment.json`);
  const subjects = read(app, 'data/subjects.json').filter(item => item.subject_id !== sid);
  const packs = read(app, 'data/packs/index.json').packs.filter(pack => pack.subject_id !== sid);
  const responses = {
    '/data/subjects.json': [...subjects, subject],
    '/data/packs/index.json': { packs: [...packs, ...fragments.packs] },
    '/data/reports/index.json': { papers: fragments.reports, unavailable: {} },
    '/data/curriculum/index.json': { mappings: [] },
    [`/data/papers/${sid}.json`]: [],
    [`/data/questions/${sid}.json`]: [],
    ...contentResponses,
  };
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    if (url.pathname in responses) return route.fulfill({ json: responses[url.pathname] });
    return route.continue();
  });
  await page.goto(base);
  await page.evaluate(async subject => {
    await (await import('/js/data/demo.js')).enterDemoAccount();
    await (await import('/js/data/api.js')).setEnrolled(subject, true);
  }, sid);

  async function selectPaper(mode, form) {
    await page.goto(`${base}/#/practice?subject=${sid}&mode=${mode}`);
    const tier = page.locator(`[data-practice-tier="${form.tier}"]`);
    await tier.click();
    assert.equal(await tier.getAttribute('aria-checked'), 'true');
    const paperFilter = await reveal(page, '[data-filter="paper"]');
    await paperFilter.selectOption(form.pid);
    assert.equal(await paperFilter.locator('option:checked').textContent(), form.paper.title);
  }
  async function imageLoaded(scope, url) {
    const image = scope.locator(`img[data-math-image="${url}"]`).first();
    await image.scrollIntoViewIfNeeded();
    await page.waitForFunction(url => {
      return [...document.querySelectorAll('img[data-math-image]')].some(image =>
        image.dataset.mathImage === url && image.complete && image.naturalWidth > 0 && image.src.startsWith('blob:'));
    }, url);
  }
  async function session() {
    return page.evaluate(async () => {
      const id = location.hash.split('/').at(-1);
      return (await import('/js/data/api.js')).getSession(id);
    });
  }

  for (const form of forms) {
    const { pid, paper, qById } = form;
    await selectPaper('individual', form);
    const question = qById.get(`${pid}_${form.example}`);
    const card = page.locator(`[data-card="${question.question_id}"]`);
    assert.ok((await card.locator('.qcard__ref').textContent()).includes(paper.title));
    const toggle = card.locator('[data-open]');
    if (await toggle.getAttribute('aria-expanded') === 'false') await toggle.click();
    await imageLoaded(card, question.context.stem_image_url);
    for (const intro of question.context.intros || []) await imageLoaded(card, intro.image_url);
    await imageLoaded(card, question.content.question_image_url);
    await card.locator('[data-scheme]').click();
    await imageLoaded(card, question.content.mark_scheme_image_url);
    await card.locator('[data-report]').click();
    const [reportPage] = evidence[pid].units.find(unit => unit.question_id === question.question_id).report_pages;
    await card.locator(`[data-er-body] a[href="${paper.examiner_report_url}#page=${reportPage}"]`).first().waitFor();
    const formula = paper.assessment_resources[0];
    assert.equal(await card.getByRole('link', { name: formula.label }).first().getAttribute('href'), formula.url);
    const paperLink = await card.getByRole('link', { name: 'View full paper' }).getAttribute('href');
    assert.equal(paperLink, '#/paper/' + sid + '/' + pid);

    await page.goto(base + '/' + paperLink);
    await page.locator(`a[href="${paper.full_paper_pdf_url}"]`).first().waitFor();
    await page.locator(`a[href="${paper.full_mark_scheme_pdf_url}"]`).first().waitFor();
    await page.locator('[data-start="timed"]').click();
    await page.waitForURL('**/#/session/**');
    const whole = await session();
    assert.equal(whole.total_marks, 80);
    assert.deepEqual(whole.question_ids, paper.question_ids);

    await selectPaper('timed_test', form);
    await page.locator('[data-minutes="90"]').click();
    await page.locator('[data-start-test]').click();
    await page.waitForURL('**/#/session/**');
    const test = await session();
    assert.equal(test.question_ids.length, form.count);
    assert.ok(test.question_ids.every(id => qById.has(id)));
    const selected = test.question_ids.map(id => qById.get(id));
    assert.equal(test.total_marks, 80);
    assert.equal(test.total_marks, selected.reduce((sum, q) => sum + q.marks, 0));
    assert.equal(new Set(test.question_ids).size, test.question_ids.length);
    for (const linked of form.linked) {
      const order = linked.map(part => test.question_ids.indexOf(`${pid}_${part}`));
      assert.ok(order[0] >= 0 && order.slice(1).every((i, index) => i > order[index]), `Invalid linked order ${linked}`);
    }
    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    await page.getByRole('heading', { name: 'Mark your answers' }).waitFor();
    for (const q of selected) {
      const field = page.locator(`[data-markbox="${q.question_id}"]`);
      assert.equal(Number(await field.locator('[data-markpick]').getAttribute('data-max')), q.marks);
      await pickMark(page, Math.min(2, q.marks), field);
    }
    await page.locator('[data-save-results]').click();
    await page.locator('.review-card__marks').first().waitFor();
    await page.reload();
    await page.locator('.review-card__marks').first().waitFor();
    const saved = await session();
    assert.deepEqual(saved.question_ids, test.question_ids);
    assert.equal(saved.total_marks, test.total_marks);
    for (const q of selected) assert.equal(saved.marks[q.question_id], Math.min(2, q.marks));
    console.log(`Browser ${form.tier} Paper 3 passed Individual Questions, both source-linked full and custom 80-mark sessions, and ${selected.length} exact part marks after reload.`);
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
  server.kill();
}
