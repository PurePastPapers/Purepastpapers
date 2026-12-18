import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { enabledSourceTypes } from '../js/config/phases.js';

// AI-written AQA A-level Politics 7152 questions (15 practice papers, 105 questions), built by
// tools/politics/build_ai_questions.py from the reviewed markdown in tools/politics/ai/.
// Always labelled AI-written, never tied to an official paper, every one with a mark scheme.

const root = new URL('../', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const pack = read('data/packs/politics-ai/AQA_7152_AI_SPEC.json');
const questions = pack.questions;
const spec = read('data/specs/AQA_ALEVEL_POL_7152.json');
const specIds = new Set();
(function walk(node) {
  if (Array.isArray(node)) node.forEach(walk);
  else if (node && typeof node === 'object') {
    if (node.id) specIds.add(node.id);
    Object.values(node).forEach(walk);
  }
})(spec.sections);
const text = (htmlString = '') => htmlString.replace(/<[^>]+>/g, ' ');

test('the Politics AI pack is listed under 7152 and the AI question pool is on', () => {
  const entry = read('data/packs/index.json').packs.find((item) => item.file === 'politics-ai/AQA_7152_AI_SPEC.json');
  assert.ok(entry, 'pack not registered in data/packs/index.json');
  assert.equal(entry.subject_id, 'AQA_ALEVEL_POL_7152');
  assert.ok(enabledSourceTypes().includes('ai_spec_question'));
  assert.deepEqual(pack.papers, []);
});

test('105 standalone AI questions, all 9 or 25 marks, no paper', () => {
  assert.equal(questions.length, 105);
  assert.equal(new Set(questions.map((q) => q.question_id)).size, 105);
  for (const q of questions) {
    assert.equal(q.source_type, 'ai_spec_question', q.question_id);
    assert.equal(q.paper_id, null, q.question_id);
    assert.ok([9, 25].includes(q.marks), q.question_id);
    assert.equal(q.marks, Number(q.question_number) <= 3 ? 9 : 25, q.question_id);
    assert.equal(q.subject_id, 'AQA_ALEVEL_POL_7152', q.question_id);
    assert.equal(q.provenance.review_status, 'ai_generated', q.question_id);
    assert.ok(!/teacher|official/i.test(q.provenance.reviewer_type), q.question_id);
  }
});

test('every spec tag exists, and all 32 spec sections are covered', () => {
  const primary = new Set();
  for (const q of questions) {
    assert.equal(q.primary_spec_points.length, 1, q.question_id);
    primary.add(q.primary_spec_points[0]);
    for (const id of [...q.primary_spec_points, ...q.crossover_spec_points]) assert.ok(specIds.has(id), `${q.question_id}: ${id}`);
  }
  assert.equal(primary.size, 32);
});

test('every extract question has two labelled extracts and no links', () => {
  const extractQs = questions.filter((q) => q.question_number === '4');
  assert.equal(extractQs.length, 15);
  for (const q of extractQs) {
    const stem = q.context.shared_stem_html || '';
    assert.equal((stem.match(/class="xq-src"/g) || []).length, 2, q.question_id);
    const labels = stem.match(/\((AI-written practice extract, not a real document|Real public-domain text, adapted for this AI-written practice question)\.\)/g) || [];
    assert.equal(labels.length, 2, q.question_id);
  }
  for (const q of questions) {
    assert.equal(q.context.official_resources, undefined, q.question_id);
    assert.ok(!/https?:\/\//.test(JSON.stringify(q.content) + JSON.stringify(q.context)), q.question_id);
  }
});

test('every mark scheme has its levels grid, caps and indicative content', () => {
  for (const q of questions) {
    const scheme = q.content.mark_scheme_html;
    assert.match(scheme, /class="xms-table xms-levels"/, q.question_id);
    const bands = q.marks === 9 ? ['7–9', '4–6', '1–3'] : ['21–25', '16–20', '11–15', '6–10', '1–5'];
    for (const band of bands) assert.ok(scheme.includes(band), `${q.question_id}: band ${band}`);
    assert.match(scheme, /Indicative content/, q.question_id);
    assert.ok(text(scheme).split(/\s+/).length > 250, `${q.question_id}: scheme too short`);
    if (q.marks === 25) assert.match(text(scheme), /expected to reach a judgement/, q.question_id);
    if (Number(q.question_number) >= 5) assert.match(text(scheme), /no synoptic points cannot go above Level 4/, q.question_id);
  }
});

test('question text carries no editor notes or markdown', () => {
  for (const q of questions) {
    const all = q.content.question_html + (q.context.shared_stem_html || '');
    assert.ok(!/Review note|\*\*|`|Spec:/.test(all), q.question_id);
  }
});
