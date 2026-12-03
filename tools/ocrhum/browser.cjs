// Serve the worktree with tools/serve.mjs. Set OCR_REGISTERED=1 to use the registered runtime.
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
const runtimePacks = registered ? read(path.join(root, 'data/packs/index.json')).packs : null;
const selected = Object.entries(qualifications).filter(([code]) => !codes.length || codes.includes(code));
const archives = new Map();
const packIndex = { packs: [] };
const reportIndex = { papers: {} };
const subjects = [];
const lookup = new Map();

for (const [code, config] of selected) {
  const dir = path.join(root, 'data/imports', config.slug);
  const accepted = path.join(staged, 'data/imports', config.slug);
  const subject = read(path.join(dir, 'subject.json'));
  archives.set(config.id, read(path.join(dir, 'archive-fragment.json')));
  const candidate = path.join(staged, 'h567-candidate-index.json');
  const index = code === 'H567' && existsSync(candidate) ? candidate : path.join(accepted, 'pack-index-fragment.json');
  const packs = registered
    ? runtimePacks.filter(pack => pack.subject_id === config.id && pack.enabled !== false)
    : existsSync(index) ? read(index).packs.map(({ enabled, ...pack }) => pack) : [];
  if (packs.length) {
    packIndex.packs.push(...packs);
    const reportPath = path.join(accepted, 'report-index-fragment.json');
    const reports = existsSync(reportPath) ? read(reportPath).papers : {};
    Object.assign(reportIndex.papers, reports);
    subject.practice_modes = ['picker', 'timed_test'];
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
  await locator.evaluate(async image => {
    const deadline = Date.now() + 10000;
    while (!(image.complete && image.naturalWidth && image.src.startsWith('blob:'))) {
      if (Date.now() >= deadline) throw new Error('Source crop did not finish loading');
      await new Promise(resolve => setTimeout(resolve, 75));
    }
  });
  assert.ok(await locator.evaluate(image => image.naturalWidth > 0 && image.src.startsWith('blob:')));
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
      if (relative.startsWith('data/reports/ocrpsychology/')) {
        const candidateFile = path.join(staged, 'data/imports/ocrpsychology/reports', path.basename(relative));
        if (existsSync(candidateFile)) return route.fulfill({ path: candidateFile, contentType: 'application/json' });
      }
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
        const livePaper = archives.get(sid).find(paper => paper.examiner_report_url);
        await exercisePaper(page, subject, livePaper);
        assert.equal(await page.getByRole('link', { name: /examiner.*report/i }).first().getAttribute('href'), livePaper.examiner_report_url);
        assert.equal(await page.getByRole('button', { name: /^Sit/ }).count(), 0);
        console.log(`${sid} publisher archive and reports available, written Practice gated: PASS`);
        continue;
      }
      await page.evaluate(async ({ sid, points }) => {
        const api = await import('/js/data/api.js');
        await api.setEnrolled(sid, true);
        await api.setLearned([...new Set(points)], true);
      }, { sid, points: questions.flatMap(q => q.primary_spec_points) });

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
