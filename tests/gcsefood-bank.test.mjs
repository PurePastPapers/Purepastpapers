import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { testPool } from '../js/engine/practice-modes.js';
import { validateQuestion, validatePaper } from '../js/data/schema.js';

const read = path => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url)));
const pack = read('data/packs/gcsefood/EDUQAS_C560P1_2025_JUNE_C1.json');
const spec = read('data/specs/EDUQAS_GCSE_FOOD_C560P1.json');
const paper = pack.papers[0];
const subjectId = spec.subject_id;
const ids = new Set(spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => p.id))));
const specIndex = { has: id => ids.has(id), subjectOf: id => ids.has(id) ? subjectId : undefined };

function assertCatalogued(asset) {
  const match = /^assets\/gcsefood\/([^/]+)\/([^/]+)$/.exec(asset);
  assert.ok(match, asset);
  const catalogue = read(`data/gcsefood-assets/${match[1]}.json`);
  assert.equal(catalogue.paper_id, match[1]);
  const entry = catalogue.assets[match[2]];
  assert.ok(entry, asset);
  const bytes = Buffer.from(entry.base64, 'base64');
  assert.ok(bytes.length > 100, asset);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), entry.sha256, asset);
}

test('Food 2025 source links, scoring units and excluded marks reconcile', () => {
  const paperIds = new Set([paper.paper_id]);
  const questionsById = new Map(pack.questions.map(q => [q.question_id, q]));
  assert.equal(questionsById.size, pack.questions.length);
  assert.deepEqual(paper.question_ids, [...questionsById.keys()]);
  assert.equal(pack.questions.reduce((sum, q) => sum + q.marks, 0), 95);
  assert.equal(paper.excluded_questions.reduce((sum, q) => sum + q.marks, 0), 5);
  assert.equal(testPool(pack.questions, new Map([[paper.paper_id, paper]])).length, pack.questions.length);
  for (const question of pack.questions) {
    assert.equal(validateQuestion(question, { specIndex, paperIds, subjectId }).filter(i => i.level === 'error').length, 0, question.question_id);
    assert.match(question.context.official_resources[0].url, /S25-C560UA0-1\.pdf#page=\d+$/);
    assert.match(question.provenance.scheme_source_url, /S25-C560UA0-1-ms\.pdf#page=\d+$/);
  }
  assert.equal(validatePaper(paper, { questionsById, subjectId }).filter(i => i.level === 'error').length, 0);
});

test('Food 2025 units render prompts and retain required visual context', () => {
  for (const question of pack.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2024 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2024_JUNE_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2023 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2023_JUNE_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2022 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2022_JUNE_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2021 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2021_NOVEMBER_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2020 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2020_NOVEMBER_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2019 units render prompts and preserve shared visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2019_JUNE_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1') assert.ok(question.context.stem_image_url, question.question_id);
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});

test('Food 2018 units render prompts and preserve visual context', () => {
  const current = read('data/packs/gcsefood/EDUQAS_C560P1_2018_JUNE_C1.json');
  for (const question of current.questions) {
    assert.ok(question.content.question_html || question.content.question_image_url, question.question_id);
    if (question.question_number === '1' || (question.question_number === '2' && ['(a)', '(b)', '(c)', '(d)'].includes(question.part_label))) {
      assert.ok(question.context.stem_image_url, question.question_id);
    }
    for (const asset of [question.content.question_image_url, question.context.stem_image_url].filter(Boolean)) {
      assertCatalogued(asset);
    }
  }
});
