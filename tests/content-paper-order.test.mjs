import { readFileSync } from 'node:fs';
import { linkGroups, expandLinkedIds } from '../js/engine/linked-parts.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import { reconcilePaperQuestions } from '../js/data/content-repository.js';

test('a complete paper keeps the printed section order when numbering restarts', () => {
  const paper_id = 'EDUQAS_C720QS_2025_SUMMER_C2';
  const question_ids = ['08', '21', '31', '32'].map(id => `${paper_id}_Q${id}_U01`);
  const paper = { paper_id, question_ids };
  const papersById = new Map([[paper_id, paper]]);
  const numbers = ['8', '21', '3.1', '3.2'];
  const questionsById = new Map(question_ids.map((id, index) => [id, { paper_id, question_id: id, question_number: numbers[index] }]));
  reconcilePaperQuestions(papersById, questionsById);
  assert.deepEqual(paper.question_ids, question_ids);
});

test('an incomplete overlay receives its omitted questions in numeric order', () => {
  const paper = { paper_id: 'P', question_ids: ['Q10', 'Qother', 'Qmissing'] };
  const questionsById = new Map([
    ['Q10', { paper_id: 'P', question_id: 'Q10', question_number: '10' }],
    ['Q2', { paper_id: 'P', question_id: 'Q2', question_number: '2' }],
    ['Qother', { paper_id: 'other', question_id: 'Qother', question_number: '1' }],
  ]);
  reconcilePaperQuestions(new Map([['P', paper]]), questionsById);
  assert.deepEqual(paper.question_ids, ['Q2', 'Q10']);
});

test('OCR PE overlays put the split parts in their printed positions before grouping', () => {
  const load = name => JSON.parse(readFileSync(new URL('../data/packs/' + name + '.json', import.meta.url)));
  const overlay = load('jpe-scored-parts');
  const packs = overlay.papers.map(p => load('jpe/' + p.paper_id));
  const questions = new Map([...packs, overlay].flatMap(pack => pack.questions.map(q => [q.question_id, q])));
  const papers = new Map(overlay.papers.map((p, i) => [p.paper_id, { ...packs[i].papers[0], ...structuredClone(p) }]));
  const ids = [...questions.keys()].sort();
  reconcilePaperQuestions(papers, questions);
  for (const printed of overlay.papers) {
    const live = [...questions.values()].filter(q => q.paper_id === printed.paper_id && !q.historical_only);
    assert.deepEqual(live.map(q => q.question_id), printed.question_ids, printed.paper_id);
    assert.equal(live.reduce((n, q) => n + q.marks, 0), papers.get(printed.paper_id).total_marks);
  }
  assert.deepEqual([...questions.keys()].sort(), ids);
  // The replaced parent must still open in an earlier session.
  assert.equal(questions.get('OCR_J587_2025_JUNE_P1_Q01').historical_only, true);
  assert.equal(questions.get('OCR_J587_2025_JUNE_P1_Q01').marks, 5);
});

test('a misplaced imported part can use its prerequisite after reconciling paper order', () => {
  const paper = { paper_id: 'P', question_ids: ['X', 'Z', 'Y'] };
  const qs = new Map(['Y', 'Z', 'X'].map(id => [id, { question_id: id, paper_id: 'P', marks: 1,
    depends_on_question_ids: id === 'Z' ? ['X'] : [] }]));
  const papers = new Map([['P', paper]]);
  reconcilePaperQuestions(papers, qs);
  linkGroups(qs, papers);
  assert.deepEqual(expandLinkedIds(['Z'], qs), ['X', 'Z']);
  assert.deepEqual([...qs.keys()], paper.question_ids);
});
