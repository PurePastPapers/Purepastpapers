import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { expandLinkedIds, linkGroups } from '../js/engine/linked-parts.js';
import { paperChoiceGroups } from '../js/engine/paper-choice.js';
import { testPool, testEntries } from '../js/engine/practice-modes.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';

const read = path => JSON.parse(readFileSync(path));
const registry = read('tools/boards/aqa/reviewed_8702.json');
test('8702 keeps the AO4 marks on the essay, preserves printed choices and uses the right text', () => {
  const totals = { tasks: 0, ao4: 0, missing: 0 };
  for (const [pid, source] of Object.entries(registry)) {
    const { papers: [paper], questions } = read('data/packs/aqagcseenglit/' + pid + '.json');
    const map = new Map(questions.map(q => [q.question_id, q]));
    const papersById = new Map([[pid, paper]]);
    linkGroups(map, papersById);
    const bundle = { subject: { subject_id: paper.subject_id }, questionsById: map, papersById };
    assert.equal(questions.length, Object.keys(source.units).length);
    const pool = testPool(questions, papersById);
    const cards = testEntries(pool, pool, map);
    const available = new Set(cards.flatMap(q => q.part_ids || [q.question_id]));
    for (const [i, q] of questions.entries()) {
      const uid = q.question_id;
      const expected = source.units[uid.slice(pid.length + 1)];
      assert.deepEqual(q.primary_spec_points, ['AQA_8702_EL_' + expected.point], uid);
      assert.equal(q.provenance.question_paper_sha256, source.qp);
      assert.equal(q.provenance.mark_scheme_sha256, source.ms);
      assert.deepEqual(q.provenance.question_regions, expected.qp);
      assert.deepEqual(q.provenance.scheme_regions, expected.ms);
      assert.doesNotMatch(q.part_label, /#/);
      assert.equal(available.has(uid), !expected.missing, uid);
      if (expected.missing) {
        totals.missing++;
        assert.match(q.context.required_stimulus_unavailable, /poem/i);
        assert.equal(q.include_in_custom_pool, false);
      }
      if (q.marks === 4) {
        totals.ao4++;
        const prev = questions[i - 1];
        assert.equal(q.context.spag_for_question_id, prev.question_id);
        assert.deepEqual(expandLinkedIds([uid], map), [prev.question_id, uid]);
        assert.deepEqual(q.primary_spec_points, prev.primary_spec_points);
        assert.equal(q.provenance.scheme_regions.length, 1);
        const snap = createTestSnapshot({ bundle, ids: [uid], title: 'Essay' });
        assert.equal(snap.totalMarks, prev.marks + 4);
      } else {
        totals.tasks++;
        if (q.marks === 8) {
          assert.ok(expected.qp.length >= 2, 'Both poems must be provided for comparison');
          assert.ok(!q.depends_on_question_ids?.length);
        } else assert.ok(expected.ms.length >= 4);
      }
    }
    const full = createTestSnapshot({bundle, ids: [...map.keys()], choices: paperChoiceGroups(paper), title: 'Full paper'});
    assert.equal(full.totalMarks, paper.total_marks);
  }
  assert.deepEqual(totals, { tasks: 288, ao4: 164, missing: 6 });
});
