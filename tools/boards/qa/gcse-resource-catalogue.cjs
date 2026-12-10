const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { chromium } = require('playwright');
const base = process.env.PPP_LOCAL_URL;
const selection = process.argv.slice(2);
const entries = JSON.parse(readFileSync('data/subjects.json', 'utf8'))
  .filter(subject => selection.includes(subject.spec_code));
const checks = [
  ['EDX_GCSE_MATH_1MA1', '&tier=Higher'],
  ['EDX_ALEVEL_MATH_9MA0', ''],
  ['EDX_ALEVEL_BIOL_9BN0', ''],
];

(async () => {
  assert.equal(entries.length, selection.length);
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  try {
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    const pageErrors = [];
    page.on('pageerror', error => pageErrors.push(String(error)));
    for (const subject of entries) {
      const lines = JSON.parse(readFileSync(`data/papers/${subject.subject_id}.json`, 'utf8'));
      await page.goto(base + `#/subjects?level=${subject.level === 'A-Level' ? 'alevel' : 'gcse'}&browse=1`);
      await page.getByRole('searchbox', { name: 'Search subjects' }).fill(subject.subject.replace(/ [AB]$/, ''));
      const row = page.locator('.catalogue-card').filter({ hasText: `${subject.board} · ${subject.spec_code}` });
      await row.getByRole('link', { name: 'Questions coming soon' }).click();
      await page.getByRole('link', { name: 'Full past papers' }).click();
      const resources = page.getByRole('link', { name: 'View resources' });
      if (subject.tiers?.length) {
        // Tiered subjects list one tier at a time.
        let listed = 0;
        for (const tier of subject.tiers) {
          const pick = page.getByRole('button', { name: tier, exact: true }).or(page.getByRole('link', { name: tier, exact: true }))
            .or(page.getByRole('radio', { name: tier, exact: true }));
          await pick.first().click();
          await resources.last().waitFor();
          listed += await resources.count();
        }
        assert.equal(listed, lines.length, subject.subject_id);
      } else {
        await resources.last().waitFor();
        assert.equal(await resources.count(), lines.length, subject.subject_id);
      }
      await resources.first().click();
      await page.waitForURL(`**/#/paper/${subject.subject_id}/**`);
      for (const paper of lines) {
        await page.goto(base + `#/paper/${subject.subject_id}/${paper.paper_id}`);
        await page.getByRole('heading', { name: 'Official links' }).waitFor();
        assert.equal(await page.getByRole('link', { name: 'Question paper (PDF)' }).getAttribute('href'), paper.full_paper_pdf_url);
        if (paper.full_mark_scheme_pdf_url) assert.equal(await page.getByRole('link', { name: 'Mark scheme (PDF)' }).getAttribute('href'), paper.full_mark_scheme_pdf_url);
        else assert.equal(await page.getByRole('link', { name: 'Mark scheme (PDF)' }).count(), 0, paper.paper_id);
        if (paper.examiner_report_url) assert.ok(await page.locator(`a[href="${paper.examiner_report_url}"]`).count(), paper.paper_id);
        for (const resource of paper.assessment_resources || []) {
          assert.ok(await page.locator(`a[href="${resource.url}"]`).count(), paper.paper_id);
        }
        assert.equal(await page.locator('[data-start], [data-log], [data-hw-paper], textarea[data-answer]').count(), 0);
      }
      for (const mode of ['individual','timed_test']) {
        await page.goto(base + `#/practice?subject=${subject.subject_id}&mode=${mode}`);
        await page.getByRole('heading', { name: 'Questions coming soon' }).waitFor();
        assert.equal(await page.locator('textarea[data-answer]').count(), 0);
      }
      for (const width of [320,390,768,1440]) {
        await page.setViewportSize({ width, height: 844 });
        await page.goto(base + `#/papers?subject=${subject.subject_id}${subject.tiers?.length ? '&tier=' + subject.tiers[0] : ''}`);
        await resources.first().waitFor();
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), subject.spec_code + ':' + width);
      }
      console.log(subject.spec_code, lines.length, 'routes checked, both inactive Practice links and four widths');
    }
    for (const [subjectId, tier] of checks) {
      await page.goto(base + '#/practice?subject=' + subjectId + '&mode=individual' + tier);
      const prompt = page.locator('.question-selected-part img').first();
      await prompt.scrollIntoViewIfNeeded();
      await page.waitForFunction(() => document.querySelector('.question-selected-part img')?.naturalWidth > 0);
      await page.locator('[data-scheme]').first().click();
      await page.waitForFunction(() => document.querySelector('.ms img')?.naturalWidth > 0);
      await page.goto(base + '#/practice?subject=' + subjectId + '&mode=timed_test' + tier);
      await page.getByText('Build a test', { exact: true }).first().waitFor();
    }
    await page.goto(base + '#/paper/OCR_GCSE_HIST_J411/OCR_J411_2025_JUNE_14');
    await page.getByRole('button', { name: 'Sit untimed', exact: true }).waitFor();
    assert.deepEqual(pageErrors, []);
    console.log('Existing OCR History, GCSE Maths, A-level Maths and Biology replayed');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
