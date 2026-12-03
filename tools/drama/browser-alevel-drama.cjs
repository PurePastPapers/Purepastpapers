// Smoke the staged Drama packs through the live app's routes before catalogue integration.
// Start node tools/serve.mjs 5196. Playwright uses its own temporary profile.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const { existsSync, readFileSync } = require('node:fs');
const path = require('node:path');

const base = process.env.AUDIT_URL || 'http://localhost:5196';
const data = file => path.join(__dirname, '../../data', file);
const read = file => JSON.parse(readFileSync(data(file)));
const banks = {
  edxdrama: { id: 'EDX_ALEVEL_DRAMA_9DR0', paper: 'EDX_9DR0_2025_JUNE_03', suffix: 'Q04_MACHINAL', selection: [0, 4, 2], texts: { B: 'machinal', C: 'hedda' } },
  aqadrama: { id: 'AQA_ALEVEL_DRAMA_7262', paper: 'AQA_7262_2025_JUNE_W', suffix: 'Q15_P1', selection: [0, 0], texts: { A: 'antigone', B: 'yerma' }, partial: 'AQA_7262_2024_JUNE_W' },
};

async function visibleImage(page, selector) {
  await page.waitForFunction(selector => {
    const image = document.querySelector(selector);
    return image?.complete && image.naturalWidth > 0 && image.src.startsWith('blob:');
  }, selector);
}

async function smoke(browser, slug, bank) {
  const { id, paper, suffix, selection, texts, partial } = bank;
  const pack = read(`packs/${slug}/${paper}.json`);
  const unit = pack.questions.find(q => q.question_id.endsWith(suffix));
  const textConfig = read(`imports/${slug}/set-texts.json`);
  const subjectPath = `imports/${slug}/subject.json`;
  const subject = existsSync(data(subjectPath)) ? read(subjectPath) : {
    subject_id: id, level: 'A-Level', subject: 'Drama and Theatre', spec_code: pack.papers[0].spec_code,
    board: pack.papers[0].board, category_group: 'humanities', practice_modes: ['individual'],
    has_written_exam: true, grade_scheme: 'alevel'
  };
  const reports = existsSync(data('reports/index.json')) ? read('reports/index.json') : { papers: {} };
  const reportFragment = read(`imports/${slug}/report-index.json`);
  Object.assign(reports.papers, reportFragment.papers);
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    const registered = read('subjects.json').some(row => row.subject_id === id);
    if (!registered) {
      await page.route('**/data/subjects.json', route => route.fulfill({ json: [...read('subjects.json'), subject] }));
      await page.route('**/data/packs/index.json', route => {
        const index = read('packs/index.json');
        for (const paperId of [paper, partial].filter(Boolean)) {
          index.packs.push({ file: `${slug}/${paperId}.json`, subject_id: id });
        }
        return route.fulfill({ json: index });
      });
      await page.route('**/data/reports/index.json', route => route.fulfill({ json: reports }));
      for (const entry of Object.values(reportFragment.papers)) {
        const filename = entry.file.split('/').at(-1);
        await page.route(`**/data/reports/${entry.file}`, route =>
          route.fulfill({ json: read(`imports/${slug}/reports/${filename}`) }));
      }
      await page.route('**/js/config/set-texts.config.js', async route => {
        const response = await route.fetch();
        const body = await response.text();
        const start = 'export const SET_TEXTS = Object.freeze({';
        assert.ok(body.includes(start));
        const merged = body.replace(start, `${start}\n  ...${JSON.stringify(textConfig)},`);
        return route.fulfill({ contentType: 'text/javascript', body: merged });
      });
    }
    await page.goto(base);
    await page.evaluate(async ({ id, points, texts }) => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      await api.setEnrolled(id, true);
      await api.setLearned(points, true);
      await api.setPreference('setTexts', { [id]: texts });
    }, { id, points: unit.primary_spec_points, texts });

    await page.goto(`${base}/#/practice?subject=${id}&mode=individual`);
    const card = page.locator('[data-search]');
    await card.waitFor();
    await card.fill(unit.preview_text.slice(0, 24));
    const scheme = `[data-scheme="${unit.question_id}"]`;
    await page.locator(scheme).waitFor();
    await visibleImage(page, '.question-selected-part img');
    if (slug === 'aqadrama') {
      const context = page.locator(`[data-question-context="${unit.question_id}"]`);
      await context.locator('summary').click();
      assert.equal(await context.locator('img').count(), 4);
      await context.locator('summary').click();
    }
    await page.locator(scheme).click();
    await visibleImage(page, '.ms img');
    await page.locator(`[data-report="${unit.question_id}"]`).first().click();
    await page.locator('[data-er-body] .er-sec').first().waitFor();
    const extractedSource = page.locator(`[data-question-resources="${unit.question_id}"] a[href*="#page="]`).first();
    assert.match(await extractedSource.getAttribute('href'), /^https:/);
    await page.setViewportSize({ width: 390, height: 850 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
    await page.setViewportSize({ width: 1440, height: 1000 });

    await page.getByRole('tab', { name: 'Build a Test' }).click();
    await page.locator('[data-start-test]').click();
    await page.locator('[data-finish]').first().waitFor();
    await page.locator('textarea:visible').first().fill('Test answer for the local smoke check.');
    await page.locator('[data-finish]').filter({ visible: true }).first().click();
    const confirm = page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true });
    await confirm.click();
    await page.locator('[data-save-results]').waitFor();
    const pickers = page.locator('[data-markpick]:visible');
    const scores = await pickers.count();
    assert.ok(scores > 0);
    for (const picker of await pickers.all()) {
      if (await picker.locator('[data-nudge="1"]').count()) await picker.locator('[data-nudge="1"]').click();
      else await picker.locator('[data-pick="1"]').click();
    }
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();

    await page.goto(`${base}/#/paper/${id}/${paper}`);
    await page.locator('[data-start="untimed"]').waitFor();
    assert.ok(await page.locator(`a[href="${pack.papers[0].full_paper_pdf_url}"]`).count());
    await page.locator('[data-start="untimed"]').click();
    for (const [index, option] of selection.entries()) {
      if (registered) {
        const definition = pack.papers[0];
        const group = page.getByRole('group', { name: definition.choice_group_labels[index], exact: true });
        await group.getByRole('radio', { name: definition.choice_option_labels[index][option], exact: true }).check();
      } else await page.locator(`input[name="paper-option-${index}"][value="${option}"]`).check();
    }
    await page.getByRole('button', { name: 'Continue', exact: true }).click();
    await page.locator('[data-finish]').filter({ visible: true }).first().waitFor();
    const result = await page.evaluate(async () => {
      const id = location.hash.split('/').at(-1);
      const session = (await import('/js/data/api.js')).getSession(id);
      return { kind: session.kind, questionIds: session.question_ids };
    });
    assert.equal(result.kind, 'full_paper');
    assert.equal(result.questionIds.length, slug === 'edxdrama' ? 4 : 5);
    assert.equal(result.questionIds.reduce((sum, id) => sum + pack.questions.find(q => q.question_id === id).marks, 0), 80);
    if (partial) {
      const partialPack = read(`packs/${slug}/${partial}.json`);
      await page.goto(`${base}/#/paper/${id}/${partial}`);
      const original = page.locator(`a[href="${partialPack.papers[0].full_paper_pdf_url}"]`);
      await original.waitFor();
      assert.equal(await page.locator('[data-start]').count(), 0);
      await page.getByText(/only partly available here/).waitFor();
    }
    await page.goto(`${base}/#/practice?subject=${id}&mode=timed_test`);
    await page.locator('[data-export-test="built"]').click();
    await page.locator('select[name="kind"]').selectOption('combined');
    await page.getByRole('button', { name: 'Prepare PDF', exact: true }).click();
    const downloadLink = page.locator('a[data-pdf-handoff][download]');
    await downloadLink.waitFor();
    const [download] = await Promise.all([page.waitForEvent('download'), downloadLink.click()]);
    assert.match(download.suggestedFilename(), /-combined\.pdf$/);
    const stream = await download.createReadStream();
    for await (const chunk of stream) {
      assert.equal(chunk.subarray(0, 5).toString(), '%PDF-');
      break;
    }
    assert.deepEqual(errors, []);
    console.log(`${slug}: original question and scheme, official source and feedback, 390px view, test marking and review, 80-mark full-paper route, and opt-in combined PDF download PASS`);
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  try {
    const names = process.argv.slice(2);
    for (const slug of names.length ? names : Object.keys(banks)) await smoke(browser, slug, banks[slug]);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
