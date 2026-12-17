import test from 'node:test';
import assert from 'node:assert/strict';
import { filterPaperLibrary, paperFilterLabel } from '../js/engine/paper-filters.js';

const example = { subject_id:'QA', level:'GCSE', paper_code:'1H', title:'June 2025 · Paper 1 (Higher)', year:2025, series:'June', tier:'Higher' };
const rows = [example, {...example,series:'November'}, {...example,year:null,is_official_sample:true,series:'Sample'},
  {...example,tier:'Foundation',paper_code:'1F'}, {...example,is_sample:true}];
test('exam series, specimens, tier and demo status respect the selected scope', () => {
  assert.deepEqual(filterPaperLibrary(rows,{year:'specimens'}),[rows[2]]);
  assert.deepEqual(filterPaperLibrary(rows,{year:'2025',series:'November',tier:'Higher'}),[rows[1]]);
  assert.deepEqual(filterPaperLibrary(rows,{series:'November',tier:'Foundation'}),[]);
  assert.deepEqual(filterPaperLibrary(rows,{tier:'Foundation'}),[rows[3]]);
  assert.deepEqual(filterPaperLibrary(rows,{code:'all'}),rows);
  assert.deepEqual(filterPaperLibrary(rows,{status:'done'},null,p => p===rows[0]?'done':'todo'),[rows[0]]);
});
test('large option lists include the printed reference and title, with no date from an arbitrary year', () => {
  const label = paperFilterLabel([{...example,paper_code:'Y102',title:'June 2025 · Anglo-Saxon England and the Norman Conquest 1035-1107'}],'Y102');
  assert.match(label,/Y102.+Anglo-Saxon/);
  assert.doesNotMatch(label,/June 2025/);
});
