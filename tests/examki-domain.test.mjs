import assert from 'node:assert/strict';
import test from 'node:test';
import { linkGroups } from '../js/engine/linked-parts.js';
import { createCard, rateCard } from '../js/flashcards/scheduler.js';
import { orderExamkiQueue, resolveExamkiQuestion } from '../js/examki/queue.js';
import { DEFAULT_RETENTION, gradeFromMarks, rateExamkiCard, SCHEDULER_VERSION } from '../js/examki/scheduler.js';

const start = Date.parse('2026-12-10T09:00:00Z');
const minute = 60_000;
const day = 24 * 60 * minute;
const dueIn = (result, duration) => Date.parse(result.card.due) - Date.parse(result.log.review) === duration;
const review = (overrides = {}) => rateExamkiCard({
  reviewedAt: start,
  marksAwarded: 4,
  maxMarks: 4,
  unaided: true,
  ...overrides,
});

test('zero, partial and aided full marks become Again; only unaided full marks become Good', () => {
  for (const marksAwarded of [0, 1, 3]) {
    assert.equal(gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: true }), 1);
  }
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: false }), 1);
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4 }), 1);
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: true }), 3);
  for (const marksAwarded of [null, -1, 1.5, 5, Infinity, '4']) {
    assert.throws(() => gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: true }), RangeError);
  }
  assert.throws(() => gradeFromMarks({ marksAwarded: 0, maxMarks: 0, unaided: true }), RangeError);
});

test('a miss returns the next day at the earliest and full unaided marks grow the interval', () => {
  const atLeastADay = (result) => Date.parse(result.card.due) - Date.parse(result.log.review) >= day;
  const first = review({ marksAwarded: 0 });
  assert.equal(first.log.rating, 'Again');
  assert.equal(first.log.scheduler_version, SCHEDULER_VERSION);
  assert.ok(dueIn(first, day), 'a first miss returns tomorrow, not after a minute');

  const partial = review({ state: first.card, marksAwarded: 3, reviewedAt: first.card.due });
  assert.equal(partial.log.rating, 'Again', 'one mark off still counts as a miss');
  assert.ok(atLeastADay(partial));

  const good = review({ state: partial.card, reviewedAt: partial.card.due });
  assert.equal(good.log.rating, 'Good');
  assert.equal(good.card.state, 'Review');
  assert.ok(Number.isFinite(good.card.stability) && good.card.stability > 0);
  assert.ok(Number.isFinite(good.card.difficulty) && good.card.difficulty > 0);
  assert.ok(dueIn(good, good.card.scheduled_days * day));
  assert.ok(good.card.scheduled_days > 1);

  const lapse = review({ state: good.card, marksAwarded: 0, reviewedAt: good.card.due });
  assert.equal(lapse.card.lapses, good.card.lapses + 1);
  assert.ok(atLeastADay(lapse), 'a lapse is not retried minutes later');
  assert.ok(lapse.card.scheduled_days < good.card.scheduled_days);
  const aided = review({ state: lapse.card, unaided: false, reviewedAt: lapse.card.due });
  assert.equal(aided.log.rating, 'Again');
  assert.ok(atLeastADay(aided));
  const recovered = review({ state: aided.card, reviewedAt: aided.card.due });
  assert.equal(recovered.log.rating, 'Good');
  assert.equal(recovered.card.state, 'Review');
  assert.equal(recovered.card.reps, 6);
  assert.equal(recovered.card.lapses, aided.card.lapses);
});

test('cards saved under the old minute steps still schedule in days', () => {
  for (const state of ['Learning', 'Relearning']) {
    const legacy = {
      due: new Date(start + minute).toISOString(), stability: 0.21, difficulty: 6.4, elapsed_days: 0, scheduled_days: 0,
      reps: 1, lapses: state === 'Relearning' ? 1 : 0, learning_steps: 0, state, last_review: new Date(start).toISOString(),
    };
    for (const marksAwarded of [0, 4]) {
      const next = review({ state: legacy, marksAwarded, reviewedAt: start + 2 * minute });
      assert.ok(Date.parse(next.card.due) - Date.parse(next.log.review) >= day, `${state} → ${next.log.rating}`);
      assert.ok(['Learning', 'Review', 'Relearning'].includes(next.card.state));
    }
  }
});

test('the persisted preference is an integer 60–90 with a default of 75', () => {
  assert.equal(DEFAULT_RETENTION, 75);
  const low = review({ retention: 60 });
  const medium = review();
  const high = review({ retention: 90 });
  assert.deepEqual([low, medium, high].map(result => result.log.target_retention), [60, 75, 90]);
  assert.ok(low.card.scheduled_days > medium.card.scheduled_days);
  assert.ok(medium.card.scheduled_days > high.card.scheduled_days);
  for (const retention of [null, 59, 91, '75', 0.75, 75.5]) {
    assert.throws(() => review({ retention }), RangeError);
  }
  assert.throws(() => rateCard(createCard(start), 3, start, 0.75), RangeError);
});

test('refresh and retry against the same review inputs produce one identical persisted state', () => {
  const first = review();
  const restored = JSON.parse(JSON.stringify(first.card));
  const next = review({ state: restored, reviewedAt: first.card.due, retention: 90 });
  assert.deepEqual(next, review({ state: first.card, reviewedAt: first.card.due, retention: 90 }));
  assert.equal(first.card.reps, 1);
  assert.equal(next.card.reps, 2);
  assert.ok(Date.parse(next.card.due) > Date.parse(first.card.due));
  assert.throws(() => review({ state: next.card, reviewedAt: first.card.last_review }), RangeError);
  assert.throws(() => review({ reviewedAt: null }), TypeError);
});

const row = (question_id, due_at, group, revision = 0) => ({ question_id, due_at, group, revision });
const ids = entries => entries.map(entry => entry.question_id);

test('the due queue protects oldest-first order, interleaves siblings among ties and skips future cards', () => {
  const entries = [
    row('same-a-one', start, 'A'), row('future', start + 1, 'B'), row('same-a-two', start, 'A'),
    row('same-b', start, 'B'), row('same-c', start, 'C'), row('oldest', start - 1, 'A'),
    row('unavailable-date', 'invalid', 'D'),
  ];
  const options = { now: start, random: () => 0, groupOf: entry => entry.group };
  const result = orderExamkiQueue(entries, options);
  assert.deepEqual(ids(result), ['oldest', 'same-b', 'same-a-two', 'same-c', 'same-a-one']);
  assert.deepEqual(ids(orderExamkiQueue(entries, options)), ids(result));
  assert.deepEqual(ids(entries), ['same-a-one', 'future', 'same-a-two', 'same-b', 'same-c', 'oldest', 'unavailable-date']);
});

test('the newest persisted revision wins after refresh and good reviews become due again', () => {
  const first = review();
  const older = row('same-question', start - minute, 'A', 0);
  const refreshed = row('same-question', first.card.due, 'A', 1);
  assert.deepEqual(orderExamkiQueue([refreshed, older], { now: start }), []);
  assert.deepEqual(orderExamkiQueue([older, refreshed], { now: new Date(first.card.due) }), [refreshed]);

  const many = Array.from({ length: 20 }, (_, index) => row(String(index), start, null));
  assert.equal(orderExamkiQueue(many, { now: start }).length, 20);
});

function bundle(units, paperOverrides = {}) {
  const question = (id, extra) => ({
    question_id: id,
    paper_id: 'paper',
    parent_question_id: 'parent',
    source_type: 'real_past_paper',
    marks: 2,
    content: {
      question_html: '<p>Question</p>',
      mark_scheme_html: '<p>Scheme</p>',
    },
    ...extra,
  });
  const questionsById = new Map(units.map(([id, extra]) => [id, question(id, extra)]));
  const papersById = new Map([['paper', { paper_id: 'paper', paper_type: 'real_past_paper', ...paperOverrides }]]);
  linkGroups(questionsById, papersById);
  return { questionsById, papersById };
}

test('question selection uses printed order and follows only the target’s genuine prerequisites', () => {
  const catalogue = bundle([
    ['a'], ['b', { depends_on_question_ids: ['a'] }], ['c'],
    ['d', { depends_on_question_ids: ['b'] }], ['e', { depends_on_question_ids: ['b'] }],
  ]);
  const resolved = resolveExamkiQuestion('d', catalogue);
  assert.equal(resolved.target.question_id, 'd');
  assert.deepEqual(ids(resolved.parts), ['a', 'b', 'd']);
  assert.deepEqual(ids(resolveExamkiQuestion('a', catalogue).parts), ['a']);
  assert.deepEqual(ids(resolveExamkiQuestion('c', catalogue).parts), ['c']);
});

test('question selection holds missing, hidden, unsafe or conflicting sources', () => {
  assert.equal(resolveExamkiQuestion('b', bundle([['b', { depends_on_question_ids: ['missing'] }]])), null);
  assert.equal(resolveExamkiQuestion('b', bundle([['a'], ['b', { depends_on_question_ids: ['a'] }]], {
    choice_groups: [['a', 'b']],
  })), null);
  for (const extra of [
    { historical_only: true },
    { is_sample: true },
    { context: { required_stimulus_unavailable: true } },
    { content: { question_html: 'Question without scheme' } },
    { source_type: 'ai_spec_question' },
  ]) {
    assert.equal(resolveExamkiQuestion('b', bundle([['a', extra], ['b', { depends_on_question_ids: ['a'] }]])), null);
  }
});
