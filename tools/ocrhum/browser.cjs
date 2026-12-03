// Serve the worktree with tools/serve.mjs and run this against a staged OCR data directory.
const assert = require('node:assert/strict');
const { existsSync, readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../..');
const staged = path.resolve(process.env.OCR_PREVIEW || root);
const registered = process.env.OCR_REGISTERED === '1';
const base = process.env.AUDIT_URL || 'http://localhost:5196';
const codes = process.argv.slice(2);
const read = file => JSON.parse(readFileSync(file, 'utf8'));
const qualifications = read(path.join(__dirname, 'qualifications.json'));
const runtime = registered ? read(path.join(root, 'data/packs/index.json')).packs : null;
const selected = Object.entries(qualifications).filter(([code]) => !codes.length || codes.includes(code));
const archives = new Map();
const packIndex = { packs: [] };
const reportIndex = { papers: {} };
const subjects = [];
const lookup = new Map();
const followOn = process.env.OCR_FOLLOW_ON === '1';
const specimens = process.env.OCR_SPECIMENS === '1';
const reviewFile = specimens ? 'reviewed-practice-specimen-fragment.json'
  : followOn ? 'reviewed-practice-follow-on-fragment.json' : 'reviewed-practice-fragment.json';
const reviewedH567 = specimens || followOn || process.env.OCR_REVIEWED === '1'
  ? read(path.join(staged, 'data/imports/ocrpsychology', reviewFile)) : null;

for (const [code, config] of selected) {
  const dir = path.join(root, 'data/imports', config.slug);
  const accepted = path.join(staged, 'data/imports', config.slug);
  const subject = read(path.join(dir, 'subject.json'));
  archives.set(config.id, read(path.join(dir, 'archive-fragment.json')));
  const candidate = path.join(staged, 'h567-candidate-index.json');
  const index = code === 'H567' && existsSync(candidate) ? candidate : path.join(accepted, 'pack-index-fragment.json');
  const reviewed = code === 'H567' ? reviewedH567 : null;
  const packs = registered
    ? runtime.filter(pack => pack.subject_id === config.id && pack.enabled !== false &&
      (!reviewed || reviewed.packs.some(selected => selected.file === pack.file)))
    : reviewed?.packs || (existsSync(index) ? read(index).packs.map(({ enabled, ...pack }) => pack) : []);
  if (packs.length) {
    packIndex.packs.push(...packs);
    const reportPath = path.join(accepted, 'report-index-fragment.json');
    const reports = reviewed?.reports || (existsSync(reportPath) ? read(reportPath).papers : {});
    Object.assign(reportIndex.papers, reports);
    subject.practice_modes = reviewed?.practice_modes || ['picker', 'timed_test'];
    const questions = packs.flatMap(pack => read(path.join(staged, 'data/packs', pack.file)).questions);
    lookup.set(config.id, questions);
  }
  subjects.push(subject);
}

async function exercisePaper(page, subject, paper) {
  await page.goto(`${base}/#/paper/${subject.subject_id}/${paper.paper_id}`);
  await page.getByRole('link', { name: 'Question paper (PDF)' }).waitFor();
  assert.equal(await page.getByRole('link', { name: 'Question paper (PDF)' }).getAttribute('href'), paper.full_paper_pdf_url);
  assert.equal(await page.getByRole('link', { name: 'Mark scheme (PDF)' }).getAttribute('href'), paper.full_mark_scheme_pdf_url);
}

async function loadImage(locator) {
  await locator.scrollIntoViewIfNeeded();
  const handle = await locator.elementHandle();
  await handle.waitForElementState('visible');
  await locator.page().waitForFunction(image => image.src.startsWith('blob:'), handle);
  await locator.evaluate(image => image.decode());
  assert.ok(await locator.evaluate(image => image.naturalWidth > 0 && image.src.startsWith('blob:')));
}

async function finishAndReview(page, expectedUnits, savedAnswer, expectedMax) {
  await page.locator('[data-finish]').first().click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  await page.getByRole('heading', { name: 'Mark your answers', exact: true }).waitFor();
  if (savedAnswer) await page.getByText(savedAnswer, { exact: true }).waitFor();
  await loadImage(page.locator('.markcard .ms img').first());
  const pickers = await page.locator('.markcard [data-markpick]').all();
  if (expectedUnits != null) assert.equal(pickers.length, expectedUnits);
  for (const picker of pickers) {
    if (await picker.locator('[data-pick="1"]').count()) await picker.locator('[data-pick="1"]').click();
    else await picker.locator('[data-pick-range]').fill('1');
  }
  await page.locator('[data-save-results]').click();
  await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
  assert.ok(await page.locator('.review-card').count());
  const result = await page.evaluate(async () => {
    const { getSession } = await import('/js/data/api.js');
    const id = decodeURIComponent(location.hash.split('/').at(-1));
    return getSession(id).result;
  });
  assert.equal(result.questions_marked, pickers.length);
  assert.equal(result.marks_awarded, pickers.length);
  if (expectedMax != null) assert.equal(result.max_marks, expectedMax);
  return pickers.length;
}

async function selectPaperFilter(page, paperId) {
  const advanced = page.locator('[data-section="fpop-more"]').first();
  if (!(await advanced.evaluate(details => details.open))) await advanced.locator('summary').click();
  await page.locator('[data-filter="paper"]:visible').first().selectOption(paperId);
}

async function findPracticeCard(page, card) {
  const next = page.getByRole('navigation', { name: 'Question results pages' })
    .getByRole('button', { name: 'Next', exact: true });
  while (!(await card.count()) && await next.count() && await next.isEnabled()) {
    await next.click();
  }
  await card.waitFor();
}

async function checkFollowOnIndividuals(page, questions) {
  for (const pid of Object.keys(reviewedH567.paper_units)) {
    await selectPaperFilter(page, pid);
    const units = questions.filter(question => question.paper_id === pid);
    const first = page.locator(`[data-card="${units[0].question_id}"]`);
    await first.waitFor();
    await loadImage(first.locator('.question-selected-part img'));
    await first.locator('[data-scheme]').click();
    await loadImage(first.locator('.ms img'));
    assert.equal(await first.locator('[data-markpick]').count(), 1);
    if (reviewedH567.reports[pid]) {
      await first.locator('[data-report]').click();
      await first.locator('[data-er-body] .er-sec__head').first().waitFor();
    }

    const dependent = units.find(unit => unit.depends_on_question_ids?.length);
    if (!dependent) continue;
    const group = page.locator('[data-group]').filter({
      has: page.locator(`textarea[data-answer="${dependent.question_id}"]`),
    });
    await findPracticeCard(page, group);
    const fields = await group.locator('textarea[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer));
    assert.ok(dependent.depends_on_question_ids.every(id => fields.includes(id)));
    assert.ok(await group.getByText('uses your answer to', { exact: false }).count());
    await group.locator('[data-scheme]').click();
    assert.equal(await group.locator('[data-markpick]').count(), fields.length);
    await loadImage(group.locator('.ms img').last());
  }
  const correctedPaper = 'OCR_H567_2021_NOVEMBER_02';
  if (reviewedH567.paper_units[correctedPaper]) {
    await selectPaperFilter(page, correctedPaper);
    const group = page.locator('[data-group]').filter({
      has: page.locator(`textarea[data-answer="${correctedPaper}_Q07_e_U01"]`),
    });
    await findPracticeCard(page, group);
    await group.getByText('Official OCR correction. Read ‘issues’ in place of ‘themes’ in this question.',
      { exact: true }).waitFor();
    await group.getByRole('link', { name: 'Official correction (PDF)', exact: true }).waitFor();
    assert.equal(await group.locator(`textarea[data-answer="${correctedPaper}_Q07_d_U01"]`).count(), 1);
    const independent = page.locator(`[data-card="${correctedPaper}_Q01_b_U01"]`);
    await selectPaperFilter(page, correctedPaper);
    await findPracticeCard(page, independent);
    await independent.getByText('This part refers to the study by Maguire et al. (2000).', { exact: true }).waitFor();
    assert.equal(await independent.locator('textarea[data-answer]').count(), 1);
  }
  if (specimens) {
    await selectPaperFilter(page, 'OCR_H567_SAMPLE_01');
    const ratio = page.locator('[data-card="OCR_H567_SAMPLE_01_Q28_b_U01"]');
    await findPracticeCard(page, ratio);
    await ratio.locator('[data-scheme]').click();
    await ratio.getByText('The published answer is 5:6.', { exact: false }).waitFor();
    const objectivity = page.locator('[data-card="OCR_H567_SAMPLE_01_Q32_b_U01"]');
    await findPracticeCard(page, objectivity);
    const resources = await objectivity.locator('[data-question-resources] img').all();
    assert.ok(resources.length >= 2);
    for (const resource of resources) await loadImage(resource);
    assert.equal(await objectivity.locator('textarea[data-answer]').count(), 1);
  }
  console.log(`H567 follow-on Individual Questions: ${Object.keys(reviewedH567.paper_units).length} papers, linked source and exact schemes passed`);
}

async function checkReviewedH567(page, subject, questions, archive) {
  const sid = subject.subject_id;
  const byId = new Map(questions.map(question => [question.question_id, question]));
  const paperIds = Object.keys(reviewedH567.paper_units);
  await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
  await page.locator('[data-reset-filters]').click();
  const advanced = page.locator('[data-section="fpop-more"]').first();
  if (followOn || specimens) await checkFollowOnIndividuals(page, questions);
  const linkedChecks = [
    ['2025_JUNE_01', '26', ['(a)', '(b)'], 'Question 26 (b)'],
    ['2024_JUNE_03', '3', ['(a)', '(b)'], 'Question 3 (a) and (b)'],
    ['2023_JUNE_02', '7', ['(e)', '(f)'], 'Question 7 (f)*'],
  ];
  for (const [suffix, number, labels, heading] of linkedChecks) {
    const pid = `OCR_H567_${suffix}`;
    if (!paperIds.includes(pid)) continue;
    if (!(await advanced.evaluate(details => details.open))) await advanced.locator('summary').click();
    await page.locator('[data-filter="paper"]:visible').first().selectOption(pid);
    const parts = questions.filter(q => q.paper_id === pid && q.question_number === number && labels.includes(q.part_label));
    const group = page.locator(`[data-group="LINKED_${parts[0].question_id}"]`);
    await group.waitFor();
    assert.deepEqual(await group.locator('textarea[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer)),
      parts.map(part => part.question_id));
    assert.ok(await group.getByText('uses your answer to', { exact: false }).count());
    await loadImage(group.locator('.qgroup__part img').first());
    await group.locator('[data-scheme]').click();
    assert.equal(await group.locator('[data-markpick]').count(), parts.length);
    await loadImage(group.locator('.ms img').last());
    await group.locator('[data-report]').click();
    const entry = reviewedH567.reports[pid];
    const report = read(path.join(staged, 'data/reports', entry.file));
    const section = report.sections.find(candidate => candidate.heading === heading);
    assert.ok(section.paras.length);
    await group.locator('[data-er-body] .er-sec__head').filter({ hasText: heading }).first().waitFor();
    await group.locator('[data-er-body]').getByText(section.paras[0].t, { exact: false }).first().waitFor();
    const independent = questions.find(q => q.paper_id === pid && q.question_number === number && !labels.includes(q.part_label));
    if (independent) {
      const card = page.locator(`[data-card="${independent.question_id}"]`);
      await card.waitFor();
      await card.locator('details.question-context summary').first().click();
      await loadImage(card.locator('details.question-context[open] img').first());
      assert.equal(await card.locator('textarea[data-answer]').count(), 1);
    }
  }

  const research2024 = 'OCR_H567_2024_JUNE_01';
  if (paperIds.includes(research2024)) {
    if (!(await advanced.evaluate(details => details.open))) await advanced.locator('summary').click();
    await page.locator('[data-filter="paper"]:visible').first().selectOption(research2024);
    const graph = page.locator(`[data-card="${research2024}_Q26_U01"]`);
    const chart = graph.locator('.question-selected-part img');
    await loadImage(chart);
    assert.ok(await chart.evaluate(image => image.naturalHeight > image.naturalWidth * 0.8));
    assert.equal(await graph.locator('textarea[data-answer]').count(), 1);
    const design = page.locator(`[data-card="${research2024}_Q20_U01"]`);
    await design.locator('[data-report]').click();
    const reportUrl = reviewedH567.reports[research2024].source_url;
    await design.locator(`[data-er-body] a[href="${reportUrl}#page=10"]`).first().waitFor();
    const part = page.locator(`[data-card="${research2024}_Q32_b_U01"]`);
    if (!(await part.count())) {
      await page.getByRole('navigation', { name: 'Question results pages' })
        .getByRole('button', { name: 'Next', exact: true }).click();
    }
    await part.locator('[data-scheme]').click();
    await loadImage(part.locator('.ms img'));
    console.log('OCR_H567_2024_JUNE_01: graph grid, isolated Q32(b) scheme, and Q20 exemplar link passed');
  }

  await page.goto(`${base}/#/practice?subject=${sid}&mode=timed_test`);
  await page.locator('[data-start-test]').click();
  await page.locator('[data-timer]').first().waitFor();
  assert.equal(await page.locator('.ms').count(), 0);
  const picked = await finishAndReview(page);
  assert.ok(picked > 1);
  console.log(`H567 Build a Test: self-marked and reviewed ${picked} scored parts`);

  for (const pid of paperIds) {
    const archived = archive.find(paper => paper.paper_id === pid);
    const { papers: [paper] } = read(path.join(staged, 'data/packs/ocrpsychology', `${pid}.json`));
    await exercisePaper(page, subject, archived);
    if (specimens) {
      assert.equal(paper.is_official_sample, true);
      await page.getByText('Official sample assessment', { exact: true }).first().waitFor();
    }
    if (pid.startsWith('OCR_H567_2021_NOVEMBER_')) {
      await page.getByText(paper.duration_note, { exact: true }).waitFor();
    }
    if (paper.coverage_status === 'partial') {
      assert.equal(await page.locator('[data-start="timed"]').count(), 0);
      assert.ok((await page.locator('.paper-qs').innerText()).includes(`${paper.available_marks} of ${paper.total_marks}`));
      console.log(`${pid}: ${paper.available_marks} verified marks with official PDF fallback`);
      continue;
    }
    await page.locator('[data-start="timed"]').click();
    let expectedIds = paper.question_ids;
    if (paper.choice_groups) {
      const dialog = page.getByRole('dialog');
      const inputs = dialog.locator('input[type=checkbox]');
      assert.equal(await inputs.count(), 4);
      await inputs.nth(1).check();
      await dialog.getByRole('button', { name: 'Continue', exact: true }).click();
      await dialog.getByText('Choose exactly 2 in choice 1.', { exact: true }).waitFor();
      await inputs.nth(3).check();
      await dialog.getByRole('button', { name: 'Continue', exact: true }).click();
      expectedIds = expectedIds.filter(id => !byId.get(id).route || ['B2', 'B4'].includes(byId.get(id).route));
    }
    await page.getByLabel('Time remaining').waitFor();
    assert.equal(await page.locator('.ms').count(), 0);
    const ids = await page.locator('textarea[data-answer]').evaluateAll(nodes => nodes.map(node => node.dataset.answer));
    assert.deepEqual(ids, expectedIds);
    assert.equal(ids.reduce((sum, id) => sum + byId.get(id).marks, 0), paper.total_marks);
    const prerequisite = ids.find(id => questions.some(question => question.depends_on_question_ids?.includes(id)));
    const answer = 'Acceptance test answer';
    await page.locator(`textarea[data-answer="${prerequisite || ids[0]}"]`).fill(answer);
    const marked = await finishAndReview(page, ids.length, answer, paper.total_marks);
    console.log(`${pid}: timed sitting, ${marked} scored parts, ${paper.total_marks} available marks, self-marking and review passed`);
  }

  for (const suffix of ['2024_JUNE_02', '2025_JUNE_02']) {
    const pid = `OCR_H567_${suffix}`;
    assert.ok(!questions.some(question => question.paper_id === pid && question.section === 'C'));
    await exercisePaper(page, subject, archive.find(paper => paper.paper_id === pid));
    assert.equal(await page.locator('[data-start="timed"]').count(), 0);
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    if (!registered) await page.route('**/data/**', async route => {
      const pathname = new URL(route.request().url()).pathname;
      const relative = pathname.replace(/^\//, '');
      if (!relative.startsWith('data/')) return route.continue();
      const stagedFile = path.join(staged, relative);
      if (relative === 'data/subjects.json') return route.fulfill({ json: subjects });
      if (relative === 'data/packs/index.json') return route.fulfill({ json: packIndex });
      if (relative === 'data/reports/index.json') return route.fulfill({ json: reportIndex });
      if (relative === 'data/curriculum/index.json') return route.fulfill({ json: { mappings: [] } });
      const aliases = /^data\/(papers|questions|specs)\/([^/]+)\.json$/.exec(relative);
      if (aliases) {
        const [, kind, id] = aliases;
        if (kind === 'papers') return route.fulfill({ json: archives.get(id) || [] });
        if (kind === 'questions') return route.fulfill({ json: [] });
        if (!existsSync(stagedFile)) return route.fulfill({ json: { subject_id: id, sections: [] } });
      }
      if (existsSync(stagedFile)) return route.fulfill({ path: stagedFile, contentType: 'application/json' });
      return route.continue();
    });
    await page.goto(base);
    await page.evaluate(async () => (await import('/js/data/demo.js')).enterDemoAccount());

    for (const subject of subjects) {
      const sid = subject.subject_id;
      const sample = archives.get(sid).find(paper => paper.is_official_sample);
      await exercisePaper(page, subject, sample);
      const questions = lookup.get(sid);
      if (!questions?.length) {
        console.log(`${sid} official specimen download path: PASS`);
        continue;
      }
      await page.evaluate(async ({ sid, points }) => {
        const api = await import('/js/data/api.js');
        await api.setEnrolled(sid, true);
        await api.setLearned([...new Set(points)], true);
      }, { sid, points: questions.flatMap(q => q.primary_spec_points) });

      if (reviewedH567 && subject.spec_code === 'H567') {
        await checkReviewedH567(page, subject, questions, archives.get(sid));
        continue;
      }

      await page.goto(`${base}/#/practice?subject=${sid}&mode=individual`);
      await page.locator('[data-reset-filters]').click();
      await loadImage(page.locator('.question-selected-part img').first());
      await page.locator('[data-scheme]').first().click();
      await loadImage(page.locator('.ms img').first());
      if (['H567', 'H580'].includes(subject.spec_code)) {
        const more = page.locator('[data-section="fpop-more"]').first();
        if (await more.count() && !(await more.evaluate(details => details.open))) {
          await more.locator('summary').click();
        }
        const psychology = subject.spec_code === 'H567';
        const paperId = `OCR_${subject.spec_code}_2025_JUNE_02`;
        const questionId = questions.find(q => q.paper_id === paperId &&
          q.question_number === '1' && (!psychology || q.part_label === '(a)')).question_id;
        await page.locator('[data-filter="paper"]').first().selectOption(paperId);
        const card = page.locator(`[data-card="${questionId}"]`);
        await card.locator('[data-report]').click();
        const report = read(path.join(staged, 'data/reports', reportIndex.papers[paperId].file));
        const section = report.sections.find(entry => entry.targets.some(target =>
          target.q === '1' && (!psychology || target.part === '(a)')));
        const expected = `${report.source_url}#page=${section.pages[0]}`;
        await card.locator(`[data-er-body] a[href="${expected}"]`).first().waitFor();
        const reportTitle = psychology ? 'Question 1 (a)' : 'Question 1';
        assert.ok(await card.getByText(reportTitle, { exact: true }).count());
        if (psychology) {
          const sibling = report.sections.find(entry => entry.targets.some(target =>
            target.q === '1' && target.part === '(b)'));
          const siblingLink = `${report.source_url}#page=${sibling.pages[0]}`;
          assert.notEqual(expected, siblingLink);
          assert.equal(await card.locator(`[data-er-body] a[href="${siblingLink}"]`).count(), 0);
        }
      }

      if (subject.spec_code === 'H569') {
        const group = await page.evaluate(async id => {
          const { getBundle } = await import('/js/data/content-repository.js');
          const bundle = await getBundle(id);
          const units = [...bundle.questionsById.values()].filter(q =>
            q.paper_id === 'OCR_H569_SAMPLE_01' && q.question_number === '26');
          return units.map(q => ({
            part: q.part_label,
            group: q.linked_group?.question_ids,
            fullContext: Boolean(q.context.full_question_image_url),
          }));
        }, sid);
        assert.equal(group.length, 3);
        assert.equal(group[0].group, undefined);
        assert.deepEqual(group[1].group, group[2].group);
        assert.equal(group[1].group.length, 2);
        assert.ok(group.every(unit => unit.fullContext));
      }

      await page.goto(`${base}/#/practice?subject=${sid}&mode=timed_test`);
      await page.locator('[data-start-test]').click();
      await page.locator('[data-timer]').first().waitFor();
      assert.equal(await page.locator('.ms').count(), 0);
      await page.locator('[data-finish]').first().click();
      await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
      await page.getByRole('heading', { name: 'Mark your answers', exact: true }).waitFor();
      await loadImage(page.locator('.markcard .ms img').first());
      for (const picker of await page.locator('.markcard [data-markpick]').all()) {
        if (await picker.locator('[data-pick="0"]').count()) await picker.locator('[data-pick="0"]').click();
        else await picker.locator('[data-pick-range]').fill('0');
      }
      await page.locator('[data-save-results]').click();
      await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
      assert.ok(await page.locator('.review-card').count());

      const candidate = archives.get(sid).find(paper =>
        questions.some(q => q.paper_id === paper.paper_id && q.route_title));
      if (candidate) {
        await exercisePaper(page, subject, candidate);
        await page.getByRole('button', { name: 'Sit untimed', exact: true }).click();
        const choice = page.getByRole('dialog');
        const choiceCount = sid.endsWith('H567') ? 2 : 1;
        const inputs = choice.locator('input:is([type=radio],[type=checkbox])');
        for (let index = 0; index < choiceCount; index++) await inputs.nth(index).check();
        await choice.getByRole('button', { name: 'Continue', exact: true }).click();
        await page.locator('textarea[data-answer]').first().waitFor();
        const ids = await page.locator('textarea[data-answer]').evaluateAll(fields => fields.map(field => field.dataset.answer));
        const selected = questions.filter(q => ids.includes(q.question_id));
        assert.ok(ids.length > 1);
        assert.equal(selected.reduce((sum, q) => sum + q.marks, 0), candidate.total_marks);
        assert.equal(new Set(selected.map(q => q.route_title).filter(Boolean)).size, choiceCount);
      }
      console.log(`${sid}: individual source + scheme, Build a Test marking + review, optional paper sitting: PASS`);
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
