import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { getBundle } from '../js/data/content-repository.js';
import { canSitPaper, paperPracticeEntries, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { createTestSnapshot, resolveTestSnapshot, scoreTestSnapshot } from '../js/engine/test-snapshot.js';

const dataRoot = new URL('../data/', import.meta.url);
globalThis.fetch = async (url) => {
  assert.ok(url.href.startsWith(dataRoot.href));
  return new Response(await readFile(url));
};

const papers = [
  ['BTEC_SPORT_2023_JUNE_U1', [['Q10', 'P15', 'P16', 14, 9], ['Q14', 'P21', 'P22', 18, 12]]],
  ['BTEC_SPORT_2019_JANUARY_U1', [['Q02', 'P02', 'P03', 3, 4], ['Q18', 'P23', 'P24', 14, 12]]],
];

for (const [paperId, tables] of papers) {
  test(`${paperId} offers each table once and retains the original saved-test records`, async () => {
    const bundle = await getBundle('BTEC_L3_SPORT');
    const paper = bundle.papersById.get(paperId);
    const visible = new Set(bundle.questions.map(q => q.question_id));
    const paperQuestions = paper.question_ids.map(id => bundle.questionsById.get(id));
    assert.equal(paper.total_marks, 80);
    assert.equal(paperQuestions.reduce((sum, q) => sum + q.marks, 0), paper.available_marks);
    assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, bundle.questionsById), []);

    const entries = paperPracticeEntries(paperQuestions, bundle.questionsById);
    for (const [number, first, second, promptPage, schemePage] of tables) {
      const id = `${paperId}_${number}_TABLE`;
      const previous = [first, second].map(part => `${paperId}_${number}_${part}`);
      const question = bundle.questionsById.get(id);
      assert.ok(visible.has(id) && question.include_in_custom_pool);
      assert.deepEqual(entries.filter(entry => entry.question_number === question.question_number).map(entry => entry.question_id), [id]);
      assert.equal(question.marks, 4);
      assert.equal(question.content.question_image_url, bundle.questionsById.get(previous[0]).content.question_image_url);
      assert.equal(question.content.mark_scheme_image_url, bundle.questionsById.get(previous[0]).content.mark_scheme_image_url);
      assert.equal(question.context.full_question_pdf_url, `${paper.full_paper_pdf_url}#page=${promptPage}`);
      assert.equal(question.context.full_scheme_pdf_url, `${paper.full_mark_scheme_pdf_url}#page=${schemePage}`);
      for (const oldId of previous) {
        const old = bundle.questionsById.get(oldId);
        assert.ok(old.historical_only && !old.include_in_custom_pool);
        assert.equal(old.marks, 2);
        assert.ok(!visible.has(oldId) && !paper.question_ids.includes(oldId));
      }
      const current = createTestSnapshot({ bundle, ids: [id], title: 'Whole table' });
      assert.equal(current.totalMarks, 4);
      assert.equal(current.groups.length, 1);
      assert.deepEqual(current.groups[0].parts.map(part => part.id), [id]);
      const oldTest = createTestSnapshot({ bundle, ids: previous, title: 'Original split table' });
      assert.equal(oldTest.totalMarks, 4);
      const restored = resolveTestSnapshot(oldTest, bundle);
      assert.deepEqual([...restored.keys()], previous);
      const result = scoreTestSnapshot(oldTest, { mode: 'parts', chosenOptions: [], marks: { [previous[0]]: 2, [previous[1]]: 1 } }, restored);
      assert.equal(result.awarded, 3);
      assert.equal(result.maxMarks, 4);
    }
  });
}

const held = [
  ['2018_JANUARY', 74, ['Q02_P04', 'Q09_P20']],
  ['2018_JUNE', 65, ['Q02_P03', 'Q02_P04', 'Q07_P13', 'Q08_P14', 'Q13_P20']],
  ['2019_JANUARY', 72, ['Q01_P01', 'Q02_P03', 'Q06_P07', 'Q09_P13', 'Q17_P21', 'Q18_P24']],
  ['2019_JUNE', 73, ['Q01_P01', 'Q01_P02', 'Q11_P17']],
  ['2021_JANUARY', 70, ['Q04_P06', 'Q11_P15', 'Q14_P20']],
  ['2023_JANUARY', 78, ['Q10_P15']],
  ['2023_JUNE', 77, ['Q04_P06', 'Q10_P16', 'Q14_P22']],
];

test('verified incomplete Sport prompts stay in historical lookups and leave new sittings', async () => {
  const bundle = await getBundle('BTEC_L3_SPORT');
  const visible = new Set(bundle.questions.map(q => q.question_id));
  for (const [series, available, ids] of held) {
    const paperId = `BTEC_SPORT_${series}_U1`;
    const paper = bundle.papersById.get(paperId);
    assert.equal(paper.coverage_status, 'partial');
    assert.equal(paper.available_marks, available);
    assert.equal(paper.total_marks, 80);
    assert.match(paper.full_paper_pdf_url, /^https:\/\/qualifications\.pearson\.com\//);
    assert.match(paper.full_mark_scheme_pdf_url, /^https:\/\/qualifications\.pearson\.com\//);
    assert.equal(canSitPaper(paper, { hasQuestions: true, hasPaperPdf: true }), false);
    assert.equal(paper.question_ids.reduce((sum, id) => sum + bundle.questionsById.get(id).marks, 0), available);
    for (const suffix of ids) {
      const id = `${paperId}_${suffix}`;
      const question = bundle.questionsById.get(id);
      assert.ok(question.historical_only && !question.include_in_custom_pool, id);
      assert.ok(!visible.has(id) && !paper.question_ids.includes(id), id);
    }
  }
  for (const series of ['2017_JUNE', '2022_JUNE']) {
    const paper = bundle.papersById.get(`BTEC_SPORT_${series}_U1`);
    assert.equal(canSitPaper(paper, { hasQuestions: true, hasPaperPdf: true }), true);
  }
});
