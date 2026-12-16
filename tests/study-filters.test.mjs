import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { filterQuestions } from '../js/engine/filter-engine.js';

const read = path => JSON.parse(readFileSync(path));
const index = read('data/packs/index.json').packs;
function fixture(bank) {
  const packs = index.filter(row => row.file.startsWith(bank + '/') && row.enabled !== false)
    .map(row => read('data/packs/' + row.file));
  const papersById = new Map(packs.flatMap(pack => pack.papers.map(paper => [paper.paper_id, paper])));
  const questions = packs.flatMap(pack => pack.questions).filter(q => !q.historical_only && q.include_in_custom_pool);
  const specIndex = createSpecIndex();
  specIndex.add(read('data/specs/' + questions[0].subject_id + '.json'));
  const context = { papersById, specIndex };
  const find = (search, study = {}, more = {}) =>
    filterQuestions(questions, { search, study, learnedOnly: false, ...more }, context).matches;
  const ids = rows => rows.map(q => q.question_id).sort();
  return { questions, context, find, expect: (rows, predicate) => {
    const expected = ids(questions.filter(predicate));
    assert.ok(expected.length, 'fixture must contain a positive control');
    assert.deepEqual(ids(rows), expected);
  } };
}

test('8700 finds each of ten printed paper and question pairs across sittings', () => {
  const { questions, find, expect, context } = fixture('gcseenglang');
  const original = JSON.stringify(questions);
  for (const p of [1, 2]) for (const n of [1, 2, 3, 4, 5]) {
    const printed = q => q.component === '8700/' + p && Number(q.question_number) === n;
    expect(find('P' + p + ' Q' + n), printed);
    expect(find('Paper ' + p + ' Question ' + n), printed);
    expect(find('', { skill: p + '.' + n }), printed);
  }
  const language = q => /_P1_Q02$|_P2_Q03$/.test(q.question_id);
  expect(find('language analysis'), language);
  expect(find('', { skill: 'language' }), language);
  expect(find('summary'), q => q.question_id.endsWith('_P2_Q02'));
  expect(find('P1 Q2', { material: 'specimen' }), q =>
    q.question_id.endsWith('_P1_Q02') && context.papersById.get(q.paper_id).is_official_sample);
  expect(find('P2Q2', {}, { years: [2024], series: ['June'] }), q => q.question_id === 'AQA_8700_2024_JUNE_P2_Q02');
  assert.equal(find('P1 Q2', {}, { learnedOnly: true }).length, 0);
  assert.equal(find('P1 Q2', { skill: '2.2' }).length, 0);
  assert.equal(JSON.stringify(questions), original);
});

test('A670QS distinguishes the printed groups from a title occurring in the task', () => {
  const { find, expect } = fixture('film');
  const hollywood = q => /_C1$/.test(q.paper_id) && q.question_number.startsWith('1');
  expect(find('Casablanca Bonnie and Clyde'), hollywood);
  expect(find('Bonnie & Clyde + Casablanca', {}, { years: [2024] }), q => hollywood(q) && q.paper_id.includes('2024'));
  expect(find('', { film: 'Casablanca', partner: 'Bonnie and Clyde' }), hollywood);
  assert.equal(find('Casablanca Vertigo').length, 0);
  assert.equal(find('', { film: 'Casablanca', partner: 'Vertigo' }).length, 0);
  assert.equal(find('', { film: 'Casablanca', mention: 'named' }).length, 0);
  assert.equal(find('Alien', {}, { years: [2024] }).length, 0);
  expect(find('Alien', {}, { years: [2025] }), q => hollywood(q) && q.paper_id.includes('2025'));
  assert.ok(find('Trainspotting Fish Tank').length);
  assert.equal(find('Trainspotting Fish Tank Moon').length, 0);
});

test('GCSE Film allows the listed pair, excludes timeline questions and retired rows', () => {
  const { find, expect } = fixture('eqfilm');
  expect(find('Dracula The Lost Boys'), q => /202[45]_SUMMER_1$/.test(q.paper_id) && q.question_number === '3');
  assert.equal(find('Dracula Grease').length, 0);
  assert.equal(find('Dracula', {}, { years: [2023] }).length, 0);
  assert.ok(find('Grease').every(q => ['2', '3'].includes(q.question_number) && !q.historical_only));
  assert.ok(find('Skyfall').every(q => /_2$/.test(q.paper_id) && q.question_number === '3'));
});

test('H410 respects periods, single versus both surrealists, and ideology slots', () => {
  const { find, expect } = fixture('ocrfilm');
  const june = { years: [2024] };
  expect(find('Wings Raging Bull', {}, june), q => q.paper_id === 'OCR_H410_2024_JUNE_01' && q.question_number === '3');
  assert.equal(find('Wings', {}, { years: [2022] }).length, 0);
  assert.equal(find('Wings The General').length, 0);
  assert.equal(find('Un Chien Andalou L’Age d’Or', {}, { years: [2025] }).length, 0);
  assert.ok(find('Un Chien Andalou L’Age d’Or', {}, june).length);
  expect(find('Moonrise Kingdom Room A Separation'), q =>
    q.paper_id.endsWith('_02') && ['5', '6'].includes(q.question_number));
  assert.equal(find('The Tree of Life Moonrise Kingdom').length, 0);
  assert.equal(find('Room Whiplash').length, 0);
  assert.ok(find('Aftersun Barbie').length);
  assert.equal(find('Aftersun Zootopia').length, 0);
});
