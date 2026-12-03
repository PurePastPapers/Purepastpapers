/* Replay the registered Pearson qualifications in an isolated browser. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { pickMark } = require('../browser-results.cjs');

const root = path.join(__dirname, '../..');
let base = process.env.AUDIT_URL;
const folders = ['edexcel-geography', 'edexcel-spanish'];
const read = (file) => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const additions = folders.map(folder => read(`data/imports/${folder}/subject.json`));
const { packs } = read('data/packs/index.json');

async function loadPixels(locator) {
  const image = locator.first();
  await image.scrollIntoViewIfNeeded();
  await image.page().waitForFunction(element =>
    element.complete && element.naturalWidth > 0, await image.elementHandle());
}

async function learnAll(page, sid) {
  await page.evaluate(async id => {
    const api = await import('/js/data/api.js?v=audit-fixes-1');
    const repo = await import('/js/data/content-repository.js');
    const { spec } = await repo.getBundle(id);
    await api.setLearned(spec.point_order, true);
  }, sid);
}

async function paperRoute(page, sid, pid) {
  await page.goto(`${base}/#/paper/${sid}/${pid}`);
  await page.locator('.page-head').waitFor();
}

async function smokePractice(page, sid) {
  const selected = packs.find(row => row.subject_id === sid);
  assert.ok(selected, `No runtime content for ${sid}`);
  const pack = read(`data/packs/${selected.file}`);
  const pid = pack.papers[0].paper_id;
  await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
  const individual = page.getByRole('tab', { name: 'Individual Questions' });
  await individual.waitFor();
  await learnAll(page, sid);
  await page.reload();
  const question = page.locator('.question-selected-part img, .question-card .qimg img, [data-question-prompt] img').first();
  await loadPixels(question);
  await page.locator('[data-scheme]').first().click();
  await loadPixels(page.locator('.ms img'));
  await page.getByRole('tab', { name: 'Build a test' }).click();
  await page.locator('[data-minutes="15"]').click();
  await page.locator('[data-start-test]').click();
  const answer = page.locator('textarea[data-answer]').first();
  await answer.fill('Browser smoke attempt');
  await page.locator('.runner__bar [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await loadPixels(page.locator('.ms img'));
  for (const picker of await page.locator('[data-markbox]').all()) await pickMark(page, 1, picker);
  await page.getByRole('button', { name: 'Save results' }).click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  assert.match(await page.locator('.result-hero__max').textContent(), /\d/);
  console.log(`${sid}: Individual question and scheme, test attempt, saved marks and review passed.`);
  return pid;
}

(async () => {
  let server;
  if (!base) {
    const { startTestServer } = await import('../../tests/helpers/server.mjs');
    const local = await startTestServer();
    server = local.server;
    base = local.base;
  }
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    args: ['--no-sandbox'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    page.setDefaultTimeout(15000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('response', response => {
      if (!response.url().startsWith(base + '/') || response.status() < 400) return;
      const pathname = new URL(response.url()).pathname;
      if (pathname.includes('edexcelgeography') || pathname.includes('edexcelspanish') ||
          pathname.includes('9GE0') || pathname.includes('9SP0')) {
        errors.push(`${response.status()} ${pathname}`);
      }
    });
    await page.goto(base);
    const geography = additions[0].subject_id;
    const spanish = additions[1].subject_id;
    await page.evaluate(async ids => {
      await (await import('/js/data/demo.js')).enterDemoAccount();
      const api = await import('/js/data/api.js');
      for (const id of ids) await api.setEnrolled(id, true);
    }, [geography, spanish]);

    await paperRoute(page, spanish, 'EDX_9SP0_SAMPLE_01');
    const samplePdf = await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).getAttribute('href');
    const sampleAudio = await page.getByRole('link', { name: 'Sample listening audio (MP3)', exact: true }).getAttribute('href');
    const pdf = await page.request.get(new URL(samplePdf, base).href);
    const audio = await page.request.get(new URL(sampleAudio, base).href);
    assert.equal((await pdf.body()).subarray(0, 5).toString(), '%PDF-');
    assert.ok(audio.ok() && (await audio.body()).length > 1_000_000);

    const geoPaper = 'EDX_9GE0_2018_JUNE_02';
    await paperRoute(page, geography, geoPaper);
    await page.getByRole('link', { name: 'Official resource booklet (PDF)' }).waitFor();
    await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
    const choices = page.getByRole('dialog');
    await choices.getByLabel('Question 3', { exact: true }).check();
    await choices.getByLabel('Question 6', { exact: true }).check();
    await choices.getByRole('button', { name: 'Continue', exact: true }).click();
    await page.locator('textarea[data-answer]').first().waitFor();
    const geoIds = await page.locator('textarea[data-answer]').evaluateAll(areas => areas.map(area => area.dataset.answer));
    assert.ok(geoIds.length > 10);
    assert.ok(geoIds.some(id => id.includes('_Q03_')) && geoIds.some(id => id.includes('_Q06_')));
    assert.ok(!geoIds.some(id => id.includes('_Q04_') || id.includes('_Q05_')));
    await page.locator('.runner__bar [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    assert.match(await page.locator('[data-markbar]').textContent(), /105/);
    const feedback = page.locator('[data-er-fold]').first();
    await feedback.locator('summary').click();
    await feedback.locator('.er-sec').first().waitFor();
    assert.match(await feedback.locator('.er-sec__head').first().textContent(), /Question 1\s*\(a\)/i);
    console.log('9GE0 June 2018 Paper 2: verified booklet, valid paired options and 105-mark prompt/review.' );

    const spanishPaper = 'EDX_9SP0_2018_JUNE_01';
    await paperRoute(page, spanish, spanishPaper);
    await page.getByRole('link', { name: 'Listening audio', exact: true }).waitFor();
    assert.equal(await page.getByRole('link', { name: /transcript/i }).count(), 0);
    await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
    await page.locator('textarea[data-answer]').first().waitFor();
    const availableAudio = page.getByRole('link', { name: 'Listening audio', exact: true });
    await availableAudio.first().waitFor();
    assert.match(await availableAudio.first().getAttribute('href'), /^https:\/\/qualifications\.pearson\.com\/.*\.mp3$/i);
    assert.equal(await page.getByRole('link', { name: /transcript/i }).count(), 0);
    await page.locator('.runner__bar [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    await page.getByRole('link', { name: /transcript/i }).first().waitFor();
    assert.match(await page.locator('[data-markbar]').textContent(), /80/);
    console.log('9SP0 June 2018 Paper 1: listening resource, 80-mark interactive sitting and transcript at marking only.');

    await paperRoute(page, spanish, 'EDX_9SP0_2018_JUNE_02');
    await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
    const dialogue = page.getByRole('dialog');
    const essay2a = dialogue.getByRole('checkbox', { name: /2\(a\).*Bodas de sangre/i });
    const essay2b = dialogue.getByRole('checkbox', { name: /2\(b\).*Bodas de sangre/i });
    const film15 = dialogue.getByRole('checkbox', { name: /15\(a\).*Diarios de motocicleta/i });
    const film16 = dialogue.getByRole('checkbox', { name: /16\(a\).*El laberinto del fauno/i });
    const next = dialogue.getByRole('button', { name: 'Continue', exact: true });
    await essay2a.check();
    await essay2b.check();
    await next.click();
    await dialogue.getByText('Choose two different texts, or one text and one film.', { exact: true }).waitFor();
    await essay2a.uncheck();
    await essay2b.uncheck();
    await film15.check();
    await film16.check();
    await next.click();
    await dialogue.getByText('Choose two different texts, or one text and one film.', { exact: true }).waitFor();
    await film16.uncheck();
    await essay2a.check();
    await next.click();
    const answers = page.locator('textarea[data-answer]');
    await answers.first().waitFor();
    assert.deepEqual(await answers.evaluateAll(areas => areas.map(area => area.dataset.answer)),
      ['Q1', 'Q2_a', 'Q15_a'].map(suffix => `EDX_9SP0_2018_JUNE_02_${suffix}`));
    await page.locator('.runner__bar [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    assert.match(await page.locator('[data-markbar]').textContent(), /120/);
    console.log('9SP0 June 2018 Paper 2 registered sitting: compulsory translation, exact essay choices and a 120-mark review.');

    await paperRoute(page, geography, 'EDX_9GE0_2025_JUNE_01');
    await page.getByRole('link', { name: 'Question paper (PDF)', exact: true }).waitFor();
    assert.equal(await page.locator('[data-questions] img').count(), 0);
    await paperRoute(page, geography, 'EDX_9GE0_2025_JUNE_04');
    await page.getByRole('link', { name: 'Pearson fieldwork guide (PDF)' }).waitFor();
    assert.equal(await page.getByRole('button', { name: /^Sit/ }).count(), 0);
    await paperRoute(page, spanish, 'EDX_9SP0_2025_JUNE_03');
    await page.getByRole('link', { name: 'Candidate cards and examiner instructions (ZIP)' }).waitFor();
    assert.equal(await page.getByRole('button', { name: /^Sit/ }).count(), 0);
    console.log('Official fallback, fieldwork and speaking resources stay accessible without fabricated written sessions.');

    await smokePractice(page, geography);
    await smokePractice(page, spanish);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    server?.kill();
  }
})().catch(error => { console.error(error); process.exit(1); });
