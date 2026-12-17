import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(path + '.json'));
const load = (bank, pid) => read('data/packs/' + bank + '/' + pid).questions;
const row = (questions, suffix) => questions.find(q => q.question_id.endsWith('_' + suffix));
const last = q => q.provenance.source_regions.at(-1);

test('AQA tick-box options stay with the task across a change of question number', () => {
  for (const [bank,pid,id,pg,end] of [
    ['aqagcsephysics','AQA_8463_2019_JUNE_1F','Q04_4',12,.34],
    ['aqasynergy','AQA_8465_2018_JUNE_3H','Q05_4',13,.73],
    ['aqagcsechem','AQA_8462_SAMPLE_2F','Q09_7',27,.42],
  ]) {
    const qs = load(bank,pid);
    const q = row(qs,id);
    assert.equal(last(q).page,pg);
    assert.ok(last(q).bbox[3]>=end,pid);
    for (const later of qs.slice(qs.indexOf(q)+1)) {
      assert.ok(!later.provenance.context_regions.some(r => r.page === pg && r.bbox[1]<end && r.bbox[3]>last(q).bbox[1]),later.question_id);
    }
  }
});

test('a two-box response and the introduction to the following part are separated', () => {
  for (const [tier,number] of [['F','05'],['H','01']]) {
    const qs = load('aqatrilogy','AQA_8464_2022_JUNE_B2' + tier);
    const q = row(qs,'Q' + number + '_4');
    const r = last(q);
    assert.equal(q.marks,2);
    assert.ok(r.bbox[3] > .357 && r.bbox[3] < .43);
    const next = row(qs,'Q' + number + '_5').provenance.context_regions;
    assert.ok(next.some(box => box.page === r.page && box.bbox[1] > r.bbox[3] && box.bbox[1] < .453 && box.bbox[3] > .49));
  }
});

test('complete the diagram, choose a circuit symbol and explain your choice retain answer areas', () => {
  for (const [bank,pid,id,minimum] of [
    ['aqagcsechem','AQA_8462_2022_JUNE_2F','Q04_1',.33],
    ['aqagcsephysics','AQA_8463_2018_JUNE_2H','Q06_1',.817],
    ['aqagcsephysics','AQA_8463_2024_JUNE_1F','Q07_3',.35],
    ['aqatrilogy','AQA_8464_2024_JUNE_P1F','Q01_7',.76],
    ['aqachem','AQA_7405_2025_JUNE_01','Q08_3',.77],
  ]) {
    assert.ok(last(row(load(bank,pid),id)).bbox[3] >= minimum,pid);
  }
});
