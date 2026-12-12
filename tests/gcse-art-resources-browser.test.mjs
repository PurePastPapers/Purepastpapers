import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subjectId = 'EDX_GCSE_ART_1AD0';

test('GCSE Art exposes Pearson’s practical assessment resources from the student subject picker', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 45_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));

  await page.goto(`${base}/#/subjects?level=gcse&browse=1`);
  await page.getByRole('searchbox', { name: 'Search subjects' }).fill('Art & Design');
  const art = page.locator('.catalogue-card').filter({ has: page.getByRole('heading', { name: 'Art & Design', exact: true }) });
  const resources = art.getByRole('link', { name: 'Edexcel 1AD0 · Assessment resources', exact: true });
  await art.getByRole('link', { name: 'AQA 8201 · Assessment resources', exact: true }).waitFor();
  await resources.click();

  await page.waitForURL(`**/#/subject/${subjectId}`);
  const official = page.getByRole('region', { name: 'Official assessment resources' });
  await official.waitFor();
  await page.getByRole('heading', { name: 'No written exam' }).waitFor();
  assert.match(await page.locator('main').textContent(), /10 hours of supervised practical work/);
  assert.equal(await official.getByRole('link').count(), 7);
  assert.match(await official.getByRole('link', { name: 'June 2024 Externally Set Assignment' }).getAttribute('href'),
    /^https:\/\/qualifications\.pearson\.com\/.*1ad0-02\.pdf$/);
  assert.match(await official.getByRole('link', { name: 'June 2024 moderators’ report' }).getAttribute('href'),
    /\/1ad0-02-pef-20240822\.pdf$/);
  assert.equal(await page.getByRole('link', { name: 'Find questions' }).count(), 0);

  await page.getByRole('link', { name: 'Papers and resources' }).click();
  await page.waitForURL(`**/#/papers?subject=${subjectId}`);
  await page.getByRole('heading', { name: 'No written exam' }).waitFor();
  await official.waitFor();

  for (const mode of ['individual', 'timed_test']) {
    await page.goto(`${base}/#/practice?subject=${subjectId}&mode=${mode}`);
    await page.getByRole('heading', { name: 'No written exam' }).waitFor();
    await official.waitFor();
  }
  assert.deepEqual(errors, []);
});
