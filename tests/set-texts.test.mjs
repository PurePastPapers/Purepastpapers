import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { SET_TEXTS } from '../js/config/set-texts.config.js';
import { OTHER_TEXT, hiddenTextPoints, normaliseTexts, questionForTexts, questionOptions, textScopeSpec } from '../js/engine/set-texts.js';

const readJson = (path) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const packs = { EDUQAS_GCSE_DRAMA_C690QS: 'gcsedrama', EDUQAS_ALEVEL_DRAMA_A690QS: 'drama', EDUQAS_GCSE_ENGLIT_C720QS: 'gcseenglit', EDX_ALEVEL_ENGLIT_9ET0: 'englit' };
const bank = (folder) => readdirSync(new URL(`../data/packs/${folder}/`, import.meta.url)).flatMap((file) => readJson(`data/packs/${folder}/${file}`).questions);
const specPoints = (id) => new Set(readJson(`data/specs/${id}.json`).sections.flatMap((s) => s.topics.flatMap((t) => (t.points || []).map((p) => p.id))));

test('every configured option points at real spec points and has questions', () => {
  for (const [id, config] of Object.entries(SET_TEXTS)) {
    const points = specPoints(id);
    const questions = bank(packs[id]);
    for (const slot of config.slots) {
      for (const option of slot.options) {
        for (const point of option.points || []) assert.ok(points.has(point), `${id} ${point}`);
        const matched = questions.filter((q) => questionOptions({ subject_id: id }, q).some((m) => m.option.id === option.id));
        assert.ok(matched.length > 0, `${id} ${option.id} has no questions`);
      }
    }
  }
});

test('no question belongs to two texts in the same slot', () => {
  for (const id of Object.keys(SET_TEXTS)) {
    for (const question of bank(packs[id])) {
      const slots = questionOptions({ subject_id: id }, question).map((m) => m.slot.id);
      assert.equal(new Set(slots).size, slots.length, question.question_id);
    }
  }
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
  assert.ok(hidden.has('EDUQAS_DRAMA_PRE1956_A.1'));
  assert.ok(!hidden.has('EDUQAS_DRAMA_PRE1956_A.4'));
  assert.ok(!hidden.has('EDUQAS_DRAMA_POST1956_B.1'));
  const spec = textScopeSpec(readJson('data/specs/EDUQAS_ALEVEL_DRAMA_A690QS.json'), hidden);
  const left = spec.sections.flatMap((s) => s.topics.map((t) => t.id));
  assert.ok(left.includes('EDUQAS_DRAMA_PRE1956'));
  assert.ok(!left.includes('EDUQAS_DRAMA_2027_A'), 'a topic of only hidden texts goes');
  assert.ok(left.includes('EDUQAS_DRAMA_CRAFT'));
});
