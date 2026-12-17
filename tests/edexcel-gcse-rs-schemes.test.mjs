import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
const pack = id => read('data/packs/' + (id.startsWith('EDX_1RA0_') ? 'edxrsa' : 'edxrsb') + '/' + id + '.json');

test('a two-mark SPaG descriptor stays with the essay, never with the next answer', () => {
  const {questions} = pack('EDX_1RA0_2020_NOVEMBER_1A');
  const last = questions[3].provenance.scheme_regions.at(-1);
  assert.equal(last.page, 8);
  assert.ok(last.bbox[3] > .55);
  assert.equal(questions[4].scheme_scope, 'part');
  assert.deepEqual(questions[4].provenance.scheme_regions.map(r => r.page), [9]);
  assert.match(questions[4].provenance.scheme_source_url, /#page=9$/);
});

test('the official human-rights row and AO heading discrepancies have a visible explanation', () => {
  const {questions} = pack('EDX_1RB0_2020_NOVEMBER_3G');
  const answer = questions.find(q => q.part_label === '4(b)');
  assert.match(answer.preview_text, /human rights/);
  assert.match(answer.scheme_source_note, /3\(b\)/);
  assert.deepEqual(answer.provenance.scheme_regions.map(r => r.page), [18]);
  const other = pack('EDX_1RA0_2020_NOVEMBER_1C');
  for (const q of other.questions.filter(q => /[34]\(a\)/.test(q.part_label))) {
    assert.equal(q.marks, 3);
    assert.match(q.scheme_source_note, /3 marks/);
  }
  const grid = pack('EDX_1RB0_2018_JUNE_3D').questions.find(q => q.part_label === '2(d)');
  assert.match(grid.scheme_source_note, /Level 4/);
  assert.deepEqual(grid.provenance.scheme_regions.map(r => r.page), [11, 12, 7]);
});

test('all RS tariffs have distinct printed answers while five old grouped IDs remain accessible', () => {
  const reviews = read('tools/boards/edexcel/gcse-rs-rows.json');
  let archived = 0, count = 0;
  for (const [pid, review] of Object.entries(reviews)) {
    const {papers:[paper], questions} = pack(pid);
    const active = questions.filter(q => !q.historical_only);
    assert.deepEqual(paper.question_ids, active.map(q => q.question_id));
    assert.equal(active.reduce((n, q) => n + q.marks, 0), paper.total_marks);
    for (const [i, q] of active.entries()) {
      const n = Math.floor(i / 4) + 1;
      assert.equal(q.part_label, n + '(' + 'abcd'[i % 4] + ')', q.question_id);
      assert.equal(q.marks, [3, 4, 5, n % 2 ? 15 : 12][i % 4]);
      assert.equal(q.scheme_scope, 'part', q.question_id);
      assert.equal(q.provenance.scheme_source_sha256, review.ms);
      assert.equal(q.provenance.question_source_sha256, review.qp);
      const spec = review.units[q.question_id.slice(pid.length+1)];
      if (spec?.s) assert.deepEqual(q.provenance.scheme_regions, spec.s);
    }
    for (const q of questions.filter(q => q.historical_only)) {
      archived++;
      assert.equal(q.include_in_custom_pool, false);
      assert.ok([20,24].includes(q.marks));
      const parts = active.filter(a => a.question_id.startsWith(q.question_id + '_'));
      assert.equal(parts.reduce((n, a) => n + a.marks, 0), q.marks);
    }
    count += active.length;
  }
  assert.equal(Object.keys(reviews).length, 216);
  assert.equal(archived, 5);
  assert.equal(count, 2864);
});
