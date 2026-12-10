import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

test('session handwriting keeps consecutive pen strokes saved while a local write is pending', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 20_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage({ viewport: { width: 820, height: 1180 }, hasTouch: true, isMobile: true });
    await page.route('**/session-ink-fixture', route => route.fulfill({
      contentType: 'text/html',
      body: '<meta name="viewport" content="width=device-width"><link rel="stylesheet" href="/css/ink-editor.css"><main></main>',
    }));
    await page.route('**/js/data/api.js', route => route.fulfill({
      contentType: 'text/javascript',
      body: `
        import { createInkRepository } from './ink.js';

        export const repository = createInkRepository('session-ink-test');
        let pending;
        export function pauseNextSave() {
          let start;
          let resume;
          const started = new Promise(resolve => { start = resolve; });
          const resumed = new Promise(resolve => { resume = resolve; });
          pending = async () => { start(); await resumed; };
          return { started, resume };
        }

        export const inkRepository = () => ({
          ownerId: repository.ownerId,
          async save(record) {
            const wait = pending;
            pending = null;
            await wait?.();
            return repository.save(record);
          },
        });
        export const loadInkState = async (responseId, partId) => ({
          record: await repository.load(responseId, partId),
          conflicts: [],
        });
        export const syncInk = async () => false;
      `,
    }));
    await page.goto(base + '/session-ink-fixture');

    await page.evaluate(async () => {
      const { createSessionInk } = await import('/js/ui/session-ink.js');
      const { repository } = await import('/js/data/api.js');
      await repository.save({
        responseId: 'session:question',
        partId: 'question',
        sections: [{
          id: 'writing',
          width: 1000,
          height: 900,
          strokes: [{ id: 'existing', width: 4, points: [{ x: 20, y: 20, pressure: 0.5 }] }],
        }],
      });
      const host = document.querySelector('main');
      const sessionInk = createSessionInk(host, {
        session_id: 'session',
        question_ids: ['question'],
        ink_answers: { question: 'session:question' },
      });
      host.innerHTML = '<textarea data-answer="question"></textarea>' + sessionInk.controls('question');
      window.sessionInk = sessionInk;
    });

    await page.getByRole('button', { name: 'Write with Pencil' }).click();
    const strokes = await page.locator('.ink-editor__canvas').evaluate(async area => {
      const { pauseNextSave, repository } = await import('/js/data/api.js');
      const bounds = area.getBoundingClientRect();
      const draw = (pointerId, left) => {
        for (const [type, offset] of [['pointerdown', 0], ['pointermove', 30], ['pointerup', 60]]) {
          area.dispatchEvent(new PointerEvent(type, {
            bubbles: true, cancelable: true, pointerType: 'pen', pointerId, isPrimary: true,
            button: 0, buttons: type === 'pointerup' ? 0 : 1, pressure: 0.5,
            clientX: bounds.left + left + offset, clientY: bounds.top + 70,
          }));
        }
      };

      const { started, resume } = pauseNextSave();
      draw(1, 100);
      await started;
      draw(2, 220);
      resume();
      await window.sessionInk.flush();

      const records = await repository.listByResponse('session:question');
      const queued = await repository.listOutbox();
      return {
        saved: records.map(record => ({ conflict: Boolean(record.conflict), count: record.sections[0].strokes.length })),
        queued: queued.map(entry => entry.record.sections[0].strokes.length),
      };
    });

    assert.deepEqual(strokes, { saved: [{ conflict: false, count: 3 }], queued: [3] });
  } finally {
    await browser?.close();
    server.kill();
  }
});
