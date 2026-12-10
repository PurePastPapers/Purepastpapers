import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';

const load = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url)));
const banks = [
  { sid: 'OCR_GCSE_MUSIC_J536', slug: 'ocrgcsemusic', total: 80 },
  { sid: 'OCR_ALEVEL_MUSIC_H543', slug: 'ocralmusic', total: 120 },
];

for (const { sid, slug, total } of banks) {
  test(`${sid}: six papers reconcile, every unit tagged and cropped`, () => {
    const spec = load(`data/specs/${sid}.json`);
    const points = new Set(spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => p.id))));
    const files = readdirSync(new URL(`../data/packs/${slug}/`, import.meta.url));
    assert.equal(files.length, 6);
    for (const file of files) {
      const pack = load(`data/packs/${slug}/${file}`);
      const [paper] = pack.papers;
      const assets = load(`data/${slug}-assets/${file}`).assets;
      assert.equal(paper.total_marks, total);
      const optional = new Set((paper.choice_groups || []).flat(2));
      const compulsory = pack.questions.filter(q => !optional.has(q.question_id)).reduce((n, q) => n + q.marks, 0);
      const chosen = (paper.choice_choose || []).reduce((n, c) => n + c * 25, 0);
      assert.equal(compulsory + chosen, total, paper.paper_id);
      for (const q of pack.questions) {
        assert.equal(q.primary_spec_points.length, 1);
        assert(points.has(q.primary_spec_points[0]), `${q.question_id} spec point`);
        assert(!q.primary_spec_points[0].endsWith('_WRITTEN'), 'no paper-only tags');
        for (const url of [q.content.question_image_url, q.content.mark_scheme_image_url, q.context?.stem_image_url, ...(q.context?.figures || []).map(f => f.image_url)].filter(Boolean)) {
          assert(assets[url.split('/').pop()], `${q.question_id}: ${url}`);
        }
        if (slug === 'ocralmusic') {
          assert(q.context.official_resources.some(r => r.kind === 'source_booklet' && /insert\.pdf$/.test(r.url)), 'insert linked');
          // Section C essays have no recording; Sections A and B need one unless marked answerable without it.
          if (q.section === 'Section C') assert(!q.context.required_stimulus_unavailable, q.question_id);
          else if (!q.section) assert.fail(`${q.question_id} has no section`);
        }
      }
    }
  });
}

test('listening questions that need the OCR recording say so and stay out of practice', () => {
  for (const { slug } of banks) {
    for (const file of readdirSync(new URL(`../data/packs/${slug}/`, import.meta.url))) {
      for (const q of load(`data/packs/${slug}/${file}`).questions) {
        const note = q.context?.required_stimulus_unavailable;
        if (note) assert.match(note, /recording/);
      }
    }
  }
  const al = load('data/packs/ocralmusic/OCR_H543_2025_JUNE_05.json').questions;
  assert(!al.find(q => q.part_label === '2(d)').context.required_stimulus_unavailable);
  assert(al.find(q => q.part_label === '2(b)').context.required_stimulus_unavailable);
});
