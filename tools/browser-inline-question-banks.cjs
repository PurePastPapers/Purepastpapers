const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { reveal } = require('./browser-results.cjs');
const { startTestServer } = require('../tests/helpers/server.mjs');

const examples = [
  ['EDUQAS_ALEVEL_FILM_A670QS', 'film/EDUQAS_A670QS_2025_JUNE_C1.json'],
  ['EDUQAS_ALEVEL_DRAMA_A690QS', 'drama/EDUQAS_A690QS_2025_JUNE_C3.json', { extract: true }],
  ['AQA_GCSE_RS_8062', 'gcsers/AQA_8062_2025_JUNE_2A.json'],
  ['EDX_GCSE_SPAN_1SP1', 'spanish/EDX_1SP1_SAMPLE_1_2F.json', { tier: 'Foundation', recording: true }],
  ['EDX_GCSE_SPAN_1SP1', 'spanish/EDX_1SP1_SAMPLE_1_4H.json', { tier: 'Higher' }],
  ['AQA_GCSE_PSYCH_8182', 'gcsepsych/AQA_8182_2025_JUNE_P2.json'],
  ['EDUQAS_GCSE_DRAMA_C690QS', 'gcsedrama/EDUQAS_C690QS_2025_JUNE_C3.json', { extract: true }],
  ['OCR_GCSE_PE_J587', 'jpe/OCR_J587_2024_JUNE_P2.json'],
  ['EDUQAS_GCSE_FOOD_C560P1', 'gcsefood/EDUQAS_C560P1_2025_JUNE_C1.json', { stem: true }],
];

async function check(browser, base, [subject, file, options = {}]) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    const response = await page.request.get(`${base}/data/packs/${file}`);
    assert.ok(response.ok(), file);
    const { questions, papers } = await response.json();
    const q = options.extract
      ? questions.find(question => question.context?.official_resources?.some(r => r.kind === 'extract_pdf'))
      : questions[0];
    assert.ok(q, file);
    const url = new URLSearchParams({ subject, mode: 'individual' });
    if (options.tier) url.set('tier', options.tier);
    await page.goto(`${base}/#/practice?${url}`);
    await page.locator('[data-output] [data-card]').first().waitFor({ timeout: 12000 });
    await (await reveal(page, '[data-filter="paper"]')).selectOption(papers[0].paper_id);
    const card = page.locator(`[data-card="${q.question_id}"]`);
    await card.waitFor();
    const prompt = card.locator('.question-selected-part').first();
    if (q.content.question_image_url) {
      const image = prompt.locator('img').first();
      await image.scrollIntoViewIfNeeded();
      await page.waitForFunction(id => {
        const node = document.querySelector(`[data-card="${CSS.escape(id)}"] .question-selected-part img`);
        return node?.complete && node.naturalWidth > 0;
      }, q.question_id, { timeout: 12000 });
    } else {
      assert((await prompt.innerText()).trim().length > 12, q.question_id);
    }
    if (options.stem) {
      const image = card.locator('.question-resources img').first();
      await image.scrollIntoViewIfNeeded();
      await page.waitForFunction(id => {
        const node = document.querySelector(`[data-card="${CSS.escape(id)}"] .question-resources img`);
        return node?.complete && node.naturalWidth > 0;
      }, q.question_id, { timeout: 12000 });
    }
    if (options.extract) {
      const links = q.context.official_resources.filter(resource => resource.kind === 'extract_pdf');
      assert(links.length > 0);
      for (const link of links) {
        await card.getByRole('link', { name: link.label, exact: true }).waitFor();
        assert.equal(await card.getByRole('link', { name: link.label, exact: true }).getAttribute('href'), link.url);
      }
    }
    if (options.recording) {
      await card.locator('a[href$="foundation-audio-recording.zip"]').waitFor();
      assert.match(await prompt.innerText(), /start at \d+:\d\d/);
    }
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      const dimensions = await card.evaluate(async el => {
        await new Promise(resolve => requestAnimationFrame(resolve));
        const content = el.querySelector('.question-selected-part');
        return {
          viewport: document.documentElement.clientWidth,
          scroll: document.documentElement.scrollWidth,
          content: content.scrollWidth,
          visible: content.clientWidth,
          overflow: Array.from(document.querySelectorAll('main *')).filter(node => node.getBoundingClientRect().right > window.innerWidth + 2).slice(0, 8).map(node => [node.tagName, String(node.className), Math.round(node.getBoundingClientRect().right)]),
        };
      });
      assert(dimensions.scroll <= dimensions.viewport + 1, `${subject} horizontal scroll at ${width}: ${JSON.stringify(dimensions)}`);
      assert(dimensions.content <= dimensions.visible + 1, `${subject} prompt overflow at ${width}`);
    }
    await card.getByRole('button', { name: /mark scheme/i }).first().click();
    await card.locator('.ms').first().waitFor();
    assert((await card.locator('.ms').first().innerText()).trim() || await card.locator('.ms img').count());
    const points = [...new Set([...q.primary_spec_points, ...(q.crossover_spec_points || [])])];
    await (await reveal(page, '[data-tree-bulk="none"]')).click();
    for (const point of points) await (await reveal(page, `[data-point="${point}"]`)).check();
    await card.waitFor();
    await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
    await page.locator('.builder').waitFor();
    for (const point of points) await (await reveal(page, `[data-point="${point}"]`)).check();
    await page.getByRole('heading', { name: 'Your test', exact: true }).waitFor({ timeout: 12000 });
    assert.deepEqual(errors, []);
    console.log(`${subject}${options.tier ? ' ' + options.tier : ''}: ${q.question_id} passed`);
  } finally {
    await page.close();
  }
}

async function main() {
  const external = process.env.BANK_BASE;
  const { server, base } = external ? { base: external } : await startTestServer();
  let browser;
  try {
    browser = await chromium.launch();
    for (let i = 0; i < examples.length; i += 3) {
      await Promise.all(examples.slice(i, i + 3).map(example => check(browser, base, example)));
    }
  } finally {
    await browser?.close();
    server?.kill();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
