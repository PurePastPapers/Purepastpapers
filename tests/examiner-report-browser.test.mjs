import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

const maths = {
  subject: 'EDX_ALEVEL_MATH_9MA0', file: 'maths/EDX_9MA0_2020_OCTOBER_01.json',
  exact: 'EDX_9MA0_2020_OCTOBER_01_Q11_U01', whole: 'EDX_9MA0_2020_OCTOBER_01_Q01_U01',
};
const biology = {
  subject: 'EDX_ALEVEL_BIOL_9BN0', file: 'biology/EDX_9BN0_2017_JUNE_01.json',
  general: 'EDX_9BN0_2017_JUNE_01_Q01_U01',
};

async function fixture(browser, { subject, file }, unitIds) {
  const page = await browser.newPage();
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file, subject_id: subject }] },
  }));
  if (unitIds) {
    const pack = JSON.parse(readFileSync(new URL('../data/packs/' + file, import.meta.url), 'utf8'));
    pack.questions = pack.questions.filter(question => unitIds.includes(question.question_id));
    for (const paper of pack.papers) paper.question_ids = paper.question_ids.filter(id => unitIds.includes(id));
    await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
  }
  return page;
}

async function individualReport(page, id) {
  const card = page.locator('[data-card="' + id + '"]');
  await card.waitFor();
  if (!(await card.locator('button[data-report]').isVisible())) await card.locator('[data-open]').click();
  await card.locator('button[data-report]').click();
  return card.locator('[data-er-panel]');
}

async function reviewReport(page, id) {
  const fold = page.locator('.review-card [data-er-fold="' + id + '"]');
  const row = fold.locator('xpath=ancestor::details[contains(@class,"fold--row")]');
  if ((await row.getAttribute('open')) === null) await row.locator(':scope > summary').click();
  await fold.locator('summary').click();
  return fold.locator('[data-er-panel]');
}

async function checkBooklet(root) {
  const link = root.getByRole('link', { name: 'Mathematical formulae and statistical tables (PDF)', exact: true });
  assert.equal(await link.count(), 1);
  assert.equal(await link.isVisible(), true);
  assert.match(await link.getAttribute('href'), /^https:\/\/qualifications\.pearson\.com\/.*\/pearson-edexcel-a-level-gce-in-mathematics-formulae-book\.pdf$/);
}

async function checkExact(panel) {
  await panel.getByText('Question 11(a)', { exact: true }).waitFor();
  const headings = await panel.locator('.er-sec__head').allTextContents();
  assert.match(headings[0], /^Question 11\(a\)$/);
  assert.match(headings[1], /^Question 11On the whole question$/);
  assert.equal(await panel.getByText('The examiner report comments on the whole question.', { exact: true }).count(), 0);
  assert.equal(await panel.getByText('Question 11(b)', { exact: true }).count(), 0);
  assert.match(await panel.locator('.erpanel__src a').first().getAttribute('href'), /9MA0_01_pef_20201217\.pdf#page=6$/);
}

async function checkWhole(panel) {
  await panel.getByText('On the whole question', { exact: true }).waitFor();
  assert.equal(await panel.getByText('The examiner report comments on the whole question.', { exact: true }).count(), 1);
  assert.match(await panel.locator('.erpanel__src a').first().getAttribute('href'), /9MA0_01_pef_20201217\.pdf#page=3$/);
}

test('examiner feedback keeps its published scope in Individual Questions and Build a Test review', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 65_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());

  const practice = await fixture(browser, maths);
  await practice.goto(base + '/#/practice?subject=' + maths.subject + '&mode=individual');
  await checkWhole(await individualReport(practice, maths.whole));
  await checkBooklet(practice.locator('[data-card="' + maths.whole + '"]'));
  await checkExact(await individualReport(practice, maths.exact));

  const bio = await fixture(browser, biology);
  await bio.goto(base + '/#/practice?subject=' + biology.subject + '&mode=individual');
  const general = await individualReport(bio, biology.general);
  await general.getByText('General feedback on this paper', { exact: true }).waitFor();
  assert.match(await general.locator('[data-er-body]').textContent(), /no separate feedback for this part/);
  assert.equal(await general.locator('.er-sec').count(), 0);

  const ids = [maths.exact, maths.whole];
  const builder = await fixture(browser, maths, ids);
  await builder.goto(base + '/#/practice?subject=' + maths.subject + '&mode=timed_test');
  await builder.locator('[data-start-test]').waitFor();
  await checkBooklet(builder);
  await builder.locator('[data-start-test]').click();
  for (const id of ids) await builder.locator('textarea[data-answer="' + id + '"]').fill('My answer');
  await checkBooklet(builder);
  assert.equal(await builder.locator('[data-er-fold]').count(), 0);
  await builder.locator('[data-finish]').first().click();
  await builder.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await builder.locator('.markbar').waitFor();
  await checkBooklet(builder);
  assert.equal(await builder.locator('.markbar').evaluate(el => getComputedStyle(el).position), 'sticky');
  for (const id of ids) {
    const picker = builder.locator('[data-markbox="' + id + '"]');
    await picker.locator('[data-pick="1"], [data-nudge="1"]').click();
  }
  await builder.locator('[data-save-results]').click();
  await builder.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  await checkBooklet(builder);
  await checkExact(await reviewReport(builder, maths.exact));
  await checkWhole(await reviewReport(builder, maths.whole));
});

test('link-only figures and scheme resources survive shared question rendering', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 25_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(base + '/privacy/');
  const checks = await page.evaluate(async () => {
    const { linkedIntro, markSchemeBody, questionBody } = await import('/js/ui/question-view.js');
    const { reportQuestionLabel } = await import('/js/data/examiner-reports.js');
    const figure = { label: 'Figure 1', source: 'insert', official_url: 'https://example.test/insert.pdf' };
    const context = { figures: [figure], mark_scheme_resources: [{ label: 'Official assessment resource', url: 'https://example.test/scheme.pdf' }] };
    const question = { question_id: 'part-a', question_number: '4', part_label: '04(a)', marks: 2, context };
    const linked = linkedIntro({ parts: [question, { ...question, question_id: 'part-b' }] }).toString();
    return {
      standalone: questionBody(question).toString(),
      officialFigureLinks: linked.match(/href="https:\/\/example\.test\/insert\.pdf"/g)?.length,
      scheme: markSchemeBody(question, { wholeQuestion: false }).toString(),
      printedLabel: reportQuestionLabel(question),
    };
  });
  assert.match(checks.standalone, /Open the official source for Figure 1/);
  assert.equal(checks.officialFigureLinks, 1);
  assert.match(checks.scheme, /href="https:\/\/example\.test\/scheme\.pdf"/);
  assert.equal(checks.printedLabel, 'Q4(a)');
});

test('whole-question fallback notes respect exact, parent and sample-commentary scopes', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 20_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(base + '/privacy/');

  const checks = await page.evaluate(async () => {
    const { reportPanel } = await import('/js/data/examiner-reports.js');
    const paper = { paper_id: 'SYNTHETIC', subject_id: 'SUBJECT', board: 'Edexcel', year: 2020 };
    const units = [
      { question_id: 'Q5A', paper_id: paper.paper_id, question_number: '5', part_label: '(a)' },
      { question_id: 'Q5B', paper_id: paper.paper_id, question_number: '5', part_label: '(b)' },
      { question_id: 'Q5CI', paper_id: paper.paper_id, question_number: '5', part_label: '(c)(i)' },
    ];
    const section = (heading, target, text) => ({
      heading, targets: [target], pages: [3], paras: [{ k: 'p', t: text }], figures: [],
    });
    const whole = section('Question 5', { q: '5', part: '' }, 'Whole-question comment.');
    const report = {
      paper_id: paper.paper_id, source_url: 'https://example.test/report.pdf',
      sections: [
        whole,
        section('Question 5(a)', { q: '5', part: '(a)' }, 'Exact part comment.'),
        section('Question 5(c)', { q: '5', part: '(c)' }, 'Broader part comment.'),
      ],
    };
    const container = document.createElement('div');
    container.innerHTML = reportPanel({ key: 'synthetic-group', units, paper, group: true, verifiedReport: report }).toString();
    document.body.append(container);
    const body = container.querySelector('[data-er-body]');
    const partNotes = [...body.querySelectorAll('.er-part')].map((heading) => ({
      part: heading.textContent,
      next: heading.nextElementSibling?.textContent,
      nextTag: heading.nextElementSibling?.tagName,
    }));
    const parentContainer = document.createElement('div');
    parentContainer.innerHTML = reportPanel({
      key: 'synthetic-parent', units: [units[2]], paper, verifiedReport: report,
    }).toString();
    document.body.append(parentContainer);
    const sample = {
      ...report, source_kind: 'sample_commentary', sections: [whole],
    };
    const sampleContainer = document.createElement('div');
    sampleContainer.innerHTML = reportPanel({
      key: 'synthetic-sample', units: [units[1]], paper, verifiedReport: sample,
    }).toString();
    document.body.append(sampleContainer);
    return {
      groupNotes: [...body.querySelectorAll('p')].map((paragraph) => paragraph.textContent),
      partNotes,
      wholeSections: [...body.querySelectorAll('.er-sec__head')].filter((heading) => heading.textContent.startsWith('Question 5On the whole question')).length,
      parentBadges: [...body.querySelectorAll('.er-sec__badge')].filter((badge) => badge.textContent === 'On a broader part').length,
      individualParentBody: parentContainer.querySelector('[data-er-body]').textContent,
      sampleBody: sampleContainer.querySelector('[data-er-body]').textContent,
    };
  });

  assert.equal(checks.groupNotes.filter((text) => text === 'The examiner report comments on the whole question.').length, 1);
  assert.equal(checks.groupNotes.filter((text) => text === 'The report covers the broader part that includes this one.').length, 0);
  assert.equal(checks.partNotes.find(({ part }) => part === 'Part (a)')?.nextTag, 'ARTICLE');
  assert.equal(checks.partNotes.find(({ part }) => part === 'Part (b)')?.next, 'The examiner report comments on the whole question.');
  assert.equal(checks.partNotes.find(({ part }) => part === 'Part (c)(i)')?.nextTag, 'ARTICLE');
  assert.equal(checks.wholeSections, 1, 'shared whole-question feedback is shown once');
  assert.equal(checks.parentBadges, 1, 'parent-part feedback keeps its broader-part scope');
  assert.match(checks.individualParentBody, /The report covers the broader part that includes this one\./);
  assert.doesNotMatch(checks.individualParentBody, /The examiner report comments on the whole question\./);
  assert.match(checks.sampleBody, /The report gives feedback on the whole question\. It has no separate comment for this part here\./);
});

test('a single Biology item keeps score buttons clear and explains the official total only during marking', {
  skip: chromium ? false : 'Playwright is not installed', timeout: 65_000,
}, async (t) => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const id = 'EDX_9BN0_2017_JUNE_02_Q03_U02';
  const note = /Pearson prints 8 marks for Question 3.*individual awards total 9 marks/;
  const page = await fixture(browser, { subject: biology.subject, file: 'biology/EDX_9BN0_2017_JUNE_02.json' }, [id]);
  const start = base + '/#/practice?subject=' + biology.subject + '&mode=';
  await page.setViewportSize({ width: 1366, height: 950 });
  await page.goto(start + 'individual');
  const card = page.locator('[data-card="' + id + '"]');
  await card.waitFor();
  if (!await card.locator('button[data-scheme]').isVisible()) await card.locator('[data-open]').click();
  assert.equal(await card.getByText(note).count(), 0);
  await card.locator('button[data-scheme]').first().click();
  await card.getByText(note).waitFor();
  await page.goto(start + 'timed_test');
  await page.locator('[data-start-test]').click();
  await page.locator('textarea[data-answer="' + id + '"]').fill('My answer');
  assert.equal(await page.getByText(note).count(), 0);
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await page.locator('.markcard').getByText(note).waitFor();
  const award = page.locator('[data-markbox="' + id + '"] [data-pick="1"]');
  await award.waitFor();
  for (const width of [1366, 820]) {
    await page.setViewportSize({ width, height: width === 1366 ? 950 : 1180 });
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
    assert.ok(await award.evaluate(button => {
      const card = button.closest('.markcard').getBoundingClientRect();
      const save = document.querySelector('.markbar').getBoundingClientRect();
      return save.top >= card.bottom;
    }), 'Save results overlaps the marking card at width ' + width);
    await award.click({ trial: true });
  }
  await award.click();
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  const storage = page.locator('.result-hero [role="status"]');
  assert.match(await storage.innerText(), /Guest results are temporary/);
  assert.equal(await page.locator('.result-hero__score').getAttribute('aria-describedby'), await storage.getAttribute('id'));
  assert.equal(await page.locator('.toasts .toast--success').count(), 0, 'results notices must not cover printed marks');
  const row = page.locator('.review-card details.fold--row').first();
  if (await row.getAttribute('open') === null) await row.locator(':scope > summary').click();
  await row.getByText(note).waitFor();
  assert.match(await row.innerText(), /1\s*\/\s*1/);
});
