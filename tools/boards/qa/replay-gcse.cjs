// Run with a local, preview or production base URL and an independently prepared scenario JSON.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { allTopics, reveal } = require('../../browser-results.cjs');

const scenarioPath = process.argv[2];
if (!scenarioPath) throw new Error('Usage: node tools/boards/qa/replay-gcse.cjs <scenario.json>');
const scenario = JSON.parse(readFileSync(scenarioPath, 'utf8'));
const base = (process.env.AUDIT_URL || 'http://127.0.0.1:5173').replace(/\/$/, '');
const evidence = { base, subject: scenario.subject, steps: [], failures: [] };
const select = (attribute, value) => '[' + attribute + '="' + value + '"]';
const answerIds = scope => scope.locator('textarea[data-answer]').evaluateAll(
  fields => fields.map(field => field.dataset.answer));
const sorted = values => [...values].sort();
const asset = (scope, path) => scope.locator(
  'img[data-math-image="' + path + '"], img[src$="' + path + '"]').first();

async function pixels(image) {
  await image.waitFor();
  await image.scrollIntoViewIfNeeded();
  await image.evaluate(node => node.decode());
  assert.ok(await image.evaluate(node => node.naturalWidth > 0 && node.naturalHeight > 0));
}

async function respectsViewport(page) {
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.waitForFunction(w => document.documentElement.scrollWidth <= w, width, { timeout: 2500 });
  }
}

async function practice(page, mode) {
  const plan = scenario.practice;
  await page.goto(base + '/#/practice?' + new URLSearchParams({ subject: scenario.subject, mode }));
  await page.locator('[data-reset-filters]').first().waitFor();
  await allTopics(page);
  if (plan.tier) {
    const tier = page.locator(select('data-practice-tier', plan.tier));
    await tier.click();
    await page.locator(select('data-practice-tier', plan.tier) + '[aria-checked=true]').waitFor();
    if (plan.otherTier) {
      await page.locator(select('data-practice-tier', plan.otherTier)).click();
      const other = await reveal(page, 'select[data-filter="paper"]');
      assert.equal(await other.locator('option[value="' + plan.paper + '"]').count(), 0);
      await page.locator(select('data-practice-tier', plan.tier)).click();
    }
  }
  if (plan.science) await page.locator(select('data-practice-science', plan.science)).click();
  for (const [name, value] of Object.entries(plan.filters || {})) {
    await (await reveal(page, 'select' + select('data-filter', name))).selectOption(value);
  }
  await (await reveal(page, 'select[data-filter="paper"]')).selectOption(plan.paper);
}

async function individual(page) {
  const plan = scenario.practice;
  await practice(page, 'individual');
  const card = page.locator(
    select(plan.parts.length > 1 ? 'data-group' : 'data-card', plan.card || plan.parts[0]));
  for (let i = 0; i < 20 && !await card.count(); i++) {
    const next = page.getByRole('button', { name: 'Next', exact: true });
    if (!await next.count() || await next.isDisabled()) break;
    await next.click();
  }
  await card.waitFor();
  const show = card.getByRole('button', { name: 'Show question', exact: true });
  if (await show.count()) await show.click();
  assert.deepEqual(await answerIds(card), plan.parts);
  for (const part of plan.parts) {
    if (plan.prompts?.[part]) await pixels(asset(card, plan.prompts[part]));
  }
  for (const required of plan.stimuli || []) {
    assert.ok(await card.locator('a[href="' + required + '"]').count(), 'Missing source insert ' + required);
  }
  const response = 'GCSE QA answer';
  const last = card.locator(select('data-answer', plan.parts.at(-1)));
  await last.fill(response);
  await card.locator('[data-scheme]').first().click();
  for (const part of plan.parts) {
    if (plan.schemes?.[part]) await pixels(asset(card, plan.schemes[part]));
  }
  if (plan.reportLinks?.length) {
    await card.locator('[data-report]').first().click();
    for (const href of plan.reportLinks) {
      await card.locator('[data-er-body] a[href="' + href + '"]').first().waitFor();
    }
  }
  assert.equal(await last.inputValue(), response);
  assert.ok(await card.locator('a[href="#/paper/' + scenario.subject + '/' + plan.paper + '"]').count());
  await respectsViewport(page);
  return { route: new URL(page.url()).hash, paper: plan.paper, parts: plan.parts,
           viewportWidths: [320, 390, 768, 1440], reportLinks: plan.reportLinks || [] };
}

async function builder(page) {
  const plan = scenario.practice;
  const builder = scenario.builder || {};
  await practice(page, 'timed_test');
  if (builder.topics?.length) {
    await page.locator('[data-tree-bulk=none]').click();
    for (const point of builder.topics) {
      await page.locator('[data-tree-search]').fill(point.search);
      await page.locator(select('data-point', point.id)).check();
    }
    await page.locator('[data-topic-coverage=strict]').check();
  }
  if (builder.minutes) await page.locator(select('data-minutes', builder.minutes)).click();
  await page.locator('[data-test-preview]').first().waitFor();
  await page.locator('[data-start-test]').click();
  await page.waitForURL(/#\/session\//);
  await page.locator('textarea[data-answer]').first().waitFor();
  const actual = await answerIds(page);
  assert.equal(new Set(actual).size, actual.length, 'The generated test repeats a scored part');
  assert.ok(actual.every(id => id.startsWith(plan.paper + '_')), 'The paper filter admitted a different paper');
  const expected = builder.requireParts || plan.parts;
  assert.ok(expected.every(id => actual.includes(id)), 'The reviewed unit or prerequisite is missing');
  if (builder.exactParts) assert.deepEqual(sorted(actual), sorted(builder.exactParts));
  const picked = expected.at(-1);
  await page.locator(select('data-answer', picked)).fill('Saved GCSE QA answer');
  if (plan.prompts?.[picked]) await pixels(asset(page, plan.prompts[picked]));
  await respectsViewport(page);
  const session = new URL(page.url()).hash;
  await page.locator('.runner__end [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await page.locator('[data-markbox]').first().waitFor();
  let cap = 0;
  const awarded = builder.award ?? 1;
  for (const markbox of await page.locator('[data-markbox]').all()) {
    const target = await markbox.getAttribute('data-markbox');
    const picker = markbox.locator('[data-markpick]');
    const max = Number(await picker.getAttribute('data-max'));
    cap += max;
    const value = target === picked ? awarded : 0;
    assert.ok(value <= max, 'Scenario gives more marks than the part allows');
    const button = picker.locator(select('data-pick', value));
    if (await button.count()) await button.click();
    else await picker.locator('[data-pick-range]').fill(String(value));
  }
  if (builder.cap !== undefined) assert.equal(cap, builder.cap);
  await page.locator('[data-save-results]').click();
  const score = page.locator('.result-hero__score');
  await score.waitFor();
  assert.match(await score.textContent(), new RegExp(awarded + '\\s*/\\s*' + cap));
  await page.goto(base + '/#/subject/' + scenario.subject);
  await page.goto(base + '/' + session);
  const review = page.getByRole('heading', { name: 'Review', exact: true });
  await review.waitFor();
  if (plan.schemes?.[picked]) {
    // Use the underlying image selector because nested locators are evaluated in the row.
    const schemePath = plan.schemes[picked];
    const match = page.locator('.review-card details.fold--row').filter({
      has: page.locator('img[data-math-image="' + schemePath + '"], img[src$="' + schemePath + '"]'),
    }).first();
    await match.locator(':scope > summary').click();
    assert.match(await match.innerText(), /Saved GCSE QA answer/);
    await pixels(asset(match, schemePath));
  }
  return { route: session, parts: actual, score: [awarded, cap], reopened: true };
}

async function sitting(page, plan) {
  await page.goto(base + '/#/paper/' + scenario.subject + '/' + plan.paper);
  await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).waitFor();
  if (plan.pdf) {
    assert.equal(await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).getAttribute('href'), plan.pdf);
  }
  const start = page.locator('[data-start=untimed]');
  if (plan.partial) {
    assert.equal(await page.locator('[data-start]').count(), 0, 'Partial paper offers a full sitting');
    if (plan.availableText) await page.getByText(plan.availableText, { exact: false }).first().waitFor();
    return { paper: plan.paper, route: new URL(page.url()).hash, partial: true };
  }
  await start.click();
  if (plan.choices?.length) {
    const dialog = page.getByRole('dialog', { name: 'Choose your paper questions' });
    const submit = dialog.getByRole('button', { name: 'Continue', exact: true });
    await submit.click();
    await dialog.getByText(/Choose exactly/).first().waitFor();
    for (const label of plan.invalidChoices || []) await dialog.getByLabel(label, { exact: true }).check();
    if (plan.invalidChoices?.length) {
      await submit.click();
      await dialog.getByText(/Choose two different texts/).first().waitFor();
      for (const label of plan.invalidChoices) await dialog.getByLabel(label, { exact: true }).uncheck();
    }
    for (const label of plan.choices) await dialog.getByLabel(label, { exact: true }).check();
    await submit.click();
  }
  await page.waitForURL(/#\/session\//);
  await page.locator('textarea[data-answer]').first().waitFor();
  const parts = await answerIds(page);
  if (plan.parts) assert.deepEqual(parts, plan.parts);
  for (const held of plan.unavailableParts || []) assert.ok(!parts.includes(held));
  await respectsViewport(page);
  return { paper: plan.paper, route: new URL(page.url()).hash, parts };
}

async function resources(page) {
  const plan = scenario.resources;
  await page.goto(base + '/#/subjects?level=gcse&browse=1');
  await page.getByRole('searchbox', { name: 'Search subjects' }).fill(plan.subjectName);
  const cards = page.locator('.catalogue-card');
  if (plan.existingIdentity) await cards.filter({ hasText: plan.existingIdentity }).waitFor();
  const choice = cards.filter({ hasText: plan.identity });
  await choice.getByRole('link', { name: 'Assessment resources' }).click();
  await page.waitForURL('**/#/subject/' + scenario.subject);
  const official = page.getByRole('region', { name: 'Official assessment resources' });
  const noWritten = page.getByRole('heading', { name: 'No written exam' });
  await noWritten.waitFor();
  for (const href of plan.links) await official.locator('a[href="' + href + '"]').first().waitFor();
  assert.equal(await official.getByRole('link').count(), plan.links.length);
  assert.equal(await page.getByRole('link', { name: 'Find questions' }).count(), 0);
  await page.getByRole('link', { name: 'Papers and resources' }).click();
  await page.waitForURL('**/#/papers?subject=' + scenario.subject);
  await noWritten.waitFor();
  await official.waitFor();
  for (const mode of ['individual', 'timed_test']) {
    await page.goto(base + '/#/practice?' + new URLSearchParams({ subject: scenario.subject, mode }));
    await noWritten.waitFor();
    await official.waitFor();
    assert.equal(await page.locator('[data-start], [data-start-test]').count(), 0);
  }
  await respectsViewport(page);
  return { route: new URL(page.url()).hash, links: plan.links, viewportWidths: [320, 390, 768, 1440] };
}

(async () => {
  const browser = await chromium.launch({ headless: true,
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  const outcomes = [];
  const add = (name, action) => outcomes.push({ name, action });
  if (scenario.practice) add('individual', individual);
  if (scenario.builder) add('builder_review', builder);
  if (scenario.resources) add('assessment_resources', resources);
  for (const plan of scenario.sittings || []) add('paper_' + plan.paper, page => sitting(page, plan));
  try {
    for (const { name, action } of outcomes) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
      const page = await context.newPage();
      page.setDefaultTimeout(12000);
      const errors = [];
      const missingContent = [];
      page.on('pageerror', error => errors.push(error.message));
      page.on('response', response => {
        const url = new URL(response.url());
        if (url.origin === new URL(base).origin && response.status() >= 400
            && /^\/(?:data|assets)\//.test(url.pathname)) {
          missingContent.push({ url: url.pathname, status: response.status() });
        }
      });
      try {
        const result = await action(page);
        assert.deepEqual(errors, []);
        evidence.steps.push({ name, ...result, status: 'passed', missingContent });
      } catch (error) {
        evidence.failures.push({ name, route: page.url(), error: String(error), pageErrors: errors, missingContent });
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  console.log(JSON.stringify(evidence, null, 2));
  if (evidence.failures.length) process.exitCode = 1;
})().catch(error => { console.error(error); process.exitCode = 1; });
