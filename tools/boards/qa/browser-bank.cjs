// Smoke-test any integrated pack bank in Chromium: every unit is discoverable in Individual
// Questions, one question and scheme crop decode, and a paper page lists its parts.
//   node tools/boards/qa/browser-bank.cjs <SUBJECT_ID> <pack dir> [<paper_id>]   (with `npm start` serving)
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const {reveal, results} = require('../../browser-results.cjs');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const base = process.env.AUDIT_URL || 'http://localhost:5173';
const [subject, dir, wantPaper] = process.argv.slice(2);
const root = path.join(__dirname, '../../..');
const read = file => JSON.parse(readFileSync(path.join(root, file), 'utf8'));
const packs = read('data/packs/index.json').packs.filter(p => p.subject_id === subject && p.file.startsWith(dir + '/'))
  .map(p => read('data/packs/' + p.file));
const units = packs.flatMap(p => p.questions);

(async () => {
  assert.ok(packs.length, `${subject}: no active packs under ${dir}/`);
  const browser = await chromium.launch({headless: true, ...(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {})});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 1000}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', m => { if (m.type() === 'error' && !/net::ERR_|Failed to load resource/.test(m.text())) errors.push(m.text()); });
    await page.goto(base);
    await page.evaluate(async id => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(id, true);
    }, subject);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    await page.waitForSelector('[data-reset-filters]');
    await page.locator('[data-reset-filters]').click();
    const count = async () => {
      await page.waitForTimeout(300);
      return Number((await page.locator('[data-output] [role="status"]').first().textContent()).match(/\d+/)[0]);
    };
    const all = await count();
    assert.equal(all, results(units), 'all units discoverable');
    const loaded = async selector => {
      await page.locator(selector).first().scrollIntoViewIfNeeded();
      await page.waitForFunction(s => { const i = document.querySelector(s); return i?.complete && i.naturalWidth > 0; }, selector, {timeout: 30000});
    };
    const paper = (wantPaper && packs.find(p => p.papers[0].paper_id === wantPaper) || packs[packs.length - 1]).papers[0];
    const select = await reveal(page, '[data-filter="paper"]');
    if (await select.locator(`option[value="${paper.paper_id}"]`).count()) {
      await select.selectOption(paper.paper_id);
      assert.equal(await count(), results(units, q => q.paper_id === paper.paper_id));
    }
    await loaded('.question-selected-part img');
    await page.locator('[data-scheme]').first().click();
    await loaded('.ms img');
    await page.goto(base + '/#/paper/' + subject + '/' + paper.paper_id);
    await page.waitForSelector('.paper-qs__count');
    assert.match(await page.locator('.paper-qs__count').textContent(), new RegExp(`${paper.question_ids.length} question`));
    assert.deepEqual(errors, []);
    console.log(`${subject}: ${packs.length} packs / ${units.length} units (${all} results); crops decode; paper page ${paper.paper_id}: PASS`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
