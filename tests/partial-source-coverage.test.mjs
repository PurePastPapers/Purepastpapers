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

import { paperCoverageDetails } from '../js/ui/assessment-resources.js';

test('Paper details distinguish missing material and syllabus changes from set text choices', () => {
  const page = file => String(paperCoverageDetails(read('data/packs/' + file + '.json').papers[0]));
  const english = page('gcseenglang/AQA_8700_2022_JUNE_P1');
  assert.match(english, /40 of 80 marks available/);
  assert.match(english, /<details/);
  for (const n of [1,2,3,4]) assert.match(english, new RegExp('Q' + n + ' '));
  assert.equal(english.split('removes the reading extract').length, 2);
  assert.doesNotMatch(english, /Q5 /);
  const anthology = page('gcseenglit/EDUQAS_C720QS_2017_SUMMER_C1');
  assert.match(anthology, /2027 anthology/);
  assert.match(anthology, /Q7\.1 /);
  assert.doesNotMatch(anthology, /Romeo and Juliet/);
  const psych = page('psychology/AQA_7182_2020_NOVEMBER_01');
  assert.match(psych, /Version 1\.4/);
  assert.match(psych, /Q5\.1 \(1 mark\)/);
  assert.match(psych, /long-term memory/);
  assert.match(page('appsci/OCR_F180_SAMPLE'), /Q11\(a\)\(i\) \(2 marks\)/);
});

test('Show original source qualifications once, without mislabelling a demo or injecting source text', () => {
  const text = String(paperCoverageDetails({ source_note:'<source>', sample_note:'Exemplar',
    pre_release_article_note:'Article unavailable', coverage_note:'Shared', practice_coverage_note:'Shared',
    excluded_questions:[{question_number:'01',missing_stimulus:['Extract A'],reason:'Omitted by AQA.'}] }));
  assert.match(text, /&lt;source&gt;/);
  for (const phrase of ['Shared','Article unavailable','Extract A','Exemplar','Q01']) assert.equal(text.split(phrase).length, 2);
  assert.equal(String(paperCoverageDetails({is_sample:true, sample_note:'Demo'})), '');
});
