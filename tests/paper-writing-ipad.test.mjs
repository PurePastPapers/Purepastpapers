// Answering on an iPad like writing on paper: the answer follows its question in one column,
// the pen thickness is one remembered setting, multiple-choice questions keep a short choice box
// with optional working space, and slow saves, late crops or a rotation never disturb a stroke.
// Runs on iPad-sized WebKit (iPad Chrome and Safari profiles) where WebKit is installed (the
// WebKit CI job), on Chromium with iPad touch emulation, and on desktop and phone Chromium.
// Synthetic account and answers only.
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let playwright;
try { playwright = createRequire(import.meta.url)('playwright'); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_PHYS_9PH0';
const paper = 'EDX_9PH0_2025_JUNE_02';
const mcqOne = paper + '_Q01_U01'; // 1 mark, multiple choice
const calculation = paper + '_Q11_U01'; // Section B, a written wavelength calculation
const business = { subject: 'EDX_GCSE_BUS_1BS0', paper: 'EDX_1BS0_2019_JUNE_P2' };
const mcqMany = business.paper + '_Q2A'; // Select two answers
const linked = [paper + '_Q17_U01', paper + '_Q17_U02']; // linked parts with the shared diagram
const written = paper + '_Q16_U02'; // 3-mark written response
const iPad = 'Mozilla/5.0 (iPad; CPU OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)';
const chromeOnIPad = iPad + ' CriOS/142.0.7444.103 Mobile/15E148 Safari/604.1';
const portrait = { width: 820, height: 1180 };
const landscape = { width: 1180, height: 820 };

const profiles = [
  { label: 'iPad Chrome (WebKit) portrait', engine: 'webkit', tablet: true, viewport: portrait, userAgent: chromeOnIPad },
  { label: 'iPad Chrome (WebKit) landscape', engine: 'webkit', tablet: true, viewport: landscape, userAgent: chromeOnIPad },
  { label: 'iPad Safari (WebKit) portrait', engine: 'webkit', tablet: true, viewport: portrait, userAgent: iPad + ' Version/18.7 Mobile/15E148 Safari/604.1' },
  { label: 'iPad emulation (Chromium) portrait', engine: 'chromium', tablet: true, viewport: portrait, userAgent: chromeOnIPad },
  { label: 'iPad emulation (Chromium) landscape', engine: 'chromium', tablet: true, viewport: landscape, userAgent: chromeOnIPad },
  { label: 'desktop Chromium', engine: 'chromium', tablet: false, viewport: { width: 1400, height: 900 } },
  { label: 'narrow phone Chromium', engine: 'chromium', tablet: false, phone: true, viewport: { width: 390, height: 844 }, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.7 Mobile/15E148 Safari/604.1' },
];

// A signed-in synthetic account whose progress survives a reload (kept in localStorage), with
// switchable slow responses for the progress save and the handwriting sync.
async function mockAccount(page) {
  await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [
      { file: 'physics/' + paper + '.json', subject_id: subject },
      { file: 'gcsebus/' + business.paper + '.json', subject_id: business.subject },
    ] },
  }));
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: 'qa-ipad', email: 'qa-ipad@example.test', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      let progress = JSON.parse(localStorage.getItem('qa-progress') || 'null') || { enrolled_subjects: ['${subject}', '${business.subject}'] };
      let stamp = localStorage.getItem('qa-stamp') || '2026-12-01T10:00:00Z';
      const slow = () => new Promise(resolve => setTimeout(resolve, globalThis.qaSlowMs || 0));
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
              select() { return query; }, eq() { return query; }, order() { return query; }, in() { return query; },
              limit() { return query; }, abortSignal() { return query; }, gt() { return query; }, is() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve, reject) {
                return slow().then(() => {
                  if (update) {
                    progress = update.progress; stamp = update.updated_at;
                    localStorage.setItem('qa-progress', JSON.stringify(progress));
                    localStorage.setItem('qa-stamp', stamp);
                    globalThis.qaSaves = (globalThis.qaSaves || 0) + 1;
                  }
                  return { data: update ? [{ user_id: user.id }] : [] };
                }).then(resolve, reject);
              },
            };
            return query;
          },
          async rpc() { await slow(); globalThis.qaSyncs = (globalThis.qaSyncs || 0) + 1; return { data: false }; },
          functions: { async invoke() { return { data: { status: 'unavailable' } }; } },
        };
      }`,
  }));
}

const frames = page => page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));

/** Pen events on a writing area, as an Apple Pencil sends them. */
async function pen(area, type, x, y, pointerId = 7) {
  await area.evaluate((node, sample) => {
    const rect = node.getBoundingClientRect();
    node.dispatchEvent(new PointerEvent(sample.type, {
      bubbles: true, cancelable: true, pointerType: 'pen', pointerId: sample.pointerId, isPrimary: true,
      button: sample.type === 'pointermove' ? -1 : 0, buttons: sample.type === 'pointerup' ? 0 : 1, pressure: 0.5,
      clientX: rect.left + sample.x, clientY: rect.top + sample.y,
    }));
  }, { type, x, y, pointerId });
}

async function stroke(area, from, to) {
  await pen(area, 'pointerdown', from[0], from[1]);
  for (let step = 1; step <= 6; step += 1) {
    await pen(area, 'pointermove', from[0] + (to[0] - from[0]) * step / 6, from[1] + (to[1] - from[1]) * step / 6);
  }
  await pen(area, 'pointerup', to[0], to[1]);
}

async function savedStrokes(page, responseId, partId) {
  return page.evaluate(async ({ responseId, partId }) => {
    const api = await import('/js/data/api.js');
    const { record } = await api.loadInkState(responseId, partId);
    return (record?.sections || []).flatMap(section => section.strokes.map(item => item.width));
  }, { responseId, partId });
}

async function openSession(page, ids, markMode, course = { subject, paper }) {
  return page.evaluate(async ({ subject, paper, ids, markMode }) => {
    const { createSession } = await import('/js/data/sessions.js');
    const api = await import('/js/data/api.js');
    const session = createSession({ kind: 'custom_test', subject_id: subject, title: 'iPad writing QA', paper_id: paper,
      question_ids: ids, mark_mode: markMode, timer: markMode === 'end' ? 'countdown' : 'off', time_limit_minutes: markMode === 'end' ? 30 : null });
    await api.saveSession(session, { silent: true });
    location.hash = '#/session/' + session.session_id;
    return session.session_id;
  }, { ...course, ids, markMode });
}

for (const profile of profiles) {
  const browserType = playwright?.[profile.engine];
  const executablePath = profile.engine === 'chromium' ? process.env.PPP_TEST_CHROMIUM : undefined;
  const skip = !browserType || (!executablePath && !existsSync(browserType.executablePath()))
    ? 'Playwright browser is unavailable' : false;
  test(`paper-like writing in tests and practice on ${profile.label}`, { skip, timeout: 150_000 }, async () => {
    const browser = await browserType.launch({ executablePath });
    const { server, base } = await startTestServer();
    const context = await browser.newContext({
      viewport: profile.viewport,
      hasTouch: Boolean(profile.tablet || profile.phone),
      isMobile: Boolean(profile.tablet || profile.phone),
      ...(profile.userAgent ? { userAgent: profile.userAgent } : {}),
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    try {
      await mockAccount(page);
      await page.goto(base + '/#/');
      await page.waitForFunction(async () => (await import('/js/data/api.js')).isSignedIn());

      // ── Build a Test runner (marked at the end): question, then answer, in one column ──
      // A late-loading question crop: its printed answer lines are trimmed while a stroke is
      // under way, which must neither move the writing area nor end the stroke.
      let releaseCrop;
      const cropHeld = new Promise(resolve => { releaseCrop = resolve; });
      await page.route(`**/Q16_U02.webp`, async route => { await cropHeld; await route.continue(); });
      await openSession(page, [mcqOne, calculation, ...linked, written], 'end');
      const writtenCard = page.locator(`.runner__item:has(textarea[data-answer="${written}"])`);
      await writtenCard.waitFor();
      const grid = writtenCard.locator('.runner__grid');
      const question = grid.locator('.qview');
      const answerCard = grid.locator('.answer-card');
      await answerCard.scrollIntoViewIfNeeded();
      const q = await question.boundingBox();
      const a = await answerCard.boundingBox();
      if (profile.tablet || profile.phone) {
        assert.ok(a.y >= q.y + q.height - 1, 'the answer sits directly below its question');
        assert.ok(Math.abs(a.x - q.x) < 2, 'question and answer share one column');
      } else {
        // Desktop keeps its own layout: the screen-fit pass places each answer, unchanged here.
        await grid.evaluate(node => new Promise(resolve => {
          const check = () => node.dataset.qlayout ? resolve() : setTimeout(check, 50);
          check();
        }));
        assert.equal(await grid.evaluate(node => getComputedStyle(node).maxWidth), 'none', 'no tablet column on desktop');
      }

      // A choice-only part keeps a compact choice input, without a writing sheet.
      const oneCard = page.locator(`.runner__item:has(input[data-answer="${mcqOne}"])`);
      assert.equal(await oneCard.locator('input[data-answer]').isVisible(), true);
      assert.equal(await oneCard.locator('textarea, [data-session-ink-toggle]').count(), 0);
      const calc = page.locator(`.runner__item:has(textarea[data-answer="${calculation}"])`);
      assert.equal(await calc.locator('textarea.answer-editor__text').isVisible(), true);
      assert.equal(await calc.locator('.answer-choice').count(), 0);
      await oneCard.locator('input[data-answer]').fill('B');
      // The linked question keeps a separate answer under each part.
      for (const part of linked) assert.equal(await page.locator(`.qgroup textarea[data-answer="${part}"]`).count(), 1);

      // Typing first: a one-mark written answer keeps its normal answer box.
      const box = writtenCard.locator(`textarea[data-answer="${written}"]`);
      assert.equal(await box.isVisible(), true);
      if (profile.tablet) assert.ok((await box.boundingBox()).height >= 330, 'a generous typed answer space on a tablet');

      // Switch to the Pencil (remembered for the next question), and write one stroke at size 3.
      const toggle = writtenCard.locator('[data-session-ink-toggle]');
      await toggle.click();
      const area = writtenCard.locator('.ink-editor__canvas').first();
      await area.waitFor();
      await frames(page);
      assert.equal(await page.evaluate(() => localStorage.getItem('ppp:answer-mode')), 'ink');
      await stroke(area, [40, 40], [160, 60]);

      // Thicker pen, then a slow save and slow sync while the next stroke is drawn.
      const bigger = writtenCard.getByRole('button', { name: 'Bigger pen' });
      for (let i = 0; i < 3; i += 1) await bigger.click();
      assert.equal(await writtenCard.locator('.ink-editor__thickness[data-tool="pen"]').inputValue(), '6');
      await writtenCard.getByLabel('Pen colour').fill('#246ab0');
      await page.evaluate(() => { globalThis.qaSlowMs = 2500; });
      await area.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
      await frames(page);
      const before = await area.boundingBox();
      const scrollBefore = await page.evaluate(() => scrollY);
      await pen(area, 'pointerdown', 60, 120);
      await pen(area, 'pointermove', 90, 130);
      releaseCrop(); // the crop arrives and is tidied mid-stroke
      await page.waitForTimeout(400);
      await pen(area, 'pointermove', 130, 140);
      const during = await area.boundingBox();
      assert.equal(await writtenCard.getByRole('button', { name: 'Undo' }).isEnabled(), true, 'the first stroke can be undone');
      assert.ok(Math.abs(during.y - before.y) <= 2, `the writing area stays put mid-stroke (${before.y} → ${during.y})`);
      assert.equal(await page.evaluate(() => scrollY), scrollBefore, 'the page does not scroll mid-stroke');
      await area.evaluate(node => { window.qaCanvas = node; });
      if (profile.tablet) {
        // An orientation change mid-stroke: the browser may scroll, but the stroke carries on.
        await page.setViewportSize({ width: profile.viewport.height, height: profile.viewport.width });
        await page.waitForTimeout(350);
        await page.setViewportSize(profile.viewport);
        await page.waitForTimeout(350);
        assert.equal(await area.evaluate(node => node === window.qaCanvas), true, 'rotating keeps the same writing area');
      }
      await pen(area, 'pointermove', 170, 150);
      await pen(area, 'pointerup', 200, 160);
      await page.waitForTimeout(3200); // let the slow save and sync land
      await page.evaluate(() => { globalThis.qaSlowMs = 0; });
      const sessionId = await page.evaluate(() => location.hash.split('/').pop());
      assert.deepEqual(await savedStrokes(page, `${sessionId}:${written}`, written), [3, 6], 'older stroke keeps size 3, new stroke size 6');

      // + More space: grows in place, with no scroll jump and the ink untouched.
      const more = writtenCard.getByRole('button', { name: '+ More space' });
      await more.evaluate(node => node.scrollIntoView({ block: 'end', behavior: 'instant' }));
      await frames(page);
      const areaTop = (await area.boundingBox()).y;
      const scrollBeforeMore = await page.evaluate(() => scrollY);
      const heightBefore = (await area.boundingBox()).height;
      // A tap on the visible button (a Playwright click may scroll a phone's viewport first).
      await more.evaluate(node => node.click());
      await frames(page);
      // Within a pixel: a fractional scroll offset can round either way on a high-density phone.
      const scrollAfterMore = await page.evaluate(() => scrollY);
      assert.ok(Math.abs(scrollAfterMore - scrollBeforeMore) <= 1, `+ More space keeps the scroll position (${scrollBeforeMore} → ${scrollAfterMore})`);
      assert.ok(Math.abs((await area.boundingBox()).y - areaTop) <= 1, '+ More space keeps the writing where it was');
      assert.ok((await area.boundingBox()).height > heightBefore + 50, '+ More space adds room below');
      await page.waitForTimeout(400);
      assert.deepEqual(await savedStrokes(page, `${sessionId}:${written}`, written), [3, 6]);

      // Reload: the writing, its sizes and the pen size all come back.
      await page.reload();
      const writtenAgain = page.locator(`.runner__item:has([data-session-ink="${written}"])`);
      await writtenAgain.locator('.ink-editor__canvas').first().waitFor();
      assert.equal(await writtenAgain.locator('.ink-editor__thickness[data-tool="pen"]').inputValue(), '6');
      assert.deepEqual(await savedStrokes(page, `${sessionId}:${written}`, written), [3, 6]);
      assert.equal(await page.locator(`input[data-answer="${mcqOne}"]`).inputValue(), 'B', 'the typed choice survives a reload');
      if (profile.tablet || profile.phone) {
        // Linked parts open in the remembered Pencil mode as they come into view.
        const part = page.locator(`[data-session-ink="${linked[0]}"]`);
        await part.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
        await part.locator('.ink-editor__canvas').first().waitFor();
      }

      // ── Individual Questions: one at a time, switching questions ──
      await openSession(page, [written, mcqOne, calculation], 'each');
      const current = page.locator('.runner__grid');
      await current.locator('.ink-editor__canvas').first().waitFor(); // opens in the Pencil mode
      assert.equal(await current.locator('.ink-editor__thickness[data-tool="pen"]').inputValue(), '6');
      const single = current.locator('.ink-editor__canvas').first();
      await stroke(single, [30, 30], [120, 40]);
      await page.locator('.runner__nav [data-go]').last().click();
      await page.locator(`input[data-answer="${mcqOne}"]`).waitFor();
      assert.equal(await page.locator('[data-session-ink-target]').isHidden(), true, 'a one-mark MCQ keeps working space closed');
      await page.locator('.runner__nav [data-go]').last().click();
      await page.locator('[data-session-ink-target] .ink-editor__canvas').first().waitFor();
      assert.equal(await current.locator(`textarea[data-answer="${calculation}"].answer-editor__text`).count(), 1);
      await page.locator('.runner__nav [data-go]').first().click(); // Previous
      await page.locator('.runner__nav [data-go]').first().click();
      await current.locator('.ink-editor__canvas').first().waitFor();
      const eachId = await page.evaluate(() => location.hash.split('/').pop());
      assert.deepEqual(await savedStrokes(page, `${eachId}:${written}`, written), [6]);

      // Choosing the keyboard is remembered too: the next written answer opens for typing.
      await current.locator('[data-session-ink-toggle]').click();
      assert.equal(await page.evaluate(() => localStorage.getItem('ppp:answer-mode')), 'type');
      await current.locator(`textarea[data-answer="${written}"]`).fill('typed working');
      await page.waitForTimeout(600);
      await page.reload();
      await page.locator(`textarea[data-answer="${written}"]`).waitFor();
      assert.equal(await page.locator(`textarea[data-answer="${written}"]`).inputValue(), 'typed working');

      // ── Practice shares the same pen size ──
      await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
      const card = page.locator('[data-card], [data-group]').filter({ has: page.locator('[data-ink-toggle]') }).first();
      await card.waitFor();
      if (!(await card.locator('[data-ink-toggle]').first().isVisible())) await card.locator('[data-open]').click();
      await card.locator('[data-ink-toggle]').first().click();
      await card.locator('.ink-editor__canvas').first().waitFor();
      assert.equal(await card.locator('.ink-editor__thickness[data-tool="pen"]').inputValue(), '6');
      assert.equal(await card.getByLabel('Pen colour').inputValue(), '#246ab0');

      // The business paper has a genuine multi-select question. Exercise both
      // modes separately so the written Physics problem never becomes a fake MCQ.
      await openSession(page, [mcqMany], 'end', business);
      await page.locator(`textarea[data-answer="${mcqMany}"]`).waitFor();
      const manyCard = page.locator(`.runner__item:has(textarea[data-answer="${mcqMany}"])`);
      assert.equal(await manyCard.locator('textarea.answer-choice__box').isVisible(), true);
      assert.equal(await manyCard.locator('textarea.answer-choice__box--short').count(), 0);
      assert.equal(await manyCard.locator('[data-session-ink-toggle]').textContent(), 'Show working space');
      await page.evaluate(() => localStorage.setItem('ppp:answer-mode', 'ink'));
      await openSession(page, [mcqMany], 'each', business);
      const manyBox = page.locator(`textarea[data-answer="${mcqMany}"]`);
      await manyBox.waitFor();
      await page.locator('[data-session-ink-target] .ink-editor__canvas').first().waitFor(); // multi-mark: working space opens
      assert.equal(await manyBox.isVisible(), true, 'the choice box stays beside the working space');
      assert.deepEqual(errors, []);
    } finally {
      await browser.close();
      server.kill();
    }
  });
}
