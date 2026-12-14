import assert from 'node:assert/strict';
import test from 'node:test';
import {
  daysUntilExam, DAY_MS, examDeadline, isExamDate, LAST_REVIEW_BEFORE_EXAM_MS, localDateString,
  MAX_EXAM_HORIZON_DAYS, MIN_GAP_DAYS, shapeDueForExam, validExamChoice,
} from '../js/examki/exam.js';
import { MAX_INTERVAL_DAYS, rateExamkiCard } from '../js/examki/scheduler.js';

const examOn = '2027-02-12';
const deadline = Date.UTC(2027, 1, 12);
const latest = deadline - LAST_REVIEW_BEFORE_EXAM_MS;
const far = deadline + 300 * DAY_MS;

test('an exam date is a real calendar date, and its deadline is the start of that day in UTC', () => {
  for (const good of ['2027-02-12', '2028-02-29']) assert.equal(isExamDate(good), true);
  for (const bad of ['2027-02-30', '2027-13-01', '2027-2-1', '12/02/2027', '', null, undefined, 20270212, '2027-02-12T00:00']) {
    assert.equal(isExamDate(bad), false, String(bad));
  }
  assert.equal(examDeadline(examOn), deadline);
  assert.equal(examDeadline(null), null);
  assert.throws(() => examDeadline('2027-02-30'), RangeError);
});

test('with no exam date nothing changes, and a short interval is never lengthened', () => {
  const reviewed = deadline - 40 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, examOn: null }).getTime(), far);
  assert.equal(shapeDueForExam({ due: reviewed + 60_000, reviewedAt: reviewed, examOn }).getTime(), reviewed + 60_000);
  assert.equal(shapeDueForExam({ due: reviewed + DAY_MS, reviewedAt: reviewed, examOn }).getTime(), reviewed + DAY_MS);
});

test('a long interval is pulled in to half the time left, and never beyond the last slot', () => {
  const reviewed = deadline - 40 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, examOn }).getTime(), reviewed + 20 * DAY_MS);
  // Less than the minimum gap is allowed to be shorter only to reach the last slot.
  const nearly = deadline - 3 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: nearly, examOn }).getTime(), latest);
  const week = deadline - 7 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: week, examOn }).getTime(), week + 3.5 * DAY_MS);
});

test('the date never moves a due time later, never lands before the review, and stops at the exam', () => {
  for (const days of [400, 90, 30, 10, 5, 3, 2, 1.2]) {
    const reviewed = deadline - days * DAY_MS;
    for (const due of [reviewed + 60_000, reviewed + 5 * DAY_MS, far]) {
      const shaped = shapeDueForExam({ due, reviewedAt: reviewed, examOn }).getTime();
      assert.ok(shaped <= due, `${days}: never later`);
      assert.ok(shaped > reviewed, `${days}: after the review`);
      assert.ok(shaped <= latest, `${days}: before the last slot`);
    }
  }
  // Inside the last 12 hours, or after the exam, the date no longer applies.
  for (const reviewed of [latest, deadline - 3_600_000, deadline, deadline + 30 * DAY_MS]) {
    assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, examOn }).getTime(), far);
  }
});

test('a question that keeps going well comes back in expanding steps and finishes before the exam', () => {
  const start = deadline - 60 * DAY_MS + 9 * 3_600_000;
  let result = rateExamkiCard({ marksAwarded: 0, maxMarks: 4, unaided: false, reviewedAt: start, examOn });
  result = rateExamkiCard({ state: result.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: result.card.due, examOn });
  const reviews = [];
  for (let step = 0; step < 20 && Date.parse(result.card.due) < latest + 1; step++) {
    reviews.push(Date.parse(result.card.due));
    result = rateExamkiCard({ state: result.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: result.card.due, examOn });
  }
  assert.ok(reviews.length >= 5 && reviews.length <= 9, `reviews before the exam: ${reviews.length}`);
  assert.ok(reviews.every(time => time <= latest));
  assert.equal(reviews.at(-1), latest, 'the last review is the final slot');
  const gaps = reviews.slice(1).map((time, index) => (time - reviews[index]) / DAY_MS);
  assert.ok(gaps.every(gap => gap >= MIN_GAP_DAYS - 1e-9 || gap > 0), 'no repeat in the same evening');
  assert.ok(gaps.slice(1).every(gap => gap >= MIN_GAP_DAYS - 1e-9), `no two reviews closer than the minimum gap: ${gaps}`);
  assert.ok(gaps[1] > gaps.at(-1), 'steps shrink as the exam gets closer');
  // After the last slot nothing is shaped: FSRS decides, within the 180-day cap.
  const after = (Date.parse(result.card.due) - latest) / DAY_MS;
  assert.ok(after > 30 && after <= MAX_INTERVAL_DAYS + 2);
});

test('an exam date changes only when a card is due, never its memory state, grade or log', () => {
  const reviewedAt = Date.parse('2026-12-20T09:00:00Z');
  const first = rateExamkiCard({ marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt });
  const second = rateExamkiCard({ state: first.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: first.card.due });
  const dated = rateExamkiCard({ state: first.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: first.card.due, examOn: '2027-03-01' });
  const { due: plainDue, scheduled_days: plainDays, ...plain } = second.card;
  const { due: datedDue, scheduled_days: datedDays, ...withDate } = dated.card;
  assert.deepEqual(withDate, plain);
  assert.deepEqual(dated.log, second.log);
  assert.ok(Date.parse(datedDue) <= Date.parse(plainDue));
  assert.ok(datedDays <= plainDays);
  assert.ok(Math.abs(Date.parse(datedDue) - Date.parse(dated.card.last_review) - datedDays * DAY_MS) <= DAY_MS / 2, 'the reported days match the due time');
  assert.throws(() => rateExamkiCard({ marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt, examOn: '2027-02-30' }), RangeError);
});

test('misses stay in minutes whatever the date says', () => {
  const reviewedAt = Date.parse('2027-02-10T09:00:00Z');
  const miss = rateExamkiCard({ marksAwarded: 1, maxMarks: 4, unaided: true, reviewedAt, examOn });
  assert.equal(Date.parse(miss.card.due) - reviewedAt, 60_000);
});

test('the page works out days left from the pupil’s local date and only accepts a date from today to the horizon', () => {
  const now = new Date(2026, 11, 14, 23, 30).getTime();
  assert.equal(localDateString(now), '2026-12-14');
  assert.equal(daysUntilExam('2026-12-14', now), 0);
  assert.equal(daysUntilExam('2026-12-15', now), 1);
  assert.equal(daysUntilExam('2026-12-13', now), -1);
  assert.equal(daysUntilExam(null, now), null);
  assert.equal(validExamChoice('2026-12-14', now), true);
  assert.equal(validExamChoice('2026-12-13', now), false);
  assert.equal(validExamChoice(localDateString(now + MAX_EXAM_HORIZON_DAYS * DAY_MS), now), true);
  assert.equal(validExamChoice(localDateString(now + (MAX_EXAM_HORIZON_DAYS + 3) * DAY_MS), now), false);
  assert.equal(validExamChoice('not a date', now), false);
});
