import assert from 'node:assert/strict';
import test from 'node:test';
import { daysUntilBelow, recallAt, STABILITY_BANDS, subjectMemory } from '../js/examki/memory.js';
import { rateExamkiCard } from '../js/examki/scheduler.js';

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
    review('A', 'Good', monday.getTime() + 3_600_000),
    review('A', 'Again', monday.getTime() + 3_600_000 * 5),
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
