import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = file => JSON.parse(readFileSync(new URL('../' + file, import.meta.url)));
const pack = pid => read('data/packs/' + (pid.startsWith('EDUQAS_A') ? 'eqalelec' : 'eqelec') + '/' + pid + '.json');
const at = (paper, label) => paper.questions.find(q => q.part_label === label);

test('GCSE Electronics 2019 opens the correct answer table, including its total column', () => {
  const group = pack('EDUQAS_C490QS_2019_SUMMER_1');
  const first = at(group,'1(a)(i)');
  assert.equal(first.scheme_scope, 'part');
  const [area] = first.provenance.scheme_regions;
  assert.equal(area.page,4);
  assert.ok(area.bbox[1] < .14 && area.bbox[2] >= .95 && area.bbox[3] < .35);
  const name = at(group,'1(b)(i) · Name'), draw = at(group,'1(b)(i) · Symbol');
  assert.deepEqual(draw.depends_on_question_ids, [name.question_id]);
  assert.deepEqual([name.marks,draw.marks], [1,1]);
});

test('the LED and oscillator tasks follow printed order, with independent answer spaces', () => {
  const a = pack('EDUQAS_A490QS_2024_SUMMER_1');
  const first = at(a,'6(b)(iii)'), second = at(a,'6(b)(iv)');
  assert.equal(a.questions.indexOf(first)+1, a.questions.indexOf(second));
  assert.equal(first.provenance.scheme_regions[0].page,11);
  assert.equal(second.provenance.scheme_regions[0].page,12);
  assert.ok(first.provenance.source_regions[0].bbox[3] < second.provenance.source_regions[0].bbox[1]);
  assert.ok(at(a,'8(a)').provenance.source_regions[0].bbox[3] > .34);
  assert.equal(at(a,'8(b)(i)').marks, 2);
});

test('the opposite-page template is available to either scorer and the old mark caps still apply', () => {
  for (const [pid, n, page] of [['EDUQAS_C490QS_2022_SUMMER_2','1',5], ['EDUQAS_C490QS_2023_SUMMER_1','8',21],
                              ['EDUQAS_C490QS_2024_SUMMER_2','1',5]]) {
    const p = pack(pid);
    for (const l of ['(a)','(b)']) assert.equal(at(p,n+l).provenance.source_regions.at(-1).page, page);
  }
  const p = pack('EDUQAS_C490QS_2022_SUMMER_2');
  assert.equal(at(p,'1(a)').marks,5);
  assert.equal(at(p,'1(b)').marks,3);
  assert.match(at(p,'1(b)').scheme_source_note,/out of 3/);
  const a = pack('EDUQAS_A490QS_2023_SUMMER_1');
  assert.deepEqual(at(a,'12(a)(ii)').depends_on_question_ids,[at(a,'12(a)(i)').question_id]);
});

test('reviewed Electronics images match edition, task, tariff and source coordinates', () => {
  const reviews = read('tools/boards/eduqas/reviewed-electronics.json');
  let count=0;
  for (const [pid,review] of Object.entries(reviews)) {
    const {papers:[paper],questions} = pack(pid);
    assert.equal(questions.reduce((sum,q)=>sum+q.marks,0), paper.total_marks);
    assert.deepEqual(paper.question_ids, questions.map(q=>q.question_id));
    assert.equal(new Set(questions.map(q=>q.part_label)).size, questions.length, pid);
    for (const q of questions) {
      const key=q.question_id.slice(pid.length+1), spec=review.parts[key];
      const pv=q.provenance;
      assert.equal(q.marks,spec.original[1]);
      assert.equal(q.part_label,spec.label || spec.original[0]);
      assert.deepEqual([pv.question_source_sha256,pv.scheme_source_sha256],[review.qp,review.ms]);
      assert.deepEqual(pv.scheme_regions,spec.scheme);
      assert.ok(pv.scheme_regions.every(r=>r.bbox[2]>.95));
      assert.ok(q.content.mark_scheme_image_url.endsWith('/'+key+'_scheme.webp'));
      if (spec.source) assert.deepEqual(pv.source_regions,spec.source);
      if (spec.context) assert.deepEqual(pv.context_regions,spec.context);
      if (spec.requires) assert.deepEqual(q.depends_on_question_ids,spec.requires);
      count++;
    }
  }
  assert.equal(count,1039);
});
