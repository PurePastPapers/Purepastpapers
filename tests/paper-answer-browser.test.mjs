import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_32';
const question = paper + '_Q04_U01';

// A signed-in account whose progress, paper_answers rows and storage live in localStorage,
// so a reload behaves like opening the page again on the same account.
async function mockAccount(page) {
  await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: 'maths/' + paper + '.json', subject_id: subject }] },
  }));
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: '00000000-0000-4000-8000-0000000000aa', email: 'qa@example.test', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      const load = (key, fallback) => JSON.parse(localStorage.getItem(key) || 'null') || fallback;
      let progress = load('qa-progress', { enrolled_subjects: ['${subject}'] });
      let stamp = '2026-12-04T10:00:00Z';
      const rows = () => load('qa-paper-rows', {});
      const files = () => load('qa-paper-files', {});
      const saveFiles = value => localStorage.setItem('qa-paper-files', JSON.stringify(value));
      window.__paperCalls = [];
      export function createClient() {
        return {
          auth: {
            async getSession() { return { data: { session: { user } } }; },
            async getUser() { return { data: { user } }; },
            onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; },
          },
          from(table) {
            if (table === 'paper_answers') {
              let keys = [];
              const query = {
                select() { return query; }, eq(column, value) { if (column === 'answer_key') keys = [value]; return query; },
                in(column, values) { keys = values; return query; },
                async maybeSingle() { const row = rows()[keys[0]]; return { data: row || null, error: null }; },
                then(resolve) { return Promise.resolve({ data: keys.map(key => rows()[key]).filter(Boolean), error: null }).then(resolve); },
              };
              return query;
            }
            let update;
            const query = {
              select() { return query; }, eq() { return query; }, order() { return query; },
              limit() { return query; }, abortSignal() { return query; }, in() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve) {
                if (update) { progress = update.progress; stamp = update.updated_at; localStorage.setItem('qa-progress', JSON.stringify(progress)); }
                return Promise.resolve({ data: update ? [{ user_id: user.id }] : [] }).then(resolve);
              },
            };
            return query;
          },
          storage: {
            from(bucket) {
              return {
                async upload(path, blob, options) {
                  window.__paperCalls.push(['upload', bucket, path, options.contentType, blob.size]);
                  const bytes = new Uint8Array(await blob.arrayBuffer());
                  let text = ''; for (const byte of bytes) text += String.fromCharCode(byte);
                  const all = files(); all[path] = btoa(text); saveFiles(all);
                  return { data: { path }, error: null };
                },
                async download(path) {
                  const encoded = files()[path];
                  if (!encoded) return { data: null, error: { message: 'missing' } };
                  return { data: new Blob([Uint8Array.from(atob(encoded), c => c.charCodeAt(0))], { type: 'image/jpeg' }), error: null };
                },
                async remove(paths) {
                  window.__paperCalls.push(['remove', bucket, ...paths]);
                  const all = files(); for (const path of paths) delete all[path]; saveFiles(all);
                  return { data: [], error: null };
                },
              };
            },
          },
          async rpc(name, params) {
            if (name !== 'save_paper_answer') return { data: false };
            window.__paperCalls.push(['rpc', params.p_key, params.p_pages.length]);
            const all = rows();
            if (!params.p_pages.length) { delete all[params.p_key]; localStorage.setItem('qa-paper-rows', JSON.stringify(all)); return { data: null, error: null }; }
            const row = { answer_key: params.p_key, pages: params.p_pages, revision: (all[params.p_key]?.revision || 0) + 1, updated_at: new Date().toISOString() };
            all[params.p_key] = row; localStorage.setItem('qa-paper-rows', JSON.stringify(all));
            return { data: row, error: null };
          },
          functions: { async invoke() { return { data: { status: 'unavailable' } }; } },
        };
      }`,
  }));
}

test('a pupil attaches a PDF of a paper answer, removes a page, and it is still there after a reload', {
  skip: chromium ? false : 'Playwright is not installed',
  timeout: 120_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    // A three-page PDF with handwriting-like text on each page.
    const maker = await browser.newPage();
    await maker.setContent(`<style>@page{size:A4;margin:20mm}section{page-break-after:always;font:28px serif}</style>
      <section>Page one: F = ma so a = 4.0 m/s²</section><section>Page two: working continued</section><section>Page three</section>`);
    const pdf = await maker.pdf({ format: 'A4' });
    await maker.close();

    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await mockAccount(page);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator(`[data-card="${question}"]`);
    await card.waitFor();
    if (!(await card.locator('[data-paper-attach]').isVisible())) await card.locator('[data-open]').click();

    const [chooser] = await Promise.all([page.waitForEvent('filechooser'), card.locator('[data-paper-attach]').click()]);
    await chooser.setFiles({ name: 'answer.pdf', mimeType: 'application/pdf', buffer: pdf });
    await card.locator('.paper-answer__page').nth(2).waitFor({ timeout: 30_000 });
    assert.equal(await card.locator('.paper-answer__title').innerText(), 'Your paper answer · 3 pages');
    assert.equal(await card.locator('textarea[data-answer]').isHidden(), true, 'the typed box gives way to the pages');
    await card.getByText('Saved to your account').waitFor();

    const uploads = await page.evaluate(() => window.__paperCalls.filter(call => call[0] === 'upload'));
    assert.equal(uploads.length, 3);
    for (const [, bucket, path, type, size] of uploads) {
      assert.equal(bucket, 'paper-answers');
      assert.match(path, /^00000000-0000-4000-8000-0000000000aa\/[A-Za-z0-9_-]{8,64}\.jpg$/);
      assert.equal(type, 'image/jpeg');
      assert.ok(size < 450_000, `page is ${size} bytes`);
    }

    await card.locator('[data-paper-remove="1"]').click();
    await page.waitForFunction(q => document.querySelectorAll(`[data-card="${q}"] .paper-answer__page`).length === 2, question);
    const removed = await page.evaluate(() => window.__paperCalls.filter(call => call[0] === 'remove'));
    assert.equal(removed.length, 1, 'the removed page is deleted from storage');
    await page.waitForFunction(() => JSON.parse(localStorage.getItem('qa-progress') || '{}').saved_answers?.some(entry => entry.has_paper));

    // The go is kept as "answered, not marked" with its pages, and they load again.
    await page.reload();
    await card.waitFor();
    if (!(await card.locator('.paper-answer').count())) {
      const open = card.locator('[data-open]');
      if (await open.count()) await open.click();
    }
    await card.locator('.paper-answer__page').nth(1).waitFor({ timeout: 15_000 });
    assert.equal(await card.locator('.paper-answer__page').count(), 2);
    await page.waitForFunction(q => [...document.querySelectorAll(`[data-card="${q}"] .paper-answer__page img`)].every(img => img.complete && img.naturalWidth > 100), question);

    // Beside the mark scheme the pages are shown large and can no longer be removed there.
    await card.getByRole('button', { name: 'Show mark scheme' }).click();
    await card.locator('.paper-answer--big').waitFor();
    assert.equal(await card.locator('[data-paper-remove]').count(), 0);

    // The pages can be put together into one image for AI marking.
    const image = await page.evaluate(async () => {
      const paper = await import('/js/data/paper-answers.js?v=paper-answers-1');
      const rows = JSON.parse(localStorage.getItem('qa-paper-rows'));
      const record = Object.values(rows)[0];
      const result = await paper.paperMarkingImage(record);
      return { width: result.width, height: result.height, bytes: Math.round((result.dataUrl.length - 23) * 0.75) };
    });
    assert.ok(image.width * image.height <= 4_000_000 && image.height <= 4096 && image.bytes <= 1_000_000, JSON.stringify(image));
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});
