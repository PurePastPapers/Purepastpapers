import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import { validateQuestion } from '../js/data/schema.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { testPool } from '../js/engine/practice-modes.js';
import { questionSchemePdfLinks } from '../js/engine/question-resources.js';
import { prepareTestPdf } from '../js/engine/test-pdf-content.js';

const read = (filename) => JSON.parse(readFileSync(new URL(`../${filename}`, import.meta.url), 'utf8'));

for (const [slug, paperId, unit, pages, resource] of [
  ['eqbus', 'EDUQAS_C510QS_2025_SUMMER_2', 'Q02_P15', [17, 18]],
  ['eqgeoga', 'EDUQAS_C111QS_2025_SUMMER_3', 'Q03_P23', [13], 'C111U30'],
  ['eqgeogb', 'EDUQAS_C112QS_2025_SUMMER_3', 'Q03_P23', [13], 'C112U30'],
]) {
  test(`${paperId} routes the affected part to its exact publisher scheme`, async () => {
    const pack = read(`data/packs/${slug}/${paperId}.json`);
    const [paper] = pack.papers;
    const question = pack.questions.find(row => row.question_id === `${paperId}_${unit}`);
    const context = question.context;
    const specIndex = createSpecIndex();
    specIndex.add(read(`data/specs/${question.subject_id}.json`));
    assert.deepEqual(validateQuestion(question, {
      specIndex, paperIds: new Set([paperId]), subjectId: question.subject_id,
    }), []);
    const links = pages.map(page => `${paper.full_mark_scheme_pdf_url}#page=${page}`);
    assert.equal(question.marks, 12);
    assert.equal(question.scheme_scope, 'part');
    assert.equal(question.content.mark_scheme_image_url, undefined);
    assert.equal(context.official_scheme_required, true);
    assert.deepEqual(questionSchemePdfLinks(question).map(link => link.url), links);
    assert.deepEqual(testPool([question], new Map([[paperId, paper]])), [question]);

    const snapshot = { version: 1, groups: [{ number: 1, parts: [{ id: question.question_id, reference: unit, maxMarks: 12 }] }] };
    const pdf = await prepareTestPdf(snapshot, new Map([[question.question_id, { question, paper }]]), { kind: 'scheme' });
    assert.deepEqual(pdf.missing, []);
    // Geography exports must also carry the SPaG grid printed on the following page.
    const exported = resource ? [...links, `${paper.full_mark_scheme_pdf_url}#page=14`] : links;
    assert.deepEqual(pdf.scheme.groups[0].blocks.filter(block => block.type === 'link').map(block => block.url), exported);
    if (resource) {
      assert.equal(context.official_resources[0].url, `https://pastpapers.download.wjec.co.uk/S25/S25-${resource}-1A.pdf#page=2`);
      assert.equal(context.mark_scheme_resources[0].url, `${paper.full_mark_scheme_pdf_url}#page=14`);
      assert.match(context.stem_image_url, /Q03_stem\.webp$/);
    }
    const sibling = pack.questions.find(row => row.question_id !== question.question_id);
    assert.ok(sibling.content.mark_scheme_image_url);
    assert.equal(sibling.context?.official_scheme_required, undefined);
  });
}

test('The conflicting Sikhism guidance is flagged in a downloaded scheme too', async () => {
  const { papers: [paper], questions } = read('data/packs/eqalrs/EDUQAS_A120QS_2018_SUMMER_1F.json');
  const question = questions.find(q => q.part_label === '4(b)');
  const id = question.question_id;
  const snapshot = { version: 1, groups: [{ number: 1, parts: [{ id, reference: '4(b)', maxMarks: 30 }] }] };
  const pdf = await prepareTestPdf(snapshot, new Map([[id, { question, paper }]]), { kind: 'scheme' });
  const blocks = pdf.scheme.groups[0].blocks;
  assert.ok(blocks.some(b => b.type === 'text' && b.text === question.scheme_source_note));
  assert.ok(blocks.some(b => b.type === 'link' && b.url.endsWith('#page=6')));
  assert.ok(!blocks.some(b => b.type === 'image'));
});

test('A marking grid can follow the indicative content, outside its inclusive page range', () => {
  const provenance = { scheme_source_url: 'https://pastpapers.download.wjec.co.uk/S25/S25-A720U20-1.pdf#page=22' };
  const links = pages => questionSchemePdfLinks({ provenance, scheme_pdf_pages: pages });
  const valid = links({ grid: 22, indicative: 7, end: 8 });
  assert.deepEqual(valid.map(item => item.url.split('#')[1]), ['page=22', 'page=7']);
  assert.deepEqual(links({ grid: 8, indicative: 7, end: 10 }), []);
  assert.deepEqual(links({ grid: 22, indicative: -1, end: 9 }), []);
});
