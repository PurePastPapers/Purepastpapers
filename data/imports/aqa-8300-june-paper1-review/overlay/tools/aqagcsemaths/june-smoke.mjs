import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { startTestServer } from '../../tests/helpers/server.mjs';
import { validatePaper, validateQuestion } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';

const sid = 'AQA_GCSE_MATH_8300';
const readBytes = path => readFileSync(new URL('../../' + path, import.meta.url));
const read = path => JSON.parse(readBytes(path));
const fragment = name => read('data/imports/aqagcsemaths/' + name + '.json');
const packEntries = fragment('pack-index-fragment');
const reportEntries = fragment('report-index-fragment');
const sourceEvidence = fragment('june-2025-paper-1-evidence').papers;
const paperIds = ['AQA_8300_2025_JUNE_1F', 'AQA_8300_2025_JUNE_1H'];
const specIndex = createSpecIndex();
specIndex.add(read('data/specs/' + sid + '.json'));
const papersById = new Map();
const questionsById = new Map();
for (const [index, pid] of paperIds.entries()) {
  const { papers: [paper], questions } = read('data/packs/aqagcsemaths/' + pid + '.json');
  papersById.set(pid, paper);
  const report = read('data/reports/' + reportEntries[pid].file);
  const { assets } = read('data/aqagcsemaths-assets/' + pid + '.json');
  const expectedCount = index ? 32 : 40;
  assert.equal(paper.total_marks, 80);
  assert.equal(paper.available_marks, 80);
  assert.equal(questions.length, expectedCount);
  assert.equal(questions.reduce((sum, unit) => sum + unit.marks, 0), 80);
  assert.deepEqual(sourceEvidence[pid].units.map(unit => unit.question_id), paper.question_ids);
  const own = new Map(questions.map(q => [q.question_id, q]));
  assert.deepEqual(validatePaper(paper, { questionsById: own, subjectId: sid }), []);
  assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, own), paper.question_ids);
  const encountered = new Set();
  for (const question of questions) {
    assert.deepEqual(validateQuestion(question, { specIndex, paperIds: new Set([pid]), subjectId: sid }), []);
    assert.equal(question.tier, paper.tier);
    assert.equal(question.part_label, question.scheme_part);
    assert.ok((question.depends_on_question_ids || []).every(id => encountered.has(id)));
    assert.ok(sectionsFor(question, report).matches.length);
    encountered.add(question.question_id);
    questionsById.set(question.question_id, question);
  }
  assert.ok(report.sections.every(section => section.paras.length === 0 && !section.img));
  for (const asset of Object.values(assets)) {
    const binary = Buffer.from(asset.base64, 'base64');
    assert.equal(binary.subarray(8, 12).toString(), 'WEBP');
    assert.equal(createHash('sha256').update(binary).digest('hex'), asset.sha256);
  }
}
const higher12 = questionsById.get(paperIds[1] + '_Q12_U01');
assert.deepEqual(higher12.provenance.scheme_regions.map(region => region.page), [12, 13]);
const higher17b = questionsById.get(paperIds[1] + '_Q17_U02');
assert.equal(higher17b.depends_on_question_ids, undefined);
assert.match(higher17b.context.figures[0].image_url, /Q17_tree\.webp$/);
for (const entry of fragment('file-digests').files) {
  const bytes = readBytes(entry.path);
  assert.equal(bytes.length, entry.bytes);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), entry.sha256);
}
console.log('Static schema, source scheme scope, asset hashes, 72 tariffs and both 80-mark caps passed.');
if (process.argv.includes('--static-only')) process.exit(0);

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const { pickMark, reveal } = require('../browser-results.cjs');
const { base, server } = await startTestServer();
try {
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM || undefined, headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1130, height: 880 }, serviceWorkers: 'block' });
    page.setDefaultTimeout(11000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const overlays = {
      '/data/subjects.json': [...read('data/subjects.json'), fragment('catalogue-fragment')],
      '/data/packs/index.json': { packs: [...read('data/packs/index.json').packs, ...packEntries] },
      '/data/reports/index.json': { papers: reportEntries, unavailable: {} },
      '/data/curriculum/index.json': { mappings: [] },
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
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
    }, sid);

    const practice = mode => base + '/#/practice?subject=' + sid + '&mode=' + mode;
    async function visibleImage(path) {
      const locator = page.locator(`img[data-math-image="${path}"]`).first();
      await locator.scrollIntoViewIfNeeded();
      await page.waitForFunction(path => {
        const image = document.querySelector(`img[data-math-image="${path}"]`);
        return image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:');
      }, path);
    }
    async function sessionData() {
      return page.evaluate(async () => {
        const id = location.hash.split('/').at(-1);
        return (await import('/js/data/api.js')).getSession(id);
      });
    }

    async function choosePaper(mode, paper) {
      await page.goto(practice(mode));
      const tier = page.locator(`[data-practice-tier="${paper.tier}"]`);
      await tier.click();
      assert.equal(await tier.getAttribute('aria-checked'), 'true');
      const papers = await reveal(page, '[data-filter="paper"]');
      await papers.selectOption(paper.paper_id);
      assert.equal(await papers.locator('option:checked').textContent(), paper.title);
    }

    for (const question of [questionsById.get(paperIds[0] + '_Q04_U01'), higher17b]) {
      const paper = papersById.get(question.paper_id);
      await choosePaper('individual', paper);
      const card = page.locator(`[data-card="${question.question_id}"]`);
      assert.ok((await card.locator('.qcard__ref').textContent()).includes(paper.title));
      const toggle = card.locator('[data-open]');
      if (await toggle.getAttribute('aria-expanded') === 'false') await toggle.click();
      await visibleImage(question.context.stem_image_url);
      for (const figure of question.context.figures || []) await visibleImage(figure.image_url);
      await visibleImage(question.content.question_image_url);
      await card.locator('[data-scheme]').click();
      await visibleImage(question.content.mark_scheme_image_url);
      await card.locator('[data-report]').click();
      const evidence = sourceEvidence[paper.paper_id].units.find(unit => unit.question_id === question.question_id);
      await card.locator(`[data-er-body] a[href="${paper.examiner_report_url}#page=${evidence.report_pages[0]}"]`).first().waitFor();
      const formula = paper.assessment_resources[0];
      assert.equal(await card.getByRole('link', { name: formula.label }).first().getAttribute('href'), formula.url);
      assert.equal(await card.getByRole('link', { name: 'View full paper' }).getAttribute('href'), '#/paper/' + sid + '/' + paper.paper_id);
    }

    for (const [index, pid] of paperIds.entries()) {
      await page.goto(base + '/#/paper/' + sid + '/' + pid);
      await page.locator('[data-start="timed"]').click();
      await page.waitForURL('**/#/session/**');
      const session = await sessionData();
      assert.equal(session.total_marks, 80);
      assert.equal(session.question_ids.length, index ? 32 : 40);
      assert.equal(new Set(session.question_ids).size, session.question_ids.length);
      assert.ok(session.question_ids.every(id => id.startsWith(pid)));
    }

    for (const pid of paperIds) {
      const paper = papersById.get(pid);
      await choosePaper('timed_test', paper);
      await page.locator('[data-minutes="15"]').click();
      await page.locator('[data-start-test]').click();
      await page.waitForURL('**/#/session/**');
      const test = await sessionData();
      assert.ok(test.question_ids.length > 1 && test.question_ids.every(id => id.startsWith(pid)));
      const selected = test.question_ids.map(id => questionsById.get(id));
      assert.equal(test.total_marks, selected.reduce((sum, q) => sum + q.marks, 0));
      assert.equal(new Set(test.question_ids).size, test.question_ids.length);
      for (const question of selected) for (const id of question.depends_on_question_ids || []) {
        assert.ok(test.question_ids.includes(id));
        assert.ok(test.question_ids.indexOf(id) < test.question_ids.indexOf(question.question_id));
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
      const saved = await sessionData();
      assert.deepEqual(saved.question_ids, test.question_ids);
      assert.equal(saved.total_marks, test.total_marks);
      for (const question of selected) assert.equal(saved.marks[question.question_id], Math.min(2, question.marks));
      console.log(`${paper.tier} custom test saved ${selected.length} exact per-question marks with a ${test.total_marks}-mark cap.`);
    }
    assert.deepEqual(errors, []);
    console.log('Browser passed Individual Questions, exact source links and crops, the 80-mark timed papers, and Build a Test with saved review in both tiers.');
  } finally {
    await browser.close();
  }
} finally {
  server.kill();
}
