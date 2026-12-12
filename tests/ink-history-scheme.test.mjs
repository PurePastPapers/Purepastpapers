import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_32';

async function mockAccount(page) {
  await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: 'maths/' + paper + '.json', subject_id: subject }] },
  }));
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: 'qa', email: 'qa@example.test', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      let progress = JSON.parse(localStorage.getItem('qa-progress') || 'null') || { enrolled_subjects: ['${subject}'] };
      let stamp = '2026-11-30T10:00:00Z';
      export function createClient() {
        return {
          auth: {
            async getSession() { return { data: { session: { user } } }; },
            async getUser() { return { data: { user } }; },
            onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; },
          },
          from() {
            let update;
            const query = {
              select() { return query; }, eq() { return query; }, order() { return query; },
              limit() { return query; }, abortSignal() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve) {
                if (update) { progress = update.progress; stamp = update.updated_at; localStorage.setItem('qa-progress', JSON.stringify(progress)); }
                return Promise.resolve({ data: update ? [{ user_id: user.id }] : [] }).then(resolve);
              },
            };
            return query;
          },
          async rpc() { return { data: false }; },
          functions: { async invoke() { return { data: { status: 'unavailable' } }; } },
        };
      }`,
  }));
}

test('handwriting keeps its undo history and the page stays put when the mark scheme opens', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await mockAccount(page);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    // Wait for async auth bootstrap before clicking controls so Practice does not re-render mid-setup.
    await page.waitForFunction(async () => (await import('/js/data/api.js')).isSignedIn());
    const cards = page.locator('[data-card]');
    await cards.nth(3).waitFor();
    // Several open questions with handwriting above the one being marked, as in the report.
    for (let index = 0; index < 4; index += 1) {
      const card = cards.nth(index);
      if (!(await card.locator('textarea[data-answer]').first().isVisible())) await card.locator('[data-open]').click();
    }
    for (let index = 0; index < 3; index += 1) await cards.nth(index).locator('[data-ink-toggle]').first().click();
    // Wait for all three async ink editors and question crop images to settle so layout height
    // above card 2 cannot shift while drawing strokes or revealing the mark scheme.
    for (let index = 0; index < 3; index += 1) {
      await cards.nth(index).locator('.ink-editor__canvas').first().waitFor();
    }
    await page.waitForFunction(() => {
      const imgs = [...document.querySelectorAll('[data-card]')].slice(0, 4)
        .flatMap(card => [...card.querySelectorAll('img')])
        .filter(img => img.offsetParent !== null);
      return imgs.every(img => img.complete);
    });
    const card = cards.nth(2);
    const canvas = card.locator('.ink-editor__canvas').first();
    await canvas.scrollIntoViewIfNeeded();
    const box = await canvas.boundingBox();
    assert.ok(box && box.width > 240 && box.height > 160, 'handwriting canvas has layout size');
    const strokeTop = Math.max(20, Math.min(box.height - 140, 40));
    for (let line = 0; line < 3; line += 1) {
      await page.mouse.move(box.x + 30, box.y + strokeTop + line * 40);
      await page.mouse.down();
      await page.mouse.move(box.x + 220, box.y + strokeTop + 10 + line * 40, { steps: 8 });
      await page.mouse.up();
    }

    // Show mark scheme: the card does not jump, and its mark scheme is brought into view.
    const show = card.getByRole('button', { name: /Show mark scheme/ });
    await show.evaluate(node => window.scrollBy(0, node.getBoundingClientRect().bottom - window.innerHeight + 20));
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await show.click();
    await card.locator('.qcompare__scheme').waitFor();
    // Wait for the debounced ink autosave/sync to finish so we verify it neither jumps scroll nor clears undo.
    await page.waitForFunction((el) => /Saved and synced|Sync pending/.test(el?.textContent || ''),
      await card.locator('.ink-editor__status').first().elementHandle(), { timeout: 10_000 });
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    const top = await card.locator('.qcompare__scheme').evaluate(node => node.getBoundingClientRect().top);
    assert.ok(top >= 0 && top < 900 * 0.6, `mark scheme in view (top ${top})`);
    assert.equal(await card.locator('.qcompare__question').isVisible(), true, 'the question stays on screen above the mark scheme');

    // The undo history survives the redraw, and the usual shortcuts work.
    const undo = card.getByRole('button', { name: 'Undo' });
    const redo = card.getByRole('button', { name: 'Redo' });
    assert.equal(await undo.isEnabled(), true, 'undo still available after Show mark scheme');
    await page.keyboard.press('Control+z');
    await page.keyboard.press('Control+z');
    await page.keyboard.press('Control+z');
    assert.equal(await undo.isEnabled(), false, 'three strokes undone with Ctrl+Z');
    await card.getByRole('button', { name: /Back to question/ }).click();
    await card.locator('.qcompare__scheme').waitFor({ state: 'detached' });
    await page.waitForFunction((el) => !/Syncing/.test(el?.textContent || ''),
      await card.locator('.ink-editor__status').first().elementHandle(), { timeout: 10_000 });
    assert.equal(await card.getByRole('button', { name: 'Redo' }).isEnabled(), true, 'redo still available after Back to question');
    await page.keyboard.press('Control+y');
    await page.keyboard.press('Control+Shift+Z');
    await page.keyboard.press('Meta+z');
    assert.equal(await card.getByRole('button', { name: 'Undo' }).isEnabled(), true);
    // Separate pen and eraser sizes, and a ring cursor as wide as the line, kept while erasing.
    assert.equal(await card.locator('[aria-label="Pen size"]').inputValue(), '3');
    assert.equal(await card.locator('[aria-label="Eraser size"]').inputValue(), '50');
    await canvas.scrollIntoViewIfNeeded();
    const area = await canvas.boundingBox();
    const hoverX = area.x + Math.min(100, area.width / 2);
    const visibleTop = Math.max(0, area.y);
    const visibleBottom = Math.min(900, area.y + area.height);
    const hoverY = visibleTop + Math.min(100, (visibleBottom - visibleTop) / 2);
    await page.mouse.move(hoverX, hoverY);
    const ring = page.locator('.ink-editor__cursor:not([hidden])');
    await ring.waitFor({ state: 'visible' });
    const penRing = await ring.evaluate(node => [node.hidden, node.getBoundingClientRect().width]);
    await page.keyboard.press('e');
    assert.equal(await card.locator('.ink-editor__toolbar [aria-pressed]').first().getAttribute('aria-pressed'), 'true', 'E switches to the eraser');
    await page.mouse.move(hoverX + 2, hoverY);
    const eraserRing = await ring.evaluate(node => [node.hidden, node.getBoundingClientRect().width, node.dataset.tool]);
    assert.equal(penRing[0], false, 'ring shown for the pen');
    assert.equal(eraserRing[0], false, 'ring still shown while erasing');
    assert.equal(eraserRing[2], 'eraser');
    assert.ok(eraserRing[1] > penRing[1] * 4, `eraser ring wider than the pen ring (${eraserRing[1]} vs ${penRing[1]})`);
    await page.keyboard.press(']');
    await card.locator('[aria-label="Bigger pen"]').click();
    assert.equal(await card.locator('[aria-label="Pen size"]').inputValue(), '4', '+ makes the pen bigger');
    await card.locator('[aria-label="Pen size"]').fill('99');
    await card.locator('[aria-label="Pen size"]').press('Tab');
    assert.equal(await card.locator('[aria-label="Pen size"]').inputValue(), '12', 'typed sizes are kept in range');
    assert.equal(await card.locator('[aria-label="Eraser size"]').inputValue(), '60', '] makes the eraser bigger');
    await page.keyboard.press('e');

    // Typing in an answer box keeps the browser's own Ctrl+Z.
    const typed = cards.nth(3).locator('textarea[data-answer]').first();
    await typed.click();
    await page.keyboard.type('abc');
    await page.keyboard.press('Control+z');
    assert.notEqual(await typed.inputValue(), 'abc', 'Ctrl+Z in a text box undoes typing');
    assert.equal(await card.getByRole('button', { name: 'Redo' }).isEnabled(), true, 'handwriting untouched by Ctrl+Z in a text box');
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});
