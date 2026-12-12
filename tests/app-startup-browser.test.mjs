import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {}

test('cold startup keeps the static catalogue out of the Practice and Flashcards loading screens', {
  skip: !chromium && 'Playwright is not installed',
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    for (const [route, heading] of [['practice', 'Choose a subject'], ['flashcards', 'Log in']]) {
      const page = await browser.newPage();
      let releaseEntry;
      const held = new Promise(resolve => { releaseEntry = resolve; });
      try {
        await page.route('**/*', async intercepted => {
          const url = new URL(intercepted.request().url());
          if (url.origin !== base) return intercepted.abort();
          if (url.pathname === '/js/main.js') await held;
          return intercepted.continue();
        });
        await page.goto(`${base}/#/${route}`, { waitUntil: 'commit' });
        await page.getByRole('status').filter({ hasText: 'Loading…' }).waitFor();
        assert.equal(await page.locator('#app .public-content').isVisible(), false);
        releaseEntry();
        await page.getByRole('heading', { name: heading, exact: true }).waitFor();
        assert.equal(await page.locator('#app-startup').isVisible(), false);
        if (route === 'flashcards') assert.match(page.url(), /next=%2Fflashcards/);
      } finally {
        releaseEntry();
        await page.close();
      }
    }
  } finally {
    await browser?.close();
    server.close();
  }
});

test('blocked or disabled JavaScript leaves the public catalogue usable', {
  skip: !chromium && 'Playwright is not installed',
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    for (const javaScriptEnabled of [false, true]) {
      const page = await browser.newPage({ javaScriptEnabled });
      try {
        await page.route('**/*', intercepted => {
          const url = new URL(intercepted.request().url());
          if (url.origin !== base || url.pathname === '/js/main.js') return intercepted.abort();
          return intercepted.continue();
        });
        await page.goto(base);
        await page.getByRole('heading', { name: 'Past papers. Your topics. Your pace.' }).waitFor();
        assert.equal(await page.locator('#app-startup-error').isVisible(), javaScriptEnabled);
        assert.equal(await page.locator('#app-startup').isVisible(), false);
        const links = [['Browse past papers', '/papers/'], ['Explore subjects', '/subjects/']];
        for (const [label, href] of links) {
          assert.equal(await page.getByRole('link', { name: label, exact: true }).getAttribute('href'), href);
        }
      } finally {
        await page.close();
      }
    }
  } finally {
    await browser?.close();
    server.close();
  }
});
