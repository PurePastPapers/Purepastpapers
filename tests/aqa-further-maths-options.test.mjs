import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

import { createSession, retrySession } from '../js/data/sessions.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { testEntries } from '../js/engine/practice-modes.js';
import { buildTest, minutesOf } from '../js/engine/test-builder.js';
import { isAqaFurtherMathsPaper3Option, paperPracticeMinutes, questionPracticeMinutes } from '../js/engine/paper-choice.js';
import { assessmentResourceLinks, practiceFormulaeLinks } from '../js/ui/assessment-resources.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* browser tests are optional without Playwright */ }

const subject = 'AQA_ALEVEL_FMATH_7367';
const booklet = 'https://filestore.aqa.org.uk/resources/mathematics/AQA-AS-A-FMATHS-FORMULAE.PDF';
const paperId = code => 'AQA_7367_2025_JUNE_' + code;
const json = path => JSON.parse(readFileSync(new URL('../data/' + path + '.json', import.meta.url)));
const pack = id => json('packs/aqaalfmath/' + id);
const note = /two options for 100 marks in 2 hours/;

test('AQA 7367 catalogue and imported Paper 3 options keep official duration and derive 60-minute practice', () => {
  const catalogue = json('papers/' + subject);
  const indexed = json('packs/index').packs.filter(entry => entry.subject_id === subject && entry.enabled !== false);
  const packPapers = indexed.flatMap(entry => json('packs/' + entry.file.replace(/\.json$/, '')).papers);
  for (const paper of [...catalogue, ...packPapers]) {
    const option = ['3D', '3M', '3S'].includes(paper.paper_code);
    assert.equal(isAqaFurtherMathsPaper3Option(paper), option, paper.paper_id);
    if (option) assert.deepEqual([paper.total_marks, paper.duration_minutes], [50, 120], paper.paper_id);
    assert.equal(paperPracticeMinutes(paper), option ? 60 : paper.duration_minutes, paper.paper_id);
    const declaresBooklet = paper.assessment_resources?.some(resource =>
      resource.kind === 'formulae_sheet' && resource.url === booklet);
    assert.equal(assessmentResourceLinks(paper).some(link => String(link).includes(booklet)),
      option || Boolean(declaresBooklet), paper.paper_id);
  }
  const optionPapers = catalogue.filter(isAqaFurtherMathsPaper3Option);
  assert.equal((String(practiceFormulaeLinks(optionPapers)).match(/FMFB16/g) || []).length, 1);
  assert.equal(isAqaFurtherMathsPaper3Option({ ...optionPapers[0], total_marks: 100 }), false);

  const option = pack(paperId('3S')).papers[0];
  const args = { kind: 'full_paper', subject_id: subject, paper_id: option.paper_id,
    title: option.title, question_ids: option.question_ids, timer: 'countdown' };
  const legacy = createSession({ ...args, time_limit_minutes: 120 });
  const practice = createSession({ ...args, time_limit_minutes: paperPracticeMinutes(option), extra_time_pct: 25 });
  assert.equal(retrySession(legacy).time_limit_minutes, 120);
  assert.deepEqual(retrySession(legacy).question_ids, legacy.question_ids);
  assert.deepEqual([practice.base_minutes, practice.time_limit_minutes], [60, 75]);
});

test('imported option estimates size real tests at 72 seconds per mark without rescaling', () => {
  for (const code of ['01', '02', '3D', '3M', '3S']) {
    const { papers: [paper], questions } = pack(paperId(code));
    const option = code.startsWith('3');
    const questionsById = new Map(questions.map(question => {
      const estimate = questionPracticeMinutes(question, paper);
      assert.equal(estimate, option ? (question.marks * 12) / 10 : question.estimated_minutes, question.question_id);
      const effective = { ...question, estimated_minutes: estimate };
      assert.equal(questionPracticeMinutes(effective, paper), estimate, question.question_id);
      return [question.question_id, effective];
    }));
    linkGroups(questionsById, new Map([[paper.paper_id, paper]]));
    const pool = [...questionsById.values()];
    const entries = testEntries(pool, pool, questionsById);
    assert.ok(Math.abs(entries.reduce((sum, q) => sum + minutesOf(q), 0)
      - (option ? 60 : questions.reduce((sum, q) => sum + minutesOf(q), 0))) < 1e-9);
    if (!option) continue;
    const all = buildTest(entries, { minutes: 60 });
    assert.deepEqual([all.total_marks, all.total_minutes, all.available_minutes, all.time_limit_minutes], [50, 60, 60, 60]);
    const realistic = buildTest(entries, { minutes: 26 });
    assert.deepEqual([realistic.total_marks, realistic.total_minutes, realistic.time_limit_minutes], [21, 25.2, 26]);
  }
  const paper = pack(paperId('3S')).papers[0];
  assert.equal(questionPracticeMinutes({ source_type: 'ai_past_paper', marks: 8, estimated_minutes: 20 }, paper), 20);
});

test('practice formulae links show distinct declared sheets and omit unrelated inserts', () => {
  const sheet = year => ({
    kind: 'formulae_sheet',
    label: `June ${year} formulae sheet (PDF)`,
    url: `https://filestore.aqa.org.uk/${year}/AQA-8365-FS-INS.PDF`,
  });
  const june2022 = sheet(2022);
  const june2023 = sheet(2023);
  const unrelated = { kind: 'insert', label: 'Reading insert', url: 'https://filestore.aqa.org.uk/reading.pdf' };
  const html = String(practiceFormulaeLinks([
    { assessment_resources: [june2022, unrelated] },
    { assessment_resources: [june2022] },
    { assessment_resources: [june2023] },
    undefined,
  ]));
  assert.equal(html.split(june2022.url).length, 2);
  assert.equal(html.split(june2023.url).length, 2);
  assert.ok(!html.includes(unrelated.url));
  assert.equal(practiceFormulaeLinks([{ assessment_resources: [unrelated] }]), '');
});

test('Paper 3 options expose FMFB16 and use the practice timer on desktop and phone', {
  skip: !chromium,
  timeout: 60000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const codes = ['01', '3D', '3M', '3S'];
  const packs = codes.map(code => ({ subject_id: subject, file: 'aqaalfmath/' + paperId(code) + '.json' }));

  for (const width of [320, 1440]) {
    const page = await browser.newPage({ viewport: { width, height: 850 } });
    try {
      await page.route(url => url.origin !== base, route => route.abort());
      await page.route('**/data/packs/index.json', route => route.fulfill({ json: { packs } }));
      const browserBooklet = scope => scope.getByRole('link', { name: 'Formulae booklet (FMFB16)', exact: true });
      const checkBooklet = async scope => {
        const link = browserBooklet(scope);
        await link.waitFor();
        assert.equal(await link.getAttribute('href'), booklet);
        await page.keyboard.press('Tab');
        await link.focus();
        assert.equal(await link.evaluate(a => a.matches(':focus-visible')), true);
        const box = await link.boundingBox();
        assert.ok(box.x >= -1 && box.x + box.width <= width + 1, JSON.stringify({ width, box }));
      };
      const timer = page.locator('[aria-label="Time remaining"]');
      for (const code of codes) {
        const id = paperId(code);
        const option = code !== '01';
        await page.goto(base + '/#/paper/' + subject + '/' + id);
        await page.locator('[data-start="timed"]').waitFor();
        assert.equal(await page.getByText(note).count(), +option);
        const start = page.getByRole('button', { name: option ? 'Practise option timed (1 h)' : 'Sit timed (2 h)', exact: true });
        await start.click();
        await timer.waitFor();
        assert.match(await timer.textContent(), option ? /^(59:5[0-9]|1:00:00)$/ : /^(1:59:5[0-9]|2:00:00)$/);
        if (option) {
          const instructions = page.locator('.runner__paper-instructions');
          assert.match(await instructions.innerText(), note);
          await checkBooklet(instructions);
        } else {
          await checkBooklet(page.locator('.runner'));
        }
      }

      for (const code of codes.slice(1)) {
        const id = paperId(code);
        await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
        await page.getByRole('tab', { name: 'Individual questions', exact: true }).waitFor();
        const paperSelect = page.locator('select[data-filter="paper"]').first();
        if (!await paperSelect.isVisible()) await page.locator('summary').filter({ hasText: /Year, paper|\d+ set/ }).click();
        await paperSelect.selectOption(id);
        const card = page.locator('.qcard').first();
        const open = card.locator('[data-open]');
        if (await open.getAttribute('aria-expanded') === 'false') await open.click();
        await checkBooklet(card);
        const example = pack(id).questions.find(q => q.marks >= 5);
        const estimateCard = page.locator('[data-card="' + example.question_id + '"]');
        const expectedEstimate = 'about ' + Math.round(example.marks * 1.2) + ' min';
        await estimateCard.getByText(expectedEstimate, { exact: true }).waitFor({ timeout: 5000 });
        await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
        const preview = page.locator('.testpreview');
        await preview.waitFor();
        await page.locator('select[data-filter="paper"]').first().selectOption(id);
        await checkBooklet(preview);
        const statistics = preview.locator('.glance b');
        const length = page.locator('[data-minutes-input]');
        await length.fill('60');
        await statistics.nth(1).filter({ hasText: /^50$/ }).waitFor({ timeout: 5000 });
        assert.equal(await statistics.nth(2).textContent(), '60');
        await length.fill('26');
        await statistics.nth(1).filter({ hasText: /^21$/ }).waitFor({ timeout: 5000 });
        assert.equal(await statistics.nth(2).textContent(), '25.2');
        await preview.getByRole('button', { name: 'Start test', exact: true }).click();
        await checkBooklet(page.locator('.runner'));
        assert.match(await timer.textContent(), /^(26:00|25:5[0-9])$/);
      }

      const id = paperId(width === 320 ? '3S' : '3M');
      // Resume a guest attempt created under the previous 120-minute setting.
      await page.evaluate(async ({ subject, id, original }) => {
        const { createSession } = await import('/js/data/sessions.js');
        const api = await import('/js/data/api.js');
        for (const session of api.resumableSessions().filter(row => row.paper_id === id)) await api.deleteSession(session.session_id);
        const session = createSession({
          kind: 'full_paper', subject_id: subject, paper_id: id, paper_type: original.paper_type,
          title: original.title, question_ids: original.question_ids, total_marks: 50,
          time_limit_minutes: 120, timer: 'countdown', mark_mode: 'end',
        });
        session.answers[original.question_ids[0]] = 'Saved legacy answer';
        await api.saveSession(session, { silent: true });
      }, { subject, id, original: pack(id).papers[0] });
      await page.goto(base + '/#/paper/' + subject + '/' + id);
      await page.getByRole('link', { name: 'Resume paper', exact: true }).click();
      await timer.waitFor();
      assert.match(await timer.textContent(), /^(1:59:5[0-9]|2:00:00)$/);
      assert.equal(await page.locator('textarea[data-answer]').first().inputValue(), 'Saved legacy answer');
    } finally {
      await page.close();
    }
  }
});
