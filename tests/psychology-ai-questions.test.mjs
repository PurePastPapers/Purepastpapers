import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { enabledSourceTypes } from '../js/config/phases.js';

// AI-written AQA A-level Psychology 7182 (Version 1.4 / June 2027) questions (112 questions
// covering all 84 Reach Free in-route spec leaves), built by tools/psychology/build_ai_questions.mjs.
// Always labelled AI-written, never tied to an official paper, every one with a mark scheme.

const root = new URL('../', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const pack = read('data/packs/psychology-ai/AQA_7182_AI_SPEC.json');
const questions = pack.questions;
const spec = read('data/specs/AQA_ALEVEL_PSYCH_7182.json');

const specIds = new Set();
const allLeaves = [];
(function walk(node) {
  if (Array.isArray(node)) node.forEach(walk);
  else if (node && typeof node === 'object') {
    if (node.id) specIds.add(node.id);
    const kids = node.children || node.topics || node.points;
    if (Array.isArray(kids) && kids.length) kids.forEach(walk);
    else if (node.id) allLeaves.push(node.id);
  }
})(spec.sections);

const OUT_OF_ROUTE = ['4.3.2', '4.3.3', '4.3.6', '4.3.7', '4.3.8', '4.3.10', '4.3.11'];
const inRouteLeaves = allLeaves.filter((id) => !OUT_OF_ROUTE.some((p) => id.startsWith(`AQA_PSYCH_${p}`)));
const V14_FORBIDDEN =
  /Zimbardo|Stanford Prison|episodic memory|semantic memory|procedural memory|Schaffer'?s stages|interactional synchrony|Psychopathology|biological rhythms|circadian|infradian|ultradian|token econom|Lombroso|atavistic|inadequate superego|thematic analysis|confounding variable|reliability and validity in the diagnosis|top-down|bottom-up|epigenetics/i;

test('the Psychology AI pack is listed under 7182 and the AI question pool is on', () => {
  const entry = read('data/packs/index.json').packs.find((item) => item.file === 'psychology-ai/AQA_7182_AI_SPEC.json');
  assert.ok(entry, 'pack not registered in data/packs/index.json');
  assert.equal(entry.subject_id, 'AQA_ALEVEL_PSYCH_7182');
  assert.ok(enabledSourceTypes().includes('ai_spec_question'));
  assert.deepEqual(pack.papers, []);
});

test('112 standalone AI questions with valid AQA 7182 marks and provenance, no paper', () => {
  assert.equal(questions.length, 112);
  assert.equal(new Set(questions.map((q) => q.question_id)).size, 112);
  for (const q of questions) {
    assert.equal(q.source_type, 'ai_spec_question', q.question_id);
    assert.equal(q.paper_id, null, q.question_id);
    assert.ok([4, 6, 8, 12, 16].includes(q.marks), q.question_id);
    assert.equal(q.subject_id, 'AQA_ALEVEL_PSYCH_7182', q.question_id);
    assert.equal(q.provenance.review_status, 'ai_generated', q.question_id);
    assert.ok(!/teacher|official/i.test(q.provenance.reviewer_type), q.question_id);
    assert.match(q.provenance.ai_label, /AI-written practice question/i, q.question_id);
  }
});

test('every spec tag exists, all 84 Reach Free leaves are covered, and no out-of-route options appear', () => {
  assert.equal(inRouteLeaves.length, 84);
  const primary = new Set();
  for (const q of questions) {
    assert.equal(q.primary_spec_points.length, 1, q.question_id);
    primary.add(q.primary_spec_points[0]);
    for (const id of [...q.primary_spec_points, ...q.crossover_spec_points]) {
      assert.ok(specIds.has(id), `${q.question_id}: unknown spec id ${id}`);
      assert.ok(!OUT_OF_ROUTE.some((p) => id.startsWith(`AQA_PSYCH_${p}`)), `${q.question_id}: out-of-route ${id}`);
    }
  }
  for (const id of inRouteLeaves) {
    assert.ok(primary.has(id), `uncovered Reach Free leaf: ${id}`);
  }
});

test('zero Version 1.4 removed content, zero raw dollar signs, zero markdown or URLs, and AQA caps present', () => {
  for (const q of questions) {
    const all = q.content.question_html + q.content.mark_scheme_html + (q.context.shared_stem_html || '');
    assert.ok(!V14_FORBIDDEN.test(all), `${q.question_id}: matched v1.4 forbidden content`);
    assert.ok(!/Review note|\*\*|`|Spec:|\$|https?:\/\//i.test(all), q.question_id);
    assert.match(q.content.mark_scheme_html, /class="xms-note"/, q.question_id);
    if (q.marks === 4 && /Distinguish between/i.test(q.content.question_html)) {
      assert.match(q.content.mark_scheme_html, /Descriptions with no explicit difference:.*maximum 1 mark/i, q.question_id);
    }
    if (q.marks === 6 && q.content.mark_scheme_html.includes('AO2 = 6')) {
      assert.match(q.content.mark_scheme_html, /No explicit application to the scenario:.*maximum 1 mark/i, q.question_id);
    }
  }
});

test('builder --check and verify_math.mjs both pass', () => {
  const buildOut = execFileSync(process.execPath, ['tools/psychology/build_ai_questions.mjs', '--check'], {
    cwd: root,
    encoding: 'utf8',
  });
  assert.equal(buildOut.trim(), 'ok');

  const mathOut = execFileSync(process.execPath, ['tools/psychology/ai/verify_math.mjs'], {
    cwd: root,
    encoding: 'utf8',
  });
  assert.match(mathOut, /verified ok/i);
});
