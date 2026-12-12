import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const fixtures = [
  {
    subject: 'OCR_GCSE_CLASSCIV_J199',
    file: 'ocrgcseclassciv/OCR_J199_2022_JUNE_11.json',
    units: [
      { part: 'Q02_P01', marks: 2, maxHeight: 100, insert: ['A', 2], earlier: ['1(b)', 2] },
      { part: 'Q04_P02', marks: 2, maxHeight: 80, insert: ['B', 2], earlier: ['4(a)', 3] },
      { part: 'Q07_P01', marks: 2, maxHeight: 102, insert: ['C', 3] },
      { part: 'Q10_P02', marks: 2, maxHeight: 80, insert: ['D', 3], earlier: ['10(a)', 5] },
      { part: 'Q12_P02', marks: 2, maxHeight: 102, insert: ['G', 5] },
      { part: 'Q13_P01', marks: 2, maxHeight: 101, insert: ['G', 5], earlier: ['12(a)', 7] },
      { part: 'Q16_P01', marks: 3, maxHeight: 120, insert: ['I', 6] },
      { part: 'Q18_P01', marks: 2, maxHeight: 80, insert: ['J', 6] },
    ],
  },
  {
    subject: 'OCR_GCSE_LATIN_J282',
    file: 'ocrgcselatin/OCR_J282_SAMPLE_05.json',
    units: [
      { part: 'Q03_P01', marks: 2, maxHeight: 355, passage: [3, 6] },
      { part: 'Q04_P03', marks: 4, maxHeight: 100, passage: [4, 7], intro: 'Q04_intro.webp' },
      { part: 'Q07_P01', marks: 4, maxHeight: 522, passage: [7, 10] },
    ],
  },
  {
    subject: 'OCR_GCSE_FOOD_J309',
    file: 'ocrgcsefood/OCR_J309_2021_NOVEMBER_01.json',
    units: [
      { part: 'Q07_P01', marks: 6, maxHeight: 242 },
      { part: 'Q08_P01', marks: 6, maxHeight: 241 },
    ],
  },
  {
    subject: 'OCR_GCSE_DRAMA_J316',
    file: 'ocrgcsedrama/OCR_J316_2025_JUNE_04.json',
    units: [
      { part: 'Q02_P01', marks: 4, maxHeight: 262 },
    ],
  },
  {
    subject: 'OCR_GCSE_PSYCH_J203',
    file: 'ocrgcsepsych/OCR_J203_2025_JUNE_02.json',
    units: [
      { part: 'Q04_P01', marks: 4, maxHeight: 154 },
      { part: 'Q12_P01', marks: 4, maxHeight: 71 },
      { part: 'Q17_P01', marks: 4, maxHeight: 131 },
      { part: 'Q20_P01', marks: 1, maxHeight: 241 },
    ],
  },
  {
    subject: 'OCR_GCSE_CLASSCIV_J199',
    file: 'ocrgcseclassciv/OCR_J199_2024_JUNE_21.json',
    duration: 90,
    units: [
      { part: 'Q04_P01', marks: 6, maxHeight: 134, insert: ['A', 2], earlierQuestion: [1, 2] },
      { part: 'Q08_P01', marks: 4, maxHeight: 111, insert: ['B', 3] },
      { part: 'Q12_P01', marks: 15, maxHeight: 162 },
      { part: 'Q14_P01', marks: 1, maxHeight: 158, insert: ['D', 5] },
      { part: 'Q16_P01', marks: 6, maxHeight: 91, insert: ['D', 5] },
      { part: 'Q20_P01', marks: 4, maxHeight: 132, insert: ['F', 7] },
      { part: 'Q23_P01', marks: 15, maxHeight: 141 },
    ],
  },
  {
    subject: 'OCR_GCSE_LATIN_J282',
    file: 'ocrgcselatin/OCR_J282_2021_NOVEMBER_05.json',
    units: [
      { part: 'Q01_P01', marks: 2, maxHeight: 410, passage: [1, 2] },
      { part: 'Q01_P02', marks: 2, maxHeight: 96, passage: [1, 2], intro: 'Q01_intro.webp' },
      { part: 'Q02_P02', marks: 2, maxHeight: 96, passage: [2, 3], intro: 'Q02_intro.webp' },
      { part: 'Q03_P01', marks: 4, maxHeight: 473, passage: [3, 4] },
      { part: 'Q04_P04', marks: 2, maxHeight: 95, passage: [4, 5], intro: 'Q04_intro.webp' },
      { part: 'Q07_P01', marks: 1, maxHeight: 397, passage: [7, 10] },
      { part: 'Q08_P01', marks: 4, maxHeight: 345, passage: [8, 11] },
    ],
  },
  {
    subject: 'OCR_GCSE_CLASSCIV_J199',
    file: 'ocrgcseclassciv/OCR_J199_2025_JUNE_21.json',
    units: [
      { part: 'Q02_P01', marks: 4, maxHeight: 111, insert: ['A', 2] },
      { part: 'Q07_P01', marks: 6, maxHeight: 113, insert: ['B', 4] },
      { part: 'Q11_P01', marks: 15, maxHeight: 197 },
      { part: 'Q23_P01', marks: 15, maxHeight: 176 },
    ],
  },
  {
    subject: 'OCR_GCSE_CLASSCIV_J199',
    file: 'ocrgcseclassciv/OCR_J199_2024_JUNE_22.json',
    units: [
      { part: 'Q05_P01', marks: 4, maxHeight: 153, insert: ['C', 3] },
      { part: 'Q11_P01', marks: 2, maxHeight: 195, insert: ['F', 4] },
      { part: 'Q12_P01', marks: 4, maxHeight: 112, insert: ['F', 4] },
      { part: 'Q16_P01', marks: 4, maxHeight: 153, insert: ['G', 4] },
    ],
  },
  {
    subject: 'OCR_GCSE_LATIN_J282',
    file: 'ocrgcselatin/OCR_J282_2022_JUNE_02.json',
    units: [
      { part: 'Q01_P01', marks: 4, maxHeight: 344, passage: [1, 2] },
      { part: 'Q06_P01', marks: 4, maxHeight: 509, passage: [6, 7] },
      { part: 'Q08_P01', marks: 10, maxHeight: 120 },
    ],
  },
];

async function selectPublishedUnits(page, { subject, file, units }) {
  const pack = JSON.parse(readFileSync(new URL('../data/packs/' + file, import.meta.url)));
  const paper = pack.papers[0];
  const ids = units.map(({ part }) => paper.paper_id + '_' + part);
  pack.questions = pack.questions.filter(({ question_id }) => ids.includes(question_id));
  paper.question_ids = paper.question_ids.filter(id => ids.includes(id));
  await page.route('**/data/packs/index.json', route => route.fulfill({ json: { packs: [{ file, subject_id: subject }] } }));
  await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
  return ids;
}

async function checkCrop(panel, unit) {
  const image = panel.locator('img[data-math-image$="/' + unit.part + '.webp"]').first();
  await image.scrollIntoViewIfNeeded();
  await panel.page().waitForFunction(element => element.src.startsWith('blob:'), await image.elementHandle());
  const crop = await image.evaluate(async img => {
    await img.decode();
    const { printedAnswerSpace } = await import('/js/engine/pdf-answer-space.js');
    const canvas = document.createElement('canvas');
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const left = Math.floor(canvas.width * 0.88);
    const top = Math.floor(canvas.height * 0.70);
    const tariff = ctx.getImageData(left, top, canvas.width - left, canvas.height - top).data;
    return {
      height: canvas.height,
      lines: printedAnswerSpace(ctx.getImageData(0, 0, canvas.width, canvas.height)).lines,
      tariffInk: tariff.some((value, index) => index % 4 === 0 && value < 120),
    };
  });
  assert.ok(crop.height <= unit.maxHeight, 'the active learner crop has the smaller height');
  assert.equal(crop.lines, 0);
  assert.ok(crop.tariffInk, 'the original tariff image is present at the right edge');
  const references = [];
  if (unit.insert) references.push(['Source ' + unit.insert[0] + ' in the official insert (PDF)', unit.insert[1]]);
  if (unit.earlier) references.push(['Earlier part ' + unit.earlier[0] + ' in the official paper (PDF)', unit.earlier[1]]);
  if (unit.earlierQuestion) references.push(['Earlier question ' + unit.earlierQuestion[0] + ' in the official paper (PDF)', unit.earlierQuestion[1]]);
  if (unit.passage) references.push(['Latin passage for question ' + unit.passage[0] + ' (PDF)', unit.passage[1]]);
  for (const [name, page] of references) {
    const href = await panel.getByRole('link', { name, exact: true }).getAttribute('href');
    assert.equal(new URL(href).hash, '#page=' + page);
  }
  if (unit.intro) {
    const intro = panel.locator('img[data-math-image$="/' + unit.intro + '"]').first();
    await intro.scrollIntoViewIfNeeded();
    await panel.page().waitForFunction(element => element.src.startsWith('blob:'), await intro.elementHandle());
    assert.ok(await intro.evaluate(async img => { await img.decode(); return img.naturalHeight; }));
  }
}

for (const fixture of fixtures) {
  test(fixture.file + ' keeps the printed tariff and source access when answer lines are removed', {
    skip: chromium ? false : 'Playwright is not installed', timeout: 70_000,
  }, async (t) => {
    const { server, base } = await startTestServer();
    t.after(() => server.kill());
    const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    t.after(() => browser.close());

    const practice = await browser.newPage();
    const ids = await selectPublishedUnits(practice, fixture);
    await practice.goto(base + '/#/practice?subject=' + fixture.subject + '&mode=individual');
    for (const [index, id] of ids.entries()) {
      const unit = fixture.units[index];
      const card = practice.locator('[data-card="' + id + '"]');
      await card.waitFor();
      if (!(await card.locator('textarea[data-answer]').isVisible())) await card.locator('[data-open]').click();
      await checkCrop(card, unit);
      const answer = card.locator('textarea[data-answer]');
      await answer.fill('My answer in Individual Questions');
      await card.getByRole('button', { name: 'Show mark scheme', exact: true }).click();
      assert.equal(await answer.inputValue(), 'My answer in Individual Questions');
      assert.equal(await card.locator('[data-markpick]').getAttribute('data-max'), String(unit.marks));
    }

    const builder = await browser.newPage();
    await selectPublishedUnits(builder, fixture);
    await builder.goto(base + '/#/practice?subject=' + fixture.subject + '&mode=timed_test');
    if (fixture.duration) await builder.locator('[data-minutes="' + fixture.duration + '"]').click();
    await builder.locator('[data-start-test]').click();
    for (const [index, id] of ids.entries()) {
      const field = builder.locator('textarea[data-answer="' + id + '"]');
      await field.fill('My answer in Build a Test');
      await checkCrop(builder.locator('[data-item]').filter({ has: field }), fixture.units[index]);
    }
    await builder.locator('[data-finish]').first().click();
    await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    for (const [index, id] of ids.entries()) {
      const picker = builder.locator('[data-markbox="' + id + '"]');
      assert.equal(await picker.locator('[data-markpick]').getAttribute('data-max'), String(fixture.units[index].marks));
      await picker.locator('[data-pick="1"], [data-nudge="1"]').click();
    }
    await builder.locator('[data-save-results]').click();
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const savedReview = new URL(builder.url()).hash;
    await builder.evaluate(() => { location.hash = '/'; });
    await builder.waitForURL(url => url.hash !== savedReview);
    await builder.evaluate(hash => { location.hash = hash; }, savedReview);
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    for (const unit of fixture.units) {
      const row = builder.locator('.review-card details.fold--row').filter({
        has: builder.locator('img[data-math-image$="/' + unit.part + '.webp"]'),
      });
      if (await row.getAttribute('open') === null) await row.locator(':scope > summary').click();
      await checkCrop(row, unit);
      assert.match(await row.textContent(), new RegExp('1/' + unit.marks));
      assert.match(await row.textContent(), /My answer in Build a Test/);
    }
  });
}
