import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds, DISTINCT_WORKS } from '../js/engine/paper-choice.js';
import { questionSchemePdfLinks } from '../js/engine/question-resources.js';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));

for (const [sid, bank, count] of [
  ['EDX_ALEVEL_FREN_9FR0', 'edxalfrench', 7],
  ['EDX_ALEVEL_GERM_9GN0', 'edxalgerman', 5],
]) {
  test(sid + ' includes the translation, two books or a book and a film, and separate assessment grids', () => {
    const source = read('papers/' + sid + '.json').filter(p => p.paper_code === '02' && !p.resources_only);
    assert.ok(source.length >= count);
    for (const entry of source) {
      const { papers: [paper], questions } = read('packs/' + bank + '/' + entry.paper_id + '.json');
      assert.equal(paper.choice_rule, DISTINCT_WORKS, paper.paper_id);
      assert.deepEqual(entry.choice_groups, paper.choice_groups);
      assert.deepEqual(entry.question_ids, []);
      assert.deepEqual(paper.question_ids, questions.map(q => q.question_id));
      assert.equal(questions.length, 26);
      const map = new Map(questions.map(q => [q.question_id, q]));
      const [translation, ...essays] = questions;
      assert.equal(translation.marks, 20);
      assert.equal(translation.estimated_minutes, 30);
      assert.equal(new Set(essays.map(q => q.work.id)).size, 25);
      assert.equal(essays.filter(q => q.work.type === 'text').length, 13);
      for (const [i, essay] of essays.entries()) {
        assert.equal(essay.question_number, String(i + 2));
        assert.equal(essay.marks, 50);
        assert.equal(essay.estimated_minutes, 65);
        assert.ok(essay.preview_text.includes(essay.work.title));
        const [grid, indicative] = questionSchemePdfLinks(essay);
        assert.ok(grid.url.endsWith('#page=' + essay.scheme_pdf_pages.grid));
        assert.ok(indicative.url.endsWith('#page=' + essay.provenance.scheme_regions[0].page));
        assert.equal(essay.primary_spec_points[0], 'EDX_' + paper.spec_code + (i < 13 ? '_LIT' : '_FILM'));
      }
      const groups = paperChoiceGroups(paper);
      assert.equal(groups.length, 1);
      let valid = 0;
      for (let i = 0; i < 25; i++) for (let j = i; j < 25; j++) {
        const chosen = paperQuestionSelection(paper, groups, [[i, j]], map);
        if (i === j || i >= 13) {
          assert.equal(chosen, null);
          continue;
        }
        valid++;
        const expected = [translation, essays[i], essays[j]].map(q => q.question_id);
        assert.deepEqual(chosen, expected);
        assert.deepEqual(paperSessionQuestionIds(paper, chosen, map), expected);
        assert.equal(chosen.reduce((m, id) => m + map.get(id).marks, 0), 120);
        assert.equal(chosen.reduce((m, id) => m + map.get(id).estimated_minutes, 0), 160);
      }
      assert.equal(valid, 234);
      if (bank === 'edxalfrench') assert.equal(questions[19].work.title, 'Intouchables');
    }
  });
}

for (const [sid, bank, lastTranslationPages] of [
  ['EDX_ALEVEL_FREN_9FR0','edxalfrench',[11,22,22,16,18,20,24]],
  ['EDX_ALEVEL_GERM_9GN0','edxalgerman',[14,15,16,16,16,16,18]],
]) {
  test(sid + ' separates reading and translation from the audio questions and transcripts', () => {
    const papers = read('papers/' + sid + '.json').filter(p => p.paper_code === '01' && !p.resources_only);
    assert.equal(papers.length,7);
    for (const {paper_id:id,year} of papers) {
      const {papers:[paper],questions} = read('packs/' + bank + '/' + id + '.json');
      assert.deepEqual(questions.map(q => q.question_number),['5','6','7','8','9','10'],id);
      assert.deepEqual(questions.map(q => q.marks),[4,4,6,8,8,20]);
      assert.equal(paper.total_marks,80);
      assert.match(paper.practice_coverage_note,/30 marks.*recording/);
      assert.deepEqual(questions.map(q => q.estimated_minutes),[7,7,10,13,13,20]);
      assert.deepEqual(questions.map(q => q.question_id),paper.question_ids);
      for (const q of questions) {
        assert.match(q.preview_text, q.question_number === '10' ? /^Translate/ : /^L(?:is|es)/);
        assert.match(q.primary_spec_points[0],q.question_number === '10' ? /_TRANS_EN$/ : /_READ$/);
      }
      const first = questions[0], reading = questions.at(-2), translation = questions.at(-1);
      assert.equal(first.provenance.source_regions[0].page,8);
      assert.equal(translation.provenance.source_regions.length,1);
      const end = reading.provenance.scheme_regions.at(-1);
      const start = translation.provenance.scheme_regions[0];
      assert.ok(end.page < start.page || end.page === start.page && end.bbox[3] <= start.bbox[1]);
      assert.equal(translation.provenance.scheme_regions.at(-1).page,lastTranslationPages[year-2019]);
    }
  });
}
