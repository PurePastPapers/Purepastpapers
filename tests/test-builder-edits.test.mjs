import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildTest, findSwap, orderTest } from '../js/engine/test-builder.js';

const q = (id, difficulty, marks, topic) => ({ question_id: id, difficulty, marks, estimated_minutes: marks, primary_spec_points: [topic] });
const pool = [
  q('a', 'easy', 2, 't1'), q('b', 'easy', 3, 't2'), q('c', 'medium', 4, 't1'), q('d', 'medium', 5, 't2'),
  q('e', 'hard', 6, 't1'), q('f', 'hard', 6, 't3'), q('g', 'medium', 4, 't1'), q('h', 'easy', 2, 't3'),
];
const topicOf = (question) => question.primary_spec_points[0];

test('pinned questions stay in the test through every shuffle', () => {
  for (let seed = 1; seed < 20; seed++) {
    const built = buildTest(pool, { minutes: 15, seed, topicOf, pinned: [pool[4]] });
    assert.ok(built.question_ids.includes('e'), `seed ${seed}`);
    assert.equal(new Set(built.question_ids).size, built.question_ids.length);
  }
});

test('a marks target fills to the marks, with a clock from the questions', () => {
  const built = buildTest(pool, { minutes: 50, marks: 12, seed: 3, topicOf });
  assert.ok(built.total_marks <= 12 && built.total_marks >= 10, String(built.total_marks));
  assert.equal(built.target_marks, 12);
  assert.equal(built.time_limit_minutes % 5, 0);
});

test('swap picks a different question, same topic and difficulty first', () => {
  const swap = findSwap(pool, pool[2], { inTest: [pool[2], pool[0]], topicOf, random: () => 0 });
  assert.equal(swap.question_id, 'g');
  assert.equal(findSwap([pool[2]], pool[2], { topicOf }), null);
});

test('order presets', () => {
  const ids = (list) => list.map((question) => question.question_id).join('');
  assert.equal(ids(orderTest(pool.slice(0, 5), 'easy')), 'abcde');
  assert.equal(ids(orderTest(pool.slice(0, 5), 'hard')), 'edcba');
  assert.equal(ids(orderTest(pool.slice(0, 5), 'topic', { topicOf })), 'acebd');
});
