import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'OCR_ALEVEL_FMATH_H645';
const paper = 'OCR_H645_2023_JUNE_Y420';
const [a, b] = ['01', '02'].map(unit => `${paper}_Q03_U${unit}`);
const topic = 'OCR_FMATH_H645_Y420_Ps2';
const input = id => `textarea[data-answer="${id}"]`;

async function checkContext(panel) {
  const context = panel.locator(`details[data-question-context="${a}"]`);
  assert.equal(await context.count(), 1);
  assert.equal(await context.getAttribute('open'), null);
  const lastPrompt = await panel.locator('[data-question-prompt]').last().elementHandle();
  assert.equal(await context.evaluate((optional, prompt) =>
    Boolean(prompt.compareDocumentPosition(optional) & Node.DOCUMENT_POSITION_FOLLOWING), lastPrompt), true);
  await context.getByText('Show full question for context', { exact: true }).click();
  await context.locator('img').scrollIntoViewIfNeeded();
  const image = context.locator('img[src^="blob:"]');
  const width = await image.evaluate(async img => {
    await img.decode();
    return img.naturalWidth;
  });
  assert.ok(width > 0, 'The full-question crop decodes to visible pixels');
  assert.match(await context.textContent(), /Context only/);
}

async function checkReport(panel) {
  await panel.getByText('Question 3 (a)', { exact: true }).waitFor();
  await panel.getByText('Question 3 (b)', { exact: true }).waitFor();
  assert.ok(await panel.locator('a[href$="703570-examiners-report-core-pure.pdf#page=7"]').count());
  assert.ok(await panel.locator('a[href$="703570-examiners-report-core-pure.pdf#page=8"]').count());
}

async function finishMarking(page) {
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  for (const id of [a, b]) {
    await page.locator(`[data-markbox="${id}"] [data-pick="1"], [data-markbox="${id}"] [data-nudge="1"]`).click();
  }
  await page.locator('[data-save-results]').click();
  const confirmation = page.getByRole('dialog', { name: 'Some questions are not marked' });
  const review = page.getByRole('heading', { name: 'Review', exact: true });
  await review.or(confirmation).waitFor();
  if (await confirmation.isVisible()) await confirmation.getByRole('button', { name: 'Save results' }).click();
  await review.waitFor();
}

function reviewRow(page) {
  return page.locator('.review-card details.fold--row').filter({
    has: page.locator(`details[data-question-context="${a}"]`),
  });
}

test('OCR MEI publishes linked context, distinct examiner comments and the selected marks through learner routes', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 85_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());

  // Use the shipped pack index, crops and official report. Guest work stays in each tab.
  const individual = await browser.newPage();
  await individual.goto(`${base}/#/practice?subject=${subject}&mode=individual&topic=${topic}`);
  await individual.locator('[data-section="fpop-more"] summary').click();
  await individual.locator('[data-filter="paper"]').selectOption(paper);
  const card = individual.locator(`[data-group="LINKED_${a}"]`);
  await card.locator(input(b)).waitFor();
  assert.deepEqual(await card.locator('textarea[data-answer]').evaluateAll(fields => fields.map(field => field.dataset.answer)), [a, b]);
  await checkContext(card);
  await card.locator(input(b)).fill('My series limit');
  await card.locator('[data-scheme]').click();
  assert.equal(await card.locator(`details[data-question-context="${a}"]`).getAttribute('open'), '');
  assert.equal(await card.locator(input(b)).inputValue(), 'My series limit');
  assert.deepEqual(await card.locator('[data-markpick]').evaluateAll(pickers => pickers.map(picker => Number(picker.dataset.max))), [5, 1]);
  await card.locator('[data-report]').click();
  await checkReport(card);
  for (const mark of await card.locator('[data-pick="1"], [data-nudge="1"]').all()) await mark.click();
  assert.match(await card.locator('[data-group-total]').textContent(), /2 \/ 6/);

  const builder = await browser.newPage();
  await builder.goto(`${base}/#/practice?subject=${subject}&mode=timed_test`);
  await builder.getByText('Paper filters', { exact: true }).click();
  await builder.locator('[data-filter="paper"]').selectOption(paper);
  await builder.locator('[data-tree-bulk="none"]').click();
  await builder.locator('[data-tree-search]').fill('Ps2');
  await builder.locator(`[data-point="${topic}"]`).check();
  await builder.locator('[data-topic-coverage="strict"]').check();
  await builder.locator('[data-minutes="15"]').click();
  const preview = builder.locator('[data-test-row]').filter({ hasText: /2 linked parts.*6 marks/s }).locator('[data-test-preview]');
  await preview.locator('summary').click();
  await preview.locator(`[data-question-context="${a}"]`).waitFor();
  await builder.locator('[data-start-test]').click();
  await builder.locator(input(b)).fill('My Build a Test answer');
  const builderSession = new URL(builder.url()).hash;
  await finishMarking(builder);
  await builder.evaluate(subjectId => { location.hash = `/subject/${subjectId}`; }, subject);
  await builder.getByRole('heading', { name: 'Further Mathematics' }).waitFor();
  await builder.evaluate(hash => { location.hash = hash; }, builderSession);
  const builtRow = reviewRow(builder);
  await builtRow.waitFor();
  if (await builtRow.getAttribute('open') === null) await builtRow.locator(':scope > summary').click();
  assert.match(await builtRow.textContent(), /2\/6/);
  await checkContext(builtRow);
  await builtRow.locator('.erfold summary').click();
  await checkReport(builtRow);

  const sitting = await browser.newPage();
  await sitting.goto(`${base}/#/paper/${subject}/${paper}`);
  await sitting.getByRole('button', { name: 'Sit untimed', exact: true }).click();
  await sitting.locator(input(b)).fill('My paper answer');
  assert.ok(await sitting.locator('textarea[data-answer]').count() > 2);
  await finishMarking(sitting);
  const paperRow = reviewRow(sitting);
  await paperRow.locator(':scope > summary').click();
  assert.match(await paperRow.textContent(), /2\/6/);
  await checkContext(paperRow);
  await paperRow.locator('.erfold summary').click();
  await checkReport(paperRow);
});
