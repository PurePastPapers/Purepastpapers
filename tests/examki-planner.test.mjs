import assert from 'node:assert/strict';
import test from 'node:test';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { selectExamkiQuestion } from '../js/examki/queue.js';
import {
  MODEL, analyseSubject, buildPlan, collectEvidence, daysToExam, describeReason, dueForecast, examWeights,
  lastSeenByQuestion, normaliseDailyMinutes, parseExamDate, retrievability, reviewCalibration, studyStreak, tagShares, todayWork, workDone,
} from '../js/examki/planner.js';

const NOW = new Date('2026-12-12T10:00:00Z').getTime();
const DAY = 86_400_000;
const HOUR = 3_600_000;
const SUBJECT = 'SYN_SUBJECT';

const spec = {
  subject_id: SUBJECT,
  sections: [{ id: 'S', title: 'Section', topics: [
    { id: 'T1', title: 'Algebra', points: [{ id: 'P1', code: '1.1', title: 'Indices' }, { id: 'P2', code: '1.2', title: 'Surds' }, { id: 'P3', code: '1.3', title: 'Quadratics' }] },
    { id: 'T2', title: 'Calculus', points: [{ id: 'P4', code: '2.1', title: 'Differentiation' }, { id: 'P5', code: '2.2', title: 'Integration' }] },
    { id: 'T3', title: 'Vectors', points: [{ id: 'P6', code: '3.1', title: 'Vectors' }] },
  ] }],
};

function specIndex() {
  const index = createSpecIndex();
  index.add(spec);
  return index;
}

/** Five June series; each point gets questions in each series. P1 and P4 carry the most marks. */
function bank({ perPoint = { P1: 3, P2: 1, P3: 1, P4: 3, P5: 1, P6: 1 }, marks = 3 } = {}) {
  const questions = [];
  const difficulties = ['easy', 'medium', 'hard'];
  for (const year of [2019, 2020, 2021, 2022, 2023]) {
    for (const [point, count] of Object.entries(perPoint)) {
      for (let n = 0; n < count; n += 1) {
        questions.push({
          question_id: `${point}-${year}-${n}`, subject_id: SUBJECT, paper_id: `paper-${year}`, year, series: 'June',
          source_type: 'real_past_paper', marks, difficulty: difficulties[n % 3], primary_spec_points: [point],
          content: { question_html: '<p>Q</p>', mark_scheme_html: '<p>MS</p>' },
        });
      }
    }
  }
  return questions;
}

function setup(options = {}) {
  const units = options.units || bank(options);
  const questionsById = new Map(units.map((unit) => [unit.question_id, unit]));
  const resolve = (id) => (questionsById.has(id) ? { target: questionsById.get(id), parts: [questionsById.get(id)] } : null);
  return { units, questionsById, specIndex: specIndex(), resolve };
}

let attemptCounter = 0;
const attempt = (question_id, marks, max, at, extra = {}) => ({
  attempt_id: `a${attemptCounter += 1}`, question_id, subject_id: SUBJECT, source_type: 'real_past_paper',
  marks_awarded: marks, max_marks: max, timestamp: new Date(at).toISOString(), ...extra,
});

function analyse(context, attempts, { now = NOW, reviews = [] } = {}) {
  const evidence = collectEvidence({ attempts, reviews, questionsById: context.questionsById, now });
  const weights = examWeights(context.units, context.specIndex);
  return analyseSubject({ subjectId: SUBJECT, evidence, questionsById: context.questionsById, specIndex: context.specIndex, weights, now }).points;
}

function plan(context, overrides = {}) {
  return buildPlan({
    subjects: [{ subjectId: SUBJECT, units: context.units, resolve: context.resolve, ...overrides.subject }],
    questionsById: context.questionsById, specIndex: context.specIndex, now: NOW, dailyMinutes: 25, ...overrides,
  });
}

test('evidence keeps only valid, official, readable marks and flags re-attempts', () => {
  const context = setup();
  const known = 'P1-2019-0';
  const evidence = collectEvidence({
    questionsById: new Map([...context.questionsById, ['ai', { ...context.questionsById.get(known), question_id: 'ai', source_type: 'ai_spec_question' }],
      ['demo', { ...context.questionsById.get(known), question_id: 'demo', is_sample: true }]]),
    now: NOW,
    attempts: [
      attempt(known, 1, 3, NOW - 3 * DAY, { attempt_id: 'dup' }),
      attempt(known, 1, 3, NOW - 3 * DAY, { attempt_id: 'dup' }),
      attempt(known, 3, 3, NOW - DAY),
      attempt(known, 4, 3, NOW - DAY),
      attempt(known, 1.5, 3, NOW - DAY),
      attempt(known, 2, 3, NOW - DAY, { timestamp: 'not a date' }),
      attempt(known, 2, 3, NOW + DAY),
      attempt('missing', 1, 3, NOW - DAY),
      attempt('ai', 0, 3, NOW - DAY),
      attempt('demo', 0, 3, NOW - DAY),
      attempt(known, 0, 3, NOW - DAY, { source_type: 'ai_generated' }),
      null, 'junk', { question_id: 7 },
    ],
    reviews: [
      { question_id: known, marks: 2, max_marks: 3, reviewed_at: new Date(NOW - HOUR).toISOString(), rating: 'Again' },
      { question_id: known, marks: 9, max_marks: 3, reviewed_at: new Date(NOW - HOUR).toISOString() },
      { question_id: known, marks: 1, max_marks: 3, reviewed_at: 'not a date' },
    ],
  });
  assert.deepEqual(evidence.map((item) => [item.marks, item.first, item.source]),
    [[1, true, 'practice'], [3, false, 'practice'], [2, false, 'examki-review']]);
  assert.deepEqual(collectEvidence({ attempts: null, reviews: undefined, questionsById: new Map(), now: NOW }), []);
});

test('dropping one mark on every question makes a point weak even with a high mark share', () => {
  const context = setup();
  const attempts = [];
  // P1: one mark lost on each of four questions. P2: four full marks. P3: three full, one blank.
  ['P1-2019-0', 'P1-2020-0', 'P1-2021-0', 'P1-2022-0'].forEach((id, n) => attempts.push(attempt(id, 2, 3, NOW - (n + 2) * DAY)));
  ['P2-2019-0', 'P2-2020-0', 'P2-2021-0', 'P2-2022-0'].forEach((id, n) => attempts.push(attempt(id, 3, 3, NOW - (n + 2) * DAY)));
  ['P3-2019-0', 'P3-2020-0', 'P3-2021-0'].forEach((id, n) => attempts.push(attempt(id, 3, 3, NOW - (n + 3) * DAY)));
  attempts.push(attempt('P3-2022-0', 0, 3, NOW - 6 * DAY));
  const points = analyse(context, attempts);
  const p1 = points.get('P1');
  const p2 = points.get('P2');
  const p3 = points.get('P3');
  assert.ok(p1.mastery > 0.6, `P1 still has most marks (${p1.mastery})`);
  assert.ok(p1.lossRate > 0.75, `P1 drops a mark almost every time (${p1.lossRate})`);
  assert.equal(p1.status, 'weak');
  assert.equal(p2.status === 'weak', false);
  assert.ok(p1.weakness > p3.weakness, 'consistent small losses outrank one blank among full marks');
  assert.ok(p3.weakness > p2.weakness);
  assert.ok(p1.need > p2.need);
  assert.match(describeReason({ kind: p1.status, state: p1 }, { pointLabel: '1.1 Indices' }), /usually drop a mark or two on 1\.1 Indices/);
});

test('recent work outweighs old work, and a repeated question counts less than a fresh one', () => {
  const context = setup();
  const improved = analyse(context, [
    attempt('P1-2019-0', 0, 3, NOW - 200 * DAY), attempt('P1-2020-0', 0, 3, NOW - 190 * DAY),
    attempt('P1-2021-0', 3, 3, NOW - 2 * DAY), attempt('P1-2022-0', 3, 3, NOW - DAY),
  ]).get('P1');
  const declined = analyse(context, [
    attempt('P1-2019-0', 3, 3, NOW - 200 * DAY), attempt('P1-2020-0', 3, 3, NOW - 190 * DAY),
    attempt('P1-2021-0', 0, 3, NOW - 2 * DAY), attempt('P1-2022-0', 0, 3, NOW - DAY),
  ]).get('P1');
  assert.ok(improved.mastery > 0.65 && declined.mastery < 0.45, `${improved.mastery} vs ${declined.mastery}`);

  const fresh = analyse(context, [
    attempt('P1-2019-0', 0, 3, NOW - 3 * DAY), attempt('P1-2020-0', 3, 3, NOW - 2 * DAY), attempt('P1-2021-0', 3, 3, NOW - DAY),
  ]).get('P1');
  const repeated = analyse(context, [
    attempt('P1-2019-0', 0, 3, NOW - 3 * DAY), attempt('P1-2019-0', 3, 3, NOW - 2 * DAY), attempt('P1-2019-0', 3, 3, NOW - DAY),
  ]).get('P1');
  assert.ok(fresh.mastery > repeated.mastery, 'full marks after seeing the scheme are weaker evidence');
});

test('thin evidence is shrunk towards the topic, and the topic towards the subject', () => {
  const context = setup();
  const one = analyse(context, [attempt('P1-2019-0', 1, 2, NOW - DAY)]).get('P1');
  assert.ok(one.mastery > 0.5 && one.mastery < 0.6, `one half-mark attempt is not 50% knowledge (${one.mastery})`);
  const strongTopic = analyse(context, [
    ...['P2-2019-0', 'P2-2020-0', 'P2-2021-0', 'P3-2019-0', 'P3-2020-0'].map((id) => attempt(id, 3, 3, NOW - 2 * DAY)),
  ]);
  assert.ok(strongTopic.get('P1').mastery > strongTopic.get('P4').mastery, 'an untried point in a strong topic is expected to go better');
  assert.equal(strongTopic.get('P1').status, 'new');
});

test('memory fades between practice and resets after a miss', () => {
  assert.ok(Math.abs(retrievability(10, 10) - 0.9) < 1e-9);
  assert.equal(retrievability(5, 0), 0);
  const context = setup();
  const recent = analyse(context, [attempt('P1-2019-0', 3, 3, NOW - DAY)]).get('P1');
  const old = analyse(context, [attempt('P1-2019-0', 3, 3, NOW - 40 * DAY)]).get('P1');
  const spaced = analyse(context, [
    attempt('P1-2019-0', 3, 3, NOW - 20 * DAY), attempt('P1-2020-0', 3, 3, NOW - 10 * DAY), attempt('P1-2021-0', 3, 3, NOW - DAY),
  ]).get('P1');
  const missedLast = analyse(context, [
    attempt('P1-2019-0', 3, 3, NOW - 20 * DAY), attempt('P1-2020-0', 3, 3, NOW - 10 * DAY), attempt('P1-2021-0', 2, 3, NOW - DAY),
  ]).get('P1');
  assert.ok(recent.retention > old.retention);
  assert.ok(spaced.stability > recent.stability, 'full marks on separate days build stability');
  assert.equal(missedLast.stability, MODEL.missStabilityDays);
  assert.ok(missedLast.need > spaced.need);
  assert.equal(old.status, 'fading');
});

test('exam weight comes from marks per series in the bank and is bounded', () => {
  const context = setup();
  const weights = examWeights(context.units, context.specIndex);
  assert.equal(weights.seriesTotal, 5);
  assert.equal(weights.appearances.get('P1'), 5);
  assert.ok(weights.importance.get('P1') > weights.importance.get('P2'));
  for (const value of weights.importance.values()) assert.ok(value >= MODEL.importanceMin && value <= MODEL.importanceMax);
  const cross = { question_id: 'x', primary_spec_points: ['P1'], crossover_spec_points: ['P4', 'P5', 'P1'] };
  const { primary, crossover, shares } = tagShares(cross, context.specIndex);
  assert.deepEqual(primary, ['P1']);
  assert.deepEqual(crossover, ['P4', 'P5']);
  assert.equal(shares.get('P1'), 1);
  assert.equal(shares.get('P4'), MODEL.crossoverShare / 2);
  const topicTag = tagShares({ primary_spec_points: ['T2'] }, context.specIndex);
  assert.deepEqual(topicTag.primary, ['P4', 'P5']);
});

test('a new student gets a spread of never-practised, high-weight topics within the budget', () => {
  const context = setup();
  const result = plan(context);
  assert.ok(result.items.length >= 3);
  assert.ok(result.items.every((item) => item.kind === 'new'));
  assert.ok(result.plannedMinutes <= 25 + Math.max(3, 25 * MODEL.fitTolerance));
  const topics = result.items.slice(0, 3).map((item) => item.topic_id);
  assert.equal(new Set(topics).size, 3, 'the first three items come from three different topics');
  assert.ok(['P1', 'P4'].includes(result.items[0].point_id), 'the most examined points come first');
  assert.ok(result.items.every((item) => item.selection.target.difficulty !== 'hard'), 'a first look avoids hard questions');
  assert.equal(new Set(result.items.map((item) => item.question_id)).size, result.items.length);
  assert.deepEqual(plan(context).items.map((item) => item.question_id), result.items.map((item) => item.question_id),
    'the plan is stable on refresh within a day');
});

test('a backlog of due reviews is capped by the budget and ordered by need, not age', () => {
  const context = setup({ perPoint: { P1: 30, P2: 30, P3: 2, P4: 2, P5: 2, P6: 2 }, marks: 2 });
  const attempts = [];
  const cards = [];
  // Old misses on P2 (rarely weak elsewhere) are oldest due; recent misses on P1 are newer.
  context.units.filter((unit) => unit.primary_spec_points[0] === 'P2').forEach((unit, n) => {
    attempts.push(attempt(unit.question_id, n % 5 ? 2 : 1, 2, NOW - 30 * DAY));
    if (n % 5 === 0) cards.push({ question_id: unit.question_id, subject_id: SUBJECT, due_at: new Date(NOW - 20 * DAY).toISOString() });
  });
  context.units.filter((unit) => unit.primary_spec_points[0] === 'P1').forEach((unit) => {
    attempts.push(attempt(unit.question_id, 0, 2, NOW - 5 * DAY));
    cards.push({ question_id: unit.question_id, subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString() });
  });
  assert.ok(cards.length > 150);
  const result = plan(context, { attempts, cards });
  const reviews = result.items.filter((item) => item.kind === 'review');
  assert.ok(reviews.length > 0 && result.items.length <= MODEL.maxItems);
  assert.ok(result.plannedMinutes <= 25 + 7);
  assert.equal(reviews[0].point_id, 'P1', 'the weak point beats the older, mostly-known one');
  assert.ok(result.items.some((item) => item.kind !== 'review'), 'a backlog never crowds out every fresh question');
  assert.equal(result.readyReviews, cards.length);
});

test('a question seen in the last few hours is never served, as a review or a fresh pick', () => {
  const context = setup();
  const recent = 'P1-2023-0';
  const attempts = context.units.filter((unit) => unit.primary_spec_points[0] === 'P1')
    .map((unit) => attempt(unit.question_id, 0, 3, NOW - 2 * HOUR));
  const cards = [
    { question_id: recent, subject_id: SUBJECT, due_at: new Date(NOW - HOUR).toISOString() },
    { question_id: 'P2-2019-0', subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString(), last_review: new Date(NOW - HOUR).toISOString() },
  ];
  const result = plan(context, { attempts, cards });
  assert.equal(result.waitingCards, 2);
  for (const item of result.items) assert.notEqual(item.point_id === 'P1' && item.kind === 'review', true);
  assert.ok(!result.items.some((item) => item.selection.parts.some((part) => part.question_id.startsWith('P1-'))));
});

test('covered topics and excluded topics limit what is served', () => {
  const context = setup();
  const learned = new Set(['P4', 'P5']);
  const covered = plan(context, { learned });
  assert.ok(covered.items.length > 0);
  assert.ok(covered.items.every((item) => ['P4', 'P5'].includes(item.point_id)));
  const excluded = plan(context, { subject: { excluded: ['T1'] } });
  assert.ok(excluded.items.every((item) => item.topic_id !== 'T1'));
  assert.ok(!excluded.points.some((state) => state.topic_id === 'T1'));
});

test('budget, extra time and work already done shape the plan', () => {
  const context = setup();
  assert.equal(normaliseDailyMinutes(undefined), MODEL.dailyMinutes.default);
  assert.equal(normaliseDailyMinutes(4), MODEL.dailyMinutes.default);
  assert.equal(normaliseDailyMinutes(181), MODEL.dailyMinutes.default);
  assert.equal(normaliseDailyMinutes(45), 45);
  const done = plan(context, { doneMinutes: 25 });
  assert.equal(done.items.length, 0);
  assert.equal(done.remaining, 0);
  const more = plan(context, { doneMinutes: 25, extraMinutes: 10 });
  assert.ok(more.items.length > 0 && more.budget === 35);
  const long = setup({ units: context.units.map((unit) => ({ ...unit, estimated_minutes: 9 })) });
  const tiny = plan(long, { dailyMinutes: 5 });
  assert.equal(tiny.items.length, 1, 'a single item is offered even when it is longer than the budget');
});

test('unavailable cards are reported, not planned, and bad input does not throw', () => {
  const context = setup();
  const cards = [
    { question_id: 'gone', subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString() },
    { question_id: 'P1-2019-0', subject_id: 'OTHER', due_at: new Date(NOW - DAY).toISOString() },
    { subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString() },
    { question_id: 'P2-2019-0', subject_id: SUBJECT, due_at: 'soon' },
    null,
  ];
  const result = plan(context, { cards: cards.filter(Boolean).concat([{ question_id: 'P3-2019-0', subject_id: SUBJECT, due_at: new Date(NOW + DAY).toISOString() }]),
    attempts: [null, { junk: true }] });
  assert.deepEqual(result.unavailableCards, ['gone', 'P1-2019-0']);
  assert.ok(!result.items.some((item) => item.question_id === 'P3-2019-0' && item.kind === 'review'));
  assert.throws(() => plan(context, { now: 'never' }), TypeError);
  const empty = buildPlan({ subjects: [{ subjectId: SUBJECT, units: [] }, { units: [] }, null], questionsById: new Map(),
    specIndex: context.specIndex, now: NOW });
  assert.deepEqual(empty.items, []);
});

test('a near exam raises urgency; past or invalid dates are ignored', () => {
  assert.equal(parseExamDate('2027-02-30'), null);
  assert.equal(parseExamDate('soon'), null);
  assert.ok(parseExamDate('2027-06-01'));
  assert.equal(daysToExam('2026-12-01', NOW), null);
  assert.equal(daysToExam('2026-12-22', new Date(2026, 11, 12, 15)), 10);
  const context = setup();
  const attempts = [attempt('P1-2019-0', 1, 3, NOW - 3 * DAY)];
  const far = plan(context, { attempts, subject: { examDate: '2027-09-01' } });
  const near = plan(context, { attempts, subject: { examDate: '2026-12-20' } });
  const past = plan(context, { attempts, subject: { examDate: '2026-01-01' } });
  const score = (result) => result.points.find((state) => state.id === 'P1').score;
  assert.ok(score(near) > score(far));
  assert.equal(score(past), score(plan(context, { attempts })));
});

test('today’s progress counts Examki work only, grouped by question', () => {
  const since = NOW - 5 * HOUR;
  const attempts = [
    attempt('a', 1, 2, NOW - HOUR, { origin: 'examki', group_attempt_id: 'g1' }),
    attempt('b', 2, 2, NOW - HOUR, { origin: 'examki', group_attempt_id: 'g1' }),
    attempt('c', 2, 2, NOW - HOUR, { origin: 'examki' }),
    attempt('d', 2, 2, NOW - HOUR),
    attempt('e', 2, 2, NOW - DAY, { origin: 'examki' }),
  ];
  const reviews = [{ question_id: 'f', reviewed_at: new Date(NOW - HOUR).toISOString() }, { question_id: 'g', reviewed_at: new Date(NOW - DAY).toISOString() }];
  const result = workDone({ attempts, reviews, since, minutesFor: () => 2 });
  assert.deepEqual(result, { minutes: 8, items: 3 });
});

test('the forecast places reviews on the day they become ready', () => {
  const now = new Date(2026, 11, 12, 10).getTime();
  const at = (days, hours = 0) => new Date(2026, 11, 12 + days, 9 + hours).toISOString();
  const cards = [
    { question_id: 'overdue', due_at: at(-3) },
    { question_id: 'today', due_at: at(0, 5) },
    { question_id: 'tomorrow', due_at: at(1) },
    { question_id: 'resting', due_at: at(-1) },
    { question_id: 'far', due_at: at(30) },
    { question_id: 'bad', due_at: 'x' },
  ];
  const lastSeen = new Map([['resting', now]]);
  const { days, later } = dueForecast({ cards, lastSeen, now, days: 14 });
  assert.equal(days.length, 14);
  assert.equal(days[0].count, 2);
  assert.equal(days[1].count, 2, 'the question seen just now waits until tomorrow');
  assert.equal(later, 1);
  const seen = lastSeenByQuestion([{ question_id: 'x', at: 5 }], [{ question_id: 'x', last_review: new Date(10).toISOString() }]);
  assert.equal(seen.get('x'), 10);
});

test('calibration compares the pass rate with the target', () => {
  const reviews = [
    { rating: 'Good', reviewed_at: new Date(NOW - DAY).toISOString() },
    { rating: 'Again', reviewed_at: new Date(NOW - DAY).toISOString() },
    { rating: 'Good', reviewed_at: new Date(NOW - 40 * DAY).toISOString() },
  ];
  assert.deepEqual(reviewCalibration(reviews, { now: NOW }), { reviews: 2, passed: 1, rate: 0.5 });
  assert.equal(reviewCalibration([], { now: NOW }).rate, null);
});

test('Examki shows only questions with exact schemes and matching tariffs', () => {
  const question = (id, extra = {}) => ({
    question_id: id, paper_id: 'paper', parent_question_id: 'parent', source_type: 'real_past_paper', marks: 2,
    content: { question_html: '<p>Q</p>', mark_scheme_html: '<p>MS</p>' }, ...extra,
  });
  const make = (units) => {
    const questionsById = new Map(units.map((unit) => [unit.question_id, unit]));
    const papersById = new Map([['paper', { paper_id: 'paper', paper_type: 'real_past_paper' }]]);
    linkGroups(questionsById, papersById);
    return { questionsById, papersById, subject: {} };
  };
  const plain = make([question('a'), question('b', { depends_on_question_ids: ['a'] })]);
  assert.deepEqual(selectExamkiQuestion('b', plain).parts.map((part) => part.question_id), ['a', 'b']);
  assert.equal(selectExamkiQuestion('b', plain, { maxMarks: 3 }), null);
  assert.equal(selectExamkiQuestion('b', plain, { holds: new Set(['a']) }), null);
  assert.equal(selectExamkiQuestion('a', make([question('a', { provenance: { scheme_fallback: true } })])), null);
  assert.equal(selectExamkiQuestion('a', { ...plain, subject: { has_written_exam: false } }), null);
  assert.equal(selectExamkiQuestion('a', null), null);
});

test('parts shown on this device rest like any other recent attempt', () => {
  const context = setup();
  const seen = new Map(context.units.filter((unit) => unit.primary_spec_points[0] === 'P1').map((unit) => [unit.question_id, NOW - HOUR]));
  const result = plan(context, { seen, dailyMinutes: 60 });
  assert.ok(result.items.length > 0);
  assert.ok(!result.items.some((item) => item.selection.parts.some((part) => seen.has(part.question_id))));
  assert.equal(result.lastSeen.get('P1-2019-0'), NOW - HOUR);
});

test('reviews with equal priority go longest-due first', () => {
  const context = setup();
  const cards = ['P6-2021-0', 'P6-2019-0', 'P6-2020-0'].map((question_id, index) => ({
    question_id, subject_id: SUBJECT, due_at: new Date(NOW - (index + 1) * HOUR * 24 * 2).toISOString(),
  }));
  const result = plan(context, { cards, dailyMinutes: 60 });
  const reviews = result.items.filter((item) => item.kind === 'review').map((item) => item.question_id);
  assert.deepEqual(reviews.slice(0, 2), ['P6-2020-0', 'P6-2019-0']);
  assert.match(describeReason(result.items.find((item) => item.kind === 'review').reason, { pointLabel: 'Vectors (3.1)' }),
    /^You dropped marks on this question before\. .*It was due \d+ days ago\.$/);
});

test('a subject session plans only that subject, reviews included, and counts ready reviews per subject', () => {
  const context = setup();
  const OTHER = 'SYN_OTHER';
  context.specIndex.add({ subject_id: OTHER, sections: [{ id: 'OS', title: 'Other', topics: [
    { id: 'OT', title: 'Other topic', points: [{ id: 'O1', code: '9.1', title: 'Other one' }, { id: 'O2', code: '9.2', title: 'Other two' }] },
  ] }] });
  const otherUnits = ['O1', 'O2'].flatMap((point) => [2021, 2022, 2023].map((year) => ({
    question_id: `${point}-${year}`, subject_id: OTHER, paper_id: `other-${year}`, year, series: 'June',
    source_type: 'real_past_paper', marks: 3, difficulty: 'medium', primary_spec_points: [point],
    content: { question_html: '<p>Q</p>', mark_scheme_html: '<p>MS</p>' },
  })));
  for (const unit of otherUnits) context.questionsById.set(unit.question_id, unit);
  const resolve = (id) => (context.questionsById.has(id) ? { target: context.questionsById.get(id), parts: [context.questionsById.get(id)] } : null);
  const due = new Date(NOW - DAY).toISOString();
  const cards = [
    { question_id: 'P1-2019-0', subject_id: SUBJECT, due_at: due },
    { question_id: 'P4-2020-0', subject_id: SUBJECT, due_at: due },
    { question_id: 'O1-2021', subject_id: OTHER, due_at: due },
  ];
  const attempts = cards.map((card) => attempt(card.question_id, 1, 3, NOW - 3 * DAY, { subject_id: card.subject_id }));
  const subjects = [
    { subjectId: SUBJECT, units: context.units, resolve },
    { subjectId: OTHER, units: otherUnits, resolve },
  ];
  const base = { subjects, attempts, cards, questionsById: context.questionsById, specIndex: context.specIndex, now: NOW, dailyMinutes: 25 };

  const all = buildPlan(base);
  assert.equal(all.readyBySubject.get(SUBJECT), 2);
  assert.equal(all.readyBySubject.get(OTHER), 1);
  assert.ok(all.items.some((item) => item.subject_id === OTHER));

  const focused = buildPlan({ ...base, onlySubject: OTHER });
  assert.equal(focused.onlySubject, OTHER);
  assert.ok(focused.items.length > 0);
  assert.ok(focused.items.every((item) => item.subject_id === OTHER), 'nothing from another subject is planned');
  assert.deepEqual(focused.items.filter((item) => item.kind === 'review').map((item) => item.question_id), ['O1-2021']);
  assert.equal(focused.readyReviews, 1);
  assert.deepEqual(focused.unavailableCards, [], 'other subjects\' cards are left out, not reported as broken');
  assert.ok(focused.points.every((state) => state.subject_id === OTHER));
  assert.equal(focused.budget, all.budget, 'a subject session shares the daily budget');
});

test('the streak counts consecutive days of Examki work, ending today or yesterday', () => {
  const local = new Date(NOW);
  local.setHours(12, 0, 0, 0);
  const at = (days) => new Date(local.getTime() - days * DAY).toISOString();
  const examki = (days) => attempt('P1-2019-0', 1, 3, at(days), { origin: 'examki' });
  const review = (days) => ({ question_id: 'P1-2019-0', reviewed_at: at(days) });
  assert.deepEqual(studyStreak({ attempts: [examki(0), examki(1)], reviews: [review(2)], now: local.getTime() }), { days: 3, today: true });
  assert.deepEqual(studyStreak({ reviews: [review(1), review(2)], now: local.getTime() }), { days: 2, today: false });
  assert.deepEqual(studyStreak({ reviews: [review(2), review(3)], now: local.getTime() }), { days: 0, today: false }, 'a missed day breaks it');
  assert.equal(studyStreak({ attempts: [attempt('P1-2019-0', 1, 3, at(0))], now: local.getTime() }).days, 0, 'ordinary practice is not Examki work');
  assert.equal(studyStreak({ reviews: [review(-1)], now: local.getTime() }).days, 0, 'future times are ignored');
});

/** Serve a day the way the page does: rebuild the plan after every answer and take its first item. */
function serveDay(context, { attempts = [], cards = [], subject, steps = 40, mark = (item) => item.selection.target.marks } = {}) {
  const start = NOW;
  let now = NOW;
  let done = 0;
  const reviews = [];
  const served = [];
  for (let step = 0; step < steps; step += 1) {
    const result = plan(context, { attempts, reviews, cards, now, doneMinutes: done, since: start, subject });
    const item = result.items[0];
    if (!item) break;
    served.push(item);
    const at = new Date(now).toISOString();
    if (item.kind === 'review') {
      reviews.push({ question_id: item.question_id, marks: mark(item), max_marks: item.selection.target.marks, reviewed_at: at });
      item.card.due_at = new Date(now + 4 * DAY).toISOString();
      item.card.last_review = at;
    } else {
      attempts.push(attempt(item.question_id, mark(item), item.selection.target.marks, now, { origin: 'examki', group_attempt_id: `g${step}` }));
    }
    done += item.minutes;
    now += item.minutes * 60_000;
  }
  return { served, done };
}

test('across a served day, reviews keep to their share and no point is served more than twice', () => {
  const context = setup({ perPoint: { P1: 6, P2: 6, P3: 3, P4: 6, P5: 3, P6: 3 } });
  const attempts = [];
  const cards = [];
  ['P1', 'P2', 'P4'].forEach((point) => context.units.filter((unit) => unit.primary_spec_points[0] === point).slice(0, 8).forEach((unit, n) => {
    attempts.push(attempt(unit.question_id, 1, 3, NOW - (10 + n) * DAY));
    cards.push({ question_id: unit.question_id, subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString() });
  }));
  const { served, done } = serveDay(context, { attempts, cards });
  const minutes = (kind) => served.filter((item) => item.bucket === kind).reduce((total, item) => total + item.minutes, 0);
  const longest = Math.max(...served.map((item) => item.minutes));
  assert.ok(done >= 25 && done <= 25 + longest);
  assert.ok(minutes('review') <= MODEL.quotas.review * 25 + longest, `reviews ${minutes('review')} of ${done} minutes`);
  assert.ok(minutes('weak') > 0 && minutes('new') > 0, 'fresh and new questions are served despite the backlog');
  const perPoint = new Map();
  for (const item of served) perPoint.set(item.point_id, (perPoint.get(item.point_id) || 0) + 1);
  assert.ok([...perPoint.values()].every((count) => count <= MODEL.maxPerPoint), JSON.stringify([...perPoint]));
});

test('without reviews, a served day still reaches never-practised points', () => {
  const context = setup();
  const attempts = ['P1', 'P2', 'P4'].flatMap((point) => [0, 1].map((n) => attempt(`${point}-2019-${n}`, 2, 3, NOW - 10 * DAY)));
  const { served } = serveDay(context, { attempts });
  assert.ok(served.some((item) => item.kind === 'new'));
  assert.ok(served.some((item) => item.kind === 'weak'));
});

test('today’s work is charged to the bucket it came from', () => {
  const context = setup();
  const sharesOf = (question) => tagShares(question, context.specIndex);
  const attempts = [
    attempt('P1-2019-0', 1, 3, NOW - 5 * DAY),
    attempt('P1-2020-0', 3, 3, NOW - HOUR, { origin: 'examki', group_attempt_id: 'g1' }),
    attempt('P6-2020-0', 3, 3, NOW - HOUR, { origin: 'examki', group_attempt_id: 'g2' }),
    attempt('P5-2020-0', 3, 3, NOW - HOUR),
  ];
  const reviews = [{ question_id: 'P2-2019-0', marks: 3, max_marks: 3, reviewed_at: new Date(NOW - HOUR).toISOString() }];
  const evidence = collectEvidence({ attempts, reviews, questionsById: context.questionsById, now: NOW });
  const today = todayWork({ attempts, reviews, evidence, since: NOW - 3 * HOUR, questionsById: context.questionsById,
    sharesOf, specIndex: context.specIndex, minutesFor: () => 4 });
  assert.deepEqual(today.minutes, { review: 4, weak: 4, new: 4 });
  assert.deepEqual(today.items.map((item) => [item.bucket, item.points.join()]), [['weak', 'P1'], ['new', 'P6'], ['review', 'P2']]);
  assert.deepEqual(todayWork({ attempts, reviews, evidence, since: null, questionsById: context.questionsById, sharesOf, specIndex: context.specIndex }).items, []);
});

test('due reviews follow the covered, excluded and eligible-unit gate', () => {
  const context = setup();
  const due = (id) => ({ question_id: id, subject_id: SUBJECT, due_at: new Date(NOW - DAY).toISOString() });
  const attempts = [attempt('P1-2019-0', 0, 3, NOW - 5 * DAY), attempt('P4-2019-0', 0, 3, NOW - 5 * DAY)];
  const cards = [due('P1-2019-0'), due('P4-2019-0')];

  const excluded = plan(context, { attempts, cards, subject: { excluded: ['T1'] } });
  assert.ok(!excluded.items.some((item) => item.question_id === 'P1-2019-0'));
  assert.ok(excluded.items.some((item) => item.question_id === 'P4-2019-0'));
  assert.deepEqual([...excluded.gatedCards], ['P1-2019-0']);
  assert.equal(excluded.readyReviews, 1);

  const covered = plan(context, { attempts, cards, learned: new Set(['P4', 'P5']) });
  assert.deepEqual([...covered.gatedCards], ['P1-2019-0']);

  const offTier = plan(context, { attempts, cards, subject: { units: context.units.filter((unit) => unit.question_id !== 'P4-2019-0') } });
  assert.deepEqual([...offTier.gatedCards], ['P4-2019-0']);
  assert.ok(!offTier.items.some((item) => item.question_id === 'P4-2019-0'));
});
