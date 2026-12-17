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

test('Pearson schemes follow the printed row, including turns, marks at the edge and diagrams', () => {
  const rows = (pid,key) => pack('EDX_' + pid).get(key).provenance.scheme_regions;
  for (const option of [26, 27, 28, 29]) {
    const q1 = rows('1HI0_2018_JUNE_' + option,'Q01');
    assert.deepEqual(q1.map(r => r.page), [4], 'Q1 must stop before the narrative account');
  }
  // Both lettered tasks live on the same 12-mark legacy card.
  const combined = rows('1HI0_2019_JUNE_10','Q02A');
  assert.deepEqual(combined.map(r => r.page), [5,6,7]);
  assert.ok(combined.at(-1).bbox[3] > .485);
  assert.deepEqual(rows('1GB0_2024_JUNE_01','Q01A').map(r => r.page),[4]);
  const marks = rows('1GB0_2023_JUNE_01','Q03B');
  assert.ok(marks.some(r => r.page===24 && r.bbox[2]>.98 && r.bbox[1]<.08 && r.bbox[3]>.725));
  assert.ok(rows('1GB0_2023_JUNE_02','Q07').some(r => r.page===13 && r.bbox[1]<.07 && r.bbox[3]>.58));
  const left = rows('1GA0_2018_JUNE_03','Q03A').at(-1);
  const right = rows('1GA0_2018_JUNE_03','Q03B')[0];
  assert.ok(left.page===12 && right.page===12 && left.bbox[3] <= right.bbox[1] && right.bbox[1] < .22);
});
