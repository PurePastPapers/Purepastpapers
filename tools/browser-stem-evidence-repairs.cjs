// Official A-level STEM evidence repairs through the actual site. Uses a disposable local profile.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, reveal } = require('./browser-results.cjs');
const base = process.env.AUDIT_URL || 'http://localhost:5173';
const ids = {
  maths: ['AQA_ALEVEL_MATH_7357', 'AQA_7357_2025_JUNE_01'],
  biology: ['AQA_ALEVEL_BIO_7402', 'AQA_7402_2025_JUNE_03'],
  physics: ['AQA_ALEVEL_PHYS_7408', 'AQA_7408_2018_JUNE_3BA'],
  chemistry: ['AQA_ALEVEL_CHEM_7405', 'AQA_7405_2020_NOVEMBER_02'],
  mei: ['OCR_ALEVEL_FMATH_H645', 'OCR_H645_2025_JUNE_Y436'],
  ocrbio: ['OCR_ALEVEL_BIO_H420', 'OCR_H420_2020_NOVEMBER_02'],
};
const waitPixels = async (image) => {
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(async img => {
    const started = Date.now();
    while (!(img.complete && img.naturalWidth && img.src.startsWith('blob:'))) {
      if (Date.now() - started > 12500) throw Error('Source image did not load: ' + img.dataset.mathImage);
      await new Promise(resolve => setTimeout(resolve, 75));
    }
  });
};
(async () => {
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}),
  });
  try {
    const page = await browser.newPage({viewport:{width:1380,height:920}});
    page.setDefaultTimeout(13000);
    const exceptions = [];
    page.on('pageerror', error => exceptions.push(error.message));

    await page.goto(base);
    await page.evaluate(async subjectIds => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      for (const id of subjectIds) await api.setEnrolled(id, true);
    }, Object.values(ids).map(([id]) => id));

    async function choosePaper([subject, paper], mode='individual') {
      await page.goto(`${base}/#/practice?subject=${subject}&mode=${mode}`);
      await page.locator('[data-reset-filters]').first().waitFor();
      await page.locator('[data-reset-filters]').first().click();
      await allTopics(page);
      const paperFilter = await reveal(page, 'select[data-filter="paper"]');
      await paperFilter.selectOption(paper);
      if (mode === 'individual') await page.locator('[data-sort]').selectOption('oldest');
    }
    await choosePaper(ids.maths);
    const maths = page.locator('[data-group="LINKED_AQA_7357_2025_JUNE_01_Q09_U03"]');
    await maths.waitFor();
    await waitPixels(maths.locator('img[data-math-image$="Q09_U04_given_formula.webp"]'));
    assert.equal(await maths.locator('.marks-pill').textContent(), '4 marks');
    assert.equal(await maths.locator('img[data-math-image$="Q09_U02.webp"]').count(), 0);
    const full = maths.getByText('Show full question for context', {exact:false}).first();
    if (await full.count()) await full.click();
    console.log('Individual Questions / Maths: formula visible and original 4-mark two-part grouping retained.');

    await choosePaper(ids.biology);
    const bio = page.locator('[data-card="AQA_7402_2025_JUNE_03_Q01_2"]');
    await waitPixels(bio.locator('.question-selected-part img'));
    assert.match(await bio.innerText(), /01\.2 only · 2 marks/);
    assert.equal(await page.locator('[data-group="LINKED_AQA_7402_2025_JUNE_03_Q01_1"]').count(),0);
    console.log('Individual Questions / Biology: independent Q01.2 card, both pages of the source prompt in its image.');

    await choosePaper(ids.chemistry);
    const chem = page.locator('[data-card="AQA_7405_2020_NOVEMBER_02_Q02_3"]');
    await chem.locator('[data-scheme]').click();
    const scheme = chem.locator('.ms img');
    await waitPixels(scheme);
    assert.match(await scheme.getAttribute('data-math-image'), /Q02_3_scheme\.webp$/);
    assert.equal(await chem.locator('.ms a[href$="#page=15"]').count(), 0);
    console.log('Individual Questions / Chemistry: Q02.3 scheme displayed, no link to adjacent page 15.');

    await choosePaper(ids.ocrbio);
    const feedback = page.locator('[data-group="LINKED_OCR_H420_2020_NOVEMBER_02_Q22_c_i"]');
    await feedback.locator('[data-report]').click();
    await feedback.locator('[data-er-body] a[href$="#page=10"]').first().waitFor();
    assert.equal(await feedback.locator('[data-er-body] a[href$="#page=11"]').count(), 1);
    console.log('Individual Questions / OCR Biology: exact autumn 2020 report links open the pages for Q22(c)(ii).');

    await choosePaper(ids.physics, 'timed_test');
    await page.locator('[data-tree-bulk=none]').click();
    for (const point of ['3.9.1.1','3.9.1.4']) {
      await page.locator('[data-tree-search]').fill(point);
      const box = page.locator(`[data-point="AQA_PHYS_7408_${point}"]`);
      await box.check();
    }
    await page.locator('[data-topic-coverage=strict]').check();
    const preview = page.locator('.testlist li').filter({hasText:/2 linked parts.*6 marks/s});
    await preview.waitFor();
    await page.locator('[data-start-test]').click();
    await page.waitForURL(/#\/session\//);
    const linkedIds = [2,3].map(part => `AQA_7408_2018_JUNE_3BA_Q01_${part}`);
    const group = page.locator('article.qgroup').filter({has:page.locator(`[data-answer="${linkedIds[0]}"]`)});
    await group.waitFor();
    assert.deepEqual(await group.locator('[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer)), linkedIds);
    assert.equal(await group.locator('.marks-pill').textContent(),'6 marks');
    await group.locator(`[data-answer="${linkedIds[0]}"]`).fill('Earlier calculation');
    await group.locator(`[data-answer="${linkedIds[1]}"]`).fill('Application of that result');
    await page.locator('.runner__end [data-finish]').click();
    await page.getByRole('dialog').getByRole('button',{name:'Finish',exact:true}).click();
    const first = page.locator(`[data-markbox="${linkedIds[0]}"]`);
    const second = page.locator(`[data-markbox="${linkedIds[1]}"]`);
    await first.waitFor();
    for (const card of await page.locator('[data-markbox]').all()) {
      const picked = card.locator('[data-pick="0"]');
      if (await picked.count()) await picked.click();
      else await card.locator('[data-pick-range]').fill('0');
    }
    await first.locator('[data-pick-range]').fill('2');
    await second.locator('[data-pick-range]').fill('3');
    await page.locator('[data-save-results]').click();
    await page.locator('.result-hero__score').waitFor();
    const review = page.locator('.review-card > details').filter({has:page.locator('img[data-math-image$="Q01_2_scheme.webp"]')});
    await review.locator(':scope > summary').click();
    assert.equal(await review.locator('.review-card__marks').textContent(),'5/6');
    assert.deepEqual(await review.locator('.answer-text').allTextContents(), ['Earlier calculation','Application of that result']);
    console.log('Build a Test / Physics: prerequisite and answer appear in order, self-mark, saved review 5/6.');

    await page.goto(`${base}/#/paper/${ids.mei.join('/')}`);
    await page.locator('[data-start="untimed"]').waitFor();
    assert.ok(await page.locator('a[href*="752325"]').count());
    await page.locator('[data-start="untimed"]').click();
    await page.waitForURL(/#\/session\//);
    const axes = page.locator('img[data-math-image$="/OCR_H645_2025_JUNE_Y436/Q01_U01.webp"]').first();
    await waitPixels(axes);
    assert.ok(await axes.evaluate(img => img.naturalHeight) > 1300);
    assert.deepEqual(exceptions,[]);
    console.log('Full paper / OCR MEI: official answer booklet link and original axes render in the full-paper session.');
  } finally {
    await browser.close();
  }
})().catch(error=>{console.error(error);process.exitCode=1;});
