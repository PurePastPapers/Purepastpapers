import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { enabledSourceTypes } from '../js/config/phases.js';

// AI-written A-level History 9HI0 specification questions, built by
// tools/history/build_ai_questions.py from the reviewed markdown in tools/history/ai/.
// Always labelled AI-written, never tied to an official paper, every one with a mark scheme.

const root = new URL('../', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const pack = read('data/packs/history-ai/EDX_9HI0_AI_SPEC.json');
const questions = pack.questions;
const spec = read('data/specs/EDX_ALEVEL_HIST_9HI0.json');
const specIds = new Set();
(function walk(node) {
  if (Array.isArray(node)) node.forEach(walk);
  else if (node && typeof node === 'object') {
    if (node.id) specIds.add(node.id);
    Object.values(node).forEach(walk);
  }
})(spec.sections);
const text = (htmlString = '') => htmlString.replace(/<[^>]+>/g, ' ');

test('the History AI pack is listed under 9HI0 and the AI question pool is on', () => {
  const entry = read('data/packs/index.json').packs.find((item) => item.file === 'history-ai/EDX_9HI0_AI_SPEC.json');
  assert.ok(entry, 'pack not registered in data/packs/index.json');
  assert.equal(entry.subject_id, 'EDX_ALEVEL_HIST_9HI0');
  assert.ok(enabledSourceTypes().includes('ai_spec_question'));
  assert.deepEqual(pack.papers, []);
});

test('108 standalone AI questions with unique ids, 20 marks and no paper', () => {
  assert.equal(questions.length, 108);
  assert.equal(new Set(questions.map((q) => q.question_id)).size, 108);
  for (const q of questions) {
    assert.equal(q.source_type, 'ai_spec_question', q.question_id);
    assert.equal(q.paper_id, null, q.question_id);
    assert.equal(q.marks, 20, q.question_id);
    assert.equal(q.subject_id, 'EDX_ALEVEL_HIST_9HI0', q.question_id);
    assert.equal(q.provenance.review_status, 'ai_generated', q.question_id);
    assert.ok(!/teacher|official/i.test(q.provenance.reviewer_type), q.question_id);
  }
});

test('every spec tag exists in the 9HI0 specification', () => {
  for (const q of questions) {
    assert.equal(q.primary_spec_points.length, 1, q.question_id);
    for (const id of [...q.primary_spec_points, ...q.crossover_spec_points]) assert.ok(specIds.has(id), `${q.question_id}: ${id}`);
  }
});

test('every source and extract is labelled AI-written, with no official links', () => {
  const withStimulus = questions.filter((q) => /Study (Sources|the source|Extracts)/.test(q.content.question_html));
  assert.equal(withStimulus.length, 26);
  for (const q of withStimulus) {
    const stem = q.context.shared_stem_html || '';
    assert.match(stem, /AI-written practice (source|extract)/, q.question_id);
    assert.match(stem, /not real documents/, q.question_id);
  }
  for (const q of questions) {
    assert.equal(q.context.official_resources, undefined, q.question_id);
    assert.ok(!/https?:\/\//.test(JSON.stringify(q.content) + JSON.stringify(q.context)), q.question_id);
  }
});

test('every mark scheme has the levels grid and indicative content for both sides', () => {
  for (const q of questions) {
    const scheme = q.content.mark_scheme_html;
    assert.match(scheme, /class="xms-table xms-levels"/, q.question_id);
    for (const band of ['1–3', '4–7', '8–12', '13–16', '17–20']) assert.ok(scheme.includes(band), `${q.question_id}: band ${band}`);
    assert.match(scheme, /Indicative content/, q.question_id);
    assert.ok(text(scheme).split(/\s+/).length > 250, `${q.question_id}: scheme too short`);
  }
});

test('question text carries no editor notes or markdown', () => {
  for (const q of questions) {
    const all = q.content.question_html + (q.context.shared_stem_html || '');
    assert.ok(!/v2:|Review note|\*\*|`/.test(all), q.question_id);
  }
});
