import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
function paper(bank, pid) {
  return read('data/packs/' + bank + '/' + pid + '.json').questions;
}
function covers(regions, page, top, bottom) {
  return regions.some(r => r.page === page && r.bbox[1] <= top && r.bbox[3] >= bottom);
}
function part(bank, id) {
  return paper(bank, id.slice(0, id.lastIndexOf('_Q'))).find(q => q.question_id === id).provenance;
}

test('Psychology students get the axes and brain diagram on the task that asks for them', () => {
  for (const [key, page, top, bottom] of [
    ['2020_NOVEMBER_02_Q04_P14', 8, .15, .631],
    ['2021_NOVEMBER_02_Q05_P14', 9, .45, .842],
    ['2022_JUNE_02_Q02_P07', 7, .14, .541],
    ['2024_JUNE_02_Q04_P10', 7, .36, .793],
    ['2023_JUNE_01_Q01_P01', 2, .20, .43],
    ['2023_JUNE_01_Q01_P02', 2, .20, .43],
  ]) assert.ok(covers(part('edxpsych', 'EDX_1PS0_' + key).source_regions, page, top, bottom), key);
});

test('Psychology marking stops before the next answer in each sitting', () => {
  const first = part('edxpsych', 'EDX_1PS0_2022_JUNE_02_Q01_P01');
  assert.ok(first.scheme_regions.at(-1).bbox[3] < .28, 'Include the final explanation and omit the next heading');
  const review = read('tools/boards/common/table-1ps0.json');
  assert.equal(Object.keys(review).length, 12);
  for (const pid of Object.keys(review)) {
    let last;
    for (const q of paper('edxpsych', pid)) {
      const rows = q.provenance.scheme_regions;
      if (last?.page === rows[0].page) assert.ok(last.bbox[3] <= rows[0].bbox[1] + .00001, q.question_id);
      last = rows.at(-1);
    }
  }
});

const files = readdirSync(new URL('../tools/boards/common/', import.meta.url));
for (const file of files.filter(name => /^table-.*\.json$/.test(name))) {
  test('Published geometry matches the edition and tariff in ' + file, () => {
    for (const [pid, spec] of Object.entries(read('tools/boards/common/' + file))) {
      const questions = new Map(paper(spec.bank, pid).map(q => [q.question_id, q]));
      for (const [key, unit] of Object.entries(spec.units)) {
        const id = pid + '_' + key, q = questions.get(id), pv = q.provenance;
        assert.equal(q.marks, unit.marks, id);
        assert.equal(pv.question_source_sha256 || pv.question_paper_sha256, spec.qp, id);
        assert.equal(pv.scheme_source_sha256 || pv.mark_scheme_sha256, spec.ms, id);
        if (unit.q) assert.deepEqual(pv.source_regions || pv.question_regions, unit.q, id);
        if (unit.s) assert.deepEqual(pv.part_scheme_regions?.length ? pv.part_scheme_regions : pv.scheme_regions, unit.s, id);
      }
    }
  });
}
