import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { paperPracticeEntries, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { practicePool } from '../js/ui/student.js';

const data = file => JSON.parse(readFileSync(file));
const ledger = data('tools/boards/common/stimulus_review.json');
const files = new Map(data('data/packs/index.json').packs.map(p => [p.file.split('/').at(-1).slice(0,-5),p.file]));
function runReview(pid) {
  const pack = data('data/packs/' + files.get(pid));
  const p = pack.papers.find(paper => paper.paper_id===pid);
  const qs = new Map(pack.questions.map(q=>[q.question_id,q]));
  linkGroups(qs,new Map([[pid,p]]));
  const entries = paperPracticeEntries(p.question_ids.map(id=>qs.get(id)),qs);
  const pool = new Set(practicePool({questions:[...qs.values()]}).map(q=>q.question_id));
  const offered = new Set(entries.flatMap(entry=>entry.part_ids||[entry.question_id]));
  return {p,qs,pool,offered};
}

test('verified copyright omissions stay out of practice and interactive scoring', () => {
  for (const [pid, groups] of Object.entries(ledger)) {
    const {p,qs,pool,offered}=runReview(pid);
    for (const group of groups) {
      assert.ok(group.pages.length);
      if (group.insert) assert.ok(JSON.stringify(p).includes(group.url));
      for (const [stem,[label,marks]] of Object.entries(group.tasks)) {
        const id=pid+'_'+stem;
        const q=qs.get(id);
        assert.ok(q, id);
        assert.equal(q.marks,marks, id);
        assert.equal(q.provenance.question_source_sha256||q.provenance.question_paper_sha256,group.qp, id);
        assert.equal(q.context?.required_stimulus_unavailable, group.reason, id + ' ' + label);
        assert.ok(!pool.has(id) && !offered.has(id), id);
        assert.deepEqual(paperSessionQuestionIds({total_marks:marks}, [id], qs), [], id);
      }
    }
  }
});

test('an omitted illustration does not suppress unrelated tasks or a supplied value', () => {
  for (const [pid,keep] of [
    ['OCR_J260_2018_JUNE_01',['10(a)(i)','10(b)(i)','10(c)']],
    ['OCR_J247_2020_NOVEMBER_01',['19(c)(ii)','19(c)(iii)']],
    ['AQA_8382_SAMPLE_1F',['7(a)','7(e)']],
    ['AQA_8572_2025_JUNE_01',['5.1']],
    ['OCR_J282_2024_JUNE_02',['8']],
    ['OCR_H408_2025_JUNE_22',['8']],
    ['OCR_H408_2024_JUNE_21',['2','4','7']],
    ['OCR_H505_2025_JUNE_Y305',['2','3','4']],
    ['OCR_J198_2025_JUNE_02',['6(c)','9']],
    ['OCR_H580_2024_JUNE_02',['1','3']],
    ['OCR_H460_2024_JUNE_02',['1(c)','1(e)']],
    ['AQA_8382_2023_JUNE_1F',['6(c)(i)','6(c)(ii)']],
    ['AQA_8261_2025_JUNE_W',['5.1']],
  ]) {
    const {qs,pool,offered}=runReview(pid);
    for (const label of keep) {
      const q = [...qs.values()].find(q=>(q.part_label||q.question_number)===label);
      assert.ok(q && pool.has(q.question_id) && offered.has(q.question_id),pid+' '+label);
    }
  }
});

test('Media Studies keeps definitions and holds only tasks requiring a missing clip or picture', () => {
  for (const sitting of ['2020_NOVEMBER','2021_NOVEMBER','2022_JUNE','2023_JUNE','2024_JUNE','SAMPLE']) {
    const id = 'AQA_8572_' + sitting + '_02';
    const {qs, pool, offered} = runReview(id);
    const intro = [...qs.values()].filter(q => q.question_number === '1');
    assert.ok(intro.length >= 3);
    assert.ok(pool.has(intro[0].question_id) && offered.has(intro[0].question_id));
    for (const q of intro.slice(1)) {
      assert.match(q.context.required_stimulus_unavailable, /extract/);
      assert.ok(!pool.has(q.question_id) && !offered.has(q.question_id));
    }
  }
  for (const [id, end] of [
    ['AQA_8572_2021_NOVEMBER_01','Q04_P04'], ['AQA_8572_SAMPLE_01','Q02_P02'],
    ['AQA_7572_2022_JUNE_01','Q02'], ['AQA_7572_2023_JUNE_01','Q02'],
  ]) {
    const {qs,pool,offered} = runReview(id);
    const uid = id + '_' + end;
    assert.ok(qs.get(uid).context.required_stimulus_unavailable);
    assert.ok(!pool.has(uid) && !offered.has(uid));
  }
});
