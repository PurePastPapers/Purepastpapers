import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import test from 'node:test';
import { validatePaper } from '../js/data/schema.js';
import { canAssignPaper, canSitPaper, paperSittingOptions } from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync(path));
for (const bank of ['aqabiology','aqacs']) {
  test(bank + ' separates missing compulsory material from the marks a student can attempt', () => {
    const path = 'data/imports/' + bank + '/unreviewed-packs/';
    for (const file of readdirSync(path).filter(f => f.endsWith('.json'))) {
      const original = read(path + file);
      const {papers: [paper], questions} = read('data/packs/' + bank + '/' + file);
      const byId = new Map(questions.map(q => [q.question_id,q]));
      const omitted = original.questions.filter(q => !byId.has(q.question_id));
      assert.ok(omitted.length > 0, file);
      assert.equal(paper.coverage_status,'partial');
      assert.equal(canSitPaper(paper, {hasQuestions:true,hasPaperPdf:true}),false);
      assert.equal(canAssignPaper(paper,byId),false);
      assert.equal(paperSittingOptions(paper,byId).interactive,false);
      assert.deepEqual(paper.excluded_questions, omitted.map(q => ({
        question_number:q.part_label || q.question_number, marks:q.marks, compulsory:true,
        reason:q.context.required_stimulus_unavailable,
      })),file);
      assert.equal(paper.available_marks + omitted.reduce((n,q) => n + q.marks,0), paper.total_marks);
      const issues = validatePaper(paper,{questionsById:byId,subjectId:paper.subject_id});
      assert.deepEqual(issues.filter(i => /marks add up/.test(i.message)),[]);
    }
  });
}

test('The retained Biology essays are alternatives, including on a partial Paper 3', () => {
  for (const [series,marks] of [['2020_NOVEMBER',75],['2022_JUNE',71],['2024_JUNE',66]]) {
    const {papers:[p],questions} = read('data/packs/aqabiology/AQA_7402_' + series + '_03.json');
    const essays = questions.filter(q => q.marks === 25).map(q => q.question_id);
    assert.equal(essays.length,2);
    assert.deepEqual(p.choice_groups,[essays]);
    assert.deepEqual(p.choice_choose,[1]);
    assert.equal(p.available_marks,marks);
    assert.match(p.choice_note,/one essay/i);
  }
});
