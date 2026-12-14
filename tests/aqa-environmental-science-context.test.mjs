import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const readPaper = suffix => readJson('../data/packs/aqaalenvsci/AQA_7447_' + suffix + '.json');
const part = (paper, suffix) => paper.questions.find(q => q.question_id.endsWith('_' + suffix));

test('Environmental Science required context stays with its printed question', () => {
  // Source review established the one complete lead-in for each of these parts.
  // The imported versions also carried a different question's table or diagram.
  const examples = [
    ['2021_NOVEMBER_02', 'Q07_1', 15, [0.0755896, 0.074829, 0.9020359, 0.4489738], 'Q07_lobster_catch'],
    ['2022_JUNE_01', 'Q04_1', 10, [0.0755896, 0.0736412, 0.9020359, 0.3575162], 'Q04_fuel_density'],
    ['2025_JUNE_01', 'Q09_1', 27, [0.0755896, 0.0760167, 0.9020359, 0.4846066], 'Q09_ozone_graph'],
  ];
  for (const [paper, label, page, bbox, crop] of examples) {
    const q = part(readPaper(paper), label);
    assert.deepEqual(q.provenance.context_regions, [{ page, bbox }], q.question_id);
    assert.equal(q.context.stem_image_url, undefined, q.question_id);
    const requiredImages = q.context.intros.map(intro => intro.image_url.split('/').at(-1));
    assert.deepEqual(requiredImages, [crop + '_required.webp'], q.question_id);
  }
});

test('June 2025 Environmental Science keeps the scored table and both essay alternatives', () => {
  const paper = readPaper('2025_JUNE_01');
  const table = part(paper, 'Q03_2');
  assert.equal(table.marks, 2);
  assert.deepEqual(table.provenance.context_regions, []);
  assert.deepEqual(table.provenance.source_regions, [
    { page: 6, bbox: [0.0755896, 0.3230711, 0.9037156, 0.8326207] },
  ]);

  const essays = ['Q11_1', 'Q11_2'].map(label => part(paper, label));
  assert.deepEqual(paper.papers[0].choice_choose, [1]);
  assert.deepEqual(paper.papers[0].choice_groups, [essays.map(essay => [essay.question_id])]);
  for (const essay of essays) {
    assert.equal(essay.marks, 25);
    assert.deepEqual(essay.provenance.context_regions, []);
    assert.equal(essay.context.stem_image_url, undefined);
  }
});
