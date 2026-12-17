import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_HIST_9HI0';
const paper = 'EDX_9HI0_2024_JUNE_1H';

test('the corrected OCR editions link the right downloads on a phone', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 45_000,
}, async t => {
  const {server,base} = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  for (const [subject,pid,archive,wrong,total] of [
    ['OCR_GCSE_ENGLANG_J351','OCR_J351_2025_JUNE_01','753305','753301',2],
    ['OCR_GCSE_RS_J625','OCR_J625_2025_JUNE_02','753375','753368',10],
  ]) {
    await page.goto(base + '/#/paper/' + subject + '/' + pid);
    await page.locator('a[href*="/'+archive+'-modified-papers.zip"]').waitFor();
    assert.equal(await page.locator('a[href*="/'+wrong+'-"]').count(),0);
    assert.equal(await page.locator('[data-start]').count(),total===2?0:2);
    if (await page.locator('[data-more]').count()) await page.locator('[data-more]').click();
    const ids=await page.locator('[data-open]').evaluateAll(nodes=>nodes.map(n=>n.dataset.open));
    assert.equal(ids.length,total);
    assert.ok(ids.every(id=>id.endsWith('_ED25')));
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
  assert.deepEqual(errors,[]);
});

test('redacted routes can use a complete copy, while available choices still work interactively', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 45_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(base + '/#/paper/AQA_ALEVEL_POL_7152/AQA_7152_2022_JUNE_02');
  await page.getByText(/your own complete copy/).waitFor();
  await page.locator('[data-start="untimed"]').click();
  await page.getByRole('button', {name:'Sit from source'}).waitFor();
  assert.equal(await page.locator('[name="paper-option-0"]').count(),0);
  await page.getByRole('button',{name:'Cancel'}).click();
  await page.goto(base + '/#/paper/AQA_GCSE_GEOG_8035/AQA_8035_2022_JUNE_02');
  await page.getByText(/GCSE Geography/).first().waitFor();
  await page.locator('[data-start="untimed"]').click();
  const choice = page.getByRole('dialog', { name:'Choose your paper questions' });
  await choice.waitFor();
  assert.equal(await choice.getByText(/Unavailable for a full interactive sitting/).count(), 3);
  const radio = choice.locator('[name="paper-option-0"]');
  assert.equal(await radio.count(),1);
  assert.equal(await radio.getAttribute('value'),'0');
  await radio.check();
  await choice.getByRole('button', {name:'Continue'}).click();
  await page.waitForURL(/#\/session\//);
});

test('a History sitting keeps its chosen questions, section instructions and saved 60-mark score', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 45_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: `history/${paper}.json`, subject_id: subject }] },
  }));

  await page.goto(`${base}/#/paper/${subject}/${paper}`);
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
  const choice = page.getByRole('dialog');
  await choice.getByText('Section A · Choose 1', { exact: true }).waitFor();
  await choice.getByText('Section B · Choose 1', { exact: true }).waitFor();
  await choice.getByLabel('Question 2', { exact: true }).check();
  await choice.getByLabel('Question 3', { exact: true }).check();
  await choice.getByRole('button', { name: 'Continue', exact: true }).click();
  const response = page.locator('textarea[data-answer]');
  await response.first().waitFor();
  assert.deepEqual(await response.evaluateAll(fields => fields.map(field => field.dataset.answer)),
    ['02', '03', '05'].map(number => `${paper}_Q${number}_U01`));
  assert.deepEqual(await page.locator('.runner__paper-section').allTextContents(), ['Section A', 'Section B', 'Section C']);
  const instructions = page.locator('.runner__paper-instructions');
  assert.match(await instructions.textContent(), /Answer one question from each choice group/);
  assert.match(await instructions.getByRole('link').getAttribute('href'), /9hi0-1h-que-20240524\.pdf$/);
  await response.last().fill('My answer to the extracts question');
  await page.getByRole('link', { name: 'Save and exit' }).click();
  await page.getByRole('link', { name: 'Resume paper' }).click();
  assert.equal(await response.last().inputValue(), 'My answer to the extracts question');

  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const picks = page.locator('[data-nudge="1"]');
  await picks.first().waitFor();
  for (const pick of await picks.all()) await pick.click();
  assert.match(await page.locator('[data-markbar]').textContent(), /3 of 3 marked · 3\/60 so far/);
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await page.evaluate(path => { location.hash = path; }, `/paper/${subject}/${paper}`);
  await page.getByRole('link', { name: 'Review', exact: true }).click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  assert.equal(await page.locator('.result-hero__value').textContent(), '3');
  assert.match(await page.locator('.result-hero__max').textContent(), /\/ 60/);
});

test('the catalogue offers a PDF sitting only with a paper-specific source', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 45_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  const subjectId = 'AQA_GCSE_ENGLANG_8700';
  const partial = 'AQA_8700_2022_JUNE_P1';
  const chemistrySubject = 'OCR_ALEVEL_CHEM_H432';
  const chemistryPaper = 'OCR_H032_2017_JUNE_02';
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [
      { file: `gcseenglang/${partial}.json`, subject_id: subjectId },
      { file: `chem/${chemistryPaper}.json`, subject_id: chemistrySubject },
    ] },
  }));

  await page.goto(`${base}/#/papers?subject=${subjectId}`);
  const catalogueCard = (id) => page.locator('.paper-card').filter({
    has: page.locator(`a[href="#/paper/${subjectId}/${id}"]`),
  });
  const partialCard = catalogueCard(partial);
  await partialCard.getByRole('link', { name: 'View available questions' }).waitFor();
  assert.equal(await partialCard.getByRole('link', { name: 'Sit paper' }).count(), 0);
  await catalogueCard('AQA_8700_2019_JUNE_P1').getByRole('link', { name: 'Find official source' }).click();
  await page.getByRole('heading', { name: 'Find this paper in the official collection' }).waitFor();
  assert.equal(await page.locator('[data-start]').count(), 0);
  assert.match(await page.getByRole('link', { name: 'Open AQA past papers' }).getAttribute('href'), /assessment-resources/);
  await page.getByRole('button', { name: 'Log a score' }).waitFor();

  await page.evaluate(path => { location.hash = path; }, `/paper/${subjectId}/${partial}`);
  await page.getByText(/only partly available here/).waitFor();
  assert.equal(await page.locator('[data-start]').count(), 0);

  await page.evaluate(path => { location.hash = path; }, `/paper/${chemistrySubject}/${chemistryPaper}`);
  await page.getByText(/Some questions are unavailable for interactive practice/).waitFor();
  await page.locator('[data-more]').click();
  const offered = await page.locator('[data-open]').evaluateAll(buttons => buttons.map(button => button.dataset.open));
  assert.ok(offered.includes(`${chemistryPaper}_Q01_a_i`));
  assert.ok(!offered.some(id => id.endsWith('Q04_b_ii') || id.endsWith('Q05_c')));
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Sit from source' }).click();
  await page.getByRole('heading', { name: 'Sit the paper' }).waitFor();
  assert.equal(await page.locator('textarea[data-answer]').count(), 0);
  assert.match(await page.getByRole('link', { name: 'Open the question paper' }).getAttribute('href'), /\.pdf$/i);
  assert.match(await page.locator('.runner').textContent(), /out of 70/);
});

test('International GCSE History requires two different depth studies', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 45_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  const subjectId = 'EDX_IGCSE_HIST_4HI1';
  const paperId = 'EDX_4HI1_2024_JUNE_01';
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: `edxighist/${paperId}.json`, subject_id: subjectId }] },
  }));

  await page.goto(`${base}/#/paper/${subjectId}/${paperId}`);
  await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
  const choice = page.getByRole('dialog', { name: 'Choose your paper questions' });
  const first = choice.getByRole('checkbox', { name: 'Q1(a), Q1(b), Q1(c)(i)', exact: true });
  const alternate = choice.getByRole('checkbox', { name: 'Q1(a), Q1(b), Q1(c)(ii)', exact: true });
  await first.check();
  await alternate.check();
  const next = choice.getByRole('button', { name: 'Continue', exact: true });
  await next.click();
  await choice.getByText('Choose two different depth studies, with one part (c) option from each.').waitFor();
  assert.equal(await page.locator('textarea[data-answer]').count(), 0);

  await alternate.uncheck();
  await choice.getByRole('checkbox', { name: 'Q2(a), Q2(b), Q2(c)(ii)', exact: true }).check();
  await next.click();
  const answers = page.locator('textarea[data-answer]');
  await answers.first().waitFor();
  const suffixes = ['Q01_U01', 'Q01_U02', 'Q01_U03', 'Q02_U01', 'Q02_U02', 'Q02_U04'];
  assert.deepEqual(await answers.evaluateAll(fields => fields.map(field => field.dataset.answer)),
    suffixes.map(suffix => `${paperId}_${suffix}`));
});
