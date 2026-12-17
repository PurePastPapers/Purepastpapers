import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

const read = f => JSON.parse(readFileSync(new URL('../' + f, import.meta.url)));
const pack = id => read('data/packs/ocrgcsemaths/' + id + '.json');

test('final guidance lines remain visible above OCR’s page number', () => {
  // The last lines include follow-through values, the warning about zero,
  // and special-case credit for 30, 32, 48 or 80, respectively.
  for (const [pid, suffix, page] of [['OCR_J560_2019_NOVEMBER_04','Q04_U02',7],
                                   ['OCR_J560_2023_JUNE_04','Q07_U02',13],
                                   ['OCR_J560_2023_JUNE_06','Q09',15]]) {
    const q = pack(pid).questions.find(q => q.question_id === pid+'_'+suffix);
    const region = q.provenance.scheme_regions.find(r => r.page===page);
    assert.ok(region.bbox[3] > 544, q.question_id);
  }
});

test('OCR maths crops stop on table rules and do not borrow another answer', () => {
  const reviews=read('tools/boards/common/table-j560.json');
  let parts=0;
  for (const [pid,review] of Object.entries(reviews)) {
    const {questions}=pack(pid);
    let previous;
    for (const q of questions.filter(q=>!q.historical_only)) {
      const key=q.question_id.slice(pid.length+1);
      const rule=review.units[key];
      const pv=q.provenance, rows=pv.scheme_regions;
      if (rule) {
        assert.equal(q.marks, rule.marks);
        assert.equal(pv.question_source_sha256,review.qp);
        assert.equal(pv.scheme_source_sha256,review.ms);
        if (rule.s) {
          assert.deepEqual(rows,rule.s, q.question_id);
          parts++;
        }
        if (rule.q) assert.deepEqual(pv.source_regions,rule.q, q.question_id);
        if (rule.c) assert.deepEqual(pv.context_regions,rule.c, q.question_id);
        if (rule.primary_spec_points) assert.deepEqual(q.primary_spec_points,rule.primary_spec_points, q.question_id);
      }
      if(previous?.page===rows[0].page) assert.ok(previous.bbox[3] <= rows[0].bbox[1]+.01, q.question_id);
      previous=rows.at(-1);
    }
  }
  assert.equal(parts,1347);
});

test('OCR worked examples stay with the matching task even when an appendix uses another number', () => {
  function question(pid, label) {
    const q = pack('OCR_J560_' + pid).questions.find(q => q.scheme_question_number === label);
    assert.ok(q, pid + ' ' + label);
    return q;
  }
  const pages = (pid,label) => question(pid,label).provenance.scheme_regions.map(r=>r.page);
  assert.deepEqual(pages('2022_JUNE_06','21'),[24,25,26]);
  assert.deepEqual(pages('2024_NOVEMBER_03','25'),[22]);
  assert.equal(pages('2024_NOVEMBER_03','6(b)').at(-1),23);
  assert.equal(pages('2024_NOVEMBER_03','11(b)').at(-1),24);
  assert.equal(pages('2017_JUNE_02','7').at(-1),18);
  assert.equal(pages('2017_NOVEMBER_04','3(b)').at(-1),16);
  assert.equal(pages('2017_NOVEMBER_04','10(b)').at(-1),16);
  assert.match(question('2017_NOVEMBER_04','3(b)').scheme_source_note,/garden/);
  assert.match(question('2017_NOVEMBER_04','10(b)').scheme_source_note,/40–50/);
});
