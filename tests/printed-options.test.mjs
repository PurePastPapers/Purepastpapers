import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';

const load = (bank, pid) => JSON.parse(readFileSync('data/packs/' + bank + '/' + pid + '.json'));

test('International GCSE Business keeps every choice below its own one-mark tariff', () => {
  for (const [pid,page,ranges] of [
    ['EDX_4BS1_2020_NOVEMBER_02R', 4, [[4,.071,.274],[5,.284,.459],[6,.475,.887]]],
    ['EDX_4BS1_2023_NOVEMBER_02', 5, [[6,.067,.588]]],
  ]) {
    const pack = load('edxigbus',pid);
    const rows = pack.questions.slice(0,7);
    for (const [n,top,bottom] of ranges) {
      const q = rows[n-1];
      assert.equal(q.marks,1);
      assert.equal(q.question_id,pid + '_Q01_U0' + n);
      const [area] = q.provenance.source_regions;
      assert.equal(area.page,page);
      assert.ok(area.bbox[1] < top && area.bbox[1] > top-.016 && area.bbox[3] > bottom,q.question_id);
      const next = rows[n].provenance.source_regions[0];
      assert.ok(next.page > page || next.bbox[1] >= area.bbox[3], q.question_id);
    }
    assert.equal(rows[6].part_label,'(b)');
    assert.deepEqual(rows[6].provenance.source_regions.map(r=>r.page),[page+1]);
    assert.equal(pack.questions.reduce((n,q)=>n+q.marks,0),pack.papers[0].total_marks);
  }
});

test('a following case starting with A stays with the next Business calculation', () => {
  const {questions} = load('edxigbus','EDX_4BS1_2019_JUNE_02');
  const [fifth,sixth] = questions.slice(4,6).map(q=>q.provenance.source_regions[0]);
  assert.equal(fifth.page,4);
  assert.ok(fifth.bbox[3] > .569 && fifth.bbox[3] < sixth.bbox[1]);
  assert.ok(sixth.bbox[1] < .580);
});
