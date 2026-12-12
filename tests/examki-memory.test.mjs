import assert from 'node:assert/strict';
import test from 'node:test';
import { daysUntilBelow, questionSawtooth, recallAt, replayHistory, STABILITY_BANDS, subjectMemory, subjectSawtooth } from '../js/examki/memory.js';
import { rateExamkiCard } from '../js/examki/scheduler.js';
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
    const good = rateExamkiCard({ state: reviewedOnce(NOW - 30 * DAY, 3, retention), marksAwarded: 3, maxMarks: 3, unaided: true, reviewedAt: new Date(NOW - 10 * DAY), retention }).card;
    // Due dates are whole days, so recall on the due date sits close to the target.
    const recall = recallAt(queued('Q2', 'S', good), Date.parse(good.due));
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

test('weekly results are real first tries per question per day, matched to the subject through their card, in Monday weeks', () => {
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
    review('A', 'Good', monday.getTime() + 3_600_000),
    // A retry later the same day is not counted again (the daily goal's rule)...
    review('A', 'Again', monday.getTime() + 3_600_000 * 5),
    // ...but the first try on the next day is.
    review('A', 'Again', monday.getTime() + DAY + 3_600_000),
    review('A', 'Good', monday.getTime() + DAY + 3_600_000 + 5 * 60_000),
    review('A', 'Good', monday.getTime() - 3_600_000),
    review('B', 'Good', monday.getTime() + 3_600_000),
    review('A', 'Good', NOW + DAY),
    review('A', 'Good', NOW - 100 * DAY),
    review('unknown', 'Good', NOW - DAY),
  ];
  const memory = subjectMemory({ cards, reviews, subjectId: 'S', now: NOW, weeks: 8 });
  assert.equal(memory.weekly.length, 8);
  assert.equal(memory.weekly[7].start.getTime(), monday.getTime());
  assert.deepEqual([memory.weekly[7].good, memory.weekly[7].again], [1, 1]);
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
  assert.equal(saw.reviews[2].rating, 'Good', 'a day shows its last result');
  assert.equal(saw.ghosts.length, 1, 'no grey line for the five-minute curve, nor before the first full marks');
});

test('a miss never lifts the memory line; only full marks do, and a just-missed card is not counted as 100%', () => {
  // Full marks 20 days ago, a miss 3 days ago with no retry yet.
  const { card, reviews } = history('M', 'S', [[20, 3], [3, 0]]);
  const replay = replayHistory(card, reviews);
  assert.equal(replay.complete, true);
  const saw = questionSawtooth(replay, { from: NOW - 21 * DAY, to: NOW + 30 * DAY, now: NOW });
  const missAt = NOW - 3 * DAY;
  const line = [...saw.solid.flat(), ...saw.projection].sort((a, b) => a.t - b.t);
  for (let index = 1; index < line.length; index += 1) {
    if (line[index].t > NOW - 20 * DAY) assert.ok(line[index].value <= line[index - 1].value + 1e-9, `no rise at ${new Date(line[index].t).toISOString()}`);
  }
  assert.equal(saw.jumps.filter((jump) => jump.t === missAt).length, 0, 'no step up at the miss');
  const memory = subjectMemory({ cards: [card], reviews, subjectId: 'S', now: NOW });
  assert.ok(memory.recallNow < 0.99, 'the headline does not treat the missed card as freshly learned');
  assert.ok(Math.abs(memory.history.average.projection[0].value - memory.recallNow) < 1e-6, 'headline and chart agree');

  // A full-marks retry after the miss does lift it.
  const fixed = history('N', 'S', [[20, 3], [3, 0], [2.99, 3]]);
  const lifted = questionSawtooth(replayHistory(fixed.card, fixed.reviews), { from: NOW - 21 * DAY, to: NOW + 30 * DAY, now: NOW });
  assert.equal(lifted.jumps.length, 1);
  assert.equal(lifted.jumps[0].rating, 'Good');
});

test('there is no line before the first full marks, and a question never answered fully is left out of the average', () => {
  const missedOnly = history('X', 'S', [[5, 0], [4, 1]]);
  const passedLater = history('Y', 'S', [[10, 0], [8, 3]]);
  const cards = [missedOnly.card, passedLater.card];
  const reviews = [...missedOnly.reviews, ...passedLater.reviews];
  const memory = subjectMemory({ cards, reviews, subjectId: 'S', now: NOW });
  assert.equal(memory.reviewedCards, 2);
  assert.equal(memory.trackedCards, 1);
  assert.deepEqual(memory.history.questions.map((question) => question.questionId), ['Y']);
  const saw = memory.history.questions[0].sawtooth;
  assert.ok(saw.solid.flat().every((point) => point.t >= NOW - 8 * DAY), 'the line starts at the first full marks');
  assert.ok(Math.abs(memory.recallNow - recallAt(passedLater.card, NOW)) < 1e-9, 'the headline is the passed card alone');

  const none = subjectMemory({ cards: [missedOnly.card], reviews: missedOnly.reviews, subjectId: 'S', now: NOW });
  assert.equal(none.trackedCards, 0);
  assert.equal(none.recallNow, null);
  assert.equal(none.history, null);
});
