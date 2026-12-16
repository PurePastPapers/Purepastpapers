import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const pid = 'EDUQAS_GCSE_ENGLANG_C700QS';
const packs = read('packs/index.json').packs.filter(x => x.subject_id === pid).map(row => read('packs/' + row.file));
const writing = 'EDUQAS_C700QS_C1_W1';

test('C700 U10 keeps the four creative titles as one 40-mark Q11, separate from reading Q5', () => {
  assert.ok(packs.length > 0);
  for (const { questions, papers: [paper] } of packs.filter(x => x.papers[0].paper_code === 'U10')) {
    const q = questions.at(-1);
    assert.equal(q.question_id, paper.paper_id + '_Q05_P06'); // stable saved-work key
    assert.equal(q.question_number, '11', paper.paper_id);
    assert.equal(q.parent_question_id, paper.paper_id + '_Q11');
    assert.equal(q.part_label, '11');
    assert.equal(q.marks, 40);
    assert.equal(q.scheme_question_number, '11');
    assert.deepEqual(q.primary_spec_points, [writing]);
    assert.equal(q.provenance.source_regions.length, 1);
    const [choices] = q.provenance.source_regions;
    assert.equal(choices.page, 3);
    assert.ok(choices.bbox[1] < 0.15 && choices.bbox[3] > 0.50);
    const evaluation = questions.at(-2);
    assert.equal(evaluation.part_label, '5');
    assert.equal(evaluation.marks, 10);
    assert.equal(evaluation.provenance.scheme_regions.at(-1).page + 1, q.provenance.scheme_regions[0].page);
    assert.equal(q.context?.official_resources?.length ?? 0, 0);
  }
  const spec = read('specs/' + pid + '.json');
  assert.ok(spec.point_order.includes(writing));
  assert.ok(spec.sections[0].topics[0].points.some(point => point.id === writing));
});

test('C700 U20 selects extracts for Q11–16 and just the writing instructions for Q21 and Q22', () => {
  for (const { questions, papers: [paper] } of packs.filter(x => x.papers[0].paper_code === 'U20')) {
    const numbers = [...new Set(questions.map(q => q.question_number))];
    assert.deepEqual(numbers, ['11', '12', '13', '14', '15', '16', '21', '22']);
    const firstPart = questions[4];
    assert.equal(firstPart.part_label, '13(a)', paper.paper_id);
    assert.equal(firstPart.scheme_question_number, '13');
    assert.deepEqual(firstPart.primary_spec_points, ['EDUQAS_C700QS_C2_R4']);
    assert.equal(firstPart.content.mark_scheme_image_url, questions[5].content.mark_scheme_image_url);
    for (const q of questions) {
      const number = Number(q.question_number);
      const resources = q.context?.official_resources ?? [];
      assert.equal(resources.length, number >= 21 ? 0 : number >= 15 ? 2 : 1, q.question_id);
      if (number >= 21) {
        assert.deepEqual(q.provenance.context_regions.map(r => r.page), [4]);
        assert.ok(q.provenance.scheme_regions.length >= 2);
      } else if (number >= 13) {
        assert.ok(resources.some(x => x.url === paper.full_paper_pdf_url + '#page=3'));
        assert.notEqual(q.context.stem_image_url, questions[0].context.stem_image_url);
      }
    }
  }
});

test('C700 gives a direct link to each embedded or separate resource, with no double-counted tariffs', () => {
  for (const { questions, papers: [paper] } of packs) {
    assert.equal(questions.reduce((n, q) => n + q.marks, 0), paper.total_marks);
    assert.equal(new Set(questions.map(q => q.part_label)).size, questions.length);
    const insert = paper.resource_booklet_pdf_url ?? paper.full_paper_pdf_url + '#page=' + (paper.paper_code === 'U10' ? 5 : 6);
    assert.equal(questions[0].context.official_resources[0].url, insert);
  }
});
