import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const maths = {
  subject: 'EDX_ALEVEL_MATH_9MA0', file: 'maths/EDX_9MA0_2020_OCTOBER_01.json',
  exact: 'EDX_9MA0_2020_OCTOBER_01_Q11_U01', whole: 'EDX_9MA0_2020_OCTOBER_01_Q01_U01',
};
const biology = {
  subject: 'EDX_ALEVEL_BIOL_9BN0', file: 'biology/EDX_9BN0_2017_JUNE_01.json',
  general: 'EDX_9BN0_2017_JUNE_01_Q01_U01',
};

async function fixture(browser, { subject, file }, unitIds) {
  const page = await browser.newPage();
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file, subject_id: subject }] },
  }));
  if (unitIds) {
    const pack = JSON.parse(readFileSync(new URL('../data/packs/' + file, import.meta.url), 'utf8'));
    pack.questions = pack.questions.filter(question => unitIds.includes(question.question_id));
    for (const paper of pack.papers) paper.question_ids = paper.question_ids.filter(id => unitIds.includes(id));
    await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
  }
  return page;
}

async function individualReport(page, id) {
  const card = page.locator('[data-card="' + id + '"]');
  await card.waitFor();
  if (!(await card.locator('button[data-report]').isVisible())) await card.locator('[data-open]').click();
  await card.locator('button[data-report]').click();
  return card.locator('[data-er-panel]');
}

async function reviewReport(page, id) {
  const fold = page.locator('.review-card [data-er-fold="' + id + '"]');
  const row = fold.locator('xpath=ancestor::details[contains(@class,"fold--row")]');
  if ((await row.getAttribute('open')) === null) await row.locator(':scope > summary').click();
  await fold.locator('summary').click();
  return fold.locator('[data-er-panel]');
}

async function checkExact(panel) {
  await panel.getByText('Question 11(a)', { exact: true }).waitFor();
  const headings = await panel.locator('.er-sec__head').allTextContents();
  assert.match(headings[0], /^Question 11\(a\)$/);
  assert.match(headings[1], /^Question 11On the whole question$/);
  assert.equal(await panel.getByText('Question 11(b)', { exact: true }).count(), 0);
  assert.match(await panel.locator('.erpanel__src a').first().getAttribute('href'), /9MA0_01_pef_20201217\.pdf#page=6$/);
}

async function checkWhole(panel) {
  await panel.getByText('On the whole question', { exact: true }).waitFor();
  assert.match(await panel.locator('[data-er-body]').textContent(), /feedback on the whole question.*no separate comment for this part/);
  assert.match(await panel.locator('.erpanel__src a').first().getAttribute('href'), /9MA0_01_pef_20201217\.pdf#page=3$/);
}

test('examiner feedback keeps its published scope in Individual Questions and Build a Test review', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 65_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());

  const practice = await fixture(browser, maths);
  await practice.goto(base + '/#/practice?subject=' + maths.subject + '&mode=individual');
  await checkWhole(await individualReport(practice, maths.whole));
  await checkExact(await individualReport(practice, maths.exact));

  const bio = await fixture(browser, biology);
  await bio.goto(base + '/#/practice?subject=' + biology.subject + '&mode=individual');
  const general = await individualReport(bio, biology.general);
  await general.getByText('General feedback on this paper', { exact: true }).waitFor();
  assert.match(await general.locator('[data-er-body]').textContent(), /no separate feedback for this part/);
  assert.equal(await general.locator('.er-sec').count(), 0);

  const ids = [maths.exact, maths.whole];
  const builder = await fixture(browser, maths, ids);
  await builder.goto(base + '/#/practice?subject=' + maths.subject + '&mode=timed_test');
  await builder.locator('[data-start-test]').click();
  for (const id of ids) await builder.locator('textarea[data-answer="' + id + '"]').fill('My answer');
  assert.equal(await builder.locator('[data-er-fold]').count(), 0);
  await builder.locator('[data-finish]').first().click();
  await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  for (const id of ids) {
    const picker = builder.locator('[data-markbox="' + id + '"]');
    await picker.locator('[data-pick="1"], [data-nudge="1"]').click();
  }
  await builder.locator('[data-save-results]').click();
  await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await checkExact(await reviewReport(builder, maths.exact));
  await checkWhole(await reviewReport(builder, maths.whole));
});

test('link-only figures and scheme resources survive shared question rendering', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 25_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(base + '/privacy/');
  const checks = await page.evaluate(async () => {
    const { linkedIntro, markSchemeBody, questionBody } = await import('/js/ui/question-view.js');
    const { reportQuestionLabel } = await import('/js/data/examiner-reports.js');
    const figure = { label: 'Figure 1', source: 'insert', official_url: 'https://example.test/insert.pdf' };
    const context = { figures: [figure], mark_scheme_resources: [{ label: 'Official assessment resource', url: 'https://example.test/scheme.pdf' }] };
    const question = { question_id: 'part-a', question_number: '4', part_label: '04(a)', marks: 2, context };
    const linked = linkedIntro({ parts: [question, { ...question, question_id: 'part-b' }] }).toString();
    return {
      standalone: questionBody(question).toString(),
      officialFigureLinks: linked.match(/href="https:\/\/example\.test\/insert\.pdf"/g)?.length,
      scheme: markSchemeBody(question, { wholeQuestion: false }).toString(),
      printedLabel: reportQuestionLabel(question),
    };
  });
  assert.match(checks.standalone, /Open the official source for Figure 1/);
  assert.equal(checks.officialFigureLinks, 1);
  assert.match(checks.scheme, /href="https:\/\/example\.test\/scheme\.pdf"/);
  assert.equal(checks.printedLabel, 'Q4(a)');
});
