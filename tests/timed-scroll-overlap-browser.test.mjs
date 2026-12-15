import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { existsSync } from 'node:fs';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_BIOL_9BN0';
const paper = 'EDX_9BN0_2017_JUNE_02';
const browserPath = process.env.PPP_TEST_CHROMIUM || process.env.PPP_CHROMIUM_EXECUTABLE
  || (existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined);
const launchBrowser = () => chromium.launch(browserPath ? { executablePath: browserPath } : {});

async function waitForImage(page, locator) {
  const handle = await locator.elementHandle();
  assert.ok(handle, 'the expected paper image is rendered');
  await page.waitForFunction(image => image.complete && image.naturalWidth > 0, handle, { timeout: 20_000 });
}

test('a timed 9BN0 paper keeps Q8 study context clear of its clock on a wide screen', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 120_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchBrowser();
  t.after(() => browser.close());
  const page = await browser.newPage({ viewport: { width: 1366, height: 950 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));

  await page.goto(`${base}/#/paper/${subject}/${paper}`);
  await page.getByRole('button', { name: /^Sit timed/ }).click();
  await page.locator('.runner--scroll').waitFor();
  assert.equal(await page.locator('.runner__item').count(), 41);

  for (const item of [
    { id: `${paper}_Q08_U03`, part: '(c)(i)' },
    { id: `${paper}_Q08_U04`, part: '(c)(ii)' },
  ]) {
    const section = page.locator('.runner__item').filter({ has: page.locator(`[data-answer="${item.id}"]`) });
    assert.equal(await section.count(), 1, `${item.id} is in the timed paper`);
    assert.equal((await section.locator('.qview__num').textContent()).trim(), `Question 8${item.part}`);

    const context = section.locator('[data-zoom-body] img[alt="Introduction to question 8, unscored context"]');
    const task = section.locator(`[data-zoom-body] img[alt*="Question 8, part ${item.part}"]`);
    await context.scrollIntoViewIfNeeded();
    await waitForImage(page, context);
    await task.scrollIntoViewIfNeeded();
    await waitForImage(page, task);

    await context.evaluate(image => {
      const documentTop = image.getBoundingClientRect().top + window.scrollY;
      window.scrollTo(0, documentTop + image.clientHeight * 0.45 - 40);
    });
    const geometry = await context.evaluate(image => {
      const rect = node => {
        const box = node.getBoundingClientRect();
        return { x: box.x, y: box.y, right: box.right, bottom: box.bottom, width: box.width, height: box.height };
      };
      const timer = document.querySelector('.runner__bar .timer');
      const button = timer.querySelector('[data-pause]');
      const runner = document.querySelector('.runner--scroll');
      const answer = image.closest('.runner__item').querySelector('.answer-card');
      return {
        image: rect(image), naturalWidth: image.naturalWidth,
        timer: rect(timer), timerPosition: getComputedStyle(timer).position,
        pause: rect(button), answer: rect(answer),
        contentRight: runner.getBoundingClientRect().right - parseFloat(getComputedStyle(runner).paddingRight),
        scrollY: window.scrollY,
      };
    });
    assert.ok(geometry.scrollY > 1000, `${item.id} was checked while scrolling the paper`);
    assert.equal(geometry.naturalWidth, 828, 'the question-specific official crop is loaded');
    assert.ok(geometry.image.width >= 600, 'the full-width shared study image remains readable');
    assert.equal(geometry.timerPosition, 'fixed');
    assert.ok(geometry.timer.x >= geometry.contentRight, 'the clock stays in its reserved rail');
    assert.ok(geometry.image.right <= geometry.timer.x || geometry.image.x >= geometry.timer.right,
      `${item.id} study image does not intersect the timer`);
    assert.ok(geometry.answer.right <= geometry.timer.x || geometry.answer.x >= geometry.timer.right,
      'the timer does not cover the answer box');
    assert.ok(geometry.pause.width >= 32 && geometry.pause.height >= 32, 'pause has a usable hit target');
    assert.equal(await section.locator('[data-answer]').getAttribute('data-answer'), item.id);
  }

  const exit = page.locator('.runner__bar [data-exit]');
  await exit.focus();
  await page.evaluate(() => {
    const context = [...document.querySelectorAll('.runner__item')]
      .find(item => item.querySelector('[data-answer$="Q08_U03"]'))
      .querySelector('[data-zoom-body] img[alt="Introduction to question 8, unscored context"]');
    window.scrollTo(0, context.getBoundingClientRect().top + window.scrollY + context.clientHeight * 0.45 - 40);
  });
  await page.keyboard.press('Tab');
  assert.equal(await page.evaluate(() => document.activeElement?.matches('.runner__bar [data-pause]')), true,
    'Tab moves from Save and exit to the fixed pause control');
  await page.keyboard.press('Space');
  await page.getByRole('button', { name: 'Resume the clock' }).waitFor();
  assert.deepEqual(errors, []);
});

test('a timed mixed test keeps its clock reachable at 820px and on a touch phone', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launchBrowser();
  t.after(() => browser.close());
  const context = await browser.newContext({ viewport: { width: 820, height: 950 }, hasTouch: true });
  const page = await context.newPage();
  t.after(() => context.close());

  await page.goto(`${base}/#/practice?subject=${subject}&mode=timed_test`);
  await page.locator('[data-start-test]').click();
  await page.locator('.runner--scroll').waitFor();
  assert.ok(await page.locator('.runner__item').count() > 1, 'the mixed test contains multiple questions');
  const lastItem = page.locator('.runner__item').last();
  await lastItem.scrollIntoViewIfNeeded();
  const timer = page.locator('.runner__bar .timer');
  const pause = page.locator('.runner__bar [data-pause]');
  assert.equal(await timer.evaluate(node => getComputedStyle(node).position), 'static', 'the tablet layout stays unchanged');
  assert.equal(await pause.isVisible(), true);

  await page.setViewportSize({ width: 390, height: 844 });
  await lastItem.scrollIntoViewIfNeeded();
  assert.equal(await pause.isVisible(), true, 'the countdown control remains available on a phone');
  await pause.tap();
  await page.locator('.runner__bar [data-pause][aria-label="Resume the clock"]').waitFor();
  assert.equal(await page.locator('.runner__bar .timer').evaluate(node => node.classList.contains('is-paused')), true);
  await page.locator('.runner__bar [data-pause][aria-label="Resume the clock"]').tap();
  await page.locator('.runner__bar [data-pause][aria-label="Pause the clock"]').waitFor();
});
