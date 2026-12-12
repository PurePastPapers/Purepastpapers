import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const banks = [
  { slug: 'gcsechem', subject: 'EDX_GCSE_CHEM_1CH0' },
  { slug: 'gcsebio', subject: 'EDX_GCSE_BIOL_1BI0' },
];
const reviews = banks.flatMap(bank => {
  const file = new URL('../data/imports/' + bank.slug + '/answer-space-reviews.json', import.meta.url);
  return Object.entries(JSON.parse(readFileSync(file))).map(([paperId, entry]) => ({ ...bank, paperId, entry }));
});
const protectedPrompts = {
  EDX_1CH0_2024_JUNE_1H: {
    Q02_U05: '9d4d6dd4e4d52adf2f0b3a8895656b7fe4454363eb0aae861ac37b9af0a22ce6',
    Q08_U01: 'dff18abaebe7b27fcc246df67f3e23390ad41491f194610d184de2995e996665',
  },
  EDX_1CH0_2025_JUNE_2H: {
    Q09_U05: '5f0c69952a9b47a4f469074f67ebcf025b7f92e0fbda7cda719f59acd8b05b25',
  },
  EDX_1BI0_2020_NOVEMBER_1H: {
    Q10_U01: '7d6a1890e79d545472aa464293b4cbccc83e0eb15123913c8cd962a16d6ae0d6',
  },
};

async function mountPack(page, { paperId, slug, subject }, parts) {
  const file = slug + '/' + paperId + '.json';
  const pack = JSON.parse(readFileSync(new URL('../data/packs/' + file, import.meta.url)));
  const ids = new Set(parts.map(part => paperId + '_' + part));
  pack.papers[0].question_ids = pack.papers[0].question_ids.filter(id => ids.has(id));
  pack.questions = pack.questions.filter(question => ids.has(question.question_id));
  assert.equal(pack.questions.length, ids.size);
  await page.route('**/data/packs/index.json', route => route.fulfill({ json: { packs: [{ file, subject_id: subject }] } }));
  await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
  return pack.questions;
}

async function checkAsset(panel, part, review, unmodifiedHash) {
  const image = panel.locator('img[data-math-image$="/' + part + '.webp"]').first();
  await image.scrollIntoViewIfNeeded();
  await panel.page().waitForFunction(element => element.src.startsWith('blob:'), await image.elementHandle());
  const asset = await image.evaluate(async img => {
    await img.decode();
    const original = await (await fetch(img.closest('a').href)).blob();
    const bytes = await original.arrayBuffer();
    const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
      value => value.toString(16).padStart(2, '0')).join('');
    const { printedAnswerSpace } = await import('/js/engine/pdf-answer-space.js');
    const canvas = document.createElement('canvas');
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const bitmap = await createImageBitmap(original);
    const height = bitmap.height;
    bitmap.close();
    return { hash, height, lines: printedAnswerSpace(ctx.getImageData(0, 0, canvas.width, canvas.height)).lines };
  });
  assert.equal(asset.hash, review?.result_sha256 ?? unmodifiedHash);
  if (review) {
    const retainedHeight = review.rows.reduce((sum, [top, bottom]) => sum + bottom - top, 0);
    assert.equal(asset.height, retainedHeight + 12 * (review.source_regions.length - 1));
    assert.equal(asset.lines, 0);
  }
}

for (const fixture of reviews) {
  const { paperId, entry, subject } = fixture;
  test(paperId + ' displays corrected prompts and preserves any protected worksheets', {
    skip: chromium ? false : 'Playwright is not installed', timeout: 90_000,
  }, async (t) => {
    const { server, base } = await startTestServer();
    t.after(() => server.kill());
    const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    t.after(() => browser.close());

    const controls = protectedPrompts[paperId] ?? {};
    const parts = Object.keys(entry.questions).concat(Object.keys(controls));
    const practice = await browser.newPage();
    const questions = await mountPack(practice, fixture, parts);
    await practice.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    await practice.getByRole('button', { name: 'Higher', exact: true }).click();
    for (const question of questions) {
      const part = question.question_id.slice(paperId.length + 1);
      const card = practice.locator('[data-card="' + question.question_id + '"]');
      await card.waitFor();
      if (!(await card.locator('textarea[data-answer]').isVisible())) await card.locator('[data-open]').click();
      await checkAsset(card, part, entry.questions[part], controls[part]);
      const answer = card.locator('textarea[data-answer]');
      await answer.fill('My individual answer');
      await card.getByRole('button', { name: 'Show mark scheme', exact: true }).click();
      assert.equal(await card.locator('[data-markpick]').getAttribute('data-max'), String(question.marks));
      assert.equal(await answer.inputValue(), 'My individual answer');
    }

    const builder = await browser.newPage();
    await mountPack(builder, fixture, parts);
    await builder.goto(base + '/#/practice?subject=' + subject + '&mode=timed_test');
    await builder.getByRole('button', { name: 'Higher', exact: true }).click();
    await builder.locator('[data-start-test]').click();
    for (const question of questions) {
      const part = question.question_id.slice(paperId.length + 1);
      const field = builder.locator('textarea[data-answer="' + question.question_id + '"]');
      await field.fill('My test answer');
      await checkAsset(builder.locator('[data-item]').filter({ has: field }), part, entry.questions[part], controls[part]);
    }
    await builder.locator('[data-finish]').first().click();
    await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    for (const question of questions) {
      const picker = builder.locator('[data-markbox="' + question.question_id + '"]');
      assert.equal(await picker.locator('[data-markpick]').getAttribute('data-max'), String(question.marks));
      await picker.locator('[data-pick="1"], [data-nudge="1"]').click();
    }
    await builder.locator('[data-save-results]').click();
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const savedReview = new URL(builder.url()).hash;
    await builder.evaluate(() => { location.hash = '/'; });
    await builder.waitForURL(url => url.hash !== savedReview);
    await builder.evaluate(hash => { location.hash = hash; }, savedReview);
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    for (const question of questions) {
      const part = question.question_id.slice(paperId.length + 1);
      const row = builder.locator('.review-card details.fold--row').filter({
        has: builder.locator('img[data-math-image$="/' + part + '.webp"]'),
      });
      if (await row.getAttribute('open') === null) await row.locator(':scope > summary').click();
      await checkAsset(row, part, entry.questions[part], controls[part]);
      assert.match(await row.textContent(), new RegExp('1/' + question.marks));
      assert.match(await row.textContent(), /My test answer/);
    }
  });
}
