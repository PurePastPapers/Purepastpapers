import { strict as assert } from 'node:assert';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
const folders = {
  C100QS: 'eqhist', C200QS: 'eqsoc', C670QS: 'eqfilm',
  C680QS: 'eqmedia', A680QS: 'eqalmedia', C700QS: 'eduqasgcseenglang',
};

for (const [paper, unit, page, end, marks, task] of [
  ['C680QS_2025_SUMMER_1', 'Q03_P07', 8, 0.632342, 12, '007 website evidence'],
  ['A680QS_2020_AUTUMN_1', 'Q01_P01', 2, 0.606722, 30, 'the compulsory comparison criteria'],
  ['C670QS_2024_SUMMER_2', 'Q01_P03_CONTEXT', 2, 0.548891, 15, 'the Film Studies prompts'],
  ['C700QS_2017_AUTUMN_U10', 'Q02_P02', 2, 0.406416, 5, 'the reference to language'],
  ['C100QS_2018_SUMMER_1A', 'Q02_P02', 4, 0.405146, 8, 'the History guidance'],
  ['C200QS_2019_SUMMER_1', 'Q04_P14', 9, 0.165231, 8, 'the number of reasons'],
]) {
  test(paper + ' ' + unit + ' includes ' + task + ' printed after the marks', () => {
    const pid = 'EDUQAS_' + paper;
    const slug = folders[paper.split('_')[0]];
    const { questions } = read('data/packs/' + slug + '/' + pid + '.json');
    const q = questions.find(x => x.question_id === pid + '_' + unit);
    const region = q.provenance.source_regions.at(-1);
    assert.equal(region.page, page);
    assert.equal(region.bbox[3], end);
    assert.equal(q.marks, marks);
    if (unit.endsWith('_CONTEXT')) {
      const old = questions.find(x => x.question_id === q.question_id.replace('_CONTEXT', ''));
      assert.equal(old.historical_only, true);
      assert.notEqual(old.content.question_image_url, q.content.question_image_url);
    }
  });
}

test('each reviewed Eduqas instruction uses the pinned source, label, marks and regenerated image', () => {
  const reviews = read('tools/boards/eduqas/reviewed-instructions.json');
  for (const [pid, units] of Object.entries(reviews)) {
    const slug = folders[pid.split('_')[1]];
    const { questions } = read('data/packs/' + slug + '/' + pid + '.json');
    const { assets } = read('data/' + slug + '-assets/' + pid + '.json');
    for (const [base, review] of Object.entries(units)) {
      const id = pid + '_' + base + (review.context ? '_CONTEXT' : '');
      const q = questions.find(x => x.question_id === id);
      assert.deepEqual(q.provenance.source_regions, review.regions, id);
      assert.equal(q.provenance.question_source_sha256, review.source_sha256);
      assert.equal(q.part_label, review.label);
      assert.equal(q.marks, review.marks);
      const file = base + (review.context ? '_instructions' : '') + '.webp';
      assert.equal(q.content.question_image_url, 'assets/' + slug + '/' + pid + '/' + file);
      assert.equal(createHash('sha256').update(Buffer.from(assets[file].base64, 'base64')).digest('hex'), review.image_sha256, id);
    }
  }
});
