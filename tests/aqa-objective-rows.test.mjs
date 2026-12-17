import assert from 'node:assert/strict';
import {readFileSync,readdirSync} from 'node:fs';
import test from 'node:test';

const dir = 'data/packs/aqagcseecon/';
const load = pid => JSON.parse(readFileSync(dir + pid + '.json')).questions;
const regions = q => q.provenance.question_regions;
const scheme = q => q.provenance.scheme_regions[0];

test('economics options including the last row of the table stay on the task that asks for them', () => {
  for (const [year,n,limit] of [[2022,3,.25],[2022,7,.34],[2024,7,.20],[2025,9,.27]]) {
    const questions = load('AQA_8136_'+year+'_JUNE_02');
    const [q,next] = questions.slice(n-1,n+1);
    const end = regions(q).at(-1);
    assert.ok(end.bbox[3] > limit,q.question_id);
    assert.ok(regions(next).every(r => r.page > end.page || r.bbox[1] >= end.bbox[3]),q.question_id);
  }
});

test('one answer per crop in both columns of the economics keys, including specimens', () => {
  for (const file of readdirSync(dir).filter(f => f.endsWith('.json'))) {
    const rows = load(file.slice(0,-5)).slice(0,10);
    for (const [i,q] of rows.entries()) {
      assert.equal(q.marks,1);
      assert.equal(q.scheme_scope,'part');
      assert.equal(q.provenance.scheme_regions.length,1);
      const {page,bbox:[l,t,r,b]} = scheme(q);
      assert.equal(page,4);
      for (const other of rows.slice(i+1)) {
        const [x,y,w,h] = scheme(other).bbox;
        assert.ok(r <= x || w <= l || b <= y || h <= t,q.question_id + ' and ' + other.question_id);
      }
    }
  }
});
