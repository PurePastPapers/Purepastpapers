import assert from 'node:assert/strict';
import test from 'node:test';
import { daysUntilBelow, questionSawtooth, recallAt, replayHistory, STABILITY_BANDS, subjectMemory, subjectSawtooth } from '../js/examki/memory.js';
import { MAX_INTERVAL_DAYS, rateExamkiCard } from '../js/examki/scheduler.js';
import { createEmptyCard, fsrs, generatorParameters, Rating, State } from '../js/flashcards/vendor/ts-fsrs-5.2.3.mjs';

const NOW = new Date('2026-12-12T10:00:00Z').getTime();
const DAY = 86_400_000;

/** A queue card as examki_queue returns it, from a real scheduler state. */
function queued(questionId, subjectId, state, extra = {}) {
  return {
    question_id: questionId, subject_id: subjectId, max_marks: 3, revision: 1, due_at: state.due,
    phase: state.state, stability: state.stability, reps: state.reps, lapses: state.lapses, last_review: state.last_review, ...extra,
  };
}

function reviewedOnce(at, marksAwarded = 3, retention = 75) {
  return rateExamkiCard({ state: null, marksAwarded, maxMarks: 3, unaided: true, reviewedAt: new Date(at), retention }).card;
}

test('predicted recall uses the scheduler’s own FSRS curve: 90% at stability, and the target at the due date', () => {
  const state = reviewedOnce(NOW - 2 * DAY);
  const card = queued('Q1', 'S', state);
  assert.equal(recallAt(card, Date.parse(state.last_review)), 1);
  const atStability = Date.parse(state.last_review) + state.stability * DAY;
  assert.ok(Math.abs(recallAt(card, atStability) - 0.9) < 1e-6);
  for (const retention of [60, 75, 90]) {
    const good = rateExamkiCard({ state: reviewedOnce(NOW - 30 * DAY, 3, retention), marksAwarded: 3, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 28 * DAY), retention }).card;
    // Due dates are whole days, so recall on the due date sits close to the target (below the 180-day cap).
    const recall = recallAt(queued('Q2', 'S', good), Date.parse(good.due));
    if (good.scheduled_days >= MAX_INTERVAL_DAYS) {
      assert.ok(recall > retention / 100, `retention ${retention}: capped, so recall on the due date is above the target`);
      continue;
    }
    assert.ok(Math.abs(recall - retention / 100) < 0.03, `retention ${retention}: ${recall}`);
  }
});

test('the subject curve averages reviewed cards only, falls over time and ignores other subjects', () => {
  const fresh = queued('A', 'S', reviewedOnce(NOW - DAY));
  const older = queued('B', 'S', reviewedOnce(NOW - 20 * DAY));
  const unreviewed = { question_id: 'C', subject_id: 'S', max_marks: 3, revision: 0, due_at: new Date(NOW).toISOString(), stability: null, last_review: null };
  const elsewhere = queued('D', 'OTHER', reviewedOnce(NOW - 200 * DAY));
  const memory = subjectMemory({ cards: [fresh, older, unreviewed, elsewhere], subjectId: 'S', now: NOW, days: 30 });

  assert.equal(memory.cards, 3);
  assert.equal(memory.reviewedCards, 2);
  assert.equal(memory.curve.length, 31);
  const expected = (recallAt(fresh, NOW) + recallAt(older, NOW)) / 2;
  assert.ok(Math.abs(memory.recallNow - expected) < 1e-12);
  for (let day = 1; day < memory.curve.length; day += 1) assert.ok(memory.curve[day].recall < memory.curve[day - 1].recall);
  assert.equal(daysUntilBelow(memory.curve, 1.01), 0);
  assert.equal(daysUntilBelow(memory.curve, 0), null);
});

test('a subject with no reviewed cards has no curve, and an empty subject has no cards', () => {
  const unreviewed = { question_id: 'C', subject_id: 'S', revision: 0, due_at: new Date(NOW).toISOString() };
  const memory = subjectMemory({ cards: [unreviewed], subjectId: 'S', now: NOW });
  assert.equal(memory.recallNow, null);
  assert.deepEqual(memory.curve, []);
  assert.equal(memory.bands[0].count, 1);
  assert.equal(subjectMemory({ cards: [], subjectId: 'S', now: NOW }).cards, 0);
  assert.throws(() => subjectMemory({ cards: [], subjectId: 'S', now: 'not a time' }), TypeError);
});

test('cards fall into stability bands at their boundaries, and only the latest revision counts', () => {
  const at = new Date(NOW - DAY).toISOString();
  const card = (id, stability, revision = 1) => ({ question_id: id, subject_id: 'S', revision, stability, last_review: at });
  const memory = subjectMemory({
    subjectId: 'S', now: NOW,
    cards: [card('a', 2), card('b', 7), card('c', 27.9), card('d', 28), card('e', 90), card('f', 400), card('a', 50, 0)],
  });
  const counts = Object.fromEntries(memory.bands.map((band) => [band.id, band.count]));
  assert.deepEqual(counts, { unreviewed: 0, days: 1, weeks: 2, months: 1, long: 2 });
  assert.equal(memory.cards, 6);
  assert.deepEqual(memory.bands.map((band) => band.id), STABILITY_BANDS.map((band) => band.id));
});

test('weekly results are real reviews, matched to the subject through their card, in Monday weeks', () => {
  const at = new Date(NOW - DAY).toISOString();
  const cards = [
    { question_id: 'A', subject_id: 'S', revision: 1, stability: 3, last_review: at },
    { question_id: 'B', subject_id: 'OTHER', revision: 1, stability: 3, last_review: at },
  ];
  const review = (question_id, rating, time) => ({ question_id, rating, reviewed_at: new Date(time).toISOString() });
  // 12 December 2026 is a Saturday, so this week started on Monday 7 December.
  const monday = new Date(NOW);
  monday.setHours(0, 0, 0, 0);
  monday.setDate(monday.getDate() - (monday.getDay() + 6) % 7);
  const reviews = [
    review('A', 'Again', monday.getTime() + 3_600_000),
    // The 5-minute retry after reading the scheme is not counted: only a question's first review each day.
    review('A', 'Good', monday.getTime() + 3_600_000 + 5 * 60_000),
    review('A', 'Good', monday.getTime() + DAY + 3_600_000),
    review('A', 'Good', monday.getTime() - 3_600_000),
    review('B', 'Good', monday.getTime() + 3_600_000),
    review('A', 'Good', NOW + DAY),
    review('A', 'Good', NOW - 100 * DAY),
    review('unknown', 'Good', NOW - DAY),
  ];
  const memory = subjectMemory({ cards, reviews, subjectId: 'S', now: NOW, weeks: 8 });
  assert.equal(memory.weekly.length, 8);
  assert.equal(memory.weekly[7].start.getTime(), monday.getTime());
  assert.deepEqual([memory.weekly[7].good, memory.weekly[7].again], [1, 1], 'Monday: the miss, not its retry; Tuesday: a pass');
  assert.deepEqual([memory.weekly[6].good, memory.weekly[6].again], [1, 0]);
  assert.equal(memory.weekly.reduce((total, week) => total + week.good + week.again, 0), 3);
});

/** A card and its real review records, built through the scheduler like the server does. */
function history(questionId, subjectId, steps, retention = 75) {
  let state = null;
  const reviews = [];
  for (const [ago, marks] of steps) {
    const reviewedAt = new Date(NOW - ago * DAY);
    state = rateExamkiCard({ state, marksAwarded: marks, maxMarks: 3, unaided: true, reviewedAt, retention }).card;
    reviews.push({ question_id: questionId, marks, max_marks: 3, unaided: true, rating: marks === 3 ? 'Good' : 'Again', reviewed_at: reviewedAt.toISOString() });
  }
  return { card: queued(questionId, subjectId, state, { revision: steps.length }), reviews };
}

/** Like history(), with the four-level rating: each step is [days ago, marks, easy?], full unaided unless partial. */
function gradedHistory(questionId, subjectId, steps) {
  let state = null;
  const reviews = [];
  for (const [ago, marks, easy = false] of steps) {
    const reviewedAt = new Date(NOW - ago * DAY);
    const unaided = marks === 3;
    const { card, log } = rateExamkiCard({ state, marksAwarded: marks, maxMarks: 3, unaided, easy, reviewedAt });
    state = card;
    reviews.push({ question_id: questionId, marks, max_marks: 3, unaided, rating: log.rating, reviewed_at: reviewedAt.toISOString() });
  }
  return { card: queued(questionId, subjectId, state, { revision: steps.length }), reviews };
}

test('replay follows the rating the server stored, so Hard and Easy replay exactly', () => {
  const { card, reviews } = gradedHistory('H', 'S', [[40, 0], [39, 2], [38, 3], [20, 3, true], [5, 2]]);
  assert.deepEqual(reviews.map((review) => review.rating), ['Again', 'Hard', 'Good', 'Easy', 'Hard']);
  const replay = replayHistory(card, reviews);
  assert.equal(replay.complete, true, 'the replay ends exactly at the stored stability');
  assert.deepEqual(replay.steps.map((step) => step.rating), ['Again', 'Hard', 'Good', 'Easy', 'Hard']);
  assert.ok(Math.abs(replay.steps.at(-1).stability - card.stability) < 1e-9);
});

test('a review saved under the old Good-or-Again rule still replays as Again, never re-graded from its marks', () => {
  // Before the four-level rating a 2 out of 3 was Again. Its stored rating is what scheduled the card.
  let state = rateExamkiCard({ state: null, marksAwarded: 3, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 30 * DAY) }).card;
  const reviews = [{ question_id: 'L', marks: 3, max_marks: 3, unaided: true, rating: 'Good', reviewed_at: new Date(NOW - 30 * DAY).toISOString() }];
  // The old server rated 2/3 as Again, which is what 0/3 gives the scheduler today.
  state = rateExamkiCard({ state, marksAwarded: 0, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 20 * DAY) }).card;
  reviews.push({ question_id: 'L', marks: 2, max_marks: 3, unaided: true, rating: 'Again', reviewed_at: new Date(NOW - 20 * DAY).toISOString() });
  const replay = replayHistory(queued('L', 'S', state), reviews);
  assert.equal(replay.complete, true);
  assert.deepEqual(replay.steps.map((step) => step.rating), ['Good', 'Again']);
  // Re-grading from marks alone would call the 2 out of 3 Hard, which does not reproduce the stored
  // stability, so the replay is refused rather than trusted.
  const bare = replayHistory(queued('L', 'S', state), reviews.map(({ rating, ...rest }) => rest));
  assert.equal(bare.complete, false);
});

test('after a Hard review the chart treats the question as not yet remembered, after Easy as remembered', () => {
  const hard = gradedHistory('HQ', 'S', [[3, 0], [2, 2]]);
  const easy = gradedHistory('EQ', 'S', [[3, 0], [2, 3], [1, 3, true]]);
  const model = subjectMemory({ cards: [hard.card, easy.card], reviews: [...hard.reviews, ...easy.reviews], subjectId: 'S', now: NOW });
  const hardOnly = subjectMemory({ cards: [hard.card], reviews: hard.reviews, subjectId: 'S', now: NOW });
  const easyOnly = subjectMemory({ cards: [easy.card], reviews: easy.reviews, subjectId: 'S', now: NOW });
  assert.equal(hardOnly.recallNow, 0, 'Hard is not full marks, so 0% until the next full-marks review');
  assert.ok(easyOnly.recallNow > 0.5, 'Easy is full marks');
  assert.ok(Math.abs(model.recallNow - easyOnly.recallNow / 2) < 1e-9, 'the average counts each question once');
});

test('weekly results count Good and Easy as full marks and Hard and Again as short of it', () => {
  const at = new Date(NOW - 5 * DAY).toISOString();
  const cards = ['E', 'G', 'H', 'A'].map((id) => ({ question_id: id, subject_id: 'S', revision: 1, stability: 3, last_review: at }));
  const day = (offset) => new Date(NOW - offset * DAY + 3_600_000).toISOString();
  const reviews = [['E', 'Easy', 1], ['G', 'Good', 2], ['H', 'Hard', 3], ['A', 'Again', 4]]
    .map(([question_id, rating, offset]) => ({ question_id, rating, reviewed_at: day(offset) }));
  const memory = subjectMemory({ cards, reviews, subjectId: 'S', now: NOW, weeks: 2 });
  const total = memory.weekly.reduce((sum, week) => ({ good: sum.good + week.good, again: sum.again + week.again }), { good: 0, again: 0 });
  assert.deepEqual(total, { good: 2, again: 2 });
});

test('replaying real reviews reproduces the stored stability, whatever retention was set at the time', () => {
  const { card, reviews } = history('Q', 'S', [[40, 3], [39, 0], [30, 3], [12, 3]], 90);
  const replay = replayHistory(card, reviews);
  assert.equal(replay.complete, true);
  assert.equal(replay.steps.length, 4);
  assert.deepEqual(replay.steps.map((step) => step.rating), ['Good', 'Again', 'Good', 'Good']);
  assert.ok(Math.abs(replay.steps[3].stability - card.stability) < 1e-9);

  // History older than the server's window: the replay would be wrong, so only the stored state is used.
  const truncated = replayHistory(card, reviews.slice(1));
  assert.equal(truncated.complete, false);
  assert.deepEqual(truncated.steps, [{ at: Date.parse(card.last_review), rating: null, stability: card.stability }]);
  assert.deepEqual(replayHistory({ question_id: 'X', stability: null }, []).steps, []);
});

test('one question’s sawtooth decays between reviews, resets at each review and keeps the old curve in grey', () => {
  const { card, reviews } = history('Q', 'S', [[20, 3], [14, 3], [5, 3]]);
  const span = { from: NOW - 21 * DAY, to: NOW + 30 * DAY, now: NOW };
  const saw = questionSawtooth(replayHistory(card, reviews), span);
  assert.equal(saw.solid.length, 3);
  assert.equal(saw.jumps.length, 2);
  assert.equal(saw.ghosts.length, 2);
  assert.equal(saw.reviews[0].first, true);
  for (const segment of saw.solid) {
    assert.equal(segment[0].value, 1, 'each segment starts at 100% just after a review');
    for (let i = 1; i < segment.length; i += 1) assert.ok(segment[i].value <= segment[i - 1].value);
  }
  for (const jump of saw.jumps) assert.ok(jump.from < 1 && jump.to === 1);
  // Later curves decay more slowly: recall one day after each review rises.
  const dayAfter = saw.solid.map((segment) => segment.find((point) => point.t >= segment[0].t + DAY)?.value);
  assert.ok(dayAfter[1] > dayAfter[0] && dayAfter[2] > dayAfter[1], `${dayAfter}`);
  // The grey line is exactly the earlier segment continued.
  const ghost = saw.ghosts[0];
  assert.ok(Math.abs(ghost[0].value - saw.jumps[0].from) < 1e-12);
  // The projection starts where the solid line ends.
  const lastSolid = saw.solid.at(-1).at(-1);
  assert.equal(saw.projection[0].t, NOW);
  assert.ok(Math.abs(saw.projection[0].value - lastSolid.value) < 1e-12);
  assert.ok(Math.abs(saw.projection[0].value - recallAt(card, NOW)) < 1e-6);
});

test('the subject sawtooth is the mean of its questions, each counted from its first review', () => {
  const a = history('A', 'S', [[20, 3], [10, 3]]);
  const b = history('B', 'S', [[6, 3]]);
  const span = { from: NOW - 21 * DAY, to: NOW + 30 * DAY, now: NOW };
  const ha = replayHistory(a.card, a.reviews);
  const hb = replayHistory(b.card, b.reviews);
  const saw = subjectSawtooth([ha, hb], span);
  assert.equal(saw.cards, 2);
  assert.ok(Math.abs(saw.projection[0].value - (recallAt(a.card, NOW) + recallAt(b.card, NOW)) / 2) < 1e-6);
  // Before B's first review, the average is A alone.
  const early = saw.solid.flat().find((point) => point.t > NOW - 8 * DAY && point.t < NOW - 7 * DAY);
  assert.ok(Math.abs(early.value - recallAt(a.card, early.t)) < 1e-6);
  assert.equal(saw.jumps.length, 2, 'A’s second review and B entering');

  const memory = subjectMemory({ cards: [a.card, b.card], reviews: [...a.reviews, ...b.reviews], subjectId: 'S', now: NOW });
  assert.equal(memory.history.questions.length, 2);
  assert.equal(memory.history.questions[0].questionId, 'A', 'most reviewed first');
  assert.equal(memory.history.questions[0].reviews, 2);
  assert.ok(memory.history.from <= NOW - 20 * DAY);
  assert.equal(memory.history.to, NOW + 30 * DAY);
});

test('cards reviewed before the learning-step change still replay exactly, and same-day retries share one marker', () => {
  // Old reviews ran with no learning steps; later ones with the current one- and five-minute steps.
  const legacy = fsrs(generatorParameters({ enable_fuzz: false, learning_steps: [], relearning_steps: [] }));
  const plan = [[30, 0], [29, 3], [10, 0]];
  let native = null;
  const reviews = [];
  plan.forEach(([ago, marks], index) => {
    const at = new Date(NOW - ago * DAY);
    const grade = marks === 3 ? Rating.Good : Rating.Again;
    native = legacy.next(native ?? createEmptyCard(at), at, grade).card;
    reviews.push({ question_id: 'L', marks, max_marks: 3, unaided: true, rating: Rating[grade], reviewed_at: at.toISOString() });
  });
  let state = { ...native, due: native.due.toISOString(), last_review: native.last_review.toISOString(), state: State[native.state] };
  // A retry five minutes after the miss, under the new steps.
  for (const [minutes, marks] of [[5, 3]]) {
    const at = new Date(NOW - 10 * DAY + minutes * 60_000);
    state = rateExamkiCard({ state, marksAwarded: marks, maxMarks: 3, unaided: true, reviewedAt: at }).card;
    reviews.push({ question_id: 'L', marks, max_marks: 3, unaided: true, rating: 'Good', reviewed_at: at.toISOString() });
  }
  const card = queued('L', 'S', state, { revision: 4 });
  const replay = replayHistory(card, reviews);
  assert.equal(replay.complete, true, 'the switch between the third and fourth review is found');
  assert.ok(Math.abs(replay.steps.at(-1).stability - card.stability) < 1e-9);

  const saw = questionSawtooth(replay, { from: NOW - 31 * DAY, to: NOW + 30 * DAY, now: NOW });
  assert.equal(saw.reviews.length, 3, 'four reviews on three days');
  assert.deepEqual(saw.reviews.map((review) => review.count), [1, 1, 2]);
  assert.equal(saw.reviews[2].rating, 'Again', 'a day shows its first result: a miss stays a miss after a passed retry');
  assert.equal(saw.ghosts.length, 1, 'no grey line for the five-minute curve, nor after a miss (there is no curve to continue)');
});

test('a card reviewed across both step changes (none, minute steps, none) still replays exactly', () => {
  const plain = fsrs(generatorParameters({ enable_fuzz: false, learning_steps: [], relearning_steps: [] }));
  const minutes = fsrs(generatorParameters({ enable_fuzz: false, learning_steps: ['1m'], relearning_steps: ['5m'] }));
  const plan = [[40, 0, plain], [38, 3, plain], [20, 0, minutes], [20 - 1 / 1440, 3, minutes], [12, 3, minutes], [3, 3, plain], [1, 0, plain]];
  let native = null;
  const reviews = [];
  for (const [ago, marks, scheduler] of plan) {
    const at = new Date(NOW - ago * DAY);
    const grade = marks === 3 ? Rating.Good : Rating.Again;
    native = scheduler.next(native ?? createEmptyCard(at), at, grade).card;
    reviews.push({ question_id: 'T', marks, max_marks: 3, unaided: true, rating: Rating[grade], reviewed_at: at.toISOString() });
  }
  const state = { ...native, due: native.due.toISOString(), last_review: native.last_review.toISOString(), state: State[native.state] };
  const replay = replayHistory(queued('T', 'S', state), reviews);
  assert.equal(replay.complete, true, 'the minute-step stretch in the middle is found');
  assert.equal(replay.steps.length, plan.length);
  assert.ok(Math.abs(replay.steps.at(-1).stability - native.stability) < 1e-9);
});

test('a card with no history that is due within a day of its last review was last missed; a pass is not', () => {
  const missed = rateExamkiCard({ state: null, marksAwarded: 0, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 3 * DAY) }).card;
  const passed = rateExamkiCard({ state: null, marksAwarded: 3, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 3 * DAY) }).card;
  assert.equal(replayHistory(queued('A', 'S', missed), []).steps[0].rating, 'Again');
  assert.equal(replayHistory(queued('B', 'S', passed), []).steps[0].rating, null);
});

test('a miss drops the line to 0% and keeps it there until the next full marks, never back up to 100%', () => {
  // Good, then a miss 6 days ago with no retry yet, on a second card a miss then a passed retry.
  const missed = history('M', 'S', [[20, 3], [6, 0]]);
  const retried = history('R', 'S', [[20, 3], [6, 0], [6 - 5 / 1440, 3]]);
  const span = { from: NOW - 21 * DAY, to: NOW + 30 * DAY, now: NOW };

  const saw = questionSawtooth(replayHistory(missed.card, missed.reviews), span);
  assert.equal(saw.jumps.length, 1);
  assert.ok(saw.jumps[0].from > 0.5 && saw.jumps[0].to === 0, 'the step at a miss goes down to 0%');
  assert.ok(saw.solid.at(-1).every((point) => point.value === 0), 'flat at 0% after the miss');
  assert.ok(saw.projection.every((point) => point.value === 0), 'no predicted recovery without a review');
  assert.equal(saw.reviews.at(-1).rating, 'Again');

  const back = questionSawtooth(replayHistory(retried.card, retried.reviews), span);
  assert.deepEqual(back.jumps.map((jump) => jump.to), [0, 1], 'down at the miss, up only at the passed retry');
  assert.equal(back.reviews.at(-1).rating, 'Again', 'the day still shows the miss');

  // Today's figures agree with the chart: the unretried miss counts as 0.
  const memory = subjectMemory({ cards: [missed.card, retried.card], reviews: [...missed.reviews, ...retried.reviews], subjectId: 'S', now: NOW });
  assert.ok(Math.abs(memory.recallNow - recallAt(retried.card, NOW) / 2) < 1e-9);
  assert.ok(Math.abs(memory.history.average.projection[0].value - memory.recallNow) < 1e-6);

  // With history out of reach, a card still in relearning was last missed.
  const fallback = replayHistory(missed.card, []);
  assert.equal(fallback.complete, false);
  assert.equal(fallback.steps[0].rating, 'Again');
});
