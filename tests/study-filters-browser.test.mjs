import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { after, before, test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

const { chromium } = await import('playwright').catch(() => ({}));
const skip = !chromium && 'Requires Playwright';
const read = file => JSON.parse(readFileSync(file));
function expected(subject, predicate) {
  return read('data/packs/index.json').packs.filter(p => p.subject_id === subject && p.enabled !== false)
    .flatMap(({ file }) => read('data/packs/' + file).questions)
    .filter(q => !q.historical_only && q.include_in_custom_pool && predicate(q)).map(q => q.question_id).sort();
}
const english = 'AQA_GCSE_ENGLANG_8700';
const film = 'EDUQAS_ALEVEL_FILM_A670QS';
let server, base, browser;
before(async () => {
  if (skip) return;
  ({ server, base } = await startTestServer());
  browser = await chromium.launch();
});
after(async () => {
  await browser?.close();
  server?.kill();
});

for (const width of [390, 820, 1366]) {
  test('Find practice and build a test at ' + width + 'px', { skip }, async () => {
    const page = await browser.newPage({ viewport: { width, height: 900 }, isMobile: width < 1000, hasTouch: width < 1000 });
    try {
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.addInitScript(() => localStorage.setItem('ppp:welcome-seen', '1'));
      await page.route('**/*', route => route.request().url().startsWith(base) ? route.continue() : route.abort());
      const open = (id, mode = 'individual') => page.goto(base + '/#/practice?subject=' + id + '&mode=' + mode);
      const field = key => page.locator('[data-study="' + key + '"]');
      const search = page.locator('[data-search]');
      const check = async ids => {
        await page.waitForFunction(count => document.querySelectorAll('[data-card]').length === count, ids.length);
        const actual = await page.locator('[data-card]').evaluateAll(cards => cards.map(el => el.dataset.card));
        assert.deepEqual(actual.sort(), ids);
        assert.match(await page.locator('.browser-results-heading').innerText(), new RegExp(ids.length + ' questions? match'));
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      };
      const first = expected(english, q => q.component === '8700/1' && q.question_number === '2');
      const summary = expected(english, q => q.component === '8700/2' && q.question_number === '2');
      await open(english);
      await search.fill('P1 Q2');
      await check(first);
      await page.locator('[data-clear-chip="search"]').click();
      await field('skill').selectOption('2.2');
      await check(summary);
      await page.reload();
      await check(summary);
      assert.equal(await field('skill').inputValue(), '2.2');
      await field('skill').selectOption('language');
      await check(expected(english, q => /_P1_Q02$|_P2_Q03$/.test(q.question_id)));
      await field('material').selectOption('specimen');
      await check(expected(english, q => q.is_official_sample && /_P1_Q02$|_P2_Q03$/.test(q.question_id)));
      await page.locator('[data-reset-filters]').click();
      assert.equal(await field('skill').inputValue(), '');
      await open(english, 'timed_test');
      await page.locator('[data-test-list]').waitFor();
      await field('skill').selectOption('1.2');
      const picked = await page.locator('[data-test-row]').evaluateAll(rows => rows.map(row => row.dataset.testRow));
      assert.ok(picked.length && picked.every(id => first.includes(id)));
      assert.equal(picked.length, new Set(picked).size);

      const literature = 'AQA_GCSE_ENGLIT_8702';
      const essays = expected(literature, q => q.study_option === 'Macbeth' && q.marks === 30);
      await open(literature, 'picker');
      await field('work').selectOption('Macbeth');
      const groups = page.locator('[data-group]');
      await page.waitForFunction(n => document.querySelectorAll('[data-group]').length === n, essays.length);
      assert.deepEqual((await groups.evaluateAll(nodes => nodes.map(n => n.dataset.group))).sort(),
        essays.map(id => 'LINKED_' + id));
      assert.equal(await page.locator('[data-card]').count(), 0);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      await page.locator('[data-section="fpop-marks"] summary').click();
      const full = page.locator('[data-multi="bands"][data-value="=34"]');
      assert.equal(await full.locator('.chip__count').innerText(), String(essays.length));
      assert.equal(await page.locator('[data-multi="bands"][data-value="=4"]').isVisible(), false);
      await full.click();
      await page.reload();
      await field('work').waitFor();
      assert.equal(await field('work').inputValue(),'Macbeth');
      assert.equal(await groups.count(), essays.length);
      await page.locator('[data-reset-filters]').click();
      await field('poem').selectOption('Kamikaze');
      await check(expected(literature,q => q.named_poems?.includes('Kamikaze')));

      await open(film);
      await field('film').waitFor();
      const pair = expected(film, q => q.paper_id.endsWith('_C1') && q.question_number.startsWith('1'));
      await search.fill('Casablanca Bonnie and Clyde');
      await check(pair);
      await page.locator('[data-clear-chip="search"]').click();
      await field('film').selectOption('Casablanca');
      const options = await field('partner').locator('option').allTextContents();
      assert.ok(options.includes('Bonnie and Clyde'));
      assert.ok(!options.includes('Vertigo'));
      await field('partner').selectOption('Bonnie and Clyde');
      await check(pair);
      await page.locator('[data-clear-chip="study"][data-chip-value="film"]').click();
      assert.equal(await field('partner').count(), 0);

      await page.goto(base + '/#/papers?subject=OCR_ALEVEL_HIST_H505');
      const paperCode = page.locator('[data-paper-code]');
      const papers = page.locator('.paper-card h3 a');
      await paperCode.selectOption('Y202');
      assert.match(await paperCode.locator(':checked').innerText(), /Charlemagne/);
      const sitting = (key, value) => page.locator('[data-filter="' + key + '"][data-value="' + value + '"]');
      await sitting('series', 'June').click();
      assert.equal(await papers.count(), 4);
      assert.ok((await papers.evaluateAll(items => items.map(a => a.href))).every(url => /_JUNE_Y202/.test(url)));
      await page.reload();
      await paperCode.waitFor();
      assert.equal(await paperCode.inputValue(), 'Y202');
      assert.equal(await papers.count(), 4);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      await sitting('year', 'specimens').click();
      assert.equal(await papers.count(), 1);
      assert.match(await papers.getAttribute('href'), /_SAMPLE_Y202/);
      await page.locator('[data-clear-papers]').click();
      assert.equal(await paperCode.inputValue(), 'all');
      assert.ok(await papers.count() > 100);
      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  });
}
