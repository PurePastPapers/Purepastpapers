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

test('precision and unit instructions preserve independent selection and real earlier work', async () => {
  const { linkGroups, retiredLinkedMembers } = await import('../js/engine/linked-parts.js');
  for (const [bank,pid,first,second] of [
    ['aqagcsephysics','AQA_8463_2018_JUNE_2H','Q06_1','Q06_2'],
    ['aqasynergy','AQA_8465_2018_JUNE_3F','Q04_2','Q04_3'],
    ['aqagcsebio','AQA_8461_2018_JUNE_1H','Q02_2','Q02_3'],
    ['aqabiology','AQA_7402_2018_JUNE_01','Q04_1','Q04_2'],
  ]) {
    const qs = load(bank,pid);
    const byId = new Map(qs.map(q => [q.question_id, q]));
    const ids = [row(qs,first).question_id, row(qs,second).question_id];
    const groups = linkGroups(byId);
    assert.deepEqual(byId.get(ids[1]).depends_on_question_ids, [], ids[1]);
    assert.ok(!byId.get(ids[1]).linked_group);
    assert.ok(!groups.has('LINKED_' + ids[0]));
    assert.deepEqual(retiredLinkedMembers('LINKED_' + ids[0], byId), ids);
  }
  const graph = load('aqagcsechem','AQA_8462_2018_JUNE_2H');
  assert.deepEqual(row(graph,'Q08_3').depends_on_question_ids, [row(graph,'Q08_2').question_id]);
  const chemistry = load('aqatrilogy','AQA_8464_2023_JUNE_C1H');
  assert.deepEqual(row(chemistry,'Q02_3').depends_on_question_ids, [row(chemistry,'Q02_2').question_id]);
});

test('every removed format-only link is pinned and reopens through its original draft group', async () => {
  const { linkGroups, retiredLinkedMembers } = await import('../js/engine/linked-parts.js');
  const banks = {7402:'aqabiology',7405:'aqachem',8461:'aqagcsebio',8462:'aqagcsechem',
    8463:'aqagcsephysics',8464:'aqatrilogy',8465:'aqasynergy'};
  for (const [pid,review] of Object.entries(read('tools/boards/aqa/answer-format'))) {
    const qs = load(banks[pid.split('_')[1]], pid);
    const byId = new Map(qs.map(q => [q.question_id, q]));
    const byLabel = new Map(qs.map(q => [q.part_label, q]));
    linkGroups(byId);
    for (const [label, [former,marks,page]] of Object.entries(review.units)) {
      const q = byLabel.get(label);
      assert.equal(q.provenance.question_source_sha256,review.qp);
      assert.equal(q.provenance.scheme_source_sha256,review.ms);
      assert.equal(q.marks, marks);
      assert.equal(q.provenance.source_regions[0].page,page);
      assert.deepEqual(q.depends_on_question_ids, []);
      let anchor = former;
      while (review.units[anchor]) anchor = review.units[anchor][0];
      const group = 'LINKED_' + byLabel.get(anchor).question_id;
      const parts = retiredLinkedMembers(group,byId);
      assert.ok(parts.includes(q.question_id) && parts.includes(byLabel.get(former).question_id), group);
    }
  }
});

test('a word bank needs its sentence, and a measurement needs all conversion steps', () => {
  for (const [paper,task,page,end,following] of [
    ['AQA_8464_2024_JUNE_B2F','Q04_4',21,.529,'Q04_5'],
    ['AQA_8464_2024_JUNE_B1F','Q01_5',5,.87,'Q02_1'],
  ]) {
    const qs = load('aqatrilogy',paper);
    const part = last(row(qs,task));
    assert.equal(part.page,page);
    assert.ok(part.bbox[3] > end,paper);
    assert.ok(!row(qs,following).provenance.context_regions.some(r => r.page===page && r.bbox[1]<end));
  }
  const qs = load('aqagcsephysics','AQA_8463_2023_JUNE_2H');
  assert.ok(last(row(qs,'Q01_1')).bbox[3] > .285);
  const ctx = row(qs,'Q01_2').provenance.context_regions;
  assert.ok(ctx.some(r => r.page===2 && r.bbox[1]>.45 && r.bbox[1]<.46 && r.bbox[3]>.72));
});

test('Synergy retains the numeric answer and units without duplicating ruled space in the next task', () => {
  const qs = load('aqasynergy','AQA_8465_2021_NOVEMBER_3F');
  const areas = row(qs,'Q01_4').provenance.source_regions;
  assert.equal(areas.at(-1).page,4);
  assert.ok(areas.at(-1).bbox[1]>.48 && areas.at(-1).bbox[3]>.55);
  assert.ok(!row(qs,'Q01_5').provenance.context_regions.some(r => r.page===4 && r.bbox[1]===.342389));
  const next = row(load('aqasynergy','AQA_8465_2022_JUNE_1F'),'Q06_3');
  assert.ok(!next.provenance.context_regions.some(r => r.page===23 && r.bbox[1]===.559872));
});
