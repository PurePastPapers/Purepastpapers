import assert from 'node:assert/strict';
import test from 'node:test';
import { QUOTA, normaliseDailyQuestions, quotaState, reviewedToday, withinQuota } from '../js/examki/quota.js';

const NOW = new Date('2026-12-12T15:00:00Z').getTime();
const SINCE = new Date('2026-12-12T00:00:00Z').getTime();
const HOUR = 3_600_000;
const review = (question_id, hoursAgo) => ({ question_id, reviewed_at: new Date(NOW - hoursAgo * HOUR).toISOString() });

test('the daily goal is a whole number of questions from 5 to 10, default 5', () => {
  assert.equal(normaliseDailyQuestions(undefined), QUOTA.default);
  assert.equal(normaliseDailyQuestions(4), QUOTA.default);
  assert.equal(normaliseDailyQuestions(11), QUOTA.default);
  assert.equal(normaliseDailyQuestions(7.5), QUOTA.default);
  assert.equal(normaliseDailyQuestions('8'), 8);
  assert.equal(normaliseDailyQuestions(10), 10);
});

test('a question counts once a day however often it is retried; other days and bad times do not count', () => {
  const reviews = [review('q1', 3), review('q1', 2.9), review('q1', 2.8), review('q2', 1), review('old', 20),
    { question_id: 'future', reviewed_at: new Date(NOW + 2 * HOUR).toISOString() }, { question_id: 'bad', reviewed_at: 'nope' }, null];
  assert.deepEqual([...reviewedToday(reviews, { since: SINCE, now: NOW })].sort(), ['q1', 'q2']);
  assert.equal(reviewedToday(reviews, { since: null, now: NOW }).size, 0);
});

test('until the goal is met every due review is offered; after it, only retries of today’s questions', () => {
  const due = ['q1', 'q2', 'q3', 'q4'].map((question_id) => ({ question_id }));
  const some = quotaState({ reviews: [review('q1', 1)], since: SINCE, now: NOW, dailyQuestions: 5 });
  assert.deepEqual({ goal: some.goal, done: some.done, met: some.met }, { goal: 5, done: 1, met: false });
  assert.equal(withinQuota(due, some).length, 4);

  const five = ['q1', 'a', 'b', 'c', 'd'].map((id) => review(id, 2));
  const met = quotaState({ reviews: five, since: SINCE, now: NOW, dailyQuestions: 5 });
  assert.equal(met.met, true);
  assert.deepEqual(withinQuota(due, met).map((item) => item.question_id), ['q1'], 'a missed question can still be finished');

  const more = quotaState({ reviews: five, since: SINCE, now: NOW, dailyQuestions: 5, more: QUOTA.more });
  assert.deepEqual({ goal: more.goal, met: more.met }, { goal: 10, met: false });
  assert.equal(withinQuota(due, more).length, 4);
});
