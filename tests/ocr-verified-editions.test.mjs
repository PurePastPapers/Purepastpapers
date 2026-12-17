import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { paperSittingOptions } from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync(path));
const bank = (name,id) => read('data/packs/'+name+'/'+id+'.json');
const rows = data => data.questions.filter(q => !q.historical_only);
const profile = q => q.provenance.question_paper_sha256 || q.provenance.question_source_sha256;

for (const [slug,code,component,marks] of [['ocrgcseenglang','J351','01',80], ['ocrgcsers','J625','02',63]]) {
  test(code + ' June 2025 uses the dated OCR paper and retains old mark limits separately', () => {
    const earlier = bank(slug, 'OCR_'+code+'_2024_JUNE_'+component);
    const verified = bank(slug, 'OCR_'+code+'_2025_JUNE_'+component);
    const [p] = verified.papers;
    const active = rows(verified);
    const legacy = verified.questions.filter(q => q.historical_only);
    assert.notEqual(profile(active[0]),profile(earlier.questions[0]));
    assert.equal(p.total_marks,marks);
    assert.deepEqual(p.question_ids, active.map(q => q.question_id));
    assert.match(p.assessment_resources.find(x => x.url.endsWith('.zip')).label,/18pt.*ZIP/);
    assert.ok(!p.full_paper_pdf_url);
    assert.equal(active.length,legacy.length);
    for (const [i,old] of legacy.entries()) {
      assert.equal(old.marks,rows(earlier)[i].marks);
      assert.equal(profile(old),profile(rows(earlier)[i]));
      assert.ok(!old.include_in_custom_pool);
      assert.match(old.scheme_source_note,/2024/);
    }
    if (code === 'J351') {
      assert.deepEqual(active.map(q=>q.marks),[2,1,1,6,12,18,40,40]);
      assert.deepEqual(active.filter(q=>q.include_in_custom_pool).map(q=>q.question_number),['5','6']);
      assert.ok(!paperSittingOptions(p,new Map(active.map(q=>[q.question_id,q]))).interactive);
    } else {
      assert.match(active[0].preview_text,/benevolent/i);
      assert.match(active.at(-1).preview_text,/Sawm/i);
      assert.equal(active.reduce((n,q)=>n+q.marks,0),63);
    }
  });
}

test('J351 has an insert for the reading tasks and complete criteria for either writing option', () => {
  let count=0;
  for (const filename of readdirSync('data/packs/ocrgcseenglang').filter(s=>s.endsWith('.json'))) {
    const data=read('data/packs/ocrgcseenglang/'+filename);
    const [p]=data.papers;
    const qs=rows(data);
    const [first,second]=qs.slice(-2);
    const grid = q => q.provenance.scheme_regions.slice(1);
    assert.ok(grid(first).length >= 2, first.question_id);
    assert.deepEqual(grid(first),grid(second));
    assert.equal(first.primary_spec_points[0], 'OCR_GCSE_ENGLANG_WRITE.'+(p.paper_code==='01'?'1':'2'));
    for (const q of qs.slice(0,-2)) {
      assert.ok(q.context.official_resources.some(r=>r.url===p.insert_pdf_url));
      assert.match(q.primary_spec_points[0], /_READ\./);
    }
    if (p.paper_id==='OCR_J351_2024_NOVEMBER_01') {
      for (const q of qs.slice(0,4)) assert.deepEqual(q.provenance.scheme_regions.map(r=>r.page),[12]);
    }
    count++;
  }
  assert.equal(count,16);
});

test('J625 carries its own level grids, SPaG and the recoverable 2024 Judaism essay', () => {
  const file=bank('ocrgcsers','OCR_J625_2024_JUNE_03');
  assert.equal(rows(file).length,10);
  assert.equal(file.papers[0].available_marks,63);
  assert.deepEqual(rows(file).at(-1).provenance.scheme_regions.map(r=>r.page),[26,27,28]);
  let written=0;
  for (const filename of readdirSync('data/packs/ocrgcsers').filter(s=>s.endsWith('.json'))) {
    for (const q of rows(read('data/packs/ocrgcsers/'+filename))) {
      if (q.marks<6) continue;
      assert.ok(q.provenance.scheme_regions.length>=2);
      if (q.marks===18) assert.ok(q.provenance.scheme_regions.at(-1).page<=11);
      written++;
    }
  }
  assert.ok(written>250);
});