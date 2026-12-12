import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const subject = 'EDX_ALEVEL_PHYS_9PH0';
const read = path => JSON.parse(readFileSync(new URL('../data/' + path + '.json', import.meta.url)));
const cases = [
  ['2017_JUNE_03', 'Q13_U05', 2, 'Q13_U05_context.webp', 'Q13_full.webp', 117],
  ['2022_JUNE_02', 'Q13_U01', 4, null, null, 251],
  ['2021_OCTOBER_03', 'Q07_U04', 3, 'Q07_U04_context.webp', 'Q07_full.webp', 175],
];

async function mountQuestion(page, paperId, unit, { bank = 'physics', subjectId = subject } = {}) {
  const file = bank + '/' + paperId + '.json';
  const pack = read('packs/' + bank + '/' + paperId);
  const id = paperId + '_' + unit;
  pack.papers[0].question_ids = [id];
  pack.questions = pack.questions.filter(question => question.question_id === id);
  assert.equal(pack.questions.length, 1);
  await page.route('**/data/packs/index.json', route => route.fulfill({ json: { packs: [{ file, subject_id: subjectId }] } }));
  await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
  return pack.questions[0];
}

function cropIn(panel, path) {
  return panel.locator('img[data-math-image$="/' + path + '"]').first();
}

async function checkImage(panel, name, expected) {
  const image = cropIn(panel, name);
  await image.scrollIntoViewIfNeeded();
  await panel.page().waitForFunction(img => img.src.startsWith('blob:') && img.complete && img.naturalWidth > 0, await image.elementHandle());
  const asset = await image.evaluate(async img => {
    if (!img.complete) await img.decode();
    const original = await (await fetch(img.closest('a')?.href ?? img.src)).arrayBuffer();
    const digest = await crypto.subtle.digest('SHA-256', original);
    return {
      height: img.naturalHeight,
      sha: Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join(''),
    };
  });
  assert.equal(asset.sha, expected.sha256, name);
  return asset.height;
}

async function checkContext(panel, stem, full, assets) {
  await checkImage(panel, stem, assets[stem]);
  const disclosure = panel.locator('details[data-question-context]');
  if (await disclosure.getAttribute('open') === null) await disclosure.locator('summary').click();
  await checkImage(disclosure, full, assets[full]);
  assert.match(await disclosure.textContent(), /Context only/);
}

for (const [series, unit, marks, stem, full, height] of cases) {
  const paperId = 'EDX_9PH0_' + series;
  const id = paperId + '_' + unit;
  const answerSelector = 'textarea[data-answer="' + id + '"]';
  test(paperId + ' ' + unit + ' preserves the scored prompt and context through practice and review', {
    skip: chromium ? false : 'Playwright is not installed', timeout: 90_000,
  }, async t => {
    const { server, base } = await startTestServer();
    t.after(() => server.kill());
    const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    t.after(() => browser.close());
    const mobile = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true };
    const assets = read('physics-assets/' + paperId).assets;
    const practice = await browser.newPage(mobile);
    const question = await mountQuestion(practice, paperId, unit);
    const name = question.content.question_image_url.split('/').at(-1);
    const scheme = question.content.mark_scheme_image_url.split('/').at(-1);
    const practiceUrl = base + '/#/practice?subject=' + subject + '&mode=';
    await practice.goto(practiceUrl + 'individual');
    const card = practice.locator('[data-card="' + id + '"]');
    await card.waitFor();
    if (!(await card.locator(answerSelector).isVisible())) await card.locator('[data-open]').click();
    assert.equal(await checkImage(card, name, assets[name]), height);
    if (stem) await checkContext(card, stem, full, assets);
    await card.locator(answerSelector).fill('My individual answer');
    await card.getByRole('button', { name: 'Show mark scheme', exact: true }).click();
    assert.equal(await card.locator('[data-markpick]').getAttribute('data-max'), String(marks));
    assert.equal(await card.locator(answerSelector).inputValue(), 'My individual answer');
    await checkImage(card, scheme, assets[scheme]);

    const builder = await browser.newPage(mobile);
    await mountQuestion(builder, paperId, unit);
    await builder.goto(practiceUrl + 'timed_test');
    await builder.locator('[data-start-test]').click();
    const answer = builder.locator(answerSelector);
    await answer.fill('My saved test answer');
    const item = builder.locator('[data-item]').filter({ has: answer });
    assert.equal(await checkImage(item, name, assets[name]), height);
    if (stem) await checkContext(item, stem, full, assets);
    await builder.locator('[data-finish]').first().click();
    await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const picker = builder.locator('[data-markbox="' + id + '"]');
    assert.equal(await picker.locator('[data-markpick]').getAttribute('data-max'), String(marks));
    await picker.locator('[data-pick="1"], [data-nudge="1"]').click();
    await builder.locator('[data-save-results]').click();
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const savedReview = new URL(builder.url()).hash;
    await builder.evaluate(() => { location.hash = '/'; });
    await builder.waitForURL(url => url.hash !== savedReview);
    await builder.evaluate(hash => { location.hash = hash; }, savedReview);
    await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const row = builder.locator('.review-card details.fold--row');
    if (await row.getAttribute('open') === null) await row.locator(':scope > summary').click();
    assert.equal(await checkImage(row, name, assets[name]), height);
    await checkImage(row, scheme, assets[scheme]);
    assert.match(await row.textContent(), new RegExp('1/' + marks));
    assert.match(await row.textContent(), /My saved test answer/);
  });
}

const orderedSetupCases = [
  { paper: 'EDX_8PH0_2019_JUNE_01', unit: 'Q16_U04', marks: 4, setup: ['Q16_U04_context.webp'], full: 'Q16_full.webp' },
  { paper: 'EDX_9PH0_2018_JUNE_03', unit: 'Q02_U02', marks: 2, setup: ['Q02_U02_context.webp'], full: 'Q02_full.webp' },
  { paper: 'EDX_9PH0_2018_JUNE_03', unit: 'Q02_U03', marks: 3, setup: ['Q02_U03_context.webp'], full: 'Q02_full.webp' },
  { paper: 'EDX_9PH0_2017_JUNE_03', unit: 'Q08_U03', marks: 4, full: 'Q08_full.webp' },
  { paper: 'EDX_9PH0_2017_JUNE_03', unit: 'Q13_U05', marks: 2, setup: ['Q13_U05_context.webp'], full: 'Q13_full.webp' },
  { paper: 'EDX_9PH0_2023_JUNE_01', unit: 'Q12_U02', marks: 2, setup: ['Q12_U02_context.webp'], full: 'Q12_full.webp' },
  { paper: 'AQA_8365_2025_JUNE_02', unit: 'Q15_P21', marks: 2, setup: ['Q15_P21_context_1.webp', 'Q15_P21_context_2.webp'], bank: 'aqagcsefmath', subjectId: 'AQA_GCSE_FMATH_8365', reference: 'Insert' },
];

async function checkSetupOrder(panel, promptName, row, assets) {
  await checkImage(panel, promptName, assets[promptName]);
  for (const setupName of row.setup) await checkImage(panel, setupName, assets[setupName]);
  const prompt = cropIn(panel, promptName);
  const placement = await prompt.evaluate((image, { setup, full, reference }) => {
    const flow = image.closest('[data-question-flow]');
    const before = (node, next) => Boolean(node.compareDocumentPosition(next) & Node.DOCUMENT_POSITION_FOLLOWING);
    const promptTop = image.getBoundingClientRect().top;
    const blocks = setup.map(name => flow.querySelector('img[data-math-image$="/' + name + '"]'));
    const disclosure = full ? flow.querySelector('details[data-question-context]') : null;
    const extra = reference ? [...flow.querySelectorAll('[data-question-references] a')].find(link => link.textContent === reference) : null;
    const frame = image.closest('.qsplit__main, .qview');
    return {
      order: blocks.every(block => before(block, image) && block.getBoundingClientRect().bottom <= promptTop + 1),
      optionalBelow: (!full || Boolean(disclosure && before(image, disclosure) && !disclosure.open))
        && (!reference || Boolean(extra && before(image, extra))),
      nestedScroll: Boolean(frame && ['auto', 'scroll', 'hidden', 'clip'].includes(getComputedStyle(frame).overflowY)
        && frame.scrollHeight > frame.clientHeight + 2),
    };
  }, row);
  assert.deepEqual(placement, { order: true, optionalBelow: true, nestedScroll: false });
  await panel.getByRole('button', { name: 'Jump to question', exact: true }).click();
  assert.equal(await prompt.evaluate(image => document.activeElement === image.closest('[data-question-prompt]')), true);
}

for (const row of orderedSetupCases) {
  const id = row.paper + '_' + row.unit;
  test(id + ' shows the printed setup first on desktop and narrow layouts', {
    skip: chromium ? false : 'Playwright is not installed', timeout: 150_000,
  }, async t => {
    const { server, base } = await startTestServer();
    t.after(() => server.kill());
    const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    t.after(() => browser.close());
    const assets = read((row.bank || 'physics') + '-assets/' + row.paper).assets;
    const url = base + '/#/practice?subject=' + (row.subjectId || subject) + '&mode=';
    for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
      const page = await browser.newPage({ viewport, isMobile: viewport.width < 600, hasTouch: viewport.width < 600 });
      try {
        const question = await mountQuestion(page, row.paper, row.unit, row);
        assert.equal(question.marks, row.marks);
        const name = question.content.question_image_url.split('/').at(-1);
        const scene = { ...row, setup: row.setup ?? [question.context.stem_image_url.split('/').at(-1)] };
        await page.goto(url + 'individual');
        const card = page.locator('[data-card="' + id + '"]');
        await card.waitFor();
        if (!(await card.locator('textarea[data-answer="' + id + '"]').isVisible())) await card.locator('[data-open]').click();
        await checkSetupOrder(card, name, scene, assets);

        await page.goto(url + 'timed_test');
        const preview = page.locator('[data-test-preview]').first();
        await preview.locator('summary').click();
        await checkSetupOrder(preview, name, scene, assets);
      } finally {
        await page.close();
      }
    }
  });
}
