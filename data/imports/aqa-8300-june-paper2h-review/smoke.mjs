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
const pid = 'AQA_8300_2025_JUNE_2H';
const slug = 'aqagcsemaths';
const importApp = path => import(pathToFileURL(resolve(app, path)));
const read = (base, path) => JSON.parse(readFileSync(resolve(base, path)));
const { validatePaper, validateQuestion } = await importApp('js/data/schema.js');
const { createSpecIndex } = await importApp('js/engine/spec-index.js');
const { sectionsFor } = await importApp('js/engine/examiner-report.js');
const { paperSessionQuestionIds } = await importApp('js/engine/paper-choice.js');
const packPath = `data/packs/${slug}/${pid}.json`;
const assetPath = `data/${slug}-assets/${pid}.json`;
const reportPath = `data/reports/${slug}/${pid}.json`;
const specPath = `data/specs/${sid}.json`;
const { papers: [paper], questions } = read(stage, packPath);
const assets = read(stage, assetPath).assets;
const report = read(stage, reportPath);
const spec = read(stage, specPath);
const evidence = read(stage, 'review-evidence.json');
const fragments = read(stage, 'index-fragment.json');
const source = read(new URL('.', import.meta.url).pathname, 'official-sources.json').records;
const qById = new Map(questions.map(question => [question.question_id, question]));
const specIndex = createSpecIndex();
specIndex.add(spec);

assert.equal(paper.total_marks, 80);
assert.equal(paper.available_marks, 80);
assert.equal(paper.official_paper_code, '8300/2H');
assert.equal(paper.calculator, true);
assert.equal(questions.length, 32);
assert.equal(questions.reduce((sum, q) => sum + q.marks, 0), 80);
assert.deepEqual(validatePaper(paper, { questionsById: qById, subjectId: sid }), []);
assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, qById), paper.question_ids);
assert.deepEqual(evidence.units.map(unit => unit.question_id), paper.question_ids);
assert.equal(paper.assessment_resources[0].url, source.find(doc => doc.kind === 'insert').url);
const wholeHistogram = evidence.units.find(unit => unit.question_part === '19');
assert.deepEqual(wholeHistogram.shared_context_pages, [18]);
assert.equal(wholeHistogram.question_page, 19);
assert.deepEqual(evidence.units.find(unit => unit.question_part === '25').scheme_pages, [28, 29]);
assert.equal(report.source_url, source.find(doc => doc.kind === 'examiner_report').url);
assert.equal(report.sections.length, 32);
assert.ok(report.sections.every(section => section.paras.length === 0 && !section.img));

for (const [index, q] of questions.entries()) {
  const check = evidence.units[index];
  assert.deepEqual(validateQuestion(q, { specIndex, subjectId: sid, paperIds: new Set([pid]) }), []);
  assert.equal(q.tier, 'Higher');
  assert.equal(q.marks, check.printed_marks);
  assert.equal(q.part_label, q.scheme_part);
  assert.ok(check.scheme_method_caps.every(cap => cap === q.marks));
  const pages = sectionsFor(q, report).matches.flatMap(({ section }) => section.pages);
  assert.deepEqual([...new Set(pages)], check.report_pages);
  for (const dependency of q.depends_on_question_ids || []) {
    const previous = paper.question_ids.indexOf(dependency);
    assert.ok(previous >= 0 && previous < index);
  }
}
assert.equal(Object.keys(assets).length, 76);
for (const asset of Object.values(assets)) {
  const binary = Buffer.from(asset.base64, 'base64');
  assert.equal(binary.subarray(8, 12).toString(), 'WEBP');
  assert.equal(createHash('sha256').update(binary).digest('hex'), asset.sha256);
}
for (const entry of read(stage, 'generated-digests.json').files) {
  const bytes = readFileSync(resolve(stage, entry.path));
  assert.equal(bytes.length, entry.bytes);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), entry.sha256);
}
console.log('Static recorded coverage passed: 32 units, 80 marks, 32 report headings and 76 decoded images.');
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
    [`/${packPath}`]: { pack_id: pid.toLowerCase(), papers: [paper], questions },
    [`/${assetPath}`]: read(stage, assetPath),
    [`/${reportPath}`]: report,
    [`/${specPath}`]: spec,
    [`/data/papers/${sid}.json`]: [],
    [`/data/questions/${sid}.json`]: [],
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

  async function selectPaper(mode) {
    await page.goto(`${base}/#/practice?subject=${sid}&mode=${mode}`);
    const tier = page.locator('[data-practice-tier="Higher"]');
    await tier.click();
    assert.equal(await tier.getAttribute('aria-checked'), 'true');
    const paperFilter = await reveal(page, '[data-filter="paper"]');
    await paperFilter.selectOption(pid);
    assert.equal(await paperFilter.locator('option:checked').textContent(), paper.title);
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

  await selectPaper('individual');
  const histogram = qById.get(pid + '_Q19_U01');
  const card = page.locator(`[data-card="${histogram.question_id}"]`);
  assert.ok((await card.locator('.qcard__ref').textContent()).includes(paper.title));
  const toggle = card.locator('[data-open]');
  if (await toggle.getAttribute('aria-expanded') === 'false') await toggle.click();
  await imageLoaded(card, histogram.context.stem_image_url);
  await imageLoaded(card, histogram.content.question_image_url);
  await card.locator('[data-scheme]').click();
  await imageLoaded(card, histogram.content.mark_scheme_image_url);
  await card.locator('[data-report]').click();
  await card.locator(`[data-er-body] a[href="${paper.examiner_report_url}#page=6"]`).first().waitFor();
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

  await selectPaper('timed_test');
  await page.locator('[data-minutes="90"]').click();
  await page.locator('[data-start-test]').click();
  await page.waitForURL('**/#/session/**');
  const test = await session();
  assert.ok(test.question_ids.every(id => qById.has(id)));
  const selected = test.question_ids.map(id => qById.get(id));
  assert.equal(test.total_marks, selected.reduce((sum, q) => sum + q.marks, 0));
  assert.equal(new Set(test.question_ids).size, test.question_ids.length);
  for (const number of ['03', '08']) {
    const earlier = test.question_ids.indexOf(`${pid}_Q${number}_U01`);
    const later = test.question_ids.indexOf(`${pid}_Q${number}_U02`);
    assert.ok(earlier >= 0 && later > earlier, `Missing ordered Q${number} parts in the custom test`);
  }
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await page.getByRole('heading', { name: 'Mark your answers' }).waitFor();
  for (const question of selected) {
    const field = page.locator(`[data-markbox="${question.question_id}"]`);
    assert.equal(Number(await field.locator('[data-markpick]').getAttribute('data-max')), question.marks);
    await pickMark(page, Math.min(2, question.marks), field);
  }
  await page.locator('[data-save-results]').click();
  await page.locator('.review-card__marks').first().waitFor();
  await page.reload();
  await page.locator('.review-card__marks').first().waitFor();
  const saved = await session();
  assert.deepEqual(saved.question_ids, test.question_ids);
  assert.equal(saved.total_marks, test.total_marks);
  for (const question of selected) assert.equal(saved.marks[question.question_id], Math.min(2, question.marks));
  assert.deepEqual(errors, []);
  console.log(`Browser passed Individual Questions and linked source assets, the 32-part 80-mark full paper, and ${selected.length} saved custom-test part marks on a ${saved.total_marks}-mark cap with Q3 and Q8 preserved in order.`);
} finally {
  await browser.close();
  server.kill();
}
