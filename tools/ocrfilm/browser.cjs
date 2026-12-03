// Exercise the real app in an isolated browser. OCR_FILM_PREVIEW overlays only the three integration indexes.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { execFileSync } = require('node:child_process');
const { resolve } = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { startTestServer } = require('../../tests/helpers/server.mjs');
const { pickMark, reveal } = require('../browser-results.cjs');
const root = resolve(__dirname, '../..');
const read = file => JSON.parse(readFileSync(resolve(root, `data/${file}`)));
const sid = 'OCR_ALEVEL_FILM_H410';
const art = 'OCR_ALEVEL_ART_H601';
const eduqas = 'EDUQAS_ALEVEL_FILM_A670QS';
const paperId = 'OCR_H410_2024_JUNE_02';
const { papers: [paper], questions } = read(`packs/ocrfilm/${paperId}.json`);
const sample = questions.find(question => question.question_number === '8');
const button = (dialog, name) => dialog.getByRole('button', { name, exact: true });

async function preview(context) {
  const subjects = [...read('imports/ocrfilm/catalogue-fragment.json'), ...read('imports/ocrfineart/catalogue-fragment.json')];
  const packs = read('imports/ocrfilm/pack-index-fragment.json');
  const reports = read('imports/ocrfilm/report-index-fragment.json');
  await context.route('**/data/subjects.json', async route => {
    const response = await route.fetch();
    const existing = (await response.json()).filter(subject => !subjects.some(row => row.subject_id === subject.subject_id));
    await route.fulfill({ response, json: [...existing, ...subjects] });
  });
  await context.route('**/data/packs/index.json', async route => {
    const response = await route.fetch();
    const index = await response.json();
    await route.fulfill({ response, json: { ...index, packs: [...index.packs.filter(row => row.subject_id !== sid), ...packs] } });
  });
  await context.route('**/data/reports/index.json', async route => {
    await route.fulfill({ json: { format: 'examiner-report-index-v1', papers: reports } });
  });
}

async function decode(image) {
  await image.scrollIntoViewIfNeeded();
  await image.page().waitForFunction(element => element.complete && element.naturalWidth > 0, await image.elementHandle());
  await image.evaluate(async element => {
    await element.decode();
    if (!element.complete || element.naturalWidth < 450) throw new Error('Original pixel crop did not render');
  });
}

async function download(page, kind) {
  await page.locator('[data-export-test="built"]').click();
  const dialog = page.getByRole('dialog');
  await dialog.locator('[name="kind"]').selectOption(kind);
  await button(dialog, 'Prepare PDF').click();
  const link = page.locator('a[data-pdf-handoff][download]').first();
  await link.waitFor({ timeout: 60000 });
  const downloaded = page.waitForEvent('download');
  await link.click();
  const download = await downloaded;
  assert.match(download.suggestedFilename(), new RegExp(`-${kind}\\.pdf$`));
  const path = await download.path();
  const text = execFileSync('pdftotext', [path, '-'], { encoding: 'utf8' });
  assert.equal(/Mark scheme/i.test(text), kind === 'combined', 'mark scheme content is opt-in');
  const deferred = page.getByRole('button', { name: 'Not yet', exact: true });
  await page.waitForFunction(() => !document.querySelector('[data-export-test="built"]')?.disabled
    || Boolean(document.querySelector('dialog[open]')?.textContent.includes('Have you already completed this test?')));
  if (await deferred.isVisible()) await deferred.click();
}

async function main() {
  const external = process.env.AUDIT_URL;
  const { server, base } = external ? { base: external } : await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
    const context = await browser.newContext({ viewport: { width: 1320, height: 950 }, reducedMotion: 'reduce' });
    if (process.env.OCR_FILM_PREVIEW === '1') await preview(context);
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(base);
    await page.evaluate(async subject => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(subject, true);
    }, sid);

    await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
    await page.locator('[data-output] [data-card]').first().waitFor();
    await (await reveal(page, '[data-filter="paper"]')).selectOption(paperId);
    const card = page.locator(`[data-card="${sample.question_id}"]`);
    await decode(card.locator('.question-selected-part img'));
    await decode(card.locator('.question-resources img'));
    assert.equal(await card.locator(`a[href="${sample.context.full_question_pdf_url}"]`).count(), 1);
    await card.locator('[data-answer]').fill('A source practice attempt.');
    await card.locator('[data-scheme]').click();
    await decode(card.locator('.ms img'));
    for (const link of sample.context.mark_scheme_resources) {
      assert.equal(await card.getByRole('link', { name: link.label, exact: true }).getAttribute('href'), link.url);
    }
    await card.locator('[data-report]').click();
    await card.locator('.erpanel .er-sec').first().waitFor();
    const feedback = await card.locator('.erpanel').innerText();
    assert.match(feedback, /Question 8\*/);
    assert.doesNotMatch(feedback, /Question 9\*/);
    await pickMark(page, 7, card);
    await card.getByText(/Saved 7\/35/).waitFor();
    console.log('Individual Questions: original question, set-film table, exact scoped scheme and report, 7/35 saved');

    // Make the preview rule deterministic by selecting one theme and one paper.
    await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
    for (const point of sample.primary_spec_points) {
      await (await reveal(page, `[data-point="${point}"]`)).check({ force: true });
    }
    await page.getByRole('heading', { name: 'Your test', exact: true }).waitFor();
    await download(page, 'question');
    await download(page, 'combined');
    await page.locator('[data-start-test]').click();
    await page.locator('[data-timer]').waitFor();
    assert.equal(await page.locator('.ms, .erfold').count(), 0);
    await page.locator('[data-finish]').first().click();
    await button(page.getByRole('dialog'), 'Finish').click();
    await page.getByRole('heading', { name: 'Mark your answers' }).waitFor();
    const cards = page.locator('.markcard');
    assert.ok(await cards.count() > 0);
    await decode(cards.first().locator('.ms img').first());
    const fold = cards.first().locator('.erfold');
    await fold.locator(':scope > summary').click();
    await fold.locator('.er-sec').first().waitFor();
    for (const markCard of await cards.all()) await pickMark(page, 0, markCard);
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    assert.ok(await page.locator('.review-card').count() > 0);
    console.log('Build a Test: downloaded question-only and combined PDFs, timed, self-marked and saved review');

    await page.goto(`${base}/#/paper/${sid}/${paperId}`);
    await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).waitFor();
    assert.equal(await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).getAttribute('href'), paper.full_paper_pdf_url);
    assert.equal(await page.getByRole('link', { name: 'Mark scheme (PDF)', exact: true }).getAttribute('href'), paper.full_mark_scheme_pdf_url);
    await page.locator('[data-start="timed"]').click();
    const choice = page.getByRole('dialog');
    await choice.getByText(/Family and Home/).waitFor();
    for (const [index, value] of [1, 0, 3].entries()) {
      await choice.locator(`input[name="paper-option-${index}"][value="${value}"]`).check();
    }
    await button(choice, 'Continue').click();
    await page.locator('[data-timer]').waitFor();
    const selected = await page.evaluate(async id => {
      const api = await import('/js/data/api.js');
      return api.resumableSessions().find(session => session.paper_id === id).question_ids;
    }, paperId);
    assert.deepEqual(selected, [2, 3, 8].map(number => questions[number - 1].question_id));
    console.log('Full paper: official PDF fallbacks, selected Q2/Q3/Q8, three 35-mark responses');

    await page.goto(`${base}/#/papers?subject=${art}`);
    await page.getByRole('heading', { name: 'No written exam' }).waitFor();
    await page.getByRole('link', { name: 'OCR assessment resources' }).waitFor();
    const official = page.getByRole('region', { name: 'Official assessment resources' });
    await official.getByRole('link', { name: 'June 2026 externally set task', exact: true }).waitFor();
    assert.equal(await official.getByRole('link').count(), 13);
    assert.equal(await page.locator('[data-start-test], .paper-card').count(), 0);
    await page.goto(`${base}/#/practice?subject=${art}&mode=timed_test`);
    await page.getByRole('heading', { name: 'No written exam' }).waitFor();
    assert.equal(await page.locator('[data-start-test]').count(), 0);
    await page.goto(`${base}/#/papers?subject=${eduqas}`);
    await page.locator('.paper-card').first().waitFor();
    assert.deepEqual(errors, []);
    console.log('Fine Art: OCR resources and no written test. Existing Eduqas Film paper cards still load.');
  } finally {
    await browser?.close();
    server?.kill();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
