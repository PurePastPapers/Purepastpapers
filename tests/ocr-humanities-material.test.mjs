import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const read = file => JSON.parse(readFileSync(file));
const paper = (slug, pid) => read('data/packs/' + slug + '/' + pid + '.json').questions.filter(q => !q.historical_only);
const spans = entries => entries.map(({page, bbox}) => [page, bbox[1], bbox[3]]);

function checkMaterials(code, slug, total, tasks) {
  test(code + ' packs reproduce the reviewed source pages and complete relevant grids', () => {
    const manifest = read('tools/ocrhum/' + code + '-materials.json');
    assert.equal(Object.keys(manifest).length, total);
    let count = 0;
    for (const [pid, m] of Object.entries(manifest)) {
      const qs = paper(slug, pid);
      assert.deepEqual(qs.map(q => q.question_id), Object.keys(m.units).map(k => pid + '_' + k));
      const used = new Set();
      for (const q of qs) {
        count++;
        const id = q.question_id;
        const u = m.units[id.slice(pid.length + 1)];
        const v = q.provenance;
        assert.equal(q.marks, u.marks, id);
        assert.equal(q.part_label || q.question_number, u.label, id);
        assert.equal(v.scheme_source_sha256, m.ms, id);
        if (m.qp) assert.equal(v.question_source_sha256, m.qp, id);
        if (u.prompt) assert.deepEqual(spans(v.source_regions), u.prompt, id);
        if (u.material) {
          const figures = q.context?.figures || [];
          assert.deepEqual(figures.map(f => f.label), u.material.map(k => m.material[k][0]), id);
          assert.deepEqual(spans(v.context_regions || []), u.material.flatMap(k => m.material[k][1]), id);
          for (const k of u.material) used.add(k);
        }
        if (u.scheme) {
          const parts = u.grid ? [...u.scheme, ...m.grids[u.grid]] : u.scheme;
          assert.deepEqual(spans(v.scheme_regions), parts, id);
          for (const [i,[page]] of u.scheme.entries()) {
            assert.deepEqual(v.scheme_regions[i].exclude_rects, u.trim?.[page], id);
          }
        }
        if (code === 'h505') assert.equal(u.grid, String(q.marks), id);
      }
      assert.deepEqual([...used].sort(), Object.keys(m.material || {}).sort(), pid);
    }
    assert.equal(count, tasks);
  });
}

checkMaterials('h505', 'ocrhistory', 326, 1211);

test('History comparison and essay have distinct guidance and printed mark limits', () => {
  const [, , comparison, essay] = paper('ocrhistory', 'OCR_H505_2023_JUNE_Y203');
  assert.notDeepEqual(comparison.provenance.scheme_regions, essay.provenance.scheme_regions);
  assert.deepEqual([comparison.marks, essay.marks], [10, 20]);
  assert.equal(essay.provenance.scheme_regions[0].page, 10);
  assert.ok(essay.provenance.scheme_regions[0].bbox[1] > .33);
  const [, , conflict] = paper('ocrhistory', 'OCR_H505_2023_JUNE_Y221');
  assert.equal(conflict.marks, 10);
  assert.match(conflict.scheme_source_note, /10 marks.*shows 20/);
});

test('History Section B retains both 20-mark options even with numbered sources or damaged tariffs', () => {
  for (const code of ['2021_NOVEMBER_Y111','2021_NOVEMBER_Y112','SAMPLE_Y108','SAMPLE_Y109']) {
    const pid = 'OCR_H505_' + code;
    const {questions, papers:[p]} = read('data/packs/ocrhistory/' + pid + '.json');
    assert.deepEqual(questions.map(q => q.question_number), ['1','2','3']);
    assert.deepEqual(questions.map(q => q.marks), [30,20,20]);
    assert.deepEqual(p.choice_groups, [[[pid + '_Q2'], [pid + '_Q3']]]);
    assert.deepEqual(p.choice_choose, [1]);
    assert.equal(p.total_marks, 50);
    assert.ok(questions[0].context.figures.length);
    assert.ok(questions.slice(1).every(q => !q.context?.figures?.length));
    if (p.is_official_sample) assert.match(questions[2].scheme_source_note, /20/);
  }
});

checkMaterials('h408', 'ocrclassciv', 41, 375);
checkMaterials('h472', 'ocrenglit', 9, 174);

test('Classical Civilisation keeps studied sources, premises and shared essay instructions with each applicable part', () => {
  const [one, two, three, four, five, six, seven, eight, nine, ten] = paper('ocrclassciv', 'OCR_H408_2024_JUNE_33');
  const image = q => q.context.figures[0].image_url;
  assert.equal(image(one), image(two));
  assert.equal(image(one), image(three));
  assert.equal(image(four), image(five));
  assert.notEqual(image(one), image(six));
  assert.equal(image(seven), image(four));
  assert.equal(image(eight), image(one));
  assert.equal(image(nine), image(ten));
  assert.ok(!two.depends_on_question_ids?.length);
  const [missing, vase, missingEssay] = paper('ocrclassciv', 'OCR_H408_2024_JUNE_21');
  for (const q of [missing, missingEssay]) assert.ok(q.context.required_stimulus_unavailable);
  assert.match(vase.context.figures[0].label, /Image 2/);
  assert.deepEqual(vase.provenance.context_regions.map(r => r.page), [3]);
  const [a, b] = paper('ocrclassciv', 'OCR_H408_SAMPLE_21');
  assert.deepEqual(a.provenance.scheme_regions.map(r => r.page), [13]);
  assert.deepEqual(b.provenance.scheme_regions.map(r => r.page), [13]);
  assert.ok(a.provenance.scheme_regions[0].bbox[3] <= b.provenance.scheme_regions[0].bbox[1] + .001);
  const optional = paper('ocrclassciv', 'OCR_H408_2024_JUNE_32').find(q => q.marks === 20);
  assert.match(optional.context.shared_stem_html, /without it/);
  assert.ok(optional.include_in_custom_pool);
});

test('Shakespeare close reading has both pages and the other alternative starts at the essay', () => {
  const qs = paper('ocrenglit', 'OCR_H472_2024_JUNE_01');
  const [a, b] = qs;
  assert.deepEqual(a.provenance.context_regions.map(r => r.page), [4,5]);
  assert.deepEqual(b.provenance.source_regions.map(r => r.page), [5]);
  assert.match(b.preview_text,/play about military values/);
  assert.ok(!b.context?.figures?.length);
  assert.deepEqual(a.provenance.scheme_regions.slice(-2).map(r => r.page), [10,11]);
  assert.deepEqual(b.provenance.scheme_regions.slice(-2).map(r => r.page), [12,13]);
  assert.deepEqual(qs[17].context.figures, qs[12].context.figures);
});

test('Unseen passages and comparison rules stay with their printed tasks', () => {
  const qs = paper('ocrenglit', 'OCR_H472_2022_JUNE_02');
  assert.deepEqual(qs[4].provenance.context_regions.map(r => r.page), [6,7]);
  assert.deepEqual(qs[5].context.figures,qs[7].context.figures);
  assert.notDeepEqual(qs[4].context.figures,qs[7].context.figures);
  assert.equal(qs[7].provenance.context_regions[0].page, 7);
});

test('Printed play headings and topic areas take precedence over keywords in the extract', () => {
  for (const pid of Object.keys(read('tools/ocrhum/h472-materials.json'))) {
    const inOrder = pid.endsWith('_01')
      ? [...['COR','HAM','MFM','R3','TEMP','TN'].flatMap(k => Array(2).fill('SH_' + k)), ...Array(6).fill('PRE_CMP')]
      : ['AMER','GOTH','DYST','WOMEN','IMM'].flatMap(k => Array(4).fill('CC_' + k));
    const qs = paper('ocrenglit', pid);
    assert.deepEqual(qs.map(q => q.primary_spec_points), inOrder.map(k => ['OCR_H472_' + k]));
    assert.ok(qs.every(q => q.provenance.tag_review === 'source_reviewed'));
  }
});

test('Economics uses the shared levels grid and only the chosen essay guidance', () => {
  const load = suffix => paper('ocreconomics', 'OCR_H460_' + suffix);
  for (const [pid, starts, grid] of [
    ['2024_JUNE_01', [[18, 19, 20], [21, 22], [24, 25, 26], [27, 28]], [[17, 18], [23, 24]]],
    ['2024_JUNE_02', [[21, 22, 23], [24, 25], [28, 29], [30, 31]], [[19, 20], [26, 27]]],
    ['2025_JUNE_02', [[22, 23, 24, 25], [26, 27, 28], [29, 30, 31], [32, 33]], [[20, 21], [20, 21]]],
  ]) {
    const qs = load(pid);
    starts.forEach((pages, i) => {
      const q = qs.find(q => q.question_number === String(i + 2));
      const shared = grid[Math.floor(i / 2)];
      const question = pid.startsWith('2024') ? [shared[0]] : [];
      assert.deepEqual(q.provenance.scheme_regions.map(x => x.page), [...question, ...pages, ...shared], q.question_id);
      assert.equal(q.marks, 25);
    });
  }
  const rows = (pid, number) => load(pid).find(q => q.question_number === number).provenance.scheme_regions;
  for (const [pid, a, b] of [['2022_JUNE_02', '1(a)', '1(b)'], ['2023_JUNE_01', '1(a)(i)', '1(a)(ii)'],
    ['2024_JUNE_01', '1(c)(i)', '1(c)(ii)']]) {
    const last = rows(pid, a).at(-1);
    const next = rows(pid, b)[0];
    assert.ok(last.page < next.page || (last.page === next.page && last.bbox[3] <= next.bbox[1]));
  }
  assert.equal(rows('2025_JUNE_02', '1(f)').at(-1).page, 19);
  assert.equal(rows('2022_JUNE_02', '5').at(-1).page, 36);
  assert.equal(rows('2021_NOVEMBER_01', '5').at(-1).page, 26);
  assert.ok(rows('2024_JUNE_01', '1(b)').at(-1).bbox[3] > .925);
});

test('Economics topics follow the task and exclude unrelated multiple-choice distractors', () => {
  const load = (ref, key) => paper('ocreconomics', 'OCR_H460_' + ref).find(q => q.question_id.endsWith('_Q' + key));
  for (const [ref, key, topic] of [
    ['2021_NOVEMBER_03', '4', 'MICRO_M3'], ['2022_JUNE_01', '2', 'MICRO_M5'],
    ['2023_JUNE_01', '3', 'MICRO_M9'], ['2024_JUNE_01', '1B', 'MICRO_M2'],
    ['2024_JUNE_03', '28', 'MACRO_N10'], ['2025_JUNE_03', '26', 'MACRO_N9'],
    ['2025_JUNE_02', '5', 'MACRO_N8'],
  ]) {
    const q = load(ref, key);
    assert.deepEqual(q.primary_spec_points, ['OCR_H460_' + topic], q.question_id);
    assert.ok(!q.crossover_spec_points.includes(q.primary_spec_points[0]));
  }
  const q = load('2023_JUNE_01', '1AII');
  assert.deepEqual(q.depends_on_question_ids, ['OCR_H460_2023_JUNE_01_Q1AI']);
  assert.equal(load('2023_JUNE_01', '1B').depends_on_question_ids, undefined);
});
