import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { enabledSourceTypes } from '../js/config/phases.js';

// AI-written AQA A-level Sociology 7192 questions (15 practice sets, 90 questions), built by
// tools/sociology/build_ai_questions.mjs from the reviewed markdown in tools/sociology/ai/.
// Always labelled AI-written, never tied to an official paper, every one with a mark scheme.

const root = new URL('../', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const pack = read('data/packs/sociology-ai/AQA_7192_AI_SPEC.json');
const questions = pack.questions;
const spec = read('data/specs/AQA_ALEVEL_SOC_7192.json');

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

const IN_ROUTE = ['4.1.1', '4.1.2', '4.1.3', '4.2.2', '4.2.5', '4.3.1'];
const OUT_OF_ROUTE = ['4.2.1', '4.2.3', '4.2.4', '4.2.6', '4.2.7', '4.2.8'];
const inRouteLeaves = allLeaves.filter((id) => IN_ROUTE.some((p) => id.startsWith(`AQA_SOC_${p}`)));
const text = (htmlString = '') => htmlString.replace(/<[^>]+>/g, ' ');

test('the Sociology AI pack is listed under 7192 and the AI question pool is on', () => {
  const entry = read('data/packs/index.json').packs.find((item) => item.file === 'sociology-ai/AQA_7192_AI_SPEC.json');
  assert.ok(entry, 'pack not registered in data/packs/index.json');
  assert.equal(entry.subject_id, 'AQA_ALEVEL_SOC_7192');
  assert.ok(enabledSourceTypes().includes('ai_spec_question'));
  assert.deepEqual(pack.papers, []);
});

test('90 standalone AI questions with valid AQA 7192 marks and provenance, no paper', () => {
  assert.equal(questions.length, 90);
  assert.equal(new Set(questions.map((q) => q.question_id)).size, 90);
  for (const q of questions) {
    assert.equal(q.source_type, 'ai_spec_question', q.question_id);
    assert.equal(q.paper_id, null, q.question_id);
    assert.ok([4, 6, 10, 20, 30].includes(q.marks), q.question_id);
    assert.equal(q.subject_id, 'AQA_ALEVEL_SOC_7192', q.question_id);
    assert.equal(q.provenance.review_status, 'ai_generated', q.question_id);
    assert.ok(!/teacher|official/i.test(q.provenance.reviewer_type), q.question_id);
    assert.match(q.provenance.ai_label, /AI-written practice question/i, q.question_id);
  }
});

test('every spec tag exists, all 30 Reach Free leaves are covered, and no out-of-route options appear', () => {
  assert.equal(inRouteLeaves.length, 30);
  const primary = new Set();
  for (const q of questions) {
    assert.equal(q.primary_spec_points.length, 1, q.question_id);
    primary.add(q.primary_spec_points[0]);
    for (const id of [...q.primary_spec_points, ...q.crossover_spec_points]) {
      assert.ok(specIds.has(id), `${q.question_id}: unknown spec id ${id}`);
      assert.ok(!OUT_OF_ROUTE.some((p) => id.startsWith(`AQA_SOC_${p}`)), `${q.question_id}: out-of-route ${id}`);
    }
  }
  for (const id of inRouteLeaves) {
    assert.ok(primary.has(id), `uncovered Reach Free leaf: ${id}`);
  }
});

test('all 50 Item questions have labelled AI-written Items and zero external links', () => {
  const withItems = questions.filter((q) => Boolean(q.context?.shared_stem_html));
  assert.equal(withItems.length, 50);
  for (const q of withItems) {
    const stem = q.context.shared_stem_html;
    assert.match(stem, /class="xq-src"/, q.question_id);
    assert.match(stem, /Read Item [A-Z] below and answer the question that follows\./, q.question_id);
    assert.match(stem, /AI-written practice item, not an official AQA item\./, q.question_id);
  }
  for (const q of questions) {
    assert.equal(q.context.official_resources, undefined, q.question_id);
    assert.ok(!/https?:\/\//i.test(JSON.stringify(q.content) + JSON.stringify(q.context)), q.question_id);
  }
});

test('every mark scheme has its appropriate grid or points marking and indicative content', () => {
  for (const q of questions) {
    const scheme = q.content.mark_scheme_html;
    if (q.marks >= 10) {
      assert.match(scheme, /class="xms-table xms-levels"/, q.question_id);
      const bands = q.marks === 10
        ? ['8–10', '4–7', '1–3']
        : q.marks === 20
          ? ['17–20', '13–16', '9–12', '5–8', '1–4']
          : ['25–30', '19–24', '13–18', '7–12', '1–6'];
      for (const band of bands) assert.ok(scheme.includes(band), `${q.question_id}: missing band ${band}`);
      assert.match(scheme, /Indicative content/, q.question_id);
      assert.ok(text(scheme).split(/\s+/).length > 180, `${q.question_id}: scheme too short`);
    } else {
      assert.match(scheme, /Points-marked/, q.question_id);
    }
    if ((q.marks === 30) || (q.marks === 20 && !scheme.includes('Methods in Context'))) {
      assert.match(text(scheme), /expected to reach a judgement/, q.question_id);
    }
  }
});

test('HTML carries no editor notes, raw markdown, or raw dollar signs, and builder --check passes', () => {
  for (const q of questions) {
    const all = q.content.question_html + q.content.mark_scheme_html + (q.context.shared_stem_html || '');
    assert.ok(!/Review note|\*\*|`|Spec:|\$|\(active\)|;\s*active/i.test(all), q.question_id);
  }
  const out = execFileSync(process.execPath, ['tools/sociology/build_ai_questions.mjs', '--check'], {
    cwd: root,
    encoding: 'utf8',
  });
  assert.equal(out.trim(), 'ok');
});
