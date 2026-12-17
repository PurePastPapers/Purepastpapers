import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {DISTINCT_WORKS, paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds, canSitPaper} from '../js/engine/paper-choice.js';
import {validatePaper} from '../js/data/schema.js';
import * as choices from '../js/engine/paper-choice.js';

test('a redacted compulsory source cannot be assigned as an interactive Politics sitting', () => {
  const pack = JSON.parse(readFileSync('data/packs/politics/AQA_7152_2022_JUNE_02.json'));
  const [paper] = pack.papers;
  const byId = new Map(pack.questions.map(q => [q.question_id, q]));
  assert.equal(choices.paperSittingOptions(paper, byId).interactive, false);
  assert.equal(choices.canAssignPaper(paper, byId), false);
});

test('one valid essay path stays available while unsuitable options keep their original positions', () => {
  const pack = JSON.parse(readFileSync('data/packs/gcsegeog/AQA_8035_2022_JUNE_02.json'));
  const [paper] = pack.papers;
  const byId = new Map(pack.questions.map(q => [q.question_id, q]));
  const sitting = choices.paperSittingOptions(paper, byId);
  assert.ok(sitting.interactive);
  assert.deepEqual([...sitting.groups[0].available], [0]);
  assert.equal(sitting.groups[0].options.length,4);
  assert.ok(choices.canAssignPaper(paper, byId));
  for (const hold of [{historical_only:true},{is_sample:true},{resources_only:true},{coverage_status:'partial'}]) {
    assert.equal(choices.canAssignPaper({...paper,...hold}, byId), false);
  }
});

test('a missing extract blocks paired options with shared tasks, retaining an independent route', () => {
  const ids = ['shared','a','b','c','d'];
  const rows = new Map(ids.map(id => [id, {marks: 5}]));
  rows.get('shared').context = {required_stimulus_unavailable:true};
  const paper = {question_ids:ids, total_marks:10, choice_groups:[[['shared','a'],['shared','b'],['c','d']]]};
  assert.deepEqual([...choices.paperSittingOptions(paper, rows).groups[0].available], [2]);
  rows.delete('d');
  assert.equal(choices.canAssignPaper(paper,rows), false);
});

test('a Spanish writing paper accepts two texts or one text and one film from different works', () => {
  const textA = {id: 'text-a', type: 'text', title: 'Text A'};
  const textB = {id: 'text-b', type: 'text', title: 'Text B'};
  const filmA = {id: 'film-a', type: 'film', title: 'Film A'};
  const filmB = {id: 'film-b', type: 'film', title: 'Film B'};
  const ids = ['01.1', '01.2', '02.1', '11.1', '12.1'];
  const questions = new Map(ids.map((id, index) => [id, {marks: 40, work: [textA, textA, textB, filmA, filmB][index]}]));
  const paper = {
    paper_id: 'SPANISH_P2', subject_id: 'SPANISH', paper_type: 'real_past_paper',
    title: 'Writing', total_marks: 80, duration_minutes: 120, question_ids: ids,
    choice_groups: [ids], choice_choose: [2], choice_rule: DISTINCT_WORKS,
  };
  const groups = paperChoiceGroups(paper);
  const choose = (...indexes) => paperQuestionSelection(paper, groups, [indexes], questions);
  assert.deepEqual(validatePaper(paper, {questionsById: questions, subjectId: paper.subject_id}), []);
  assert.deepEqual(choose(2, 0), ['01.1', '02.1']);
  assert.deepEqual(choose(1, 3), ['01.2', '11.1']);
  assert.deepEqual(paperSessionQuestionIds(paper, choose(1, 3), questions), ['01.2', '11.1']);
  assert.equal(choose(0, 1), null);
  assert.equal(choose(3, 4), null);
  assert.equal(choose(3), null);
  assert.deepEqual(paperSessionQuestionIds(paper, ['11.1', '12.1'], questions), []);
});

test('a full Politics past paper uses its official 77 marks with exactly one chosen essay', () => {
  const pack = JSON.parse(readFileSync(new URL('../data/packs/politics/AQA_7152_2022_JUNE_03.json', import.meta.url), 'utf8'));
  const [paper] = pack.papers;
  const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
  const groups = paperChoiceGroups(paper);
  const selected = paperQuestionSelection(paper, groups, [[2]]);
  assert.equal(paper.total_marks, 77);
  assert.equal(selected.length, paper.question_ids.length - 4);
  assert.deepEqual(paperSessionQuestionIds(paper, selected, questionsById), selected);
  assert.equal(paperQuestionSelection(paper, groups, [[]]), null);
  assert.equal(paperQuestionSelection(paper, groups, [[0, 1]]), null);
});

test('an answer-two section includes every part of each chosen option in paper order', () => {
  const paper = {
    question_ids: ['C', 'A1', 'A2', 'B1', 'B2', 'D'],
    choice_groups: [[['A1', 'A2'], ['B1', 'B2'], 'D']],
    choice_choose: [2],
    total_marks: 40,
  };
  const groups = paperChoiceGroups(paper);
  const selected = paperQuestionSelection(paper, groups, [[2, 0]]);
  assert.deepEqual(selected, ['C', 'A1', 'A2', 'D']);
  assert.equal(paperQuestionSelection(paper, groups, [[1, 8]]), null);
  const questionMap = new Map(selected.map(id => [id, {marks: 10}]));
  assert.deepEqual(paperSessionQuestionIds(paper, selected, questionMap), selected);
  questionMap.delete('A2');
  assert.deepEqual(paperSessionQuestionIds(paper, selected, questionMap), []);
});

test('options that share a question keep it when any option holding it is chosen (GCSE Geography June 2022 Paper 2)', () => {
  const pack = JSON.parse(readFileSync(new URL('../data/packs/gcsegeog/AQA_8035_2022_JUNE_02.json', import.meta.url), 'utf8'));
  const [paper] = pack.papers;
  const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
  const groups = paperChoiceGroups(paper);
  assert.equal(groups.length, 1);
  assert.equal(groups[0].options.length, 4);
  const numbers = (ids) => [...new Set(ids.map(id => questionsById.get(id).question_number))];
  const water = paperQuestionSelection(paper, groups, [[2]]);
  assert.deepEqual(numbers(water), ['1', '3', '5']);
  const sectionB = paperQuestionSelection(paper, groups, [[0]]);
  assert.deepEqual(numbers(sectionB), ['1', '2']);
  // Question 3.1 was removed for copyright, so each option is one mark short of the official 63 and the
  // paper is sat from the original source (an empty list), as for other booklets with an excluded part.
  const marks = (ids) => ids.reduce((sum, id) => sum + questionsById.get(id).marks, 0);
  assert.equal(marks(sectionB), 63);
  assert.equal(marks(water), 62);
  assert.deepEqual(paperSessionQuestionIds(paper, sectionB, questionsById), sectionB);
});

test('paper sitting requires indexed questions or a paper-specific PDF', () => {
  const paper = { total_marks: 80 };
  const availability = (paper, hasQuestions, hasPaperPdf) => canSitPaper(paper, { hasQuestions, hasPaperPdf });
  assert.equal(availability(paper, false, false), false);
  assert.equal(availability(paper, false, true), true);
  assert.equal(availability(paper, true, false), true);
  assert.equal(availability({ ...paper, available_marks: 40 }, true, true), false);
  assert.equal(availability({ ...paper, resources_only: true }, false, true), false);
});

test('an unindexed required question blocks interactive sitting even when available marks match', () => {
  const paper = { total_marks: 10 };
  const questions = new Map([['available', { marks: 10 }]]);
  assert.deepEqual(paperSessionQuestionIds(paper, ['available'], questions), ['available']);
  assert.deepEqual(paperSessionQuestionIds(paper, ['available', 'missing'], questions), []);
});
