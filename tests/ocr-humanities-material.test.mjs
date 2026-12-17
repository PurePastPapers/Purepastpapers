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
