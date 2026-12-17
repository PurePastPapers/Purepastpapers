import assert from 'node:assert/strict';
import test from 'node:test';
import { linkGroups } from '../js/engine/linked-parts.js';
import { createCard, rateCard } from '../js/flashcards/scheduler.js';
import { orderExamkiQueue, resolveExamkiQuestion } from '../js/examki/queue.js';
import {
  DEFAULT_RETENTION, earnedFullMarks, gradeFromMarks, LEARNING_STEPS, MAX_INTERVAL_DAYS, MISS_RETRY_DAYS, missedRating,
  RELEARNING_STEPS, rateExamkiCard, SCHEDULER_VERSION,
} from '../js/examki/scheduler.js';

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

// ts-fsrs ratings: Again 1, Hard 2, Good 3, Easy 4.
test('under half the marks is Again, half or more is Hard, full unaided marks are Good, and Easy needs a tick on top', () => {
  for (const marksAwarded of [0, 1]) {
    assert.equal(gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: true }), 1, `${marksAwarded}/4 is Again`);
  }
  for (const marksAwarded of [2, 3]) {
    assert.equal(gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: false }), 2, `${marksAwarded}/4 is Hard`);
    // An unaided tick never lifts a partial mark to Good.
    assert.equal(gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: true }), 2);
  }
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: false }), 2, 'full marks with help is Hard');
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4 }), 2);
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: true }), 3);
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: true, easy: false }), 3);
  assert.equal(gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: true, easy: true }), 4);

  // Odd tariffs round towards Hard: half of 3 is 1.5, so 2 passes and 1 does not.
  assert.equal(gradeFromMarks({ marksAwarded: 1, maxMarks: 3, unaided: false }), 1);
  assert.equal(gradeFromMarks({ marksAwarded: 2, maxMarks: 3, unaided: false }), 2);
  assert.equal(gradeFromMarks({ marksAwarded: 0, maxMarks: 1, unaided: false }), 1);
  assert.equal(gradeFromMarks({ marksAwarded: 1, maxMarks: 1, unaided: false }), 2);
  assert.equal(gradeFromMarks({ marksAwarded: 1, maxMarks: 1, unaided: true }), 3);

  // "That felt easy" is refused unless the answer was full marks without help.
  assert.throws(() => gradeFromMarks({ marksAwarded: 4, maxMarks: 4, unaided: false, easy: true }), RangeError);
  assert.throws(() => gradeFromMarks({ marksAwarded: 3, maxMarks: 4, unaided: true, easy: true }), RangeError);
  for (const marksAwarded of [null, -1, 1.5, 5, Infinity, '4']) {
    assert.throws(() => gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: true }), RangeError);
  }
  assert.throws(() => gradeFromMarks({ marksAwarded: 0, maxMarks: 0, unaided: true }), RangeError);
});

test('pass ratings are Good and Easy only; Again and Hard both count as a miss', () => {
  assert.deepEqual(['Again', 'Hard', 'Good', 'Easy'].map(earnedFullMarks), [false, false, true, true]);
  assert.deepEqual(['Again', 'Hard', 'Good', 'Easy'].map(missedRating), [true, true, false, false]);
  assert.equal(earnedFullMarks(null), false);
  assert.equal(missedRating(null), false, 'an unknown rating is not treated as a miss');
});

test('a miss comes back tomorrow, however well the card was known, and full unaided marks push it out', () => {
  const first = review({ marksAwarded: 0 });
  assert.equal(first.log.rating, 'Again');
  assert.equal(first.log.scheduler_version, SCHEDULER_VERSION);
  assert.equal(first.card.state, 'Review', 'no minute-long learning step');
  assert.ok(dueIn(first, day), 'a new miss is due in a day, not a minute');

  const partial = review({ state: first.card, marksAwarded: 1, reviewedAt: first.card.due });
  assert.equal(partial.log.rating, 'Again');
  assert.ok(Date.parse(partial.card.due) - Date.parse(partial.log.review) <= day);
  const good = review({ state: partial.card, reviewedAt: partial.card.due });
  assert.equal(good.log.rating, 'Good');
  assert.equal(good.card.state, 'Review');
  assert.ok(dueIn(good, good.card.scheduled_days * day));
  assert.ok(good.card.scheduled_days >= 1);
  const established = review({ state: good.card, reviewedAt: good.card.due });
  const wellKnown = review({ state: established.card, reviewedAt: established.card.due });
  assert.ok(wellKnown.card.scheduled_days > 5);

  // FSRS alone sends a lapsed, well-known card out for over a week; Examki brings it back in a day.
  const lapse = review({ state: wellKnown.card, marksAwarded: 0, reviewedAt: wellKnown.card.due });
  assert.equal(lapse.log.rating, 'Again');
  assert.equal(lapse.card.lapses, wellKnown.card.lapses + 1);
  assert.ok(Date.parse(lapse.card.due) - Date.parse(lapse.log.review) <= day);
  assert.equal(lapse.card.scheduled_days, 1);
  const aided = review({ state: lapse.card, marksAwarded: 1, reviewedAt: lapse.card.due });
  assert.equal(aided.log.rating, 'Again');
  assert.ok(Date.parse(aided.card.due) - Date.parse(aided.log.review) <= day);
  const recovered = review({ state: aided.card, reviewedAt: aided.card.due });
  assert.equal(recovered.log.rating, 'Good');
  assert.equal(recovered.card.state, 'Review');
  assert.ok(recovered.card.scheduled_days >= 1);
  assert.ok(dueIn(recovered, recovered.card.scheduled_days * day));
});

test('a question worth 9 marks or more passes at 75%; a smaller one still needs full marks', () => {
  const big = (marksAwarded, unaided = true, easy = false) => review({ marksAwarded, maxMarks: 20, unaided, easy });
  assert.equal(big(15).log.rating, 'Good');
  assert.equal(big(20).log.rating, 'Good');
  assert.equal(big(14).log.rating, 'Hard', '70% is half the marks or more but not a pass');
  assert.equal(big(9).log.rating, 'Again', 'under half');
  assert.equal(big(15, false).log.rating, 'Hard', 'the pass mark still needs the unaided tick');
  assert.equal(big(15, true, true).log.rating, 'Easy', '"felt easy" counts on a pass of a big question');
  assert.throws(() => big(14, true, true), RangeError);
  assert.equal(review({ marksAwarded: 7, maxMarks: 9, unaided: true }).log.rating, 'Good');
  assert.equal(review({ marksAwarded: 6, maxMarks: 9, unaided: true }).log.rating, 'Hard');
  assert.equal(review({ marksAwarded: 7, maxMarks: 8, unaided: true }).log.rating, 'Hard', 'under 9 marks it is full marks');
  assert.ok(big(15).card.scheduled_days > 1 && big(14).card.scheduled_days === 1, 'a pass schedules out, a miss is tomorrow');
});

test('Hard comes back tomorrow like Again but is not a lapse, and keeps more memory than Again', () => {
  const miss = review({ marksAwarded: 0 });
  const hardFirst = review({ state: miss.card, marksAwarded: 2, reviewedAt: miss.card.due });
  assert.equal(hardFirst.log.rating, 'Hard');
  assert.equal(hardFirst.card.state, 'Review');
  assert.ok(Date.parse(hardFirst.card.due) - Date.parse(hardFirst.log.review) <= day, 'Hard is due within a day');

  const good = review({ state: miss.card, reviewedAt: miss.card.due });
  const settled = review({ state: good.card, reviewedAt: good.card.due });
  const goodAgain = review({ state: settled.card, reviewedAt: settled.card.due });
  const hardSettled = review({ state: settled.card, marksAwarded: 2, reviewedAt: settled.card.due });
  const againSettled = review({ state: settled.card, marksAwarded: 0, reviewedAt: settled.card.due });
  assert.equal(hardSettled.card.state, 'Review');
  assert.equal(hardSettled.card.lapses, settled.card.lapses, 'Hard is not a lapse');
  assert.equal(againSettled.card.lapses, settled.card.lapses + 1);
  assert.ok(Date.parse(hardSettled.card.due) - Date.parse(hardSettled.log.review) <= day, 'a settled card that scores Hard is also due within a day');
  assert.ok(hardSettled.card.stability < goodAgain.card.stability);
  assert.ok(hardSettled.card.stability > againSettled.card.stability, 'Hard keeps more of the memory than Again');
});

test('Easy pushes a new question much further out than Good, stays within a day or two of the interval cap, and is refused without an unaided pass', () => {
  const good = review();
  const easy = review({ easy: true });
  assert.equal(easy.log.rating, 'Easy');
  assert.equal(easy.log.rating_value, 4);
  assert.equal(easy.card.state, 'Review');
  assert.ok(easy.card.scheduled_days > good.card.scheduled_days * 2, `Easy ${easy.card.scheduled_days} days vs Good ${good.card.scheduled_days}`);
  let card = easy.card;
  for (let index = 0; index < 4; index += 1) card = review({ state: card, easy: true, reviewedAt: card.due }).card;
  // At the cap ts-fsrs still keeps Hard < Good < Easy a day apart, so Good can reach 181 and Easy 182.
  assert.ok(card.scheduled_days >= MAX_INTERVAL_DAYS, 'repeated Easy reaches the cap');
  assert.ok(card.scheduled_days <= MAX_INTERVAL_DAYS + 2, `the cap still holds for Easy, give or take the ordering day (${card.scheduled_days})`);
  assert.throws(() => review({ easy: true, unaided: false }), RangeError);
  assert.throws(() => review({ easy: true, marksAwarded: 3 }), RangeError);
});

test('the miss rule only shortens: a pass is never touched, and the memory state is the same as plain FSRS', () => {
  assert.equal(MISS_RETRY_DAYS, 1);
  assert.deepEqual(LEARNING_STEPS, []);
  assert.deepEqual(RELEARNING_STEPS, []);
  const first = review();
  const next = review({ state: first.card, reviewedAt: first.card.due });
  assert.ok(next.card.scheduled_days > first.card.scheduled_days, 'a pass keeps growing');
  const missed = review({ state: next.card, marksAwarded: 0, reviewedAt: next.card.due });
  assert.equal(missed.card.stability, review({ state: next.card, marksAwarded: 0, reviewedAt: next.card.due, exams: [] }).card.stability);
});

test('persisted minute-step states and day-scheduled review cards remain usable', () => {
  for (const state of ['Learning', 'Relearning', 'Review']) {
    const legacy = {
      due: new Date(start + minute).toISOString(), stability: 0.21, difficulty: 6.4, elapsed_days: 0, scheduled_days: 1,
      reps: 1, lapses: state === 'Relearning' ? 1 : 0, learning_steps: 0, state, last_review: new Date(start).toISOString(),
    };
    const missed = review({ state: legacy, marksAwarded: 0, reviewedAt: legacy.due });
    assert.ok(Date.parse(missed.card.due) - Date.parse(missed.log.review) <= day, `${state}: a miss is due within a day`);
    const good = review({ state: legacy, reviewedAt: legacy.due });
    assert.equal(good.card.state, 'Review');
    assert.ok(good.card.scheduled_days >= 1);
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

test('no question waits much longer than 180 days, at any retention, however many Goods', () => {
  assert.equal(MAX_INTERVAL_DAYS, 180);
  for (const retention of [60, 75, 90]) {
    let state = null;
    let at = start;
    const intervals = [];
    for (let goods = 0; goods < 6; goods += 1) {
      const { card } = review({ state, reviewedAt: at, retention });
      intervals.push((Date.parse(card.due) - at) / day);
      state = card;
      at = Date.parse(card.due);
    }
    // ts-fsrs can add one day so that Good stays longer than Hard at the cap. Uncapped, 75% reached 7,944 days.
    assert.ok(Math.max(...intervals) <= MAX_INTERVAL_DAYS + 1, `retention ${retention}: ${intervals}`);
    assert.ok(intervals.at(-1) >= MAX_INTERVAL_DAYS, `retention ${retention} reaches the cap: ${intervals}`);
    assert.ok(intervals[0] < MAX_INTERVAL_DAYS, 'the first interval is untouched');
  }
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
