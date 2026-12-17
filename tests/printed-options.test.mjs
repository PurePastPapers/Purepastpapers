import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { printedChoice, printedChoices } from '../js/engine/printed-choices.js';

const load = (bank, pid) => JSON.parse(readFileSync('data/packs/' + bank + '/' + pid + '.json'));

test('every reviewed choice is an exact, active part of the stated paper edition', () => {
  const index = JSON.parse(readFileSync('data/packs/index.json')).packs;
  const expected = new Map();
  const courses = new Set();
  for (const [pid,[,list]] of Object.entries(printedChoices)) {
    const keys = list.trim().split(' ');
    assert.equal(keys.length,new Set(keys).size,pid);
    for (const key of keys) expected.set(pid + '_' + key, null);
  }
  for (const {file,enabled,subject_id} of index) {
    if (enabled !== false && printedChoices[file.split('/').at(-1).slice(0,-5)]) courses.add(subject_id);
  }
  // Process supplementary packs in catalogue order, including the PE scored parts.
  for (const {file,enabled,subject_id} of index) {
    if (enabled === false || !courses.has(subject_id)) continue;
    for (const q of JSON.parse(readFileSync('data/packs/'+file)).questions || []) {
      if (expected.has(q.question_id)) expected.set(q.question_id,q);
    }
  }
  for (const [id,q] of expected) {
    assert.ok(q && !q.historical_only && q.include_in_custom_pool !== false,id);
    assert.ok(printedChoice(q),id);
    assert.ok(!printedChoice({...q,marks:2}));
    assert.ok(!printedChoice({...q,provenance:{question_source_sha256:'0'.repeat(64)}}));
  }
});

test('a questionnaire, labelled table or choice requiring a written reason is not a selection task', () => {
  for (const [bank,paper,id] of [
    ['edxpsych','EDX_1PS0_2020_NOVEMBER_02','Q01_P02'],
    ['edxpsych','EDX_1PS0_2020_NOVEMBER_02','Q02_P06'],
    ['aqagcsestats','AQA_8382_2025_JUNE_1H','Q18_P38'],
    ['edxigbus','EDX_4BS1_2020_NOVEMBER_02R','Q01_U07'],
  ]) {
    const q = load(bank,paper).questions.find(q=>q.question_id === paper + '_' + id);
    assert.equal(q.marks,1);
    assert.equal(printedChoice(q),false);
  }
});

test('the search facet leaves the existing response mode and saved handwriting available', () => {
  const q = load('edxigbus','EDX_4BS1_2020_NOVEMBER_02R').questions[3];
  const before = structuredClone(q);
  assert.equal(printedChoice(q),true);
  assert.deepEqual(q,before);
  assert.ok(!q.multiple_choice && q.question_type !== 'multiple_choice');
});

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
