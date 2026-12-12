import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const maths = 'EDX_ALEVEL_MATH_9MA0';
const furtherMaths = 'EDX_ALEVEL_FMATH_9FM0';
const ocrFurtherMaths = 'OCR_ALEVEL_FMATH_H645';
const aqaMaths = 'AQA_ALEVEL_MATH_7357';
const ids = [maths, furtherMaths, ocrFurtherMaths, aqaMaths];
const registry = JSON.parse(readFileSync(new URL('../data/subjects.json', import.meta.url)));

function signal() {
  let resolve;
  const promise = new Promise(done => { resolve = done; });
  return { promise, resolve };
}

test('Browse bounds bundle checks and gives the next slot to the filtered catalogue', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  const papersRequested = new Set();
  const gates = new Map(ids.slice(0, 2).map(id => [
    id, { started: signal(), finish: signal() },
  ]));
  try {
    browser = await chromium.launch();
    const page = await browser.newPage({ serviceWorkers: 'block' });
    await page.route('**/data/subjects.json', route => route.fulfill({
      json: ids.map(id => registry.find(subject => subject.subject_id === id)),
    }));
    await page.route('**/data/papers/*.json', async route => {
      const id = new URL(route.request().url()).pathname.split('/').at(-1).replace(/\.json$/, '');
      papersRequested.add(id);
      const gate = gates.get(id);
      if (gate) {
        gate.started.resolve();
        await gate.finish.promise;
      }
      await route.continue();
    });
    await page.goto(base + '/#/subjects?level=alevel&browse=1&mode=individual');
    await Promise.all([...gates.values()].map(gate => gate.started.promise));
    const search = page.getByRole('searchbox', { name: 'Search subjects' });
    const boardLink = (boardAndCode, status) => page.locator('[data-catalogue]')
      .getByRole('link', { name: `${boardAndCode} · ${status}`, exact: true });
    const findQuestions = boardAndCode => boardLink(boardAndCode, 'Find questions');

    await search.fill('H645');
    assert.deepEqual([...papersRequested].sort(), [maths, furtherMaths].sort());
    await boardLink('OCR H645', 'Checking questions…').waitFor();

    gates.get(maths).finish.resolve();
    await findQuestions('OCR H645').waitFor();
    assert.equal(await findQuestions('OCR H645').getAttribute('href'),
      '#/practice?subject=' + ocrFurtherMaths + '&mode=individual');
    assert.ok(!papersRequested.has(aqaMaths), 'the hidden card must wait until it is shown');

    await search.clear();
    await findQuestions('AQA 7357').waitFor();
    await findQuestions('Edexcel 9MA0').waitFor();
    gates.get(furtherMaths).finish.resolve();
    await findQuestions('Edexcel 9FM0').waitFor();
    assert.deepEqual([...papersRequested].sort(), [...ids].sort());
  } finally {
    for (const gate of gates.values()) gate.finish.resolve();
    await browser?.close();
    server.kill();
  }
});
