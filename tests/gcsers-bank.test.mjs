import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {createSpecIndex} from '../js/engine/spec-index.js';
import {validateBundle} from '../js/data/schema.js';
import {testPool} from '../js/engine/practice-modes.js';
import {paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds} from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url)));
const spec = read('../data/specs/AQA_GCSE_RS_8062.json');
const index = createSpecIndex(); index.add(spec);
for (const [year, series] of [[2020,'NOVEMBER'],[2021,'NOVEMBER'],[2022,'JUNE'],[2023,'JUNE'],[2024,'JUNE'],[2025,'JUNE']]) for (const component of ['13','15']) test(`${year} ${component}: complete religion booklet, source links and tariff`, () => {
  const {papers, questions} = read(`../data/packs/gcsers/AQA_8062_${year}_${series}_${component}.json`);
  const [paper] = papers;
  assert.equal(questions.length, 10);
  assert.deepEqual(questions.map(q => q.marks), [1,2,4,5,15,1,2,4,5,12]);
  assert.equal(questions.reduce((sum, q) => sum + q.marks, 0), 51);
  assert.equal(paper.total_marks, 51);
  assert.deepEqual(paper.question_ids, questions.map(q => q.question_id));
  assert.equal(questions.filter(q => q.provenance.spag_marks_included).length, 1);
  for (const q of questions) {
    assert.match(q.context.official_resources[0].url, /#page=\d+$/);
    assert.match(q.provenance.scheme_source_url, /#page=\d+$/);
    assert.equal(q.primary_spec_points.length, 1);
  }
  const subject = {subject_id: 'AQA_GCSE_RS_8062'};
  assert.deepEqual(validateBundle({subject, papers, questions, questionsById: new Map(questions.map(q => [q.question_id, q]))}, index), []);
  assert.equal(testPool(questions, new Map([[paper.paper_id, paper]])).length, 10);
});
for (const [year, series] of [[2020,'NOVEMBER'],[2021,'NOVEMBER'],[2022,'JUNE'],[2023,'JUNE'],[2024,'JUNE'],[2025,'JUNE']]) test(`${year} 2A: choose four content-only themes; SPaG is never multiplied`, () => {
  const {papers, questions} = read(`../data/packs/gcsers/AQA_8062_${year}_${series}_2A.json`);
  const [paper] = papers;
  assert.equal(questions.length, 30);
  assert.deepEqual(paper.choice_choose, [4]);
  assert.equal(paper.choice_groups[0].length, 6);
  assert.deepEqual(paper.choice_groups[0].map(group => group.length), [5,5,5,5,5,5]);
  assert.deepEqual(questions.map(q => q.marks), Array(6).fill([1,2,4,5,12]).flat());
  assert.equal(paper.total_marks, 96);
  assert.equal(paper.official_maximum_marks, 99);
  assert.equal(paper.omitted_paper_spag_marks, 3);
  const byId = new Map(questions.map(q => [q.question_id, q]));
  const selection = paperQuestionSelection(paper, paperChoiceGroups(paper), [[0,2,4,5]], byId);
  assert.equal(selection.length, 20);
  assert.equal(paperSessionQuestionIds(paper, selection, byId).length, 20);
  assert.equal(selection.reduce((sum, id) => sum + byId.get(id).marks, 0), 96);
  assert.match(paper.choice_note, /not scored here/);
  assert.ok(questions.every(q => !q.provenance.spag_marks_included));
  assert.deepEqual(validateBundle({subject: {subject_id: 'AQA_GCSE_RS_8062'}, papers, questions, questionsById: new Map(questions.map(q => [q.question_id, q]))}, index), []);
  assert.equal(testPool(questions, new Map([[paper.paper_id, paper]])).length, 30);
});
for (const sample of ['SAM1','SAM2','SAM2026']) for (const component of ['13','15']) test(`${sample} ${component}: official specimen, correct assessment tariffs`, () => {
  const {papers, questions} = read(`../data/packs/gcsers/AQA_8062_${sample}_${component}.json`);
  const [paper] = papers;
  const tariff = sample === 'SAM2026' ? [1,1,4,6,15,1,1,4,6,12] : [1,2,4,5,15,1,2,4,5,12];
  assert.equal(paper.is_official_sample, true);
  assert.ok(questions.every(q => q.is_official_sample));
  assert.deepEqual(questions.map(q => q.marks), tariff);
  assert.equal(questions.reduce((sum,q) => sum+q.marks,0), 51);
  assert.deepEqual(validateBundle({subject: {subject_id:'AQA_GCSE_RS_8062'}, papers, questions, questionsById: new Map(questions.map(q => [q.question_id,q]))}, index), []);
  assert.equal(testPool(questions, new Map([[paper.paper_id, paper]])).length, 10);
});
for (const sample of ['SAM1','SAM2','SAM2026']) test(`${sample} 2A: specimen themes preserve choice and exclude shared SPaG`, () => {
  const {papers, questions} = read(`../data/packs/gcsers/AQA_8062_${sample}_2A.json`);
  const [paper] = papers; const byId = new Map(questions.map(q => [q.question_id,q]));
  assert.equal(paper.is_official_sample,true);
  assert.deepEqual(questions.map(q => q.marks),Array(6).fill(sample === 'SAM2026' ? [1,1,4,6,12] : [1,2,4,5,12]).flat());
  const selection=paperQuestionSelection(paper,paperChoiceGroups(paper),[[0,1,2,3]],byId);
  assert.equal(paperSessionQuestionIds(paper,selection,byId).length,20);
  assert.equal(selection.reduce((sum,id)=>sum+byId.get(id).marks,0),96);
  assert.equal(paper.official_maximum_marks,99);
  assert.deepEqual(validateBundle({subject:{subject_id:'AQA_GCSE_RS_8062'},papers,questions,questionsById:byId},index),[]);
});

test('all RS parts contain full visible prompts with printed choices and evaluation instructions', () => {
  const paths = readdirSync(new URL('../data/packs/gcsers/', import.meta.url)).filter(name => name.endsWith('.json'));
  assert.equal(paths.length, 27);
  let count = 0;
  for (const name of paths) {
    const {questions} = read(`../data/packs/gcsers/${name}`);
    for (const q of questions) {
      const prompt = q.content.question_html;
      assert.ok(prompt?.startsWith('<p>'), q.question_id);
      assert.doesNotMatch(prompt, /\bbox<\/p>|[\uE000-\uF8FF]/, q.question_id);
      if (q.multiple_choice) for (const option of ['A.', 'B.', 'C.', 'D.']) assert.ok(prompt.includes(`<li>${option} `), `${q.question_id} ${option}`);
      if (q.extended_response) { assert.match(prompt, /Evaluate this statement/); assert.ok((prompt.match(/<li>/g) || []).length >= 4); }
      assert.ok(q.provenance.scheme_source_url && q.context.official_resources[0].url);
      count++;
    }
  }
  assert.equal(count, 450);
});

test('religion booklet choices preserve the tick instruction and omit the far-right mark box', () => {
  const { questions } = read('../data/packs/gcsers/AQA_8062_2025_JUNE_13.json');
  const prompt = questions[0].content.question_html;
  assert.match(prompt, /<p>Put a tick \(✓\) in the box next to the correct answer\.<\/p>/);
  assert.match(prompt, /<li>D\. Resurrection<\/li>/);
  const themes = read('../data/packs/gcsers/AQA_8062_2025_JUNE_2A.json');
  assert.doesNotMatch(themes.questions[0].content.question_html, /Put a tick/);
});

test('multiple-choice options do not include the printed mark-box number', () => {
  for (const file of readdirSync(new URL('../data/packs/gcsers/', import.meta.url)).filter(f => f.endsWith('.json'))) {
    const pack = JSON.parse(readFileSync(new URL('../data/packs/gcsers/' + file, import.meta.url), 'utf8'));
    for (const q of pack.questions.filter(q => q.multiple_choice)) {
      assert.doesNotMatch(q.content.question_html, /<li>D\. [^<]* 1<\/li>/, q.question_id);
    }
  }
});

test('inline multiple-choice schemes match the displayed answer and retain the official source', () => {
  let count = 0;
  const norm = value => value.toLowerCase().replace(/[^a-z0-9]/g, '');
  for (const file of readdirSync(new URL('../data/packs/gcsers/', import.meta.url)).filter(f => f.endsWith('.json'))) {
    const pack = JSON.parse(readFileSync(new URL('../data/packs/gcsers/' + file, import.meta.url), 'utf8'));
    for (const q of pack.questions.filter(q => q.multiple_choice)) {
      const scheme = q.content.mark_scheme_html;
      if (q.question_id === 'AQA_8062_SAM2_15_Q01_P01') { assert.match(scheme, /Award the mark for B \(Justice\)/); assert.match(q.content.question_html, /B\. Justice/); continue; }
      const answer = scheme.match(/^<p>Answer: ([A-D]) (.+)<\/p>$/);
      assert.ok(answer, q.question_id);
      const choice = q.content.question_html.match(new RegExp(`<li>${answer[1]}\\. ([^<]+)</li>`));
      assert.ok(choice, q.question_id);
      assert.equal(norm(answer[2]), norm(choice[1]), q.question_id);
      assert.equal(q.marks, 1);
      assert.match(q.provenance.inline_scheme_source_sha256, /^[0-9a-f]{64}$/);
      assert.ok(q.provenance.scheme_source_url);
      count++;
    }
  }
  assert.equal(count, 89);
});

test('written schemes cover every part, evaluation levels and included SPaG', () => {
  let count = 0;
  for (const file of readdirSync(new URL('../data/packs/gcsers/', import.meta.url)).filter(f => f.endsWith('.json'))) {
    const pack = JSON.parse(readFileSync(new URL('../data/packs/gcsers/' + file, import.meta.url), 'utf8'));
    for (const q of pack.questions.filter(q => !q.multiple_choice)) {
      const scheme = q.content.mark_scheme_html;
      assert.ok(scheme.length > 100, q.question_id);
      assert.match(scheme, /Target:\s*AO/i, q.question_id);
      if (q.part_label.endsWith('.5')) assert.match(scheme, /Level/i, q.question_id);
      if (q.provenance.spag_marks_included) assert.match(scheme, /Spelling, punctuation and grammar \(3 marks\)/i, q.question_id);
      assert.match(q.provenance.inline_scheme_source_sha256, /^[0-9a-f]{64}$/);
      assert.ok(q.provenance.scheme_source_url);
      count++;
    }
  }
  assert.equal(count, 360);
});
