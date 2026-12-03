import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { SET_TEXTS } from '../js/config/set-texts.config.js';
import { OTHER_TEXT, hiddenTextPoints, normaliseTexts, optionHasPoint, questionForTexts, questionOptions, slotPick, textScopeSpec } from '../js/engine/set-texts.js';

const readJson = (path) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const index = readJson('data/packs/index.json').packs;
const bankOf = (subjectId) => index.filter((pack) => pack.subject_id === subjectId).flatMap((pack) => readJson(`data/packs/${pack.file}`).questions);
const packs = Object.fromEntries(Object.keys(SET_TEXTS).map((id) => [id, id]));
const bank = (idOrFolder) => (SET_TEXTS[idOrFolder] ? bankOf(idOrFolder) : readdirSync(new URL(`../data/packs/${idOrFolder}/`, import.meta.url)).flatMap((file) => readJson(`data/packs/${idOrFolder}/${file}`).questions));
const specPoints = (id) => new Set(readJson(`data/specs/${id}.json`).sections.flatMap((s) => s.topics.flatMap((t) => (t.points || []).map((p) => p.id))));

test('every configured option points at real spec points and has questions', () => {
  for (const [id, config] of Object.entries(SET_TEXTS)) {
    const points = specPoints(id);
    const questions = bank(packs[id]);
    for (const slot of config.slots) {
      for (const option of slot.options) {
        for (const point of option.points || []) assert.ok(points.has(point), `${id} ${point}`);
        if (option.prefixes) assert.ok([...points].some((point) => optionHasPoint(option, point)), `${id} ${option.id} matches no spec point`);
        const matched = questions.filter((q) => questionOptions({ subject_id: id }, q).some((m) => m.option.id === option.id));
        assert.ok(matched.length > 0, `${id} ${option.id} has no questions`);
      }
    }
  }
});

test('an either/or question shows when any of its options is chosen', () => {
  const subject = { subject_id: 'AQA_GCSE_GEOG_8035' };
  const both = bank('AQA_GCSE_GEOG_8035').find((q) => questionOptions(subject, q).filter((m) => m.slot.id === 'living').length === 2);
  assert.ok(both);
  assert.ok(questionForTexts(subject, both, { living: 'cold' }));
  assert.ok(questionForTexts(subject, both, { living: 'hot-deserts' }));
  assert.ok(!questionForTexts(subject, both, { living: OTHER_TEXT }));
});

test('choosing a play hides the other plays but keeps untagged questions', () => {
  const subject = { subject_id: 'EDUQAS_GCSE_DRAMA_C690QS' };
  const questions = bank('gcsedrama');
  const kept = questions.filter((q) => questionForTexts(subject, q, { play: 'dna' }));
  assert.ok(kept.every((q) => !q.route_title || q.route_title === 'DNA'));
  assert.equal(kept.filter((q) => q.route_title === 'DNA').length, questions.filter((q) => q.route_title === 'DNA').length);
  assert.equal(kept.filter((q) => !q.route_title).length, questions.filter((q) => !q.route_title).length);
  assert.equal(questions.filter((q) => questionForTexts(subject, q, {})).length, questions.length);
  assert.ok(questions.filter((q) => questionForTexts(subject, q, { play: OTHER_TEXT })).every((q) => !q.route_title));
});

test('undecided slots show every text; choices hide the other texts’ spec points', () => {
  const subject = { subject_id: 'EDUQAS_ALEVEL_DRAMA_A690QS' };
  assert.deepEqual(normaliseTexts(subject, { a: 'machinal', b: 'nope', z: 'x', c: '' }), { a: 'machinal' });
  const hidden = hiddenTextPoints(subject, { a: 'machinal' });
  assert.ok(hidden('EDUQAS_DRAMA_PRE1956_A.1'));
  assert.ok(!hidden('EDUQAS_DRAMA_PRE1956_A.4'));
  assert.ok(!hidden('EDUQAS_DRAMA_POST1956_B.1'));
  const spec = textScopeSpec(readJson('data/specs/EDUQAS_ALEVEL_DRAMA_A690QS.json'), hidden);
  const left = spec.sections.flatMap((s) => s.topics.map((t) => t.id));
  assert.ok(left.includes('EDUQAS_DRAMA_PRE1956'));
  assert.ok(!left.includes('EDUQAS_DRAMA_2027_A'), 'a topic of only hidden texts goes');
  assert.ok(left.includes('EDUQAS_DRAMA_CRAFT'));
});

test('pick-several slots keep any ticked option', () => {
  const subject = { subject_id: 'AQA_GCSE_GEOG_8035' };
  assert.deepEqual(normaliseTexts(subject, { landscapes: ['rivers', 'coasts', 'x'], living: 'cold' }), { landscapes: ['rivers', 'coasts'], living: 'cold' });
  const questions = bank('AQA_GCSE_GEOG_8035');
  const kept = questions.filter((q) => questionForTexts(subject, q, { landscapes: ['rivers', 'coasts'] }));
  assert.ok(kept.length < questions.length);
  assert.ok(kept.every((q) => !(q.primary_spec_points || []).some((p) => p.startsWith('AQA_GCSE_GEOG_UKLAND_3.4.'))));
  assert.ok(kept.some((q) => (q.primary_spec_points || []).some((p) => p.startsWith('AQA_GCSE_GEOG_UKLAND_3.3.'))));
});

test('a registered specification can scope options by the official work identity', () => {
  const subject = {
    subject_id: 'EXAMPLE_ALEVEL_LIT_1',
    set_texts: { slots: [{ id: 'play', options: [
      { id: 'othello', work_ids: ['OTHELLO'] },
      { id: 'shrew', work_ids: ['THE_TAMING_OF_THE_SHREW'] },
    ] }] },
  };
  const choice = { play: 'othello' };
  assert.equal(questionForTexts(subject, { work: { id: 'OTHELLO' } }, choice), true);
  assert.equal(questionForTexts(subject, { work: { id: 'THE_TAMING_OF_THE_SHREW' } }, choice), false);
  assert.equal(questionForTexts(subject, { primary_spec_points: ['UNSEEN'] }, choice), true);
});
