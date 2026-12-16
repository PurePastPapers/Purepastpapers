import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { chromium } from 'playwright';
import { startTestServer } from './helpers/server.mjs';

const papers = [
  ['eqgeoga', 'EDUQAS_C111QS_2019_SUMMER_3'],
  ['eqgeogb', 'EDUQAS_C112QS_2018_SUMMER_3'],
];

for (const [bank, paperId] of papers) {
  test(`${paperId} essay reuses one response and keeps separate marks`, { timeout: 90000 }, async t => {
    const { server, base } = await startTestServer();
    t.after(() => server.kill());
    const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
    t.after(() => browser.close());
    const file = `${bank}/${paperId}.json`;
    const original = JSON.parse(readFileSync(new URL(`../data/packs/${file}`, import.meta.url)));
    const essay = paperId + '_Q03_P23';
    const spag = paperId + '_Q03_P24';
    const questions = original.questions.filter(q => [essay, spag].includes(q.question_id));
    assert.deepEqual(questions.map(q => q.marks), [12, 4]);
    assert.deepEqual(questions[1].depends_on_question_ids, [essay]);
    assert.equal(questions[1].context.spag_for_question_id, essay);
    const subject = questions[0].subject_id;
    const pack = {
      ...original, questions,
      papers: original.papers.map(paper => ({ ...paper, question_ids: [essay, spag] })),
    };
    const page = await browser.newPage();
    await page.route('**/data/packs/index.json', route => route.fulfill({ json: { packs: [{ file, subject_id: subject }] } }));
    await page.route('**/data/packs/' + file, route => route.fulfill({ json: pack }));
    await page.goto(`${base}/#/practice?subject=${subject}&mode=individual`);
    const group = page.locator('[data-group]').first();
    const criterion = group.locator(`[data-shared-answer="${spag}"]`);
    await group.waitFor();
    if (!await criterion.isVisible()) await group.locator('button[data-open]').click();
    await criterion.waitFor();
    assert.equal(await group.locator(`textarea[data-answer="${essay}"]`).count(), 1);
    assert.equal(await criterion.locator('textarea[data-answer]').count(), 0);

    await page.goto('about:blank');
    await page.goto(`${base}/#/practice?subject=${subject}&mode=timed_test`);
    await page.locator('[data-start-test]').click();
    const editor = page.locator(`textarea[data-answer="${essay}"]`);
    const response = 'Synthetic essay used for both marking criteria.';
    await editor.fill(response);
    const shared = page.locator(`[data-shared-answer="${spag}"]`);
    await shared.waitFor();
    assert.equal(await shared.locator('textarea[data-answer]').count(), 0);
    await page.locator('[data-finish]').first().click();
    const finish = page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true });
    if (await finish.isVisible()) await finish.click();

    for (const [id, max] of [[essay, 12], [spag, 4]]) {
      const box = page.locator(`[data-markbox="${id}"]`);
      await box.waitFor();
      const aspect = box.locator('..');
      await aspect.getByText(response, { exact: true }).waitFor();
      assert.ok((await box.innerText()).includes(String(max)));
      await box.locator('[data-pick="1"], [data-nudge="1"]').first().click();
    }
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const review = page.locator('.review-card');
    assert.equal(await review.getByText('2/16', { exact: true }).count(), 1);
    assert.equal(await review.getByText(response, { exact: true }).count(), 2);
  });
}
