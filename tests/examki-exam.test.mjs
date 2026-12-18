import assert from 'node:assert/strict';
import test from 'node:test';
import {
  daysUntilExam, DAY_MS, EXAM_KINDS, examDeadline, examListProblem, examTarget, isExamDate, LAST_REVIEW_BEFORE_EXAM_MS,
  localDateString, MAX_DATES_PER_SUBJECT, MAX_EXAM_HORIZON_DAYS, MIN_GAP_DAYS, nextExam, shapeDueForExam, validExamChoice,
} from '../js/examki/exam.js';
import { MAX_INTERVAL_DAYS, rateExamkiCard } from '../js/examki/scheduler.js';

const examOn = '2027-02-12';
const exams = [{ exam_on: examOn, kind: 'exam' }];
const deadline = Date.UTC(2027, 1, 12);
const latest = deadline - LAST_REVIEW_BEFORE_EXAM_MS;
const far = deadline + 300 * DAY_MS;
const on = (offsetDays) => new Date(deadline + offsetDays * DAY_MS).toISOString().slice(0, 10);

test('a date is a real calendar date, and its deadline is the start of that day in UTC', () => {
  for (const good of ['2027-02-12', '2028-02-29']) assert.equal(isExamDate(good), true);
  for (const bad of ['2027-02-30', '2027-13-01', '2027-2-1', '12/02/2027', '', null, undefined, 20270212, '2027-02-12T00:00']) {
    assert.equal(isExamDate(bad), false, String(bad));
  }
  assert.equal(examDeadline(examOn), deadline);
  assert.equal(examDeadline(null), null);
  assert.throws(() => examDeadline('2027-02-30'), RangeError);
});

test('with no dates nothing changes, and a short interval is never lengthened', () => {
  const reviewed = deadline - 40 * DAY_MS;
  for (const none of [undefined, null, []]) {
    assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, exams: none }).getTime(), far);
  }
  assert.equal(shapeDueForExam({ due: reviewed + 60_000, reviewedAt: reviewed, exams }).getTime(), reviewed + 60_000);
  assert.equal(shapeDueForExam({ due: reviewed + DAY_MS, reviewedAt: reviewed, exams }).getTime(), reviewed + DAY_MS);
});

test('a long interval is pulled in to half the time left, and never beyond the last slot', () => {
  const reviewed = deadline - 40 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, exams }).getTime(), reviewed + 20 * DAY_MS);
  const nearly = deadline - 3 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: nearly, exams }).getTime(), latest);
  const week = deadline - 7 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: week, exams }).getTime(), week + 3.5 * DAY_MS);
});

test('a date never moves a due time later, never lands before the review, and stops at its day', () => {
  for (const days of [400, 90, 30, 10, 5, 3, 2, 1.2]) {
    const reviewed = deadline - days * DAY_MS;
    for (const due of [reviewed + 60_000, reviewed + 5 * DAY_MS, far]) {
      const shaped = shapeDueForExam({ due, reviewedAt: reviewed, exams }).getTime();
      assert.ok(shaped <= due, `${days}: never later`);
      assert.ok(shaped > reviewed, `${days}: after the review`);
      assert.ok(shaped <= latest, `${days}: before the last slot`);
    }
  }
  for (const reviewed of [latest, deadline - 3_600_000, deadline, deadline + 30 * DAY_MS]) {
    assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, exams }).getTime(), far);
  }
});

test('topic tests and mocks only count inside their lead window; an exam always counts', () => {
  assert.deepEqual(Object.fromEntries(Object.entries(EXAM_KINDS).map(([kind, { windowDays }]) => [kind, windowDays])),
    { test: 14, mock: 42, exam: null });
  const at = (kind, daysAway) => examTarget([{ exam_on: examOn, kind }], deadline - daysAway * DAY_MS);
  assert.equal(at('test', 15), null, 'a topic test 15 days away is ignored');
  assert.equal(at('test', 14), examOn);
  assert.equal(at('mock', 43), null);
  assert.equal(at('mock', 42), examOn);
  assert.equal(at('exam', 700), examOn);
  assert.equal(examTarget([{ exam_on: examOn }], deadline - 700 * DAY_MS), examOn, 'a missing kind means exam');
  assert.throws(() => examTarget([{ exam_on: examOn, kind: 'quiz' }], deadline - DAY_MS), RangeError);
  // An ignored date changes nothing.
  const reviewed = deadline - 30 * DAY_MS;
  assert.equal(shapeDueForExam({ due: far, reviewedAt: reviewed, exams: [{ exam_on: examOn, kind: 'test' }] }).getTime(), far);
});

test('a review aims at the earliest date that counts, and the next one takes over when it has gone', () => {
  const list = [
    { exam_on: on(0), kind: 'exam' },
    { exam_on: on(-30), kind: 'mock' },
    { exam_on: on(-31), kind: 'test' },
  ];
  const daysBefore = (days) => deadline - days * DAY_MS;
  assert.equal(examTarget(list, daysBefore(100)), on(0), 'the mock and the topic test are too far off to count');
  assert.equal(examTarget(list, daysBefore(80)), on(0));
  assert.equal(examTarget(list, daysBefore(70)), on(-30), 'the mock is 40 days away, inside six weeks');
  assert.equal(examTarget(list, daysBefore(44)), on(-31), 'the topic test is 13 days away and is earlier than the mock');
  // After each day starts to be too close, the next date takes over.
  assert.equal(examTarget(list, Date.parse(on(-31)) - 6 * 3_600_000), on(-30));
  assert.equal(examTarget(list, Date.parse(on(-30)) - 6 * 3_600_000), on(0));
  assert.equal(examTarget(list, deadline - 6 * 3_600_000), null);
  assert.equal(examTarget(list, deadline + 5 * DAY_MS), null);
});

test('the shaping follows the date it aims at, so a close topic test pulls reviews in hard', () => {
  const list = [{ exam_on: on(0), kind: 'exam' }, { exam_on: on(-20), kind: 'test' }];
  const reviewed = deadline - 30 * DAY_MS;
  // Topic test 10 days away: half is 5 days, and 4.5 days is left before its last slot.
  const test = Date.parse(on(-20));
  const shaped = shapeDueForExam({ due: far, reviewedAt: reviewed, exams: list }).getTime();
  assert.equal(shaped, Math.min(reviewed + 5 * DAY_MS, test - LAST_REVIEW_BEFORE_EXAM_MS));
  assert.ok(shaped < reviewed + 15 * DAY_MS, 'much sooner than aiming at the exam 30 days away would give');
});

test('a question that keeps going well comes back in expanding steps and finishes before the exam', () => {
  const start = deadline - 60 * DAY_MS + 9 * 3_600_000;
  let result = rateExamkiCard({ marksAwarded: 0, maxMarks: 4, unaided: false, reviewedAt: start, exams });
  result = rateExamkiCard({ state: result.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: result.card.due, exams });
  const reviews = [];
  for (let step = 0; step < 20 && Date.parse(result.card.due) < latest + 1; step++) {
    reviews.push(Date.parse(result.card.due));
    result = rateExamkiCard({ state: result.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: result.card.due, exams });
  }
  assert.ok(reviews.length >= 5 && reviews.length <= 9, `reviews before the exam: ${reviews.length}`);
  assert.ok(reviews.every(time => time <= latest));
  assert.equal(reviews.at(-1), latest, 'the last review is the final slot');
  const gaps = reviews.slice(1).map((time, index) => (time - reviews[index]) / DAY_MS);
  assert.ok(gaps.slice(1).every(gap => gap >= MIN_GAP_DAYS - 1e-9), `no two reviews closer than the minimum gap: ${gaps}`);
  assert.ok(gaps[1] > gaps.at(-1), 'steps shrink as the exam gets closer');
  const after = (Date.parse(result.card.due) - latest) / DAY_MS;
  assert.ok(after > 30 && after <= MAX_INTERVAL_DAYS + 2);
});

test('with a mock then an exam, reviews aim at the mock, then carry on towards the exam', () => {
  const list = [{ exam_on: on(-100), kind: 'mock' }, { exam_on: on(0), kind: 'exam' }];
  const mockDeadline = Date.parse(on(-100));
  const start = mockDeadline - 40 * DAY_MS;
  let result = rateExamkiCard({ marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: start, exams: list });
  const times = [];
  for (let step = 0; step < 30 && Date.parse(result.card.due) < deadline; step++) {
    times.push(Date.parse(result.card.due));
    result = rateExamkiCard({ state: result.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: result.card.due, exams: list });
  }
  assert.ok(times.some(time => time > mockDeadline - 3 * DAY_MS && time <= mockDeadline - LAST_REVIEW_BEFORE_EXAM_MS),
    'there is a review just before the mock');
  assert.ok(times.some(time => time > mockDeadline && time <= latest), 'and reviews after it, before the exam');
  assert.equal(times.at(-1), latest, 'the last one lands before the exam');
});

test('dates change only when a card is due, never its memory state, grade or log', () => {
  const reviewedAt = Date.parse('2026-12-20T09:00:00Z');
  const first = rateExamkiCard({ marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt });
  const second = rateExamkiCard({ state: first.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: first.card.due });
  const dated = rateExamkiCard({
    state: first.card, marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt: first.card.due,
    exams: [{ exam_on: '2027-03-01', kind: 'exam' }],
  });
  const { due: plainDue, scheduled_days: plainDays, ...plain } = second.card;
  const { due: datedDue, scheduled_days: datedDays, ...withDate } = dated.card;
  assert.deepEqual(withDate, plain);
  assert.deepEqual(dated.log, second.log);
  assert.ok(Date.parse(datedDue) <= Date.parse(plainDue));
  assert.ok(datedDays <= plainDays);
  assert.ok(Math.abs(Date.parse(datedDue) - Date.parse(dated.card.last_review) - datedDays * DAY_MS) <= DAY_MS / 2, 'the reported days match the due time');
  assert.throws(() => rateExamkiCard({
    marksAwarded: 4, maxMarks: 4, unaided: true, reviewedAt, exams: [{ exam_on: '2027-02-30', kind: 'exam' }],
  }), RangeError);
});

test('a miss comes back tomorrow whatever the dates say, and never later than the last slot', () => {
  const reviewedAt = Date.parse('2027-02-10T09:00:00Z');
  const miss = rateExamkiCard({ marksAwarded: 1, maxMarks: 4, unaided: true, reviewedAt, exams });
  assert.equal(Date.parse(miss.card.due) - reviewedAt, DAY_MS);
  const lateMiss = rateExamkiCard({ marksAwarded: 1, maxMarks: 4, unaided: true, reviewedAt: Date.parse('2027-02-11T09:00:00Z'), exams });
  assert.equal(Date.parse(lateMiss.card.due), latest, 'the day before the exam, the miss lands on the last slot');
});

test('the page shows the next date still to come, from the pupil’s local date', () => {
  const now = new Date(2026, 11, 14, 23, 30).getTime();
  assert.equal(localDateString(now), '2026-12-14');
  assert.equal(daysUntilExam('2026-12-14', now), 0);
  assert.equal(daysUntilExam('2026-12-15', now), 1);
  assert.equal(daysUntilExam('2026-12-13', now), -1);
  assert.equal(daysUntilExam(null, now), null);
  assert.equal(nextExam([], now), null);
  assert.equal(nextExam(undefined, now), null);
  assert.deepEqual(nextExam([
    { exam_on: '2027-06-01', kind: 'exam' },
    { exam_on: '2026-12-13', kind: 'test' },
    { exam_on: '2027-01-20', kind: 'mock' },
    { exam_on: 'bad', kind: 'mock' },
  ], now), { exam_on: '2027-01-20', kind: 'mock', days: 37 });
  assert.equal(nextExam([{ exam_on: '2026-12-14', kind: 'test' }], now).days, 0, 'today still counts');
  assert.equal(nextExam([{ exam_on: '2027-01-20', kind: 'odd' }], now).kind, 'exam');
});

test('a pupil’s list is checked before it is saved', () => {
  const now = new Date(2026, 11, 14, 12).getTime();
  const ok = [{ exam_on: '2026-12-20', kind: 'test' }, { exam_on: '2027-01-20', kind: 'mock' }, { exam_on: '2027-06-01', kind: 'exam' }];
  assert.equal(examListProblem(ok, now), null);
  assert.equal(examListProblem([], now), null);
  assert.match(examListProblem([{ exam_on: '2026-12-13', kind: 'test' }], now), /from today/);
  assert.match(examListProblem([{ exam_on: '', kind: 'test' }], now), /from today/);
  assert.match(examListProblem([{ exam_on: '2026-12-20', kind: 'quiz' }], now), /what each date is for/);
  assert.match(examListProblem([{ exam_on: '2026-12-20', kind: 'test' }, { exam_on: '2026-12-20', kind: 'mock' }], now), /only be added once/);
  const many = Array.from({ length: MAX_DATES_PER_SUBJECT + 1 }, (_, index) => ({ exam_on: localDateString(now + (index + 1) * DAY_MS), kind: 'test' }));
  assert.match(examListProblem(many, now), /Keep it to 10/);
  assert.equal(validExamChoice(localDateString(now + MAX_EXAM_HORIZON_DAYS * DAY_MS), now), true);
  assert.equal(validExamChoice(localDateString(now + (MAX_EXAM_HORIZON_DAYS + 3) * DAY_MS), now), false);
});
