import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

async function withRenderer(run) {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    const page = await browser.newPage();
    await page.route(base + '/ink-image-test', route => route.fulfill({ contentType: 'text/html', body: '<html></html>' }));
    await page.goto(base + '/ink-image-test');
    return await page.evaluate(run);
  } finally {
    await browser?.close();
    server.kill();
  }
}

const options = { skip: chromium ? false : 'Playwright is not installed' };

test('ink export keeps fine strokes clear regardless of unused writing space', options, async () => {
  const sizes = await withRenderer(async () => {
    const { renderInkImage } = await import('/js/ui/ink-editor.js');
    const stroke = { tool: 'pen', width: 1, points: [{ x: 0, y: 0 }, { x: 100, y: 100 }] };
    const render = height => renderInkImage({ schemaVersion: 1, sections: [{ width: 1000, height, strokes: [stroke] }] });
    const short = await render(900);
    const long = await render(4320);
    return { short: short.dataUrl, long: long.dataUrl, width: long.width, height: long.height };
  });
  assert.equal(sizes.long, sizes.short);
  assert.ok(sizes.width >= 240 && sizes.height >= 240, 'fine strokes render at two pixels per logical unit with padding');
});

test('ink export clips erasers to their section and crops erased strokes', options, async () => {
  const result = await withRenderer(async () => {
    const { renderInkImage } = await import('/js/ui/ink-editor.js');
    const pen = { tool: 'pen', width: 8, points: [{ x: 100, y: 94 }, { x: 300, y: 94 }] };
    const first = { width: 1000, height: 100, strokes: [pen] };
    const nextPen = { tool: 'pen', width: 3, points: [{ x: 50, y: 0 }, { x: 150, y: 0 }] };
    const eraser = { tool: 'eraser', width: 30, points: nextPen.points };
    // Different logical widths, as in earlier records. The second section's
    // eraser overlaps the first section's line on an unclipped canvas.
    const second = { width: 500, height: 100, strokes: [nextPen, eraser] };
    const ink = sections => ({ schemaVersion: 1, sections });
    const firstOnly = await renderInkImage(ink([first]));
    const both = await renderInkImage(ink([first, second]));
    let erased;
    try { await renderInkImage(ink([second])); } catch (error) { erased = error.message; }
    return { firstOnly: firstOnly.dataUrl, both: both.dataUrl, erased };
  });
  assert.equal(result.both, result.firstOnly);
  assert.match(result.erased, /No saved handwriting/);
});

test('ink export fits a full-height essay within the JPEG budget and retains its first and last lines', options, async () => {
  const result = await withRenderer(async () => {
    const { renderInkImage } = await import('/js/ui/ink-editor.js');
    const strokes = Array.from({ length: 90 }, (_, row) => ({
      tool: 'pen',
      width: 2,
      points: Array.from({ length: 140 }, (_, index) => ({
        x: 12 + index * 7,
        y: 12 + row * 48 + index % 3 * 10,
      })),
    }));
    const maxBytes = 1_000_000;
    const image = await renderInkImage({ schemaVersion: 1, sections: [{ width: 1000, height: 4320, strokes }] }, { maxBytes });
    const decoded = new Image();
    decoded.src = image.dataUrl;
    await decoded.decode();
    const canvas = document.createElement('canvas');
    canvas.width = image.width;
    canvas.height = image.height;
    const context = canvas.getContext('2d');
    context.drawImage(decoded, 0, 0);
    const darkPixels = top => {
      const { data } = context.getImageData(0, top, image.width, 48);
      return data.filter((channel, index) => index % 4 === 0 && channel < 175).length;
    };
    return {
      width: image.width, height: image.height, decodedWidth: decoded.width, decodedHeight: decoded.height,
      bytes: atob(image.dataUrl.split(',')[1]).length, maxBytes,
      start: darkPixels(0), end: darkPixels(image.height - 48),
    };
  });
  assert.equal(result.width, result.decodedWidth);
  assert.equal(result.height, result.decodedHeight);
  assert.ok(result.width * result.height <= 4_000_000);
  assert.ok(result.height >= 3900 && result.height <= 4096);
  assert.ok(result.bytes <= result.maxBytes);
  assert.ok(result.start > 200 && result.end > 200, 'the first and last lines remain visible');
});
