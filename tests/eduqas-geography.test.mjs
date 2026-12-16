import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { expandLinkedIds, linkGroups } from '../js/engine/linked-parts.js';
import { paperChoiceGroups } from '../js/engine/paper-choice.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const published = read('packs/index.json').packs;
const papers = published.filter(p => /^eqgeog[ab]\//.test(p.file)).map(row => read('packs/' + row.file));

test('Geography SPaG marks assess the essay, retaining separate limits in printed order', () => {
  assert.ok(papers.length > 0);
  for (const { papers: [paper], questions } of papers) {
    const map = new Map(questions.map(q => [q.question_id, q]));
    const papersById = new Map([[paper.paper_id, paper]]);
    linkGroups(map, papersById);
    const units = questions.filter(q => q.part_label.endsWith(' SPaG'));
    assert.equal(units.length, 1, paper.paper_id);
    const [spag] = units;
    const essay = questions[questions.indexOf(spag) - 1];
    const ids = [essay.question_id, spag.question_id];
    assert.equal(spag.part_label, essay.part_label + ' SPaG');
    assert.equal(spag.marks, 4);
    assert.ok([8, 12].includes(essay.marks));
    assert.deepEqual(expandLinkedIds([spag.question_id], map), ids);
    assert.deepEqual(expandLinkedIds([essay.question_id], map), ids);
    assert.deepEqual(spag.depends_on_question_ids, [essay.question_id]);
    assert.ok(spag.primary_spec_points[0].endsWith('_SKILL_SPAG'));
    assert.ok(spag.provenance.scheme_regions.at(-1).page > 3);
    const bundle = { subject: { subject_id: essay.subject_id }, questionsById: map, papersById };
    const saved = createTestSnapshot({ bundle, ids: [spag.question_id], title: 'Essay and SPaG' });
    assert.equal(saved.totalMarks, essay.marks + spag.marks);
    assert.deepEqual(saved.groups.flatMap(group => group.parts.map(p => p.maxMarks)), [essay.marks, 4]);
    const full = createTestSnapshot({ bundle, ids: [...map.keys()], choices: paperChoiceGroups(paper), title: 'Full paper' });
    assert.equal(full.totalMarks, paper.total_marks);
  }
});

test('The South Africa trade essay is 2(d), following the earlier 2(c)(iii)', () => {
  const { questions } = read('packs/eqgeoga/EDUQAS_C111QS_2020_AUTUMN_2.json');
  const index = questions.findIndex(q => q.question_id.endsWith('_Q02_P21'));
  assert.deepEqual(questions.slice(index - 1, index + 2).map(q => q.part_label), ['2(c)(iii)', '2(d)', '2(d) SPaG']);
  assert.ok(questions[index].provenance.source_regions[0].bbox[1] < 0.114);
  assert.equal(questions[index].provenance.scheme_regions[0].page, 12);
});

for (const year of [2024, 2025]) {
  test('The tick table stays with its own question in the shared fieldwork paper, ' + year, () => {
    for (const { papers: [p], questions } of papers.filter(pack => pack.papers[0].paper_id.endsWith(year + '_SUMMER_3'))) {
      const i = questions.findIndex(q => q.part_label === (year === 2024 ? '3(f)' : '3(d)'));
      const table = questions[i].provenance.source_regions.at(-1);
      const next = questions[i + 1].provenance.source_regions[0];
      assert.ok(table.bbox[3] >= (year === 2024 ? 0.394 : 0.869), p.paper_id);
      assert.equal(next.page, table.page + 1);
    }
  });
}

test('Summer 2023 component 2 offers either Q3 or Q4 and prints the graph before the factors', () => {
  const { papers: [p], questions } = read('packs/eqgeoga/EDUQAS_C111QS_2023_SUMMER_2.json');
  const [options] = paperChoiceGroups(p);
  assert.equal(options?.count, 1);
  assert.deepEqual(options.options, [3, 4].map(number =>
    questions.filter(q => q.question_number === String(number)).map(q => q.question_id)));
  assert.deepEqual(p.question_ids, questions.map(q => q.question_id));
  assert.deepEqual(questions.slice(-8, -6).map(q => q.part_label), ['3(a)(i)', '3(a)(ii)']);
  const graph = questions.at(-8);
  assert.equal(graph.question_id, p.paper_id + '_Q03_P26');
  assert.ok(graph.provenance.source_regions[0].bbox[3] < 0.73);
  assert.ok(graph.context.stem_image_url.endsWith('Q03_A_stem.webp'));
  assert.equal(questions.at(-6).provenance.scheme_regions[0].page, 15);
});

test('The 2019 Geography B answers open on their own scheme pages after the general guidance', () => {
  const { questions } = read('packs/eqgeogb/EDUQAS_C112QS_2019_SUMMER_1.json');
  for (const [label, page] of [['1(a)(i)', 5], ['1(b)(iv)', 7], ['1(c)(ii)', 8], ['1(d)', 9]]) {
    const q = questions.find(q => q.part_label === label);
    assert.equal(q.provenance.scheme_regions[0].page, page);
    assert.equal(q.scheme_question_number, label);
  }
});
