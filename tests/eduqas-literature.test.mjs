import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const subject = { subject_id: 'EDUQAS_ALEVEL_ENGLIT_A720QS' };
const published = read('papers/' + subject.subject_id + '.json').filter(p => p.paper_code === '3');
const papers = published.map(p => read('packs/eqalenglit/' + p.paper_id + '.json'));

test('Unseen texts counts one 50-mark passage and one 30-mark poem with their advised timings', () => {
  assert.ok(papers.length >= 9);
  for (const [i, { papers: [paper], questions }] of papers.entries()) {
    assert.equal(published[i].total_marks, 80);
    assert.equal(paper.total_marks, 80);
    const questionsById = new Map(questions.map(q => [q.question_id, q]));
    const bundle = { subject, questionsById, papersById: new Map([[paper.paper_id, paper]]) };
    const groups = paperChoiceGroups(paper);
    assert.deepEqual(groups.map(g => [g.count, g.options.length]), [[1, 2], [1, 2]]);
    for (const a of [0, 1]) for (const b of [0, 1]) {
      const ids = paperQuestionSelection(paper, groups, [[a], [b]], questionsById);
      assert.deepEqual(paperSessionQuestionIds(paper, ids, questionsById), ids);
      assert.deepEqual(ids.map(id => questionsById.get(id).marks), [50, 30]);
      assert.deepEqual(ids.map(id => questionsById.get(id).estimated_minutes), [75, 45]);
    }
    assert.equal(paperQuestionSelection(paper, groups, [[0, 1], []], questionsById), null);
    const saved = createTestSnapshot({ bundle, ids: paper.question_ids, choices: groups, title: 'Unseen texts' });
    assert.equal(saved.totalMarks, paper.total_marks);
  }
});

test('Each unseen task includes the printed text, section guidance and shared assessment grid', () => {
  for (const { questions } of papers) {
    for (const [i, q] of questions.entries()) {
      const { source_regions: prompt, scheme_regions: marking } = q.provenance;
      assert.ok(prompt.at(-1).bbox[3] >= 0.90, q.question_id);
      assert.ok(prompt.some(r => r.page === questions[i - i % 2].provenance.source_regions[0].page));
      if (i < 2) assert.ok(new Set(prompt.map(r => r.page)).size >= 2);
      assert.ok(marking.length >= 3);
      const other = questions[i ^ 1].provenance.scheme_regions;
      assert.equal(marking.at(-1).page, other.at(-1).page);
      assert.equal(marking[0].page, other[0].page);
      assert.notDeepEqual(marking, other);
    }
  }
});
