import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';

const data = file => JSON.parse(readFileSync(new URL('../data/' + file, import.meta.url)));
const pack = (bank, pid) => data('packs/' + bank + '/' + pid + '.json');
const label = (p, name) => p.questions.find(q => q.part_label === name);

test('Combined Science keeps historical keys while restoring printed questions 14–18 and their own rows', () => {
  const id = 'OCR_J250_2022_JUNE_06';
  const p = pack('ocrgcsecomba', id);
  const end = p.questions.slice(-14);
  assert.deepEqual(end.map(q => q.part_label), [
    '14','15(a)','15(b)','16(a)','16(b)','16(c)','16(d)(i)','16(d)(ii)','16(d)(iii)',
    '17(a)(i)','17(a)(ii)','17(b)','18(a)','18(b)',
  ]);
  assert.equal(end[0].question_id, id + '_Q13_P05');
  assert.equal(end[0].marks, 6);
  assert.equal(end.at(-1).parent_question_id, id + '_Q18');
  assert.equal(end.at(-1).question_id, id + '_Q13_P18');
  assert.deepEqual(p.papers[0].question_ids, p.questions.map(q => q.question_id));
  assert.equal(new Set(end.map(q => JSON.stringify(q.provenance.scheme_regions))).size, end.length);
  assert.ok(end.every(q => q.scheme_scope === 'part'));
});

test('a clipped Chemistry setup, a shared force diagram and split DNA prompts follow their printed boundaries', () => {
  const chemistry = pack('ocrgcsechemb', 'OCR_J258_2022_JUNE_04');
  const copper = label(chemistry, '7(b)(i)');
  assert.ok(copper);
  assert.ok(copper.provenance.question_regions[0].bbox[1] < 0.07315);
  assert.equal(copper.provenance.question_regions[0].page, 17);
  const physics = pack('ocrgcsephysb', 'OCR_J259_2019_JUNE_01');
  const first = label(physics, '12(a)(i)');
  const second = label(physics, '12(a)(ii)');
  assert.deepEqual(first.provenance.scheme_regions, second.provenance.scheme_regions);
  assert.equal(first.provenance.scheme_regions[0].page, 18);
  assert.match(second.scheme_source_note, /diagram/);
  for (const [pid, before, after] of [
    ['OCR_J257_2018_JUNE_01', '2(a)(i)', '2(a)(ii)'],
    ['OCR_J257_2024_JUNE_01', '5(c)', '5(d)'],
  ]) {
    const p = pack('ocrgcsebiob', pid);
    const a = label(p, before).provenance.question_regions.at(-1);
    const b = label(p, after).provenance.question_regions[0];
    assert.equal(a.page, b.page);
    assert.ok(a.bbox[3] <= b.bbox[1] + .011);
  }
});

test('printed grids, figures and tables are available when the task first uses them', () => {
  for (const [bank, id, name, page, top, bottom] of [
    ['chema', 'J248_2022_JUNE_02', '22(b)', 23, .075, .758],
    ['chema', 'J248_2022_JUNE_04', '16(b)', 11, .075, .758],
    ['physa', 'J249_2020_NOVEMBER_02', '22(b)(i)', 23, .079, .498],
    ['physa', 'J249_2020_NOVEMBER_04', '17(b)(i)', 11, .079, .499],
    ['physa', 'J249_2021_NOVEMBER_01', '16(b)(i)', 10, .596, .853],
    ['comba', 'J250_2020_NOVEMBER_06', '14(b)', 16, .233, .501],
    ['comba', 'J250_2021_NOVEMBER_02', '13(a)(i)', 11, .461, .696],
    ['physb', 'J259_2018_JUNE_02', '6(b)(i)', 16, .42, .775],
    ['physb', 'J259_2018_JUNE_04', '5(b)(i)', 16, .435, .794],
    ['physb', 'J259_2022_JUNE_04', '4(a)', 6, .412, .906],
  ]) {
    const q = label(pack('ocrgcse' + bank, 'OCR_' + id), name);
    assert.ok(q.provenance.question_regions.some(r =>
      r.page === page && r.bbox[1] <= top && r.bbox[3] >= bottom), q.question_id);
  }
});

test('all OCR GCSE science labels are unique and in order, with unchanged caps and verifiable crops', () => {
  let papers = 0, parts = 0;
  for (const bank of ['bioa','biob','chema','chemb','physa','physb','comba','combb'].map(name => 'ocrgcse' + name)) {
    for (const file of readdirSync(new URL('../data/packs/' + bank, import.meta.url)).filter(f => f.endsWith('.json'))) {
      const p = data('packs/' + bank + '/' + file);
      const paper = p.papers[0];
      if (!/^OCR_J(?:24[789]|25[0789]|260)_/.test(paper.paper_id)) continue;
      const catalogue = data(bank + '-assets/' + file).assets;
      const labels = new Set();
      let last = 0, marks = 0;
      for (const q of p.questions) {
        assert.match(q.part_label, /^\d+(?:\([a-z]+\)){0,2}$/, q.question_id);
        assert.ok(!labels.has(q.part_label), q.question_id);
        labels.add(q.part_label);
        assert.equal(q.part_label.split('(')[0], q.question_number);
        assert.ok(+q.question_number >= last && +q.question_number <= last + 1, q.question_id);
        last = +q.question_number;
        for (const key of ['question_image_url','mark_scheme_image_url']) {
          const item = catalogue[q.content[key].split('/').at(-1)];
          assert.equal(createHash('sha256').update(Buffer.from(item.base64, 'base64')).digest('hex'), item.sha256);
        }
        marks += q.marks;
        parts++;
      }
      assert.equal(marks, paper.total_marks, paper.paper_id);
      papers++;
    }
  }
  assert.equal(papers, 332);
  assert.equal(parts, 14658);
});

test('Worked diagrams reach the last table rule and contact details stay out of the scheme', () => {
  for (const [bank, pid, part, page, bottom] of [
    ['chema', 'J248_2019_JUNE_01', '19(d)', 14, .865],
    ['chema', 'J248_2022_JUNE_01', '20(c)', 22, .60],
    ['comba', 'J250_2020_NOVEMBER_07', '15(b)(ii)', 14, .855],
    ['comba', 'J250_2021_NOVEMBER_03', '11', 8, .71],
    ['comba', 'J250_2023_JUNE_09', '16(b)', 19, .714],
    ['comba', 'J250_2024_JUNE_06', '16(d)(iv)', 20, .87],
    ['physb', 'J259_2023_JUNE_02', '1', 11, .48],
    ['combb', 'J260_2018_JUNE_08', '6(a)(ii)', 16, .86],
    ['combb', 'J260_2025_JUNE_03', '10(b)(iii)', 21, .732],
    ['combb', 'J260_2025_JUNE_07', '2(b)(i)', 12, .80],
  ]) {
    const q = label(pack('ocrgcse' + bank, 'OCR_' + pid), part);
    const rows = q.provenance.scheme_regions;
    assert.ok(rows.some(r => r.page === page && r.bbox[3] >= bottom), q.question_id);
    if (part === '19(d)') assert.deepEqual(rows.map(r => r.page), [14, 15]);
    else assert.equal(rows.at(-1).page, page);
  }
  const physics = pack('ocrgcsephysa', 'OCR_J249_2025_JUNE_02');
  assert.deepEqual(label(physics, '23(b)(ii)').provenance.scheme_regions.map(r => r.page), [24]);
  assert.deepEqual(label(physics, '23(c)').provenance.scheme_regions.map(r => r.page), [26]);
  const combined = pack('ocrgcsecomba', 'OCR_J250_2019_JUNE_01');
  assert.deepEqual(label(combined, '16(b)(ii)').provenance.scheme_regions.map(r => r.page), [13]);
  assert.equal(label(combined, '16(c)').provenance.scheme_regions[0].page, 14);
});
