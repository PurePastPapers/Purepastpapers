import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';

const read = path => JSON.parse(readFileSync(path + '.json'));
function pack(pid) {
  const slug = { '1GA0':'edxgcsegeoga','1GB0':'edxgcsegeogb','1HI0':'edxgcsehist' }[pid.split('_')[1]];
  const rows = read('data/packs/' + slug + '/' + pid).questions;
  return new Map(rows.map(q => [q.question_id.slice(pid.length+1),q]));
}

test('Geography map and graph bounds do not pull in the following or the preceding task', () => {
  for (const [paper, endD, startB] of [
    ['EDX_1GA0_2024_JUNE_01',.4022,.4135],
    ['EDX_1GB0_2024_JUNE_02',.3683,.3784],
    ['EDX_1GB0_2025_JUNE_02',.3737,.3845],
  ]) {
    const qs = pack(paper);
    const first = qs.get('Q01A'), second = qs.get('Q01B');
    assert.equal(first.marks,1);
    const a = first.provenance.source_regions.at(-1);
    const b = second.provenance.source_regions[0];
    assert.ok(a.page===2 && b.page===2 && a.bbox[3]>=endD && b.bbox[1]<=startB,paper);
    assert.ok(a.bbox[3] < b.bbox[1],paper);
  }
  const question = pack('EDX_1GB0_2025_JUNE_02').get('Q05C');
  assert.equal(question.marks,2);
  const start = question.provenance.source_regions[0].bbox[1];
  assert.ok(start > .70 && start < .721);
});

test('the plotting grid, data, map and photographs are continuous on the Geography task', () => {
  for (const [paper,question,page,start,end] of [
    ['EDX_1GA0_2020_NOVEMBER_03','Q01C',4,.138,.581],
    ['EDX_1GA0_2021_NOVEMBER_03','Q02B',6,.174,.455],
    ['EDX_1GA0_2022_JUNE_03','Q03B',8,.123,.669],
    ['EDX_1GB0_2020_NOVEMBER_03','Q03B',7,.155,.362],
    ['EDX_1GB0_2021_NOVEMBER_02','Q04',8,.148,.668],
    ['EDX_1GB0_2024_JUNE_02','Q02A',3,.167,.412],
    ['EDX_1GB0_2025_JUNE_02','Q03A',5,.152,.334],
  ]) {
    const q = pack(paper).get(question);
    assert.ok(q.provenance.source_regions.some(r=>r.page===page &&
      r.bbox[1] < start && r.bbox[3] > end),q.question_id);
  }
});
