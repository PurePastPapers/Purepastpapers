import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subjectId = 'OCR_GCSE_PSYCH_J203';
const papers = JSON.parse(readFileSync(new URL(`../data/papers/${subjectId}.json`, import.meta.url)));

test('the GCSE chooser opens OCR Psychology’s official papers and practice questions', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));

  await page.goto(`${base}/#/subjects?level=gcse&browse=1`);
  await page.getByRole('searchbox', { name: 'Search subjects' }).fill('Psychology');
  const psychology = page.locator('.catalogue-card').filter({ has: page.getByRole('heading', { name: 'Psychology', exact: true }) });
  await psychology.getByRole('link', { name: 'AQA 8182 · Find questions', exact: true }).waitFor();
  await psychology.getByRole('link', { name: 'OCR J203 · Find questions', exact: true }).waitFor();
  assert.equal(await psychology.count(), 1);
  await psychology.getByRole('button', { name: 'Find questions' }).click();
  const chooser = page.getByRole('dialog', { name: 'Choose an exam board for Psychology' });
  await chooser.getByRole('link', { name: /^OCR J203 · Find questions/ }).click();
  await page.waitForURL(`**/#/practice?subject=${subjectId}`);
  await page.goto(`${base}/#/papers?subject=${subjectId}`);
  const resourceCards = page.locator('.paper-card').getByRole('link', { name: /^(Sit paper|View|Practise questions)$/ });
  await resourceCards.last().waitFor();
  assert.equal(await resourceCards.count(), papers.length);
  assert.equal(papers.length, 12);

  for (const paper of papers) {
    await page.goto(`${base}/#/paper/${subjectId}/${paper.paper_id}`);
    const official = page.getByRole('heading', { name: 'Get the paper' });
    await official.waitFor();
    assert.equal(await page.getByRole('link', { name: 'Question paper (PDF)' }).getAttribute('href'), paper.full_paper_pdf_url);
    assert.equal(await page.getByRole('link', { name: 'Mark scheme (PDF)' }).getAttribute('href'), paper.full_mark_scheme_pdf_url);
    const report = page.getByRole('link', { name: 'Official examiner’s report (PDF)' });
    if (paper.examiner_report_url) assert.equal(await report.getAttribute('href'), paper.examiner_report_url);
    else assert.equal(await report.count(), 0);
    const correction = paper.assessment_resources?.[0];
    if (correction) assert.ok(await page.locator(`a[href="${correction.url}"]`).count(), paper.paper_id);
    assert.ok(await page.locator('[data-start]').count(), `${paper.paper_id} can be started`);
  }

  for (const mode of ['individual', 'timed_test']) {
    await page.goto(`${base}/#/practice?subject=${subjectId}&mode=${mode}`);
    await page.waitForLoadState('networkidle');
    assert.equal(await page.getByRole('heading', { name: 'Questions coming soon' }).count(), 0, mode);
  }
  assert.deepEqual(errors, []);
});
