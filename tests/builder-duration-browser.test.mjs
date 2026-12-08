import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

test('start and export use the latest valid custom duration immediately', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 30_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(`${base}/#/practice?subject=AQA_GCSE_RS_8062&mode=timed_test`);
  const input = page.locator('[data-minutes-input]');
  await input.waitFor();
  assert.equal(await input.inputValue(), '50');

  // Edit and use the control in the same task, before any pending preview redraw.
  const enterAndClick = (length, button) => input.evaluate((field, [value, selector]) => {
    field.value = value;
    field.dispatchEvent(new Event('input', { bubbles: true }));
    document.querySelector(selector).click();
  }, [length, button]);

  await enterAndClick('5', '[data-export-test="built"]');
  const exportDialog = page.getByRole('dialog', { name: 'Export PDF' });
  await exportDialog.getByText(/Custom 5 min test/).waitFor();
  await exportDialog.getByRole('button', { name: 'Cancel' }).click();

  await enterAndClick('4', '[data-start-test]');
  assert.equal(await input.getAttribute('aria-invalid'), 'true');
  assert.equal(await page.locator('[data-answer]').count(), 0);
  await page.locator('[data-minutes="50"]').click();
  assert.equal(await input.inputValue(), '50');

  await enterAndClick('5', '[data-start-test]');
  await page.getByRole('heading', { name: /Custom 5 min test/ }).waitFor();
  const session = await page.evaluate(async () => {
    const api = await import('/js/data/api.js?v=teacher-preview-2');
    return api.getSession(location.hash.split('/').at(-1));
  });
  assert.equal(session.time_limit_minutes, 5);
});
