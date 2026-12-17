import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read = file => JSON.parse(readFileSync(new URL('../'+file,import.meta.url)));
const pack = id => read('data/packs/ocrrs/'+id+'.json');
const pages = q => q.provenance.scheme_regions.map(r=>r.page);

test('both OCR assessment objectives travel with the first essay through to the fourth', () => {
  const {questions} = pack('OCR_H573_2021_NOVEMBER_01');
  for (const q of questions) assert.deepEqual(pages(q).slice(-3),[11,12,13]);
  assert.ok(!pages(questions[0]).includes(5));
  const earlier = pack('OCR_H573_2021_NOVEMBER_02');
  for (const q of earlier.questions) assert.deepEqual(pages(q).slice(-3),[7,8,9]);
  const labeled = pack('OCR_H573_2022_JUNE_04');
  for (const q of labeled.questions) assert.match(q.scheme_source_note,/16 marks for AO1 and 24 for AO2/);
});

test('H573 retains each 40-mark choice, its own commentary and the two complete scales', () => {
  const marks=read('tools/ocrhum/h573-materials.json');
  assert.equal(Object.keys(marks).length,41);
  for (const [pid, review] of Object.entries(marks)) {
    const {questions,papers:[paper]}=pack(pid);
    assert.equal(questions.length,4);
    assert.equal(paper.total_marks,120);
    for(const q of questions) {
      const unit=review.units[q.question_id.substring(pid.length+1)];
      assert.equal(q.marks,40);
      assert.equal(unit.label,q.question_number);
      assert.equal(q.provenance.scheme_source_sha256, review.ms);
      assert.doesNotMatch(q.preview_text,/SPECIMEN/);
      assert.deepEqual(pages(q),[...unit.scheme, ...review.grids.essay].map(zone=>zone[0]));
      assert.equal(new Set(pages(q)).size,pages(q).length);
    }
  }
});
