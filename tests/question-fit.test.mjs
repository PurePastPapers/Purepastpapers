// Real runner layouts with synthetic bank data. The same tariff must produce the
// same placement regardless of prompt height or how the session was started.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { answerSpace, initialInkHeight } from '../js/ui/answer-space.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {}
const subject = 'ANSWER_SPACE_QA';
const paper = 'ANSWER_SPACE_PAPER';
const marks = [1, 2, 3, 5, 5, 6, 7];
const questions = marks.map((max, index) => ({
  question_id: `q${index}`, subject_id: subject, paper_id: paper,
  parent_question_id: `parent${index}`, question_number: index + 1,
  source_type: 'real_past_paper', marks: max, primary_spec_points: ['point'],
  content: { question_html: index === 4 ? '<p>Work from this description.</p>'.repeat(28) : '<p>Give your answer.</p>', mark_scheme_html: '<p>Scheme</p>' },
}));
const data = new Map([
  ['/data/subjects.json', [{ subject_id: subject, subject: 'Practice QA', level: 'A-Level', board: 'Test' }]],
  ['/data/packs/index.json', { packs: [] }],
  ['/data/reports/index.json', { papers: {} }],
  [`/data/questions/${subject}.json`, questions],
  [`/data/papers/${subject}.json`, [{ paper_id: paper, subject_id: subject, paper_type: 'real_past_paper',
     title: 'Synthetic paper', question_ids: questions.map(q => q.question_id), total_marks: 29 }]],
  [`/data/specs/${subject}.json`, { subject_id: subject, sections: [{ id: 'section', topics: [{ id: 'topic', points: [{ id: 'point', code: '1', title: 'Practice' }] }] }] }],
]);

test('answer-space boundaries are based on the scored part and keep a safe fallback', () => {
  assert.deepEqual([0, 1, 2, 3, 6, 7, 20, null].map(answerSpace),
    ['standard', 'short', 'short', 'standard', 'standard', 'extended', 'extended', 'standard']);
  assert.ok(initialInkHeight('short') < initialInkHeight('standard'));
  assert.ok(initialInkHeight('standard') < initialInkHeight('extended'));
  assert.equal(initialInkHeight(undefined), undefined);
});

test('past papers and built tests put short answers on the right only on wide screens', {
  skip: !chromium && 'Playwright is not installed', timeout: 60_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage({ viewport: { width: 1365, height: 900 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== base) return route.abort();
    if (url.pathname === '/data/cache-manifest.json') return route.fulfill({ status: 404 });
    if (data.has(url.pathname)) return route.fulfill({ json: data.get(url.pathname) });
    return route.continue();
  });
  await page.goto(base);
  await page.evaluate(async () => { await (await import('/js/data/demo.js')).enterDemoAccount(); });
  for (const kind of ['full_paper', 'custom_test']) {
    await page.evaluate(async ({ subject, paper, kind, ids }) => {
      const { createSession } = await import('/js/data/sessions.js');
      const api = await import('/js/data/api.js');
      const session = createSession({ kind, subject_id: subject, title: 'Answer space QA', paper_id: paper, question_ids: ids, mark_mode: 'end' });
      await api.saveSession(session, { silent: true });
      location.hash = '#/session/' + session.session_id;
    }, { subject, paper, kind, ids: questions.map(q => q.question_id) });
    const grids = page.locator('.runner__list .runner__grid[data-answer-space]');
    await grids.nth(6).waitFor();
    const sizes = async () => grids.evaluateAll(nodes => nodes.map(node => {
      const prompt = node.querySelector('.qview').getBoundingClientRect();
      const answer = node.querySelector('.answer-card').getBoundingClientRect();
      return { space: node.dataset.answerSpace, right: answer.left >= prompt.right - 2, below: answer.top >= prompt.bottom - 2,
        height: node.querySelector('textarea').getBoundingClientRect().height };
    }));
    const wide = await sizes();
    assert.deepEqual(wide.map(row => row.space), ['short', 'short', 'standard', 'standard', 'standard', 'standard', 'extended']);
    assert.deepEqual(wide.map(row => row.right), [true, true, false, false, false, false, false]);
    assert.ok(wide.slice(2).every(row => row.below));
    assert.equal(wide[3].height, wide[4].height, 'two 5-mark questions get the same space');
    assert.ok(wide[6].height > wide[5].height);
    await page.setViewportSize({ width: 390, height: 844 });
    assert.ok((await sizes()).every(row => row.below));
    await page.setViewportSize({ width: 1365, height: 900 });
  }
  assert.deepEqual(errors, []);
});
