// Browser acceptance through native routes, with the three subject fragments staged by HTTP.
// Run npm start with AUDIT_URL pointing at its port.
const assert = require('node:assert/strict');
const { readFileSync, existsSync } = require('node:fs');
const { execFileSync } = require('node:child_process');
const { join } = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const root = join(__dirname, '..');
const origin = process.env.AUDIT_URL || 'http://localhost:5173';
const read = name => JSON.parse(readFileSync(join(root, 'data', name), 'utf8'));
const fragment = name => read('imports/aqaenglit/' + name);
const referenceReportIndex = existsSync(join(root, 'data/reports/index.json')) ? read('reports/index.json')
  : JSON.parse(execFileSync('git', ['show', 'HEAD:data/reports/index.json'], {cwd: root, maxBuffer: 8 * 1024 * 1024}));
const registry = [
  ['subjects.json', [...read('subjects.json'), ...fragment('catalogue-fragment.json')]],
  ['packs/index.json', {packs: [...read('packs/index.json').packs, ...fragment('pack-index-fragment.json').packs]}],
  ['reports/index.json', {...referenceReportIndex, papers: {...referenceReportIndex.papers, ...fragment('report-index-fragment.json').papers}}],
];
const paperPath = (subject, paper) => `/#/paper/${subject}/${paper}`;
const practicePath = (subject, mode) => `/#/practice?subject=${subject}&mode=${mode}`;

async function verify(browser, code, paperId, expected) {
  const subject = 'AQA_ALEVEL_ENGLIT_' + code;
  const page = await browser.newPage({viewport: {width: 1440, height: 1000}});
  try {
    if (!read('subjects.json').some(row => row.subject_id === subject)) {
      for (const [file, json] of registry) await page.route(origin + '/data/' + file, route => route.fulfill({json}));
    }
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(origin);
    const points = read(`specs/${subject}.json`).sections.flatMap(section => section.topics.flatMap(topic => topic.points.map(point => point.id)));
    await page.evaluate(async ({subject, points}) => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      await api.setEnrolled(subject, true);
      await api.setLearned(points, true);
    }, {subject, points});

    await page.goto(origin + practicePath(subject, 'picker'));
    await page.locator('[data-reset-filters]').waitFor();
    const more = page.locator('[data-section="fpop-more"]').first();
    if (await more.count() && !(await more.evaluate(details => details.open))) await more.locator('summary').click();
    await page.locator('[data-filter="paper"]').first().selectOption(paperId);
    const question = page.locator('[data-card="' + paperId + '_Q01"]');
    await question.waitFor();
    await question.locator('.question-selected-part img').evaluate(image => image.scrollIntoView());
    await page.waitForFunction(id => {
      const image = document.querySelector(`[data-card="${id}_Q01"] .question-selected-part img`);
      return image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:');
    }, paperId);
    await question.locator('[data-scheme]').click();
    await question.getByRole('link', {name: /official indicative content for question 01/i}).waitFor();
    await question.locator('.ms img').evaluate(image => image.scrollIntoView());
    await page.waitForFunction(id => document.querySelector(`[data-card="${id}_Q01"] .ms img`)?.naturalWidth > 0, paperId);
    const reportIndex = fragment('report-index-fragment.json').papers;
    const officialReport = read('reports/' + reportIndex[paperId].file);
    const section = officialReport.sections.find(item => item.targets.some(target => target.q === '01'));
    assert.ok(section, 'the 2025 examiner report mentions Q01');
    await question.locator('[data-report]').click();
    const link = question.locator('.er-sec a').first();
    await link.waitFor();
    assert.equal(await link.getAttribute('href'), officialReport.source_url + '#page=' + section.pages[0]);

    await page.goto(origin + practicePath(subject, 'timed_test'));
    await page.locator('[data-start-test]').click();
    await page.locator('[data-timer]').first().waitFor();
    assert.equal(await page.locator('.ms').count(), 0);
    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', {name: 'Finish', exact: true}).click();
    await page.getByRole('heading', {name: 'Mark your answers', exact: true}).waitFor();
    await page.getByRole('link', {name: /official indicative content/i}).first().waitFor();
    for (const picker of await page.locator('.markcard [data-markpick]').all()) {
      const zero = picker.locator('[data-pick="0"]');
      if (await zero.count()) await zero.click();
      else await picker.locator('[data-pick-range]').fill('0');
    }
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', {name: 'Review', exact: true}).waitFor();

    const redacted = code === '7712' ? 'AQA_7712_2025_JUNE_2B' : 'AQA_7717_2022_JUNE_2A';
    await page.goto(origin + paperPath(subject, redacted));
    await page.getByRole('link', {name: /question paper.*pdf/i}).first().waitFor();
    assert.equal(await page.locator('[data-start="timed"]').count(), 0);
    await page.goto(origin + paperPath(subject, paperId));
    await page.getByRole('link', {name: /question paper.*pdf/i}).first().waitFor();
    await page.locator('[data-start="timed"]').click();
    const dialog = page.getByRole('dialog');
    const choices = await dialog.locator('fieldset').all();
    assert.equal(choices.length, expected.length);
    for (const [index, option] of expected.entries()) await choices[index].locator('input').nth(option).check();
    await dialog.getByRole('button', {name: 'Continue', exact: true}).click();
    await page.locator('[data-timer]').first().waitFor();
    const session = await page.evaluate(async () => {
      const api = await import('/js/data/api.js');
      return api.resumableSessions().find(item => item.kind === 'full_paper');
    });
    assert.equal(session.total_marks, 75);
    assert.equal(session.question_ids.length, 3);
    if (code === '7712') assert.deepEqual(session.question_ids.map(id => id.slice(-2)), ['07', '11', '12']);
    assert.deepEqual(errors, []);
    console.log(code + ' Individual Questions, Build a Test, marking, review and full-paper choice (75 marks): PASS');
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({headless: true, ...(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {})});
  try {
    await verify(browser, '7712', 'AQA_7712_2025_JUNE_2A', [4]);
    await verify(browser, '7717', 'AQA_7717_2025_JUNE_1A', [0, 0, 0]);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
