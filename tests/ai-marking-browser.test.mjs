import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';
import { startTestServer } from './helpers/server.mjs';

const engine = process.env.PPP_AI_BROWSER === 'webkit' ? 'webkit' : 'chromium';
let browserType;
try { browserType = createRequire(import.meta.url)('playwright')[engine]; } catch { /* skipped below */ }
const launch = () => browserType.launch(engine === 'chromium' ? { executablePath: process.env.PPP_TEST_CHROMIUM } : {});

const subject = 'EDX_ALEVEL_MATH_9MA0';
const paper = 'EDX_9MA0_2025_JUNE_32';
const speed = paper + '_Q01_U01';
const vector = paper + '_Q04_U01';
const selfMarked = paper + '_Q02_U01';
const asPaper = 'EDX_8MA0_2021_NOVEMBER_21';
const asQuestion = asPaper + '_Q03_U03';

async function mockAccount(page, paperId = paper, subjectId = subject, slug = 'maths', {
  failFirstCatalogue = false, failFirstQuestionId = null, failAsNetwork = false, scoreDelay = 150,
  denyAi = false, guest = false, initialProgress = { enrolled_subjects: [subjectId] }, otherPacks = [],
} = {}) {
  const pack = JSON.parse(readFileSync(new URL(`../data/packs/${slug}/${paperId}.json`, import.meta.url)));
  const questionMarks = Object.fromEntries(pack.questions.map(question => [question.question_id, question.marks]));
  await page.addInitScript(() => {
    localStorage.setItem('ppp:welcome-seen', '1');
    window.aiFixtureCalls = [];
    window.aiFixturePeak = 0;
  });
  await page.route('**/data/packs/index.json', route => route.fulfill({
    json: { packs: [{ file: slug + '/' + paperId + '.json', subject_id: subjectId }, ...otherPacks] },
  }));
  await page.route('**/js/vendor/supabase/supabase-js-*.mjs', route => route.fulfill({
    contentType: 'application/javascript',
    body: `
      const user = { id: 'ai-qa', email: 'synthetic@reachfree.co.uk', email_confirmed_at: '2026-11-30', user_metadata: { privacy_version: '${PRIVACY_POLICY_VERSION}' } };
      let progress = JSON.parse(sessionStorage.getItem('fixture-cloud-progress')) || ${JSON.stringify(initialProgress)};
      let stamp = '2026-11-30T10:00:00Z';
      let activeScores = 0;
      let failNextCatalogue = ${failFirstCatalogue};
      let failedFirstQuestion = false;
      export function createClient() {
        return {
          auth: {
            async getSession() { return { data: { session: ${guest} ? null : { user } } }; },
            async getUser() { return { data: { user: ${guest} ? null : user } }; },
            onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; },
          },
          from(table) {
            let update;
            const query = {
              select() { return query; },
              eq() { return query; },
              order() { return query; },
              limit() { return query; },
              abortSignal() { return query; },
              upsert() { return query; },
              update(value) { update = value; return query; },
              async maybeSingle() { return { data: { progress, updated_at: stamp } }; },
              then(resolve) {
                if (update) { progress = update.progress; stamp = update.updated_at; sessionStorage.setItem('fixture-cloud-progress', JSON.stringify(progress)); }
                return Promise.resolve({ data: update ? [{ user_id: user.id }] : [] }).then(resolve);
              },
            };
            return query;
          },
          async rpc() { return { data: false }; },
          functions: {
            async invoke(name, { body }) {
              if (name !== 'ai-marking') return { data: {} };
              window.aiFixtureCalls.push(body);
              if (body.action === 'catalogue' && (failNextCatalogue || window.failNextCatalogue)) {
                failNextCatalogue = false;
                window.failNextCatalogue = false;
                return { error: { context: new Response(JSON.stringify({ status: 'unavailable' }), { status: 503 }) } };
              }
              if (body.action === 'catalogue' && ${denyAi}) return { data: { status: 'unavailable' } };
              if (body.action === 'catalogue') return { data: {
                status: 'available', privacyUrl: '/privacy/',
                qualifications: ${JSON.stringify([...new Set(pack.questions.map(question => question.qualification_code))])},
                questions: [{ id: '${vector}', requiresAnswerImage: false }],
              } };
              window.aiFixturePeak = Math.max(window.aiFixturePeak, ++activeScores);
              if (window.holdAiScores) {
                await new Promise(resolve => (window.releaseAiScores ||= []).push(resolve));
              }
              await new Promise(resolve => setTimeout(resolve, ${scoreDelay}));
              activeScores--;
              if (!failedFirstQuestion && body.questionId === ${JSON.stringify(failFirstQuestionId)}) {
                failedFirstQuestion = true;
                return ${failAsNetwork} ? { error: {} } : { data: { status: 'failed' } };
              }
              if (body.answerText === 'Synthetic answer with an unavailable mark scheme') return { data: { status: 'unavailable' } };
              if (body.questionId.startsWith('EDX_9HI0_')) return { data: {
                status: 'marked', marks: 12, maxMarks: 20, band: { label: 'Level 3', min: 9, max: 12 },
                points: [{ id: 'strength-0', awarded: 1, feedback: 'Relevant comparison of the sources.' },
                         { id: 'improvement-0', awarded: 0, feedback: 'Evaluate the second interpretation more directly.' }],
              } };
              const maxMarks = ${JSON.stringify(questionMarks)}[body.questionId];
              return { data: { status: 'marked', marks: maxMarks, maxMarks, points: [] } };
            },
          },
        };
      }`,
  }));
}

async function writeWithPen(container) {
  const canvas = container.locator('.ink-editor__canvas');
  await canvas.evaluate(element => {
    const bounds = element.getBoundingClientRect();
    // Synthetic pen events do not have native pointer capture.
    element.setPointerCapture = () => {};
    for (const [type, offset] of [['pointerdown', 0], ['pointermove', 35], ['pointerup', 55]]) {
      element.dispatchEvent(new PointerEvent(type, {
        bubbles: true, pointerType: 'pen', pointerId: 10, button: 0,
        buttons: type === 'pointerup' ? 0 : 1, pressure: 0.7,
        clientX: bounds.left + 30 + offset, clientY: bounds.top + 25,
      }));
    }
  });
}

const reviewedEvidenceFixtures = [
  ['2021 Trilogy Chemistry restored nitrogen-dioxide table', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2021_NOVEMBER_C2F', '_Q02_4',
    '(35 + 37 + 37 + 34 + 37) ÷ 5 = 36 arbitrary units.', 'picker'],
  ['2021 Trilogy Chemistry isolated catalyst prompt', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2021_NOVEMBER_C2H', '_Q06_2',
    'A catalyst provides an alternative reaction pathway with a lower activation energy.', 'picker', 'Higher'],
  ['2020 Trilogy restored leaf-results table', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2020_NOVEMBER_B1F', '_Q03_4',
    '0.15 ÷ 24 = 0.00625 g per hour.', 'picker'],
  ['2020 Trilogy restored reaction-time comparison', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2020_NOVEMBER_B2H', '_Q02_5',
    'The tennis players had a shorter mean reaction time, 0.30 seconds compared with 0.40 seconds.', 'picker', 'Higher'],
  ['2021 Trilogy restored allele definitions', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2021_NOVEMBER_B2F', '_Q01_5',
    'The genotype is tt.', 'picker'],
  ['2021 Trilogy restored reaction-time table', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2021_NOVEMBER_B2H', '_Q05_4',
    'Exclude pair 8. The other results add to 0.210 s, which divided by seven is 0.030 s.', 'picker', 'Higher'],
  ['Environmental Science isolated conservation table', 'aqaalenvsci', 'AQA_ALEVEL_ENVSCI_7447', 'AQA_7447_2025_JUNE_02', '_Q04_1',
    'D is critically endangered and most at risk of extinction. Fragmentation isolates its populations and restricts gene flow. It is endemic, so loss in this area would mean global extinction.', 'picker'],
  ['AQA Level 2 Further Maths complete coordinate scheme', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2025_JUNE_01', '_Q10_P13',
    'The gradient of QR is −2, so the gradient of PQ is 1/2. (12 − a)/3 = 1/2, hence a = 10.5.', 'picker'],
  ['AQA Level 2 Further Maths isolated expansion', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2022_JUNE_02', '_Q19_P22',
    '(3x + 4)(2x − 3) = 6x² − x − 12, so the product is 30x³ − 17x² − 58x + 24.', 'picker'],
  ['AQA Level 2 Further Maths complete elimination scheme', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2022_JUNE_02', '_Q17_P20',
    'Eliminate a to get 15b − 13c = 21 and 5b − 7c = −1. Subtract the first equation from three times the second to get c = 3. Then b = 4 and a = −2.', 'picker'],
  ['Statistics restored three-method conditional probability scheme', 'aqagcsestats', 'AQA_GCSE_STATS_8382', 'AQA_8382_2025_JUNE_2H', '_Q15_P44',
    'P(A ∩ B) = (2/5) P(B) = (1/4) P(A), so P(A) = (8/5) P(B).', 'picker', 'Higher'],
  ['Statistics repaired specimen ratio with printed table', 'aqagcsestats', 'AQA_GCSE_STATS_8382', 'AQA_8382_SAMPLE_1F', '_Q02_P05',
    'There are 20 cakes. Rocco missed the five vanilla cakes when calculating the total.', 'picker'],
  ['Statistics isolated two-series comparison scheme', 'aqagcsestats', 'AQA_GCSE_STATS_8382', 'AQA_8382_2020_NOVEMBER_2H', '_Q07_P22',
    '360 − 208 − 86 = 66 degrees. 312 × 66 ÷ 208 = 99 teapots, so William made more than 95 in 2019.', 'picker', 'Higher'],
  ['Statistics isolated specimen probability scheme', 'aqagcsestats', 'AQA_GCSE_STATS_8382', 'AQA_8382_SAMPLE_1F', '_Q12_P44',
    '1/36', 'picker'],
  ['2022 Trilogy repaired bean results', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2022_JUNE_B2F', '_Q02_9',
    'Bean plants were shorter in the acid soil.', 'picker'],
  ['2023 Trilogy printed bar chart', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2023_JUNE_B1F', '_Q06_6',
    'Smokers had babies with lower birth mass. Across the categories, higher BMI was associated with higher birth mass.', 'picker'],
  ['2022 Trilogy restored word equation', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2022_JUNE_C1F', '_Q02_2',
    'Sodium chloride.', 'picker'],
  ['2022 Trilogy restored calculation rubric', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2022_JUNE_C1F', '_Q02_3',
    '3.65 + 4.00 − 1.80 = 5.85 g.', 'picker'],
  ['AQA Level 2 Further Maths restored matrix options', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2023_JUNE_01', '_Q03_P04',
    'The matrix is [[0, -1], [-1, 0]].', 'picker'],
  ['AQA Level 2 Further Maths cuboid proof', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2023_JUNE_02', '_Q09_P11',
    'Four edges of each length gives 24x + 8y = 300. Then 2y = 75 − 6x, so y = (75 − 6x)/2.', 'picker'],
  ['AQA Level 2 Further Maths sequence', 'aqagcsefmath', 'AQA_GCSE_FMATH_8365', 'AQA_8365_2025_JUNE_02', '_Q10_P11',
    'The second difference is 8, so a = 4. The first term is −1, so b = −5 and the nth term is 4n² − 5.', 'picker'],
  ['AQA Further Maths vector', 'aqaalfmath', 'AQA_ALEVEL_FMATH_7367', 'AQA_7367_2024_JUNE_02', '_Q08_U01',
    'Use anti-commutativity and distribute to get the column vector (16, 8, −18).'],
  ['archive Synergy Paper 1F repaired stem', 'aqasynergy', 'AQA_GCSE_COMBSCI_8465', 'AQA_8465_2024_JUNE_1F', '_Q05_7',
    '450 milliseconds divided by 1000 is 0.45 seconds.'],
  ['archive Synergy repaired collision stem', 'aqasynergy', 'AQA_GCSE_COMBSCI_8465', 'AQA_8465_2024_JUNE_3F', '_Q03_3',
    'Kinetic energy = 0.5 × 60 × 3² = 270 J.'],
  ['archive Biology corrected shared stem', 'aqagcsebio', 'AQA_GCSE_BIOL_8461', 'AQA_8461_2023_JUNE_1F', '_Q02_8',
    'The immune response produces antibodies.'],
  ['archive Biology repaired investigation', 'aqagcsebio', 'AQA_GCSE_BIOL_8461', 'AQA_8461_2023_JUNE_1F', '_Q01_9',
    'Test several additional salt concentrations.'],
  ['archive Biology one-box', 'aqagcsebio', 'AQA_GCSE_BIOL_8461', 'AQA_8461_2023_JUNE_1F', '_Q01_8',
    'The membrane lets some particles cross it.'],
  ['archive Biology', 'aqagcsebio', 'AQA_GCSE_BIOL_8461', 'AQA_8461_2022_JUNE_1F', '_Q07_9',
    'Water moves out of the potato cells by osmosis because the solution outside the cells is more concentrated.'],
  ['archive Chemistry', 'aqagcsechem', 'AQA_GCSE_CHEM_8462', 'AQA_8462_2022_JUNE_2F', '_Q10_2',
    'Mass equals density times volume, so the carton has a mass of 0.40 times 40, or 16 g.'],
  ['archive Synergy', 'aqasynergy', 'AQA_GCSE_COMBSCI_8465', 'AQA_8465_2023_JUNE_4F', '_Q03_6',
    'Power equals voltage times current. 3.0 × 0.25 = 0.75 W.'],
  ['Synergy', 'aqasynergy', 'AQA_GCSE_COMBSCI_8465', 'AQA_8465_2025_JUNE_3F', '_Q09_2',
    'Carbon is oxidised because it gains oxygen.'],
  ['Chemistry', 'aqagcsechem', 'AQA_GCSE_CHEM_8462', 'AQA_8462_2024_JUNE_1F', '_Q03_6',
    '25 cm³ is 0.025 dm³, so 6.75 g divided by 0.025 dm³ is 270 g/dm³.'],
  ['Trilogy', 'aqatrilogy', 'AQA_GCSE_COMBSCI_8464', 'AQA_8464_2024_JUNE_B1F', '_Q06_2',
    "Heat the drink with Benedict’s solution. A brick-red colour is a positive result."],
];

for (const [label, bank, subjectId, paperId, suffix, syntheticAnswer, practiceMode = 'individual', tier = 'Foundation'] of reviewedEvidenceFixtures) {
  test(`reviewed ${label} uses the same part and cap in Individual Questions and Build a Test`, {
    skip: browserType ? false : 'Playwright is not installed',
    timeout: 60_000,
  }, async () => {
    const { server, base } = await startTestServer();
    let browser;
    try {
      const questionId = paperId + suffix;
      const pack = JSON.parse(readFileSync(new URL(
        '../data/packs/' + bank + '/' + paperId + '.json', import.meta.url)));
      const question = pack.questions.find(item => item.question_id === questionId);
      const pageUrl = base + '/#/practice?subject=' + subjectId + '&mode=' + practiceMode;
      const max = question.marks;
      browser = await launch();
      const page = await browser.newPage();
      await mockAccount(page, paperId, subjectId, bank, {
        initialProgress: { enrolled_subjects: [subjectId], preferences: { tiers: { [subjectId]: tier } } },
      });
      await page.route('**/data/packs/' + bank + '/' + paperId + '.json', route => route.fulfill({
        json: { ...pack, questions: [question] },
      }));
      await page.goto(pageUrl);
      const card = page.locator('[data-card="' + questionId + '"]');
      await card.waitFor();
      const answer = card.locator('textarea[data-answer]');
      if (!(await answer.isVisible())) await card.locator('[data-open]').click();
      await answer.fill(syntheticAnswer);
      await card.getByRole('button', { name: 'Mark with AI', exact: true }).click();
      await card.getByText(`Suggested mark: ${max} out of ${max}`).waitFor();
      await card.getByRole('button', { name: `Use ${max}/${max}`, exact: true }).click();
      await card.getByText(`Saved ${max} out of ${max}`).waitFor();

      await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
      await page.getByRole('button', { name: 'Start test', exact: true }).click();
      await page.locator('textarea[data-answer="' + questionId + '"]').fill(syntheticAnswer);
      await page.locator('.runner__bar [data-finish]').click();
      await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
      const batch = page.getByRole('region', { name: 'AI marking for this attempt' });
      await batch.getByRole('button', { name: 'AI mark all eligible answers' }).click();
      await batch.getByText(`Suggested total: ${max} out of ${max}`).waitFor();
      await batch.getByRole('button', { name: 'Use these marks' }).click();
      await page.getByRole('button', { name: 'Save results' }).click();
      await page.getByRole('heading', { name: `${max} / ${max}`, exact: true }).waitFor();
      assert.deepEqual(await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score')
        .map(call => call.questionId)), [questionId, questionId]);
    } finally {
      await browser?.close();
      server.kill();
    }
  });
}

test('AI marking is available before the scheme in Practice and reviews test answers in order', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1194, height: 834 }, hasTouch: true, isMobile: true });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await mockAccount(page, paper, subject, 'maths', { failFirstCatalogue: true });
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator(`[data-card="${vector}"]`);
    await card.waitFor();
    const answer = card.locator('textarea[data-answer]');
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    await card.getByRole('button', { name: 'Retry availability check' }).click();
    assert.equal(await card.getByRole('link', { name: 'AI marking privacy notice' }).isVisible(), true);
    const mark = card.getByRole('button', { name: 'Mark with AI', exact: true });
    await mark.waitFor();
    assert.equal(await mark.isDisabled(), true);
    assert.equal(await card.getByRole('button', { name: 'Show mark scheme' }).isVisible(), true);
    assert.deepEqual(await page.evaluate(() => window.aiFixtureCalls.map(call => call.action)), ['catalogue', 'catalogue']);
    await answer.fill('(a) 32i − 16j. (b) 16√5 m.');
    await mark.click();
    assert.equal(await page.getByRole('dialog', { name: 'About AI marking' }).count(), 0);
    await card.getByText(/Suggested mark: 3 out of 3/).waitFor();
    await card.getByRole('button', { name: 'Use 3/3', exact: true }).click();
    await card.getByText(/Saved 3 out of 3/).waitFor();

    for (const kind of ['custom_test', 'full_paper']) {
      await page.setViewportSize(kind === 'custom_test' ? { width: 1280, height: 960 } : { width: 390, height: 844 });
      const id = await page.evaluate(async ({ kind, subject, paper, speed, vector, selfMarked }) => {
        window.aiFixtureCalls.length = 0;
        window.failNextCatalogue = true;
        const { createSession } = await import('/js/data/sessions.js');
        const api = await import('/js/data/api.js');
        const session = createSession({
          kind, subject_id: subject, title: 'Synthetic AI marking attempt', paper_id: paper,
          question_ids: [speed, selfMarked, vector], mark_mode: 'end', timer: 'off',
        });
        session.answers = { [speed]: '23 m/s', [selfMarked]: 'Checked manually', [vector]: '(a) 32i − 16j. (b) 16√5 m.' };
        session.marks[selfMarked] = 1;
        await api.saveSession(session, { silent: true });
        location.hash = '#/session/' + session.session_id;
        return session.session_id;
      }, { kind, subject, paper, speed, vector, selfMarked });
      await page.locator('.runner__bar [data-finish]').click();
      await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
      const batch = page.getByRole('region', { name: 'AI marking for this attempt' });
      await page.getByRole('button', { name: 'Retry availability check' }).first().click();
      await batch.waitFor();
      assert.equal(await batch.getByRole('link', { name: 'AI marking privacy notice' }).isVisible(), true);
      await batch.getByText('2 answers ready for AI marking.').waitFor();
      await batch.getByText('1 already marked', { exact: true }).waitFor();
      const markAll = batch.getByRole('button', { name: 'AI mark all eligible answers' });
      assert.equal(await markAll.evaluate(button => button.classList.contains('btn--primary')), true);
      assert.equal(await batch.evaluate(panel => panel.previousElementSibling.matches('.mark-head')), true);
      await markAll.click();
      assert.equal(await page.getByRole('dialog', { name: 'About AI marking' }).count(), 0);
      await batch.getByText(/Partial suggested total: 5 out of 5/).waitFor();
      assert.equal(await batch.locator('[data-ai-batch-item]').count(), 2);
      assert.deepEqual((await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score').map(call => call.questionId))).sort(), [speed, vector].sort());
      const before = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id).marks, id);
      assert.deepEqual(before, { [selfMarked]: 1 });
      await batch.getByRole('button', { name: 'Use these marks' }).click();
      await batch.getByText('Added 2 suggested marks to this attempt.').waitFor();
      await page.getByRole('button', { name: 'Save results' }).click();
      await page.waitForFunction(async id => (await import('/js/data/api.js')).getSession(id)?.status === 'completed', id);
      const saved = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id), id);
      assert.deepEqual(saved.marks, { [selfMarked]: 1, [speed]: 2, [vector]: 3 });
      assert.deepEqual(saved.mark_provenance, { [speed]: 'ai-suggested', [vector]: 'ai-suggested' });
      assert.equal(saved.result.marks_awarded, 6);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), true);
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('the combined Edexcel Q12 offers AI marking for the whole question before the scheme', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    const paperId = 'EDX_9MA0_2019_JUNE_01';
    const questionId = `${paperId}_Q12_U01`;
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1280, height: 960 } });
    await mockAccount(page, paperId);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator(`[data-card="${questionId}"]`);
    await card.waitFor();
    const answer = card.locator('textarea[data-answer]');
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    const mark = card.getByRole('button', { name: 'Mark with AI', exact: true });
    await mark.waitFor();
    assert.equal(await mark.isDisabled(), true);
    await answer.fill('Synthetic multipart working for the interface regression.');
    await mark.click();
    await card.getByText(/Suggested mark: 10 out of 10/).waitFor();
    assert.deepEqual(await page.evaluate(() => window.aiFixtureCalls
      .filter(call => call.action === 'score').map(call => call.questionId)), [questionId]);
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('Build a Test marks typed and Pencil answers together and explains which parts need self-marking', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1194, height: 834 }, hasTouch: true, isMobile: true });
    await mockAccount(page);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    await page.getByRole('tab', { name: 'Build a test' }).click();
    await page.locator('[data-minutes="90"]').click();
    await page.getByRole('button', { name: 'Start test', exact: true }).click();
    await page.locator('.runner__bar [data-finish]').waitFor();
    const id = new URL(page.url()).hash.split('/').at(-1);
    const areas = page.locator('.runner textarea[data-answer]');
    const ids = await areas.evaluateAll(elements => elements.map(area => area.dataset.answer));
    assert.ok(ids.length >= 8, 'the test can exercise a queue longer than the old quota');
    const { questions } = JSON.parse(readFileSync(new URL(`../data/packs/maths/${paper}.json`, import.meta.url)));
    const eligible = new Set(questions.filter(aiMarkingCandidate).map(question => question.question_id));
    const supportedIds = ids.filter(id => eligible.has(id));
    const unsupportedIds = ids.filter(id => !eligible.has(id));
    assert.ok(supportedIds.length > 6);
    const inkId = supportedIds.at(-1);
    const typedIds = supportedIds.slice(0, -1);
    for (const [index, questionId] of typedIds.entries()) {
      await page.locator(`textarea[data-answer="${questionId}"]`).fill(
        index ? `Synthetic test answer ${index}` : 'Synthetic answer with an unavailable mark scheme',
      );
    }
    for (const id of unsupportedIds) {
      await page.locator(`textarea[data-answer="${id}"]`).fill('Synthetic answer requiring manual marking');
    }
    const ink = page.locator(`[data-session-ink="${inkId}"]`);
    await ink.getByRole('button', { name: 'Write with Pencil' }).click();
    await writeWithPen(ink);
    await ink.getByText('Saved on this device', { exact: true }).waitFor();
    await page.locator('.runner__bar [data-finish]').click();
    await page.waitForFunction(() => window.aiFixtureCalls.some(call => call.action === 'catalogue'));
    assert.equal(await page.evaluate(() => window.aiFixtureCalls.some(call => call.action === 'score')), false);
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const batch = page.getByRole('region', { name: 'AI marking for this attempt' });
    await batch.getByText(`${typedIds.length + 1} answers ready for AI marking.`).waitFor();
    if (unsupportedIds.length) await batch.getByText(`${unsupportedIds.length} unsupported`).waitFor();
    await batch.getByRole('button', { name: 'AI mark all eligible answers' }).click();
    await batch.getByText(`Checked ${typedIds.length + 1} of ${typedIds.length + 1} answers.`, { exact: false }).waitFor();
    const scores = await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score'));
    assert.deepEqual(scores.map(call => call.questionId).sort(), [...typedIds, inkId].sort());
    assert.equal(await page.evaluate(() => window.aiFixturePeak), 6, 'scoring overlaps within the six-request limit');
    const handwritten = scores.find(call => call.questionId === inkId);
    assert.match(handwritten.image.dataUrl, /^data:image\/jpeg;base64,/);
    assert.equal(Object.hasOwn(handwritten, 'answerText'), false);
    assert.equal(await batch.locator('[data-ai-batch-item]').count(), typedIds.length);
    await batch.locator('[data-ai-batch-notes] summary').click();
    await batch.getByText('AI marking is not available for this question or account.', { exact: false }).waitFor();
    await batch.getByText(/Partial suggested total:/).waitFor();
    await batch.getByRole('button', { name: 'Use these marks' }).click();
    await batch.getByText(`Added ${typedIds.length} suggested marks to this attempt.`).waitFor();
    for (const id of [typedIds[0], ...unsupportedIds]) {
      await page.locator(`[data-markbox="${id}"]`).locator('[data-pick="0"], [data-nudge="-1"]').click();
    }
    await page.getByRole('button', { name: 'Save results' }).click();
    await page.waitForFunction(async id => (await import('/js/data/api.js')).getSession(id)?.status === 'completed', id);
    const saved = await page.evaluate(async id => (await import('/js/data/api.js')).getSession(id), id);
    for (const id of unsupportedIds) {
      assert.equal(saved.marks[id], 0);
      assert.equal(Object.hasOwn(saved.mark_provenance, id), false);
    }
    assert.equal(saved.kind, 'custom_test');
    assert.equal(saved.marks[typedIds[0]], 0);
    assert.equal(Object.keys(saved.mark_provenance).length, typedIds.length);
    assert.equal(saved.result.marks_awarded, Object.values(saved.marks).reduce((a, b) => a + b, 0));
  } finally {
    await browser?.close();
    server.kill();
  }
});


test('one whole-test action stops the queue, retries only failures and keeps suggestions stable', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 75_000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launch();
  t.after(() => browser.close());
  const pack = JSON.parse(readFileSync(new URL(`../data/packs/maths/${paper}.json`, import.meta.url)));
  const slots = 6;
  const ids = pack.questions.filter(aiMarkingCandidate).slice(0, slots + 1).map(question => question.question_id);
  assert.equal(ids.length, slots + 1);
  const openReview = async (page, kind, { blank = false } = {}) => {
    await page.goto(base + '/');
    await page.evaluate(async ({ ids, paper, subject, kind, blank }) => {
      const { createSession } = await import('/js/data/sessions.js');
      const api = await import('/js/data/api.js');
      const session = createSession({ kind, subject_id: subject, paper_id: paper, title: 'AI fixture',
        question_ids: ids, mark_mode: 'end' });
      session.status = 'marking';
      if (blank) session.marks[ids[0]] = 0;
      else session.answers = Object.fromEntries(ids.map(id => [id, 'Synthetic answer']));
      await api.saveSession(session, { silent: true });
      location.hash = '#/session/' + session.session_id;
    }, { ids, paper, subject, kind, blank });
    await page.getByRole('button', { name: 'Save results', exact: true }).waitFor();
    return page.getByRole('region', { name: 'AI marking for this attempt' });
  };
  const page = await browser.newPage();
  await mockAccount(page, paper, subject, 'maths', { failFirstQuestionId: ids[0], failAsNetwork: true });
  const batch = await openReview(page, 'custom_test');
  const calls = () => page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score'));
  assert.equal((await calls()).length, 0, 'no answers are sent on opening the marking screen');
  await page.evaluate(() => { window.holdAiScores = true; });
  await batch.getByRole('button', { name: 'AI mark all eligible answers' }).evaluate(button => {
    button.click();
    document.querySelector('[data-ai-batch-start]').click();
  });
  await page.waitForFunction(slots => window.releaseAiScores?.length === slots, slots);
  assert.equal(await page.evaluate(() => window.aiFixturePeak), slots);
  await batch.getByRole('button', { name: 'Stop after current answers' }).click();
  // Release a successful score first so progress and the partial grade can be checked
  // while the other requests are still in flight.
  await page.evaluate(failingId => {
    const scores = window.aiFixtureCalls.filter(call => call.action === 'score');
    const successIndex = scores.findIndex(call => call.questionId !== failingId);
    window.releaseAiScores.splice(successIndex, 1)[0]();
  }, ids[0]);
  await batch.getByText(`Stopping. 1 of ${ids.length} answers checked.`).waitFor();
  assert.equal(await batch.locator('[data-ai-batch-item]').count(), 1);
  assert.equal((await calls()).length, slots);
  await page.evaluate(() => {
    window.holdAiScores = false;
    window.releaseAiScores.splice(0).forEach(release => release());
  });
  await batch.getByText(`Stopped after checking ${slots} of ${ids.length} answers.`, { exact: false }).waitFor();
  const first = await calls();
  assert.equal(first.length, slots);
  await batch.getByRole('button', { name: 'Retry failed answers' }).click();
  await batch.getByText(/Checked 1 of 1 answers/).waitFor();
  const afterRetry = await calls();
  assert.equal(afterRetry.length, slots + 1);
  assert.deepEqual(afterRetry.at(-1), first.find(call => call.questionId === ids[0]), 'retry uses the same scoring identity');
  await batch.getByRole('button', { name: 'AI mark all eligible answers' }).click();
  await batch.getByText(/Checked 1 of 1 answers/).waitFor();
  assert.equal((await calls()).length, ids.length + 1);
  assert.equal(await batch.locator('[data-ai-batch-item]').count(), ids.length);
  assert.equal(await batch.getByRole('button', { name: /AI mark all eligible answers|Retry failed answers/ }).count(), 0);
  const total = ids.reduce((sum, id) => sum + pack.questions.find(question => question.question_id === id).marks, 0);
  await batch.getByText(`Suggested total: ${total} out of ${total}`, { exact: false }).waitFor();

  const noEligiblePage = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await mockAccount(noEligiblePage);
  const noEligible = await openReview(noEligiblePage, 'custom_test', { blank: true });
  await noEligible.getByText('No answers ready for AI marking.', { exact: false }).waitFor();
  await noEligible.getByText(`${slots} blank · 1 already marked`, { exact: true }).waitFor();
  assert.equal(await noEligible.getByRole('button', { name: 'AI mark all eligible answers' }).count(), 0);
  assert.equal(await noEligiblePage.getByRole('button', { name: 'Save results', exact: true }).isEnabled(), true);
  assert.equal(await noEligiblePage.evaluate(() => window.aiFixtureCalls.some(call => call.action === 'score')), false);
  await noEligiblePage.close();

  for (const options of [{ denyAi: true }, { guest: true }]) {
    const blocked = await browser.newPage();
    await mockAccount(blocked, paper, subject, 'maths', options);
    const denied = await openReview(blocked, 'full_paper');
    assert.equal(await denied.isVisible(), false);
    assert.equal(await blocked.evaluate(() => window.aiFixtureCalls.some(call => call.action === 'score')), false);
    await blocked.close();
  }
});

test('AS Statistics shows AI marking and enables it when handwriting autosaves', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1194, height: 834 }, hasTouch: true, isMobile: true });
    await mockAccount(page, asPaper);
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const question = page.locator(`[data-card="${asQuestion}"]`);
    const mark = question.getByRole('button', { name: 'Mark with AI', exact: true });
    await mark.waitFor();
    assert.equal(await mark.isDisabled(), true);
    await question.getByRole('button', { name: 'Write with Pencil' }).click();
    await writeWithPen(question);
    assert.equal(await question.getByRole('button', { name: 'Save handwritten answer', exact: true }).count(), 0);
    await question.getByRole('status').getByText(/Saved on this device/).waitFor();
    assert.equal(await mark.isEnabled(), true);
    await mark.click();
    await question.getByRole('img', { name: 'Preview of the handwriting selected for marking' }).waitFor();
    assert.deepEqual(await page.evaluate(() => window.aiFixtureCalls.map(call => call.action)), ['catalogue']);
    await question.getByRole('button', { name: 'Mark handwriting', exact: true }).click();
    await question.getByText(/Suggested mark: 1 out of 1/).waitFor();
    await question.getByRole('button', { name: 'Discard feedback and mark it myself', exact: true }).click();
    await mark.waitFor();
    assert.equal(await question.getByText(/Suggested mark:/).count(), 0);
    const calls = await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action !== 'catalogue'));
    assert.deepEqual(calls.map(call => [call.action, call.questionId]), [['score', asQuestion]]);
    assert.match(calls[0].image.dataUrl, /^data:image\/jpeg;base64,/);
    assert.equal(Object.hasOwn(calls[0], 'answerText'), false);
  } finally {
    await browser?.close();
    server.kill();
  }
});


test('History question picker shows the suggested best-fit band and lets pupils accept the mark', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1194, height: 834 }, hasTouch: true, isMobile: true });
    const historySubject = 'EDX_ALEVEL_HIST_9HI0';
    const historyPaper = 'EDX_9HI0_2017_JUNE_1H';
    await mockAccount(page, historyPaper, historySubject, 'history');
    await page.goto(base + '/#/practice?subject=' + historySubject + '&mode=picker');
    const card = page.locator(`[data-card="${historyPaper}_Q05_U01"]`);
    await card.locator('textarea[data-answer]').fill('The two extracts differ on the scale of structural economic change.');
    await card.getByRole('button', { name: 'Mark with AI', exact: true }).click();
    await card.getByText(/Suggested mark: 12 out of 20 · Level 3 \(9–12 marks\)/).waitFor();
    await card.getByText('Good:').waitFor();
    await card.getByText('Next time:').waitFor();
    await card.getByRole('button', { name: 'Use 12/20', exact: true }).click();
    await card.getByText(/Saved 12 out of 20/).waitFor();
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('returning school pupil explicitly adds AQA Maths and marks its questions and test separately from Edexcel', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async () => {
  const alternative = 'AQA_ALEVEL_MATH_7357';
  const aqaPaper = 'AQA_7357_2023_JUNE_01';
  const questionId = aqaPaper + '_Q01_U01';
  const oldAttempt = {
    attempt_id: 'edexcel-attempt', subject_id: subject, question_id: speed,
    timestamp: '2026-10-01T13:00:00Z', marks_awarded: 1, max_marks: 2,
  };
  const initialProgress = {
    enrolled_subjects: [subject], question_attempts: [oldAttempt],
    learned_spec_points: ['EDX_MATH_PURE_PROOF_1.1'], preferences: { targetGrades: { [subject]: 'A' } },
  };
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage();
    await page.route('https://**', route => route.abort());
    await mockAccount(page, aqaPaper, alternative, 'aqamaths', {
      initialProgress, otherPacks: [{ subject_id: subject, file: 'maths/' + paper + '.json' }],
    });
    // Limit this flow to three scored units, preserving the pack's IDs, tags and evidence.
    const aqaPack = JSON.parse(readFileSync(new URL('../data/packs/aqamaths/' + aqaPaper + '.json', import.meta.url)));
    aqaPack.questions = aqaPack.questions.slice(0, 3);
    aqaPack.papers[0].question_ids = aqaPack.questions.map(q => q.question_id);
    await page.route('**/data/packs/aqamaths/' + aqaPaper + '.json', route => route.fulfill({ json: aqaPack }));
    const progress = () => page.evaluate(async () => (await import('/js/data/api.js')).getProgress());
    await page.goto(base + '/#/subjects');
    await page.locator('[data-unenrol="' + subject + '"]').waitFor();
    await page.getByRole('searchbox', { name: 'Search subjects' }).fill('Mathematics');
    await page.getByRole('combobox', { name: 'Filter by exam board', exact: true }).selectOption('AQA');
    // AQA also offers Further Mathematics 7367, so pick the Mathematics 7357 card.
    const result = page.locator('[data-catalogue] article').filter({ hasText: /AQA\s*7357/ });
    assert.equal(await result.count(), 1);
    await result.getByRole('button', { name: 'Add subject' }).click();
    await page.getByRole('dialog').getByRole('button', { name: 'Cancel' }).click();
    assert.deepEqual((await progress()).enrolled_subjects, [subject]);
    await result.getByRole('button', { name: 'Add subject' }).click();
    await page.getByRole('dialog').getByText('Skip for now').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Add Mathematics' }).click();
    await page.locator('[data-unenrol="' + alternative + '"]').waitFor();
    await page.reload();
    await page.locator('[data-unenrol="' + alternative + '"]').waitFor();
    assert.deepEqual((await progress()).enrolled_subjects, [subject, alternative]);
    await page.goto(base + '/#/practice?subject=' + alternative + '&mode=individual');
    const card = page.locator('[data-card="' + questionId + '"]');
    await card.waitFor();
    const nav = page.getByRole('navigation', { name: 'Subject', exact: true });
    await nav.getByRole('link', { name: 'Mathematics · Edexcel 9MA0' }).waitFor();
    assert.equal(await nav.getByRole('link', { name: 'Mathematics · AQA 7357' }).getAttribute('aria-current'), 'true');
    const answer = card.locator('textarea[data-answer]');
    if (!(await answer.isVisible())) await card.locator('[data-open]').click();
    await answer.fill('Synthetic coefficient answer');
    await card.getByRole('button', { name: 'Mark with AI' }).click();
    await card.getByRole('button', { name: 'Use 1/1', exact: true }).click();
    await card.getByText(/Saved 1 out of 1/).waitFor();
    const after = await progress();
    assert.deepEqual(after.question_attempts.find(item => item.subject_id === subject), oldAttempt);
    assert.equal(after.question_attempts.find(item => item.question_id === questionId)?.subject_id, alternative);
    assert.deepEqual(after.learned_spec_points, initialProgress.learned_spec_points);
    assert.equal(after.preferences.targetGrades[subject], 'A');
    await page.getByRole('tab', { name: 'Build a test' }).click();
    await page.getByRole('button', { name: 'Start test', exact: true }).click();
    const runner = page.locator('.runner');
    const answers = runner.locator('textarea[data-answer]');
    await answers.first().waitFor();
    const ids = await answers.evaluateAll(items => items.map(item => item.dataset.answer));
    assert.ok(ids.length > 1 && ids.every(id => id.startsWith(aqaPaper + '_Q')));
    for (const area of await answers.all()) await area.fill('Synthetic test answer');
    await runner.locator('.runner__bar [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const batch = page.getByRole('region', { name: 'AI marking for this attempt' });
    await batch.getByRole('button', { name: 'AI mark all eligible answers' }).click();
    await batch.getByRole('button', { name: 'Use these marks' }).click();
    await page.getByRole('button', { name: 'Save results' }).click();
    await page.waitForFunction(async () => (await import('/js/data/api.js')).getProgress().paper_attempts.length > 0);
    const saved = await progress();
    assert.equal(saved.paper_attempts.at(-1).subject_id, alternative);
    assert.deepEqual(saved.question_attempts.filter(item => item.subject_id === subject), [oldAttempt]);
    assert.deepEqual((await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score').map(call => call.questionId))).sort(), [questionId, ...ids].sort());
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('a staged AQA Maths timed paper preserves typed and written answers for marking after the clock stops', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 90_000,
}, async (t) => {
  const subjectId = 'AQA_ALEVEL_MATH_7357';
  const paperId = 'AQA_7357_2023_JUNE_01';
  const typed = paperId + '_Q01_U01', written = paperId + '_Q02_U01';
  const pack = JSON.parse(readFileSync(new URL(`../data/packs/aqamaths/${paperId}.json`, import.meta.url)));
  const selected = pack.questions.filter(aiMarkingCandidate).slice(0, 16);
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await launch();
  t.after(() => browser.close());
  const page = await browser.newPage(engine === 'webkit'
    ? { viewport: { width: 820, height: 1180 }, isMobile: true, hasTouch: true }
    : {});
  await page.route('https://**', route => route.abort());
  await mockAccount(page, paperId, subjectId, 'aqamaths');
  await page.goto(base + '/#/paper/' + subjectId + '/' + paperId);
  await page.getByRole('button', { name: /Sit timed/ }).click();
  const clock = page.getByLabel('Time remaining');
  await clock.waitFor();
  await page.getByRole('button', { name: 'Pause the clock' }).click();
  await page.getByRole('button', { name: 'Resume the clock' }).first().click();
  const areas = page.locator('.runner [data-answer]');
  assert.equal(await areas.count(), 41);
  assert.equal(await page.getByRole('button', { name: 'Mark with AI', exact: true }).count(), 0);
  for (const { question_id: id } of selected) {
    if (id !== written) await page.locator(`textarea[data-answer="${id}"]`).fill('Synthetic timed answer');
  }
  const ink = page.locator('[data-session-ink="' + written + '"]');
  await ink.getByRole('button', { name: 'Write with Pencil' }).click();
  await writeWithPen(ink);
  await ink.getByText('Saved on this device', { exact: true }).waitFor();
  await page.locator('.runner__bar [data-finish]').click();
  await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
  const batch = page.getByRole('region', { name: 'AI marking for this attempt' });
  await batch.getByText(`${selected.length} answers ready for AI marking.`).waitFor();
  await batch.getByText(`${pack.questions.length - selected.length} blank`, { exact: true }).waitFor();
  const markAll = batch.getByRole('button', { name: 'AI mark all eligible answers' });
  await markAll.waitFor();
  assert.equal(await markAll.evaluate(button => button.getBoundingClientRect().bottom <= window.innerHeight), true);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), true);
  await markAll.click();
  await batch.getByText(`Checked ${selected.length} of ${selected.length} answers.`, { exact: false }).waitFor();
  const marks = selected.reduce((total, question) => total + question.marks, 0);
  await batch.getByText(`Partial suggested total: ${marks} out of ${marks}`, { exact: false }).waitFor();
  await batch.locator('[data-ai-batch-notes] summary').click();
  assert.ok(await batch.getByText(/No answer/).count() > 0);
  const scores = await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score'));
  assert.deepEqual(scores.map(call => call.questionId).sort(), selected.map(q => q.question_id).sort());
  assert.equal(await page.evaluate(() => window.aiFixturePeak), 6);
  assert.equal(scores.find(call => call.questionId === typed).answerText, 'Synthetic timed answer');
  const sample = scores.find(call => call.questionId === written);
  assert.match(sample.image.dataUrl, /^data:image\/jpeg;base64,/);
  assert.equal(Object.hasOwn(sample, 'answerText'), false);
});

test('reviewed AQA Chemistry parts accept a suggested mark and booklet-dependent parts keep self-marking', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    const subjectId = 'AQA_ALEVEL_CHEM_7405';
    const paperId = 'AQA_7405_2025_JUNE_03';
    const supported = paperId + '_Q01_1';
    const requiresBooklet = paperId + '_Q01_2';
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1280, height: 960 } });
    await mockAccount(page, paperId, subjectId, 'aqachem');
    await page.goto(base + '/#/practice?subject=' + subjectId + '&mode=individual');
    const answer = page.locator(`textarea[data-answer="${supported}"]`);
    await answer.fill('KOH(s) → K+(aq) + OH−(aq).');
    const card = page.locator(`[data-card="${supported}"]`);
    await card.getByRole('button', { name: 'Mark with AI', exact: true }).click();
    await card.getByText(/Suggested mark: 1 out of 1/).waitFor();
    await card.getByRole('button', { name: 'Use 1/1' }).click();
    await card.getByText(/Saved 1 out of 1/).waitFor();
    const manual = page.locator('article.qcard').filter({ has: page.locator(`textarea[data-answer="${requiresBooklet}"]`) });
    await manual.getByRole('button', { name: /Show mark scheme/ }).waitFor();
    const unavailable = manual.locator(`[data-ai-practice$=":${requiresBooklet}"]`);
    await unavailable.waitFor();
    assert.equal(await unavailable.textContent(), 'AI marking needs more of the official source material for this question.');
    assert.equal(await unavailable.getByRole('button', { name: 'Mark with AI', exact: true }).count(), 0);
    assert.deepEqual(await page.evaluate(() => window.aiFixtureCalls.filter(call => call.action === 'score').map(call => call.questionId)), [supported]);
  } finally {
    await browser?.close();
    server.kill();
  }
});

test('Data Hub AI feedback tab lists saved feedback and survives a reload', {
  skip: browserType ? false : 'Playwright is not installed',
  timeout: 60_000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width: 1194, height: 834 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const attempt = {
      attempt_id: 'att_fb_1', question_id: vector, subject_id: subject, source_type: 'real_past_paper', difficulty: 'medium',
      marks_awarded: 2, max_marks: 3, timestamp: '2026-12-01T10:00:00Z', marked_by: 'ai-suggested', answer: 'Synthetic saved answer',
      ai_feedback: { marks: 2, max_marks: 3, earned: ['Synthetic good line'], missing: ['Synthetic next-time line'], saved_at: '2026-12-01T10:00:00Z' },
    };
    const kinematics = { ...attempt, attempt_id: 'att_fb_2', question_id: speed, answer: 'Synthetic kinematics answer',
      ai_feedback: { ...attempt.ai_feedback, earned: ['Synthetic kinematics line'], missing: [] } };
    await mockAccount(page, paper, subject, 'maths', { initialProgress: { enrolled_subjects: [subject], question_attempts: [attempt, kinematics] } });
    await page.goto(base + '/#/hub');
    await page.getByRole('link', { name: 'AI feedback', exact: true }).click();
    // Filter by spec point: only the kinematics question (Q1, EDX_MATH_MECH_KIN_7.3) stays.
    const filter = page.getByLabel('Topic or spec point');
    await filter.selectOption('point:EDX_MATH_MECH_KIN_7.3');
    await page.getByText('Showing 1 of 2').waitFor();
    assert.equal(await page.getByText('Synthetic kinematics line').isVisible(), true);
    assert.equal(await page.getByText('Synthetic good line').isVisible(), false);
    // Filter by topic: the vectors question's topic hides the kinematics one.
    const vectorTopic = await filter.locator('option[value^="topic:"]').evaluateAll(options => options.map(option => option.value).find(value => /VEC/.test(value)));
    await filter.selectOption(vectorTopic);
    await page.getByText('Showing 1 of 2').waitFor();
    assert.equal(await page.getByText('Synthetic good line').isVisible(), true);
    assert.equal(await page.getByText('Synthetic kinematics line').isVisible(), false);
    await filter.selectOption('');
    await page.getByText('Showing 2 of 2').waitFor();
    await page.getByText('Synthetic good line').waitFor();
    assert.equal(await page.getByText('Synthetic next-time line').isVisible(), true);
    assert.equal(await page.getByText('Synthetic saved answer').isVisible(), true);
    await page.reload();
    await page.getByText('Synthetic good line').waitFor();
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    server.kill();
  }
});


test('linked Physics retry and test review use only the earlier energy from the selected attempt', {
  skip: !browserType,
  timeout: 90000,
}, async () => {
  const { server, base } = await startTestServer();
  let browser;
  try {
    const subjectId = 'EDX_ALEVEL_PHYS_9PH0';
    const paperId = 'EDX_8PH0_2016_JUNE_01';
    const energy = paperId + '_Q14_U01';
    const charge = paperId + '_Q14_U02';
    const pack = JSON.parse(readFileSync(new URL(`../data/packs/physics/${paperId}.json`, import.meta.url)));
    browser = await launch();
    const page = await browser.newPage();
    await mockAccount(page, paperId, subjectId, 'physics', { failFirstQuestionId: charge });
    await page.route('**/data/packs/physics/' + paperId + '.json', route => route.fulfill({
      json: { ...pack, questions: pack.questions.filter(q => [energy, charge].includes(q.question_id)) },
    }));
    await page.goto(base + '/#/practice?subject=' + subjectId + '&mode=individual');
    const part = id => page.locator('.qgroup__part', { has: page.locator(`textarea[data-answer="${id}"]`) });
    const energyPanel = part(energy);
    const chargePanel = part(charge);
    await energyPanel.locator('textarea').fill('My calculation gives 20 kJ');
    await energyPanel.getByRole('button', { name: 'Mark with AI', exact: true }).click();
    await energyPanel.getByRole('button', { name: 'Use 1/1', exact: true }).click();
    await energyPanel.getByText('Saved 1 out of 1').waitFor();
    await chargePanel.locator('textarea').fill('Q = 20000 / 3.82 = 5236 C');
    await chargePanel.getByRole('button', { name: 'Mark with AI', exact: true }).click();
    await chargePanel.getByText(/Could not create a suggestion/).waitFor();
    await chargePanel.getByRole('button', { name: 'Retry AI marking', exact: true }).click();
    await chargePanel.getByText('Suggested mark: 2 out of 2').waitFor();

    await page.getByRole('tab', { name: 'Build a test', exact: true }).click();
    await page.locator('[data-minutes-input]').fill('8');
    await page.locator('[data-minutes-input]').press('Tab');
    await page.getByRole('button', { name: 'Start test', exact: true }).click();
    await page.locator(`textarea[data-answer="${energy}"]`).fill('25 kJ');
    await page.locator(`textarea[data-answer="${charge}"]`).fill('6545 C');
    await page.locator('.runner__bar [data-finish]').click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const panel = page.locator(`[data-ai-panel="${charge}"]`);
    await panel.getByRole('button', { name: 'Mark with AI', exact: true }).click();
    await panel.getByText('Suggested mark: 2 out of 2').waitFor();
    const calls = await page.evaluate(id => window.aiFixtureCalls.filter(item => item.action === 'score' && item.questionId === id), charge);
    assert.deepEqual(calls.map(item => item.prerequisite), [20000, 20000, 25000].map(joules => ({ questionId: energy, joules })));
    assert.ok(calls.every(call => !JSON.stringify(call).includes('My calculation gives')));
    assert.equal(calls[0].attemptId, calls[1].attemptId);
    assert.notEqual(calls[0].attemptId, calls[2].attemptId);
  } finally {
    await browser?.close();
    server.kill();
  }
});
