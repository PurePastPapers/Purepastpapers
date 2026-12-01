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
