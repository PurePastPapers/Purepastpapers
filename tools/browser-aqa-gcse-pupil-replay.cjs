// Original synthetic learner data. Official source references are metadata only and external requests are blocked.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { allTopics, pickMark } = require('./browser-results.cjs');

const inventory = require('../docs/audits/gcse-aqa-stem/official-resources.json');
const subject = 'EDX_GCSE_PHYS_1PH0';
const base = process.env.AUDIT_URL || 'http://localhost:5173';
const spec = require('../data/specs/EDX_GCSE_PHYS_1PH0.json');
const point = spec.sections.flatMap(section => section.topics).flatMap(topic => topic.points ?? [topic])
  .find(node => node.tier !== 'Higher' && !node.higher_only).id;

function form(tier, component) {
  const id = `SYNTHETIC_8463_2025_JUNE_${component}`;
  function source(kind) {
    const rows = inventory.qualifications['8463'].resources.filter(row =>
      row.series === '2025-06' && row.component === component && row.kind === kind && !row.variant.length);
    assert.equal(rows.length, 1, `${component} needs one standard ${kind}`);
    return rows[0].url;
  }
  const paperUrl = source('question_paper');
  const schemeUrl = source('mark_scheme');
  const references = [{ kind: 'data_sheet', label: 'Equation insert for the source form', url: source('insert') }];
  const ids = ['01', '02', '03'].map(part => `${id}_${part}`);
  const papers = [{
    subject_id: subject, paper_id: id, paper_code: component, official_paper_code: `8463/${component}`,
    year: 2025, series: 'June', title: `Synthetic ${tier} practice`, tier, total_marks: 5, duration_minutes: 10,
    paper_type: 'real_past_paper', question_ids: ids, full_paper_pdf_url: paperUrl, full_mark_scheme_pdf_url: schemeUrl,
    assessment_resources: references, data_sheet_url: references[0].url,
  }];
  const questions = ids.map((question_id, index) => {
    const label = `7.${index + 1}`;
    return {
      subject_id: subject, paper_id: id, question_id, tier, level: 'GCSE', source_type: 'real_past_paper',
      question_number: '7', part_label: label, parent_question_id: `${id}_GROUP`,
      marks: index === 1 ? 1 : 2, estimated_minutes: 2, difficulty: 'easy', include_in_custom_pool: true,
      primary_spec_points: [point], depends_on_question_ids: index === 2 ? [ids[0]] : [],
      provenance: { question_source_url: paperUrl, scheme_source_url: schemeUrl, review_status: 'model_reviewed' },
      content: {
        question_html: `<p>Synthetic ${tier} prompt ${label}.</p>`,
        mark_scheme_html: `<p>Synthetic ${tier} scheme ${label}.</p>`,
      },
      context: { official_resources: references,
        ...(index === 0 ? { shared_stem_html: '<p>Synthetic earlier reference for the follow-up.</p>' } : {}) },
    };
  });
  return { tier, ids, pack: { papers, questions }, group: `LINKED_${ids[0]}`, references };
}

const forms = [form('Foundation', '1F'), form('Higher', '1H')];

async function replay() {
  const browser = await chromium.launch({ headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  try {
    const context = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1360, height: 950 } });
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    const exceptions = [];
    page.on('pageerror', error => { exceptions.push(error.message); console.error(error.message); });
    const root = join(__dirname, '..');
    const packIndex = JSON.parse(readFileSync(join(root, 'data/packs/index.json'), 'utf8'));
    const routes = new Map([
      ['/data/packs/index.json', { packs: [...packIndex.packs.filter(entry => entry.subject_id !== subject),
        { file: 'synthetic-tier-replay.json', subject_id: subject }] }],
      ['/data/packs/synthetic-tier-replay.json', {
        papers: forms.flatMap(({ pack }) => pack.papers), questions: forms.flatMap(({ pack }) => pack.questions),
      }],
      [`/data/papers/${subject}.json`, []], [`/data/questions/${subject}.json`, []],
    ]);
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin !== new URL(base).origin) return route.abort();
      if (routes.has(url.pathname)) return route.fulfill({ json: routes.get(url.pathname) });
      return route.continue();
    });
    await page.goto(base);
    await page.evaluate(async id => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      await (await import('/js/data/api.js')).setEnrolled(id, true);
    }, subject);

    for (const { tier, ids: [earlier, independent, later], group, references } of forms) {
      async function choose(mode) {
        await page.goto(`${base}/#/practice?subject=${subject}&mode=${mode}`);
        const initialTier = page.locator('[data-tier-prompt]').getByRole('button', { name: tier, exact: true });
        await initialTier.or(page.locator('[data-reset-filters]').first()).first().waitFor();
        if (await initialTier.isVisible()) await initialTier.click();
        await page.locator('[data-reset-filters]').first().click().catch(async error => {
          console.error((await page.locator('body').innerText()).slice(0, 3500));
          throw error;
        });
        await allTopics(page);
        await page.locator(`[data-practice-tier="${tier}"]`).click();
        await page.locator(`[data-practice-tier="${tier}"][aria-checked="true"]`).waitFor();
      }
      const texts = (scope, kind) => scope.locator('p').filter({ hasText: new RegExp('^Synthetic (Foundation|Higher) ' + kind + ' 7\\.[123]\\.$') }).allTextContents();
      const expected = (kind, ...parts) => parts.map(part => `Synthetic ${tier} ${kind} 7.${part}.`);
      const idsOf = (scope, locator, attr) => scope.locator(locator).evaluateAll((nodes, key) =>
        nodes.map(node => node.getAttribute(key)), attr);
      const answer = (scope, id) => scope.locator(`textarea[data-answer="${id}"]`);
      await choose('individual');
      const card = page.locator(`[data-group="${group}"]`);
      await card.waitFor();
      assert.equal(await page.locator('[data-group]').count(), 1);
      await card.locator('[data-scheme]').waitFor();
      assert.deepEqual(await texts(card, 'prompt'), expected('prompt', 1, 3));
      await card.getByText('Synthetic earlier reference for the follow-up.').waitFor();
      await card.locator(`a[href="${references[0].url}"]`).first().waitFor();
      await answer(card, earlier).fill(`${tier} earlier answer`);
      await answer(card, later).fill(`${tier} later answer`);
      await card.locator('[data-scheme]').click();
      assert.deepEqual(await texts(card, 'scheme'), expected('scheme', 1, 3));
      await card.locator('[data-scheme]').click();
      assert.equal(await answer(card, earlier).inputValue(), `${tier} earlier answer`);
      assert.equal(await answer(card, later).inputValue(), `${tier} later answer`);

      await choose('timed_test');
      await page.locator('[data-tree-bulk="all"]').click();
      await page.locator('[data-start-test]').click();
      await page.waitForURL(/#\/session\//);
      const sessionGroup = page.locator('article.qgroup').filter({ has: answer(page, earlier) });
      await sessionGroup.waitFor();
      assert.deepEqual(await idsOf(sessionGroup, 'textarea[data-answer]', 'data-answer'), [earlier, later]);
      assert.deepEqual(await texts(sessionGroup, 'prompt'), expected('prompt', 1, 3));
      assert.equal(await sessionGroup.locator('.marks-pill').textContent(), '4 marks');
      await answer(sessionGroup, earlier).fill(`${tier} prior working`);
      await answer(sessionGroup, later).fill(`${tier} derived answer`);
      await page.locator('.runner__end [data-finish]').click();
      await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
      for (const [part, mark] of [[earlier, 1], [later, 2], [independent, 0]]) {
        const box = page.locator(`[data-markbox="${part}"]`);
        await box.waitFor();
        assert.deepEqual(await texts(box.locator('..'), 'scheme'), expected('scheme', [earlier, independent, later].indexOf(part) + 1));
        await pickMark(page, mark, box);
      }
      await page.locator('[data-save-results]').click();
      await page.locator('.result-hero__score').waitFor();
      await page.reload();
      const review = page.locator('.review-card > details').filter({ hasText: `Synthetic ${tier} scheme 7.3.` });
      await review.locator(':scope > summary').click();
      assert.equal(await review.locator('.review-card__marks').textContent(), '3/4');
      assert.deepEqual(await review.locator('.answer-text').allTextContents(), [`${tier} prior working`, `${tier} derived answer`]);
      console.log(`${tier}: both practice routes, exact prompt/scheme IDs, prerequisite, and saved review passed`);
    }
    assert.deepEqual(exceptions, []);
  } finally {
    await browser.close();
  }
}

replay().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
