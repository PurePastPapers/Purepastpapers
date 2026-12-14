import assert from 'node:assert/strict';
import test from 'node:test';
import { linkGroups } from '../js/engine/linked-parts.js';
import { createCard, rateCard } from '../js/flashcards/scheduler.js';
import { orderExamkiQueue, resolveExamkiQuestion } from '../js/examki/queue.js';
import { DEFAULT_RETENTION, earnedFullMarks, gradeFromMarks, MAX_INTERVAL_DAYS, missedRating, rateExamkiCard, SCHEDULER_VERSION } from '../js/examki/scheduler.js';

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

test('full-marks ratings are Good and Easy only; Again and Hard both count as a miss', () => {
  assert.deepEqual(['Again', 'Hard', 'Good', 'Easy'].map(earnedFullMarks), [false, false, true, true]);
  assert.deepEqual(['Again', 'Hard', 'Good', 'Easy'].map(missedRating), [true, true, false, false]);
  assert.equal(earnedFullMarks(null), false);
  assert.equal(missedRating(null), false, 'an unknown rating is not treated as a miss');
});

test('learning and relearning repeat at their original steps until full unaided marks', () => {
  const first = review({ marksAwarded: 0 });
  assert.equal(first.log.rating, 'Again');
  assert.equal(first.log.scheduler_version, SCHEDULER_VERSION);
  assert.equal(first.card.state, 'Learning');
  assert.ok(dueIn(first, minute));

  const partial = review({ state: first.card, marksAwarded: 1, reviewedAt: first.card.due });
  assert.equal(partial.log.rating, 'Again');
  assert.equal(partial.card.state, 'Learning');
  assert.ok(dueIn(partial, minute));
  const good = review({ state: partial.card, reviewedAt: partial.card.due });
  assert.equal(good.log.rating, 'Good');
  assert.equal(good.card.state, 'Review');
  assert.ok(dueIn(good, good.card.scheduled_days * day));
  assert.equal(good.card.scheduled_days, 1);
  const established = review({ state: good.card, reviewedAt: good.card.due });
  assert.ok(established.card.scheduled_days > 1);

  const lapse = review({ state: established.card, marksAwarded: 0, reviewedAt: established.card.due });
  assert.equal(lapse.card.state, 'Relearning');
  assert.equal(lapse.card.lapses, established.card.lapses + 1);
  assert.ok(dueIn(lapse, 5 * minute));
  const aided = review({ state: lapse.card, marksAwarded: 1, reviewedAt: lapse.card.due });
  assert.equal(aided.log.rating, 'Again');
  assert.ok(dueIn(aided, 5 * minute));
  const recovered = review({ state: aided.card, reviewedAt: aided.card.due });
  assert.equal(recovered.log.rating, 'Good');
  assert.equal(recovered.card.state, 'Review');
  assert.ok(dueIn(recovered, recovered.card.scheduled_days * day));
  assert.equal(recovered.card.reps, 7);
  assert.equal(recovered.card.lapses, aided.card.lapses);
});

test('Hard keeps a new or lapsed card in its short steps, but only slightly longer than Again; on a settled card it keeps the card in Review', () => {
  const miss = review({ marksAwarded: 0 });
  const hardFirst = review({ state: miss.card, marksAwarded: 2, reviewedAt: miss.card.due });
  assert.equal(hardFirst.log.rating, 'Hard');
  assert.equal(hardFirst.card.state, 'Learning', 'a Hard answer on a card still learning does not graduate it');
  const hardDelay = Date.parse(hardFirst.card.due) - Date.parse(hardFirst.log.review);
  assert.ok(hardDelay > minute && hardDelay < 10 * minute, `Hard in learning returns within minutes, not days (${hardDelay / minute} min)`);

  const good = review({ state: miss.card, reviewedAt: miss.card.due });
  const settled = review({ state: good.card, reviewedAt: good.card.due });
  const lapse = review({ state: settled.card, marksAwarded: 0, reviewedAt: settled.card.due });
  const hardRelearn = review({ state: lapse.card, marksAwarded: 2, reviewedAt: lapse.card.due });
  assert.equal(hardRelearn.card.state, 'Relearning');
  assert.ok(Date.parse(hardRelearn.card.due) - Date.parse(hardRelearn.log.review) < 30 * minute);

  const goodAgain = review({ state: settled.card, reviewedAt: settled.card.due });
  const hardSettled = review({ state: settled.card, marksAwarded: 2, reviewedAt: settled.card.due });
  assert.equal(hardSettled.card.state, 'Review', 'a settled card that scores Hard stays in Review, with no relearning step');
  assert.equal(hardSettled.card.lapses, settled.card.lapses, 'Hard is not a lapse');
  assert.ok(hardSettled.card.scheduled_days <= goodAgain.card.scheduled_days, 'Hard never waits longer than Good');
  assert.ok(hardSettled.card.stability < goodAgain.card.stability);
});

test('Easy pushes a new question much further out than Good, stays within a day or two of the interval cap, and is refused without full unaided marks', () => {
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

test('persisted learning states and day-scheduled review cards remain usable', () => {
  for (const [state, delay] of [['Learning', minute], ['Relearning', 5 * minute], ['Review', 5 * minute]]) {
    const legacy = {
      due: new Date(start + minute).toISOString(), stability: 0.21, difficulty: 6.4, elapsed_days: 0, scheduled_days: 1,
      reps: 1, lapses: state === 'Relearning' ? 1 : 0, learning_steps: 0, state, last_review: new Date(start).toISOString(),
    };
    const missed = review({ state: legacy, marksAwarded: 0, reviewedAt: legacy.due });
    assert.ok(dueIn(missed, delay));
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
