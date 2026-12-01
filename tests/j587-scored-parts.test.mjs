import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { getBundle } from '../js/data/content-repository.js';
import { questionAvailability } from '../js/ui/student.js';
import { paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';

import { sourceAuditSnapshotRevisions } from '../js/engine/source-audit-snapshot-revisions.js';

const subjectId = 'OCR_GCSE_PE_J587';
const paperId = 'OCR_J587_2018_JUNE_P1';
const parentId = `${paperId}_Q22`;
const read = async (path) => JSON.parse(await readFile(new URL(`../data/${path}`, import.meta.url)));

test('J587 independent printed parts are available and earlier whole-question records can still be marked', async (t) => {
  const fetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = fetch; });
  globalThis.fetch = async url => new Response(await readFile(url));
  const bundle = await getBundle(subjectId);
  const paper = bundle.papersById.get(paperId);
  const historical = bundle.questionsById.get(parentId);
  const published = (await read(`packs/jpe/${paperId}.json`)).questions.find(q => q.question_id === parentId);
  const earlier = structuredClone(published);
  delete earlier.content.mark_scheme_image_url;
  delete earlier.context.mark_scheme_resources;
  delete earlier.provenance.inline_scheme_source_pages;
  const checksums = async paths => new Map(await Promise.all(paths.map(async path => {
    const [, slug, paper, filename] = path.split('/');
    const catalogue = await read(`${slug}-assets/${paper}.json`);
    return [path, catalogue.assets[filename]?.sha256];
  })));
  for (const original of [earlier, published]) {
    const prior = { ...bundle, questionsById: new Map([[parentId, original]]) };
    const questions = new Map([[parentId, {question: original, paper}]]);
    const snapshot = await pinTestCrops(createTestSnapshot({bundle: prior, ids: [parentId], title: 'Old PE test'}), questions, {checksums});
    const resolved = resolveTestSnapshot(snapshot, bundle, {sourceRevisions: sourceAuditSnapshotRevisions});
    assert.equal(resolved.get(parentId)?.question, historical);
    const verified = (await verifyTestCrops(snapshot, resolved, {checksums})).get(parentId);
    assert.equal(verified?.promptRevised, false);
    assert.equal(verified?.schemeRevised, false);
  }
  assert.equal(historical.marks, 10);
  assert.equal(bundle.questions.some(q => q.question_id === parentId), false);
  assert.equal(paper.question_ids.includes(parentId), false);
  const first = `${parentId}_a`;
  const second = `${parentId}_b`;
  const records = [first, second].map(id => bundle.questionsById.get(id));
  assert.deepEqual(records.map(q => [q.part_label, q.marks, q.primary_spec_points]), [
    ['(a)', 4, ['OCR_GCSE_PE_1.2.a']],
    ['(b)', 6, ['OCR_GCSE_PE_1.2.c', 'OCR_GCSE_PE_2.2.b']],
  ]);
  assert.deepEqual(records.map(q => new URL(q.provenance.scheme_source_url).hash), ['#page=9', '#page=10']);
  assert.deepEqual(records.map(q => q.provenance.inline_scheme_source_pages), [[9, 10], [10, 11, 12]]);
  assert.ok(records.every(q => q.scheme_scope === 'part' && q.content.mark_scheme_image_url));
  const children = bundle.questions.filter(q => q.parent_question_id);
  assert.equal(children.length, 290);
  assert.ok(children.every(q => q.content.mark_scheme_image_url && ['part', 'full_question'].includes(q.scheme_scope)));
  const idx = paper.question_ids.indexOf(first);
  assert.deepEqual(paper.question_ids.slice(idx, idx + 2), [first, second]);
  const offer = questionAvailability(bundle).entries;
  for (const id of [first, second]) {
    const part = offer.find(q => q.question_id === id);
    assert.ok(part);
    assert.equal(Boolean(part.linked_group), false);
  }

  const dependent = bundle.questionsById.get('OCR_J587_2019_JUNE_P1_Q10_ii');
  assert.deepEqual(dependent.depends_on_question_ids, ['OCR_J587_2019_JUNE_P1_Q10_i']);
  assert.ok(dependent.linked_group);

  const wordBank = bundle.questionsById.get('OCR_J587_2022_JUNE_P1_Q13_a');
  assert.equal(wordBank.context.intros[0].label, 'Word bank');
  assert.ok(wordBank.context.stem_image_url);
  assert.equal(new URL(wordBank.provenance.scheme_source_url).hash, '#page=10');
  const linkedFigure = bundle.questionsById.get('OCR_J587_SPECIMEN_01_Q03_a');
  assert.match(linkedFigure.content.question_html, /Label the muscle group A and the bone B/);
  assert.equal(linkedFigure.content.question_image_url, undefined);
  assert.ok(linkedFigure.context.official_resources.some(r => r.label.includes('Diagram of the knee')));

  for (const sitting of bundle.papers.filter(p => p.question_ids.length)) {
    assert.deepEqual(paperSessionQuestionIds(sitting, sitting.question_ids, bundle.questionsById), sitting.question_ids);
    assert.equal(sitting.question_ids.reduce((total, id) => total + bundle.questionsById.get(id).marks, 0), 60);
  }
});
