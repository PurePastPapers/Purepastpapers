import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { startTestServer } from '../../tests/helpers/server.mjs';
import { validatePaper, validateQuestion } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';

const sid = 'AQA_GCSE_MATH_8300';
const read = path => JSON.parse(readFileSync(new URL('../../' + path, import.meta.url), 'utf8'));
const fragment = name => read('data/imports/aqagcsemaths/' + name + '.json');
const reports = fragment('report-index-fragment');
const packs = fragment('pack-index-fragment');
const documents = fragment('source-manifest').records;
const subjects = read('data/subjects.json');
assert.equal(subjects.some(subject => subject.subject_id === sid), false);
assert.equal(subjects.filter(subject => subject.subject_id === 'EDX_GCSE_MATH_1MA1').length, 1);
const specIndex = createSpecIndex();
specIndex.add(read('data/specs/' + sid + '.json'));
let units = 0;
let marks = 0;
for (const entry of packs) {
  const { papers: [paper], questions } = read('data/packs/' + entry.file);
  const report = read('data/reports/' + reports[paper.paper_id].file);
  const catalogue = read('data/aqagcsemaths-assets/' + paper.paper_id + '.json');
  assert.equal(paper.coverage_status, 'partial');
  assert.equal(paper.total_marks, 80);
  const questionsById = new Map(questions.map(question => [question.question_id, question]));
  const issues = validatePaper(paper, { questionsById, subjectId: sid });
  assert.equal(issues.length, 1);
  assert.equal(issues[0].level, 'warning');
  assert.match(issues[0].message, /paper is only partly extracted/);
  assert.deepEqual(paper.question_ids, [...questionsById.keys()]);
  assert.equal(paper.available_marks, questions.reduce((sum, question) => sum + question.marks, 0));
  for (const question of questions) {
    const evidence = question.provenance;
    assert.deepEqual(validateQuestion(question, { specIndex, paperIds: new Set([paper.paper_id]), subjectId: sid }), []);
    assert.equal(question.tier, paper.tier);
    assert.equal(question.question_number, '1');
    assert.equal(question.scheme_question_number, '1');
    assert.equal(question.part_label, question.scheme_part);
    assert.ok(question.include_in_custom_pool);
    assert.ok(documents.some(doc => doc.sha256 === evidence.question_source_sha256 && doc.url === paper.full_paper_pdf_url));
    assert.ok(documents.some(doc => doc.sha256 === evidence.scheme_source_sha256 && doc.url === paper.full_mark_scheme_pdf_url));
    assert.ok(sectionsFor(question, report).matches.some(({ section }) => section.pages.includes(4)));
    assert.ok(report.sections.every(({ paras }) => paras.length === 0));
  }
  for (const asset of Object.values(catalogue.assets)) {
    const binary = Buffer.from(asset.base64, 'base64');
    assert.equal(binary.subarray(8, 12).toString(), 'WEBP');
    assert.equal(createHash('sha256').update(binary).digest('hex'), asset.sha256);
  }
  units += questions.length;
  marks += paper.available_marks;
}
assert.deepEqual({ units, marks }, { units: 10, marks: 12 });
console.log('Schema, exact source attribution, marks, report scopes and lossless asset checks passed.');
if (process.argv.includes('--static-only')) process.exit(0);

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const { pickMark } = require('../browser-results.cjs');
const { base, server } = await startTestServer();
try {
  const browser = await chromium.launch({
    executablePath: process.env.PPP_TEST_CHROMIUM || undefined,
    headless: true,
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1100, height: 850 }, serviceWorkers: 'block' });
    page.setDefaultTimeout(8500);
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    const overlays = {
      '/data/subjects.json': [...subjects, fragment('catalogue-fragment')],
      '/data/packs/index.json': { packs: [...read('data/packs/index.json').packs, ...packs] },
      '/data/reports/index.json': { papers: reports, unavailable: {} },
    };
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin !== base) return route.abort();
      if (url.pathname in overlays) return route.fulfill({ json: overlays[url.pathname] });
      return route.continue();
    });
    await page.goto(base);
    await page.evaluate(async subject => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      await api.setEnrolled(subject, true);
    }, sid);
    await page.goto(base + '/#/practice?subject=' + sid + '&mode=individual');
    const all = page.locator('[data-card]');
    await all.first().waitFor();
    assert.equal(await all.count(), 10);
    await page.locator('[data-practice-tier="Foundation"]').click();
    await page.waitForFunction(() => document.querySelectorAll('[data-card]').length === 7);
    const foundation = page.locator('[data-card="AQA_8300_2025_JUNE_1F_Q01_U01"]');
    const questionToggle = foundation.locator('[data-open]');
    if (await questionToggle.getAttribute('aria-expanded') === 'false') await questionToggle.click();
    async function imageLoaded(selector) {
      const image = page.locator(selector).first();
      await image.scrollIntoViewIfNeeded();
      await page.waitForFunction(selector => {
        const el = document.querySelector(selector);
        return el?.complete && el.naturalWidth > 0 && el.src.startsWith('blob:');
      }, selector);
    }
    await imageLoaded('.question-selected-part img');
    await foundation.locator('[data-scheme]').click();
    await imageLoaded('.ms img');
    await foundation.locator('[data-report]').click();
    await foundation.locator('[data-er-body] a[href$="#page=4"]').first().waitFor();
    await foundation.getByRole('link', { name: /2025 Foundation formulae sheet/ }).first().waitFor();
    const paperLink = await foundation.getByRole('link', { name: 'View full paper' }).getAttribute('href');
    await page.goto(base + '/' + paperLink);
    await page.getByText(/4 of 80 marks/).first().waitFor();
    assert.equal(await page.locator('[data-start]').count(), 0);
    await page.goto(base + '/#/practice?subject=' + sid + '&mode=individual');
    await page.locator('[data-practice-tier="Higher"]').click();
    await page.waitForFunction(() => document.querySelectorAll('[data-card]').length === 3);
    await page.locator('[data-mode="timed_test"]').click();
    await page.locator('[data-start-test]').click();
    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    await page.getByRole('heading', { name: 'Mark your answers' }).waitFor();
    await imageLoaded('.ms img');
    const marksInputs = page.locator('[data-markbox]');
    assert.equal(await marksInputs.count(), 3);
    const maxMarks = await marksInputs.locator('[data-markpick]').evaluateAll(
      pickers => pickers.map(picker => Number(picker.dataset.max)),
    );
    assert.deepEqual([...maxMarks].sort(), [1, 1, 3]);
    for (let i = 0; i < maxMarks.length; i++) await pickMark(page, maxMarks[i] === 3 ? 2 : 0, marksInputs.nth(i));
    await page.locator('[data-save-results]').click();
    const reviewMarks = page.locator('.review-card__marks');
    await reviewMarks.first().waitFor();
    assert.deepEqual((await reviewMarks.allTextContents()).sort(), ['0/1', '0/1', '2/3']);
    await page.reload();
    await reviewMarks.first().waitFor();
    assert.deepEqual((await reviewMarks.allTextContents()).sort(), ['0/1', '0/1', '2/3']);
    assert.deepEqual(errors, []);
    console.log('Local browser passed Individual Questions, Foundation/Higher filters, PDF links, Build a Test and saved review.');
  } catch (error) {
    for (const page of browser.contexts().flatMap(context => context.pages())) {
      console.error(await page.evaluate(() => ({ url: location.href, headings: [...document.querySelectorAll('h1, h2')].map(h => h.textContent).slice(0, 15), cards: document.querySelectorAll('[data-card]').length, schemes: document.querySelectorAll('[data-scheme]').length })));
    }
    throw error;
  } finally {
    await browser.close();
  }
} finally {
  server.kill();
}
