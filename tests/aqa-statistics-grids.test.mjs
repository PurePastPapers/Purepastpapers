import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { linkGroups, expandLinkedIds } from '../js/engine/linked-parts.js';

function load(edition) {
  const pid = 'AQA_8382_' + edition;
  const pack = JSON.parse(readFileSync('data/packs/aqagcsestats/' + pid + '.json'));
  const byLabel = new Map(pack.questions.map(q => [q.part_label, q.question_id]));
  const map = new Map(pack.questions.map(q => [q.question_id, q]));
  const paper = pack.papers[0];
  linkGroups(map, new Map([[pid, paper]]));
  return {
    paper, labels: [...byLabel.keys()],
    at: name => map.get(byLabel.get(name)),
    path: name => expandLinkedIds([byLabel.get(name)], map).map(id => map.get(id).part_label),
  };
}

test('AQA 8382 specimen keeps printed 8(d)–(h), stable IDs, 9(a) and 80 marks', () => {
  const { at, labels, paper } = load('SAMPLE_1F');
  assert.equal(labels.length, paper.question_ids.length);
  assert.deepEqual(labels.slice(27, 33), ['8(d)', '8(e)', '8(f)', '8(g)', '8(h)', '9(a)']);
  for (const [index, name] of labels.slice(27, 32).entries()) {
    const q = at(name);
    assert.equal(q.question_id, 'AQA_8382_SAMPLE_1F_Q09_P' + (28 + index));
    assert.equal(q.question_number, '8');
    assert.equal(q.parent_question_id, at('8(a)').parent_question_id);
  }
  assert.equal(labels.reduce((n, name) => n + at(name).marks, 0), 80);
  assert.ok(at('8(d)').context.intros.length);
  assert.ok(at('8(c)').primary_spec_points.includes('AQA_8382_ST_R1'));
  assert.ok(!at('9(b)').depends_on_question_ids?.length);
});

test('Foundation specimen choices appear with their own instruction, including multi-select', () => {
  const { at } = load('SAMPLE_1F');
  for (const [part, page, low, high, marks] of [
    ['1(a)', 2, 92, 207, 1], ['1(b)', 2, 270, 360, 1],
    ['1(c)', 2, 425, 540, 2], ['4(a)', 6, 53, 125, 2],
  ]) {
    const q = at(part);
    const [region] = q.provenance.question_regions;
    assert.equal(region.page, page);
    assert.equal(q.marks, marks);
    assert.ok(region.bbox[1] * 841.92 <= low && region.bbox[3] * 841.92 > high, part);
    assert.ok(region.bbox[1] * 841.92 > low - 20, part);
  }
  for (const part of ['1(b)', '1(c)']) {
    assert.ok(at(part).context.intros.some(i => /brothers/.test(i.label)));
  }
});

test('graphs, templates and response tables are on the task where the student needs them', () => {
  for (const [edition, name, page, bottom] of [
    ['2020_NOVEMBER_1H', '16(g)', 27, 404],
    ['2021_NOVEMBER_2H', '10(f)(i)', 14, 242],
    ['2022_JUNE_1H', '9(a)', 10, 474],
    ['2022_JUNE_2F', '11(b)', 13, 742],
    ['2023_JUNE_1F', '10(b)', 23, 455],
    ['2023_JUNE_1H', '18(d)', 27, 529],
    ['2025_JUNE_1H', '5(c)', 7, 724],
    ['SAMPLE_1F', '2(a)', 3, 506],
    ['SAMPLE_1F', '3(c)', 5, 378],
    ['SAMPLE_1F', '6(a)', 8, 379],
    ['SAMPLE_1F', '8(c)', 13, 783],
  ]) {
    const q = load(edition).at(name);
    const region = q.provenance.question_regions.find(v => v.page === page);
    assert.ok(region.bbox[3] * 841.92 >= bottom, q.question_id);
  }
});

test('named results expand in printed order, leaving model assumptions and supplied data standalone', () => {
  for (const [edition, name, needs, avoid] of [
    ['2022_JUNE_1H', '15(c)(ii)', ['15(c)(i)'], '15(b)'],
    ['2020_NOVEMBER_2H', '5(c)(ii)', ['5(c)(i)'], '5(b)'],
    ['2021_NOVEMBER_2F', '12(d)', ['12(a)'], '12(c)'],
    ['2021_NOVEMBER_2F', '12(e)(iv)', ['12(e)(iii)'], '12(e)(i)'],
    ['2021_NOVEMBER_2H', '10(f)(ii)', ['10(b)', '10(c)', '10(d)', '10(f)(i)'], '10(a)'],
    ['2022_JUNE_1H', '14(c)(ii)', ['14(c)(i)'], '14(a)'],
    ['2022_JUNE_2F', '6(d)', ['6(a)', '6(b)', '6(c)'], '6(e)'],
    ['2023_JUNE_1F', '6(c)(iii)', ['6(b)'], '6(c)(ii)'],
    ['2023_JUNE_1H', '15(c)', ['15(a)', '15(b)'], '14(a)'],
    ['2023_JUNE_2H', '5(d)', ['5(b)(i)', '5(c)'], '5(b)(ii)'],
    ['2025_JUNE_1F', '6(g)(ii)', ['6(g)(i)'], '6(c)(i)'],
  ]) {
    const { path } = load(edition);
    const selected = path(name);
    assert.ok(!selected.includes(avoid), edition + ' ' + name + ' includes ' + avoid);
    assert.deepEqual(selected.filter(l => needs.includes(l) || l === name), [...needs, name]);
  }
  const { at } = load('2021_NOVEMBER_2F');
  assert.ok(at('8(c)(ii)').context.intros.length >= 2);
  assert.ok(!at('8(c)(ii)').depends_on_question_ids?.length);
  assert.ok(at('8(d)').context.intros.length);
  assert.equal(at('8(c)(i)').include_in_custom_pool, false);
});
