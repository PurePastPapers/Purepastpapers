import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_PHYS_9PH0';
const paper = 'EDX_9PH0_2025_JUNE_01';
const tablet = { width: 1194, height: 834 };
const iPad = 'Mozilla/5.0 (iPad; CPU OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)';
const profiles = [
  { label: 'Chrome iPad profile', engine: 'webkit', touch: true, userAgent: iPad + ' CriOS/142.0.7444.103 Mobile/15E148 Safari/604.1' },
  { label: 'Safari iPad profile', engine: 'webkit', touch: true, userAgent: iPad + ' Version/18.7 Mobile/15E148 Safari/604.1' },
  { label: 'desktop Chromium', engine: 'chromium', touch: false },
];

async function delaySchemeImage(page) {
  let finishImage;
  const pending = new Promise(resolve => { finishImage = resolve; });
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: 'physics/' + paper + '.json', subject_id: subject }] },
  }));
  await page.route('**/data/packs/physics/' + paper + '.json', async route => {
    const response = await route.fetch();
    const pack = await response.json();
    const written = new Set([paper + '_Q11_U01', paper + '_Q12_U01']);
    pack.questions = pack.questions.filter(question => written.has(question.question_id));
    for (const entry of pack.papers) entry.question_ids = entry.question_ids.filter(id => written.has(id));
    for (const question of pack.questions) {
      question.content.mark_scheme_image_url = '/__test_scheme_crop.svg';
    }
    await route.fulfill({ response, json: pack });
  });
  await page.route('**/__test_scheme_crop.svg', async route => {
    await pending;
    await route.fulfill({ contentType: 'image/svg+xml', body: '<svg xmlns="http://www.w3.org/2000/svg" width="500" height="850"><rect width="500" height="850" fill="#fff"/></svg>' });
  });
  return finishImage;
}

async function frames(page) {
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}

// Next scrolls the following question to the top of the page (js/ui/views/practice.js), smoothly
// on desktop. Chromium does not stop that animation dead when a later instant scroll lands: the
// page keeps moving for a frame or two (tens of pixels mid-animation), so a position read while
// Next is still scrolling is stale by the time the editor opens. Wait for the question to arrive.
async function nextScrollFinished(page, id) {
  await page.waitForFunction(cardId => {
    const card = document.querySelector(`[data-card="${cardId}"]`);
    const top = (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0)
      + (parseFloat(getComputedStyle(card).scrollMarginTop) || 0);
    return Math.abs(card.getBoundingClientRect().top - top) < 1;
  }, id);
}

async function openWriting(card, selector, activate) {
  const button = card.locator(selector);
  await button.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await button.evaluate(node => { window.currentWritingToggle = node; });
  const before = (await button.boundingBox()).y;
  await activate(button);
  const canvas = card.locator('.ink-editor__canvas canvas').first();
  await canvas.waitFor();
  await frames(card.page());
  assert.equal(await button.getAttribute('aria-expanded'), 'true');
  assert.equal(await button.evaluate(node => window.currentWritingToggle === node), true, 'keeps the writing control mounted');
  assert.ok(Math.abs((await button.boundingBox()).y - before) <= 4, 'opening the editor keeps its control in place');
  await canvas.evaluate(node => { window.currentWritingCanvas = node; });
  return canvas;
}

for (const { label, engine, touch, userAgent } of profiles) {
  const browserType = playwright?.[engine];
  const executablePath = engine === 'chromium' ? process.env.PPP_TEST_CHROMIUM : undefined;
  const skip = !browserType || (!executablePath && !existsSync(browserType.executablePath()))
    ? 'Playwright browser is unavailable' : false;
  test(`Practice and Test keep their writing surfaces in place after Next and Mark scheme on ${label}`, { skip, timeout: 60_000 }, async () => {
    const browser = await browserType.launch({ executablePath });
    const { server, base } = await startTestServer();
    const page = await browser.newPage({
      viewport: touch ? tablet : { width: 1400, height: 900 },
      hasTouch: touch,
      isMobile: touch,
      userAgent,
    });
    const activate = node => touch ? node.tap() : node.click();
    let finishImage;
    try {
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
      finishImage = await delaySchemeImage(page);
      const practice = base + '/#/practice?subject=' + subject + '&mode=individual';
      await page.goto(practice);
      const first = page.locator('.qcard:has(+ .qcard[data-card])').first();
      const nextId = await first.evaluate(node => {
        window.followingQuestion = node.nextElementSibling;
        return node.nextElementSibling.dataset.card;
      });
      const next = page.locator(`[data-card="${nextId}"]`);
      await activate(first.locator('[data-next]'));
      await frames(page);
      assert.equal(await next.evaluate(node => window.followingQuestion === node), true, 'Next retains the loaded question');
      assert.equal(await first.locator('[data-open]').getAttribute('aria-expanded'), 'false');
      if (!touch) {
        await page.waitForFunction(id => Boolean(document.querySelector(`[data-card="${id}"] .qsplit`)?.dataset.qlayout), nextId);
        await nextScrollFinished(page, nextId);
      }
      const canvas = await openWriting(next, '[data-ink-toggle]', activate);
      const scheme = next.locator('[data-scheme]');
      if (touch) await activate(scheme);
      else await scheme.press('Enter');
      const heading = next.locator('.qcompare__scheme .qsplit__head');
      await heading.waitFor();
      await frames(page);
      const beforeLoad = (await heading.boundingBox()).y;
      if (!touch) {
        assert.equal(await heading.evaluate(node => node === document.activeElement), true, 'keyboard focus moves to the revealed scheme');
        assert.ok(beforeLoad >= 0 && beforeLoad < 900 * 0.6, 'the desktop leaves room below the heading to read the scheme');
      }
      finishImage();
      await next.locator('.qcompare__scheme img[src="/__test_scheme_crop.svg"]').evaluate(img => img.decode());
      await frames(page);
      assert.equal(await canvas.evaluate(node => window.currentWritingCanvas === node), true, 'opening the scheme keeps the answer canvas');
      assert.ok(Math.abs((await heading.boundingBox()).y - beforeLoad) <= 4, 'loading the scheme crop keeps its heading in place');
      await activate(scheme);
      assert.equal(await canvas.evaluate(node => window.currentWritingCanvas === node), true, 'closing the scheme keeps the answer canvas');

      await page.goto(practice);
      const cards = page.locator('article[data-card]');
      await cards.nth(0).locator('[data-select]').check();
      await cards.nth(1).locator('[data-select]').check();
      await activate(page.locator('[data-start-set]'));
      await page.locator('.runner__nav--pinned').waitFor();
      await activate(page.locator('.runner__nav--pinned [data-go]').last());
      await page.getByRole('heading', { name: 'Question 2 of 2' }).waitFor();
      const session = page.locator('.runner__grid');
      if (!touch) await page.waitForFunction(() => Boolean(document.querySelector('.runner__grid')?.dataset.qlayout));
      const sessionCanvas = await openWriting(session, '[data-session-ink-toggle]', activate);
      if (touch) {
        const beforeResize = await sessionCanvas.boundingBox();
        const surface = session.locator('.ink-editor__canvas').first();
        const pen = (type, x, y) => surface.evaluate((node, sample) => {
          const rect = node.getBoundingClientRect();
          node.dispatchEvent(new PointerEvent(sample.type, {
            bubbles: true, cancelable: true, pointerType: 'pen', pointerId: 31, button: 0,
            clientX: rect.left + sample.x, clientY: rect.top + sample.y,
          }));
        }, { type, x, y });
        await pen('pointerdown', 40, 40);
        await pen('pointermove', 80, 60);
        await page.setViewportSize({ ...tablet, height: 750 });
        // The desktop fit uses a 250 ms resize debounce. Let it run if a tablet accidentally opts in.
        await page.waitForTimeout(300);
        assert.equal((await sessionCanvas.boundingBox()).width, beforeResize.width);
        assert.equal((await sessionCanvas.boundingBox()).height, beforeResize.height);
        assert.equal(await session.getAttribute('data-qlayout'), 'below');
        const undo = session.getByRole('button', { name: 'Undo' });
        assert.equal(await undo.isEnabled(), false, 'resizing does not finish the stroke early');
        await pen('pointermove', 120, 80);
        await pen('pointerup', 160, 100);
        assert.equal(await undo.isEnabled(), true, 'the stroke finishes on pen-up');
      }
      await activate(page.locator('.runner__nav--pinned [data-reveal]'));
      await page.locator('.qview--scheme').waitFor();
      assert.equal(await sessionCanvas.evaluate(node => node === window.currentWritingCanvas), true, 'comparison keeps the live session editor');
      await activate(page.locator('.runner__nav--pinned [data-unreveal]'));
      assert.equal(await sessionCanvas.evaluate(node => node === window.currentWritingCanvas), true);
      assert.deepEqual(errors, []);
    } finally {
      finishImage?.();
      await browser.close();
      server.kill();
    }
  });
}
