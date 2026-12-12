import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {}

test('a guest can browse from the hero or choose a subject without waiting for question banks', {
  skip: !chromium && 'Playwright is not installed',
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
  const subjects = JSON.parse(await readFile(new URL('../data/subjects.json', import.meta.url)));
  const availability = Object.fromEntries(subjects.map(({ subject_id: id }) => [
    id, id === 'AQA_ALEVEL_BIO_7402' ? { state: 'populated', modes: ['individual'] } : { state: 'empty', modes: [] },
  ]));
  const totals = { subjects: 2, spec_points: 30, questions: 12345, papers: 10 };
  const requests = [];
  let release;
  const gate = new Promise(resolve => { release = resolve; });
  t.after(() => release());
  await page.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    requests.push(url.pathname);
    if (url.pathname !== '/data/cache-manifest.json') return route.continue();
    await gate;
    return route.fulfill({ json: { version: 1, totals, availability } });
  });
  await page.goto(base, { waitUntil: 'domcontentloaded' });
  const hero = page.locator('.lp-hero a').first();
  await hero.waitFor();
  assert.ok((await hero.boundingBox()).y < 790);
  assert.equal(await hero.getAttribute('href'), '#/subjects?browse=1&mode=individual');
  release();
  await page.getByText('12,345').waitFor();
  assert.equal(await page.locator('.view--landing a').filter({ hasText: 'Browse Questions' }).count(), 4);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
  assert.ok(!requests.some(path => /promo|stats\.json|\/packs\/|\/questions\//.test(path)));
  await page.locator('.lp-levels').getByText('A-Level', { exact: true }).click();
  await page.getByRole('searchbox').fill('biology');
  const biology = page.locator('.lp-list:visible [data-name="biology"] a');
  await biology.focus();
  await page.keyboard.press('Enter');
  const board = page.locator('[data-board-choice="AQA_ALEVEL_BIO_7402"]');
  await board.waitFor();
  assert.equal(await board.getAttribute('href'), '#/practice?subject=AQA_ALEVEL_BIO_7402&mode=individual');
  assert.match(await page.locator('[data-board-choice="OCR_ALEVEL_BIO_H420"]').getAttribute('href'), /^#\/subject\//);
  await board.click();
  await page.locator('[data-mode="individual"][aria-selected="true"]').waitFor();
  await page.goBack();
  await board.waitFor();
  await page.keyboard.press('Escape');
  await board.waitFor({ state: 'hidden' });
  assert.deepEqual(await page.evaluate(async () => (await import('/js/data/api.js')).getProgress().enrolled_subjects), []);
});
