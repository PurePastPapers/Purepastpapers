import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { paperChoiceGroups, paperQuestionSelection } from '../js/engine/paper-choice.js';

const load = path => JSON.parse(readFileSync(path));
const reviews = load('tools/boards/edexcel/alevel_assessments.json');
const banks = { '9PS0': 'edxalpsych', '9ST0': 'edxalstats', '9CH0': 'edxalchem' };
for (const [code, bank] of Object.entries(banks)) {
  test(code + ' keeps the printed totals, complete schemes and every valid route', () => {
    const editions = Object.entries(reviews).filter(([id]) => id.startsWith('EDX_' + code + '_'));
    assert.ok(editions.length);
    for (const [id, review] of editions) {
      const { papers: [paper], questions } = load('data/packs/' + bank + '/' + id + '.json');
      assert.deepEqual(questions.map(q => q.marks), review.marks, id);
      const byId = new Map(questions.map(q => [q.question_id, q]));
      assert.deepEqual([...byId.keys()], paper.question_ids);
      for (const [i, q] of questions.entries()) {
        const p = q.provenance;
        const expected = review.questions[i + 1];
        assert.equal(q.question_number, String(i + 1));
        assert.equal(p.question_source_sha256, review.qp);
        assert.equal(p.scheme_source_sha256, review.ms);
        assert.deepEqual(p.source_regions, expected.qp);
        assert.deepEqual(p.scheme_regions, expected.ms);
        for (const field of ['source_regions', 'scheme_regions']) {
          let previous = questions[i - 1]?.provenance[field].at(-1);
          assert.ok(p[field].length > 0);
          for (const r of p[field]) {
            const [x, top, right, bottom] = r.bbox;
            assert.ok(x >= 0 && x < right && right <= 1 && top >= 0 && top < bottom && bottom <= 1);
            if (previous) assert.ok(r.page > previous.page ||
              (r.page === previous.page && top >= previous.bbox[3]), q.question_id + ' ' + field);
            previous = r;
          }
        }
        if (code === '9PS0') {
          assert.match(q.assessment_section, /^(?:Section [A-E]|Option [123]) · /);
          assert.ok(p.source_regions[0].page >= 8);
          assert.ok(q.context.official_resources.some(r => r.url === paper.full_paper_pdf_url + '#page=2'));
          assert.doesNotMatch(q.preview_text, /blank page|total for section|formulae and statistical tables/i);
        }
      }
      const groups = paperChoiceGroups(paper);
      const choices = code === '9PS0' && paper.paper_code === '02';
      assert.equal(groups.length, choices ? 1 : 0);
      for (const pick of choices ? [[[0]], [[1]], [[2]]] : [[]]) {
        const ids = choices ? paperQuestionSelection(paper, groups, pick, byId) : paper.question_ids;
        assert.equal(new Set(ids).size, ids.length);
        assert.equal(ids.reduce((sum, key) => sum + byId.get(key).marks, 0), paper.total_marks, id);
        if (choices) {
          const option = ids.map(key => byId.get(key)).filter(q => q.assessment_section.startsWith('Option'));
          assert.equal(option.length, 4);
          assert.ok(option.every(q => q.assessment_section.startsWith('Option ' + (pick[0][0] + 1))));
          assert.equal(option.reduce((sum, q) => sum + q.marks, 0), 36);
        }
      }
    }
  });
}
