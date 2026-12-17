import { readFileSync } from 'node:fs';
import test from 'node:test';
import assert from 'node:assert/strict';
import { expandLinkedIds, linkGroups } from '../js/engine/linked-parts.js';
import { paperChoiceGroups } from '../js/engine/paper-choice.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';
import { testPool } from '../js/engine/practice-modes.js';

const load = path => JSON.parse(readFileSync(path));
const reviews = load('tools/boards/ocr/reviewed_written.json');
const exclusions = load('tools/boards/common/stimulus_review.json');
const configs = load('tools/boards/ocr/gcse_quals.json');

for (const code of ['J352', 'J198', 'J282', 'J310']) {
  test(code + ' preserves separate tasks, supplied instructions and shared marks', () => {
    let count = 0;
    for (const [pid, edition] of Object.entries(reviews)) {
      if (!pid.startsWith('OCR_' + code + '_')) continue;
      const { papers: [paper], questions } = load('data/packs/' + configs[code].slug + '/' + pid + '.json');
      const map = new Map(questions.map(q => [q.question_id, q]));
      const papersById = new Map([[pid, paper]]);
      const bundle = { subject: { subject_id: paper.subject_id }, questionsById: map, papersById };
      linkGroups(map, papersById);
      const selectable = new Set(testPool([...map.values()], papersById).map(q => q.question_id));
      for (const [suffix, row] of Object.entries(edition.units)) {
        const id = pid + '_' + suffix;
        const q = map.get(id);
        count++;
        assert.equal(q.marks, row.marks);
        assert.equal(q.part_label, row.label);
        assert.equal(q.provenance.question_paper_sha256, edition.qp);
        assert.equal(q.provenance.mark_scheme_sha256, edition.ms);
        assert.deepEqual(q.provenance.question_regions, row.qp);
        assert.deepEqual(q.provenance.scheme_regions, row.ms);
        assert.equal(q.primary_spec_points[0].endsWith('_' + row.point), true);
        const missing = row.missing || !!exclusions[pid]?.some(entry => entry.tasks[suffix]);
        assert.equal(Boolean(q.context?.required_stimulus_unavailable), !!missing, id);
        assert.equal(selectable.has(id), !missing, id);
        if (row.link) assert.equal(testPool([q], papersById).length, 0, id + ' needs its earlier part');
        if (row.link) {
          const previous = questions[questions.findIndex(part => part.question_id === id) - 1];
          assert.deepEqual(expandLinkedIds([id], map), [previous.question_id, id]);
          const snap = createTestSnapshot({ bundle, ids: [id], title: 'One printed task' });
          assert.equal(snap.totalMarks, previous.marks + q.marks);
          if (row.link === 'writing') {
            assert.equal(q.context.spag_for_question_id, previous.question_id);
            assert.equal(q.marks, 5);
          }
        }
        if (code === 'J352') {
          assert.equal(q.study_option, row.title);
          assert.equal(q.assessment_section, row.task);
          if (q.part_label.endsWith('(b)')) {
            const a = questions[questions.findIndex(part => part.question_id === id) - 1];
            assert.notEqual(a.provenance.scheme_regions.at(-1).page, row.ms.at(-1).page);
            assert.equal(a.study_option, row.title);
            assert.ok(q.context.full_question_pdf_url.includes('#page='));
          }
        }
        if (code === 'J282') {
          assert.equal(q.scheme_scope, 'full_question');
          assert.equal(row.qp.length, 2);
          assert.ok(!q.depends_on_question_ids?.length);
        }
      }
      for (const passage of edition.passages || []) {
        const section = questions.filter(q => passage.start < Number(q.question_number) && Number(q.question_number) <= passage.end);
        assert.ok(section.length > 0);
        for (const part of section) {
          assert.deepEqual(part.provenance.passage_regions, [passage.region]);
          assert.ok(part.context.intros.some(i => i.label.includes('vocabulary')));
        }
      }
      if (edition.depth_studies) {
        assert.deepEqual(paper.choice_choose, [1]);
        assert.deepEqual(paper.choice_groups[0].map(opt => opt.reduce((s, k) => s + map.get(k).marks, 0)), [45, 45, 45]);
      }
      const full = createTestSnapshot({bundle, ids: [...map.keys()], choices: paperChoiceGroups(paper), title: 'Paper'});
      assert.equal(full.totalMarks, paper.total_marks);
    }
    assert.ok(count > 0);
  });
}
