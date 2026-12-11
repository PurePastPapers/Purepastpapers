import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { filterQuestions } from '../js/engine/filter-engine.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { createTestSnapshot, resolveTestSnapshot } from '../js/engine/test-snapshot.js';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const subject = 'EDX_ALEVEL_BIOA_9BI0';
const source = read(`data/specs/${subject}.json`);
const reviews = read('tools/boards/edexcel/biology_b_topic_reviews.json');
const entries = read('data/packs/index.json').packs.filter(entry => entry.subject_id === subject);
const packs = entries.map(entry => read('data/packs/' + entry.file));
const questions = packs.flatMap(pack => pack.questions);
const official = 'EDX_9BI0_B_';
const sourceReviewed = 'source-reviewed against Pearson Biology B question papers, mark schemes and specification (Issue 4)';
const keywordMatch = 'keyword match against specification topic headings';
const componentTopics = {
  '01': [1, 2, 3, 4, 5, 6, 7],
  '02': [1, 2, 3, 4, 8, 9, 10],
  '03': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
};
const holds = ['EDX_9BI0_2023_JUNE_02_Q03_U01', 'EDX_9BI0_2023_JUNE_02_Q04_U01'];

test('Biology B practice questions use the source-reviewed specification topics', () => {
  const specIndex = createSpecIndex();
  specIndex.add(source);
  const usedReviews = new Set();
  for (const { papers: [paper], questions: units } of packs) {
    const id = paper.paper_id;
    const allowed = componentTopics[id.slice(-2)];
    assert.equal(units.reduce((total, unit) => total + unit.marks, 0), paper.total_marks, id);
    for (const unit of units) {
      if (unit.include_in_custom_pool === false) continue;
      const refs = reviews[id]?.[unit.question_number];
      assert.ok(refs?.length, unit.question_id);
      assert.deepEqual(unit.spec_tag_review, { source_url: source.source_url, references: refs });
      assert.equal(unit.provenance.topic_basis, sourceReviewed, unit.question_id);
      const roots = [...new Set(refs.map(ref => Number(ref.split('.')[0])))];
      assert.ok(roots.every(root => allowed.includes(root)), unit.question_id);
      assert.deepEqual(unit.primary_spec_points, roots.map(root => official + root), unit.question_id);
      assert.ok(unit.primary_spec_points.every(tag => specIndex.has(tag)), unit.question_id);
      usedReviews.add(`${id}/${unit.question_number}`);
    }
  }
  const reviewKeys = Object.entries(reviews).flatMap(([id, units]) =>
    Object.keys(units).map(number => `${id}/${number}`));
  assert.deepEqual([...usedReviews].sort(), reviewKeys.sort());
});

test('a multi-topic question uses the same topic selection rules and keeps its tariff', () => {
  const specIndex = createSpecIndex();
  specIndex.add(source);
  const sample = 'EDX_9BI0_2021_OCTOBER_03_Q01_U01';
  const select = (topics, selectionMode) => filterQuestions(questions, {
    focus: topics.map(topic => official + topic),
    selectionMode,
    learnedOnly: false,
  }, { specIndex }).matches.find(unit => unit.question_id === sample);
  assert.equal(select([2], 'strict'), undefined);
  assert.equal(select([4], 'crossover')?.marks, 6);
  assert.equal(select([2, 4], 'strict')?.marks, 6);
});

test('the two image-rights holds remain excluded from the practice pool', () => {
  const specIndex = createSpecIndex();
  specIndex.add(source);
  const excluded = questions.filter(unit => unit.include_in_custom_pool === false);
  assert.deepEqual(excluded.map(unit => unit.question_id).sort(), holds);
  for (const unit of excluded) {
    assert.ok(!unit.spec_tag_review, unit.question_id);
    assert.equal(unit.provenance.topic_basis, keywordMatch, unit.question_id);
    assert.ok(!unit.content.question_image_url, unit.question_id);
  }
  const pool = filterQuestions(questions, { learnedOnly: false }, { specIndex }).matches;
  assert.ok(pool.every(unit => !holds.includes(unit.question_id)));
});


test('saved Biology B tests accept the topic provenance correction and detect other source changes', () => {
  const papersById = new Map(packs.flatMap(pack => pack.papers).map(paper => [paper.paper_id, paper]));
  const reviewed = questions.filter(unit => unit.spec_tag_review);
  const questionsById = new Map(reviewed.map(unit => [unit.question_id, unit]));
  const bundle = { subject: { subject_id: subject }, papersById, questionsById };
  const ids = [...questionsById.keys()];
  for (const oldBasis of [keywordMatch, 'keyword match against legacy imported topic groups awaiting Biology B specification review']) {
    const previous = new Map(reviewed.map(unit => [unit.question_id, {
      ...unit,
      provenance: { ...unit.provenance, topic_basis: oldBasis },
    }]));
    const snapshot = createTestSnapshot({ bundle: { ...bundle, questionsById: previous }, ids, title: 'Biology B' });
    assert.equal(resolveTestSnapshot(snapshot, bundle).size, reviewed.length);
    const [first] = reviewed;
    const altered = new Map(questionsById);
    altered.set(first.question_id, {
      ...first,
      provenance: { ...first.provenance, scheme_regions: [] },
    });
    assert.equal(resolveTestSnapshot(snapshot, { ...bundle, questionsById: altered }).has(first.question_id), false);
  }
});
