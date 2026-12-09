import assert from 'node:assert/strict';
import test from 'node:test';
import { createSpecIndex } from '../js/engine/spec-index.js';
import {
  completionText, completionUnits, defaultTargets, needsExcluded, nextMilestone, pace, parseDay,
  progressEvents, questionStates, resolveTargets, share, statusOf, subjectCompletion, sumCounts,
  defaultMockDate, yearTwelveUnits,
} from '../js/engine/completion.js';

const attempt = (question_id, marks_awarded, max_marks, timestamp) => ({ question_id, marks_awarded, max_marks, timestamp });

function geographyIndex() {
  const index = createSpecIndex();
  index.add({ subject_id: 'GEO', sections: [
    { id: 'P1', title: 'Physical', topics: [
      { id: 'COAST', code: '3.1.3', title: 'Coastal systems', points: [{ id: 'COAST_1', code: '3.1.3.1' }, { id: 'COAST_2', code: '3.1.3.2' }] },
      { id: 'GLAC', code: '3.1.4', title: 'Glacial systems', points: [{ id: 'GLAC_1', code: '3.1.4.1' }] },
    ] },
    { id: 'SK', title: 'Skills', topics: [{ id: 'SKILLS', code: '3.4', title: 'Skills checklist', points: [{ id: 'SK_1', code: '3.4.1' }] }] },
  ] });
  return index;
}

test('units are one per separately marked part, each question once', () => {
  const units = completionUnits([
    { question_id: 'A' },
    { question_id: 'LINKED_1', parts: [{ question_id: 'B1' }, { question_id: 'B2' }] },
    { question_id: 'LINKED_2', parts: [{ question_id: 'B2' }, { question_id: 'B3' }] },
  ]);
  assert.deepEqual(units.map((unit) => unit.question_id), ['A', 'B1', 'B2', 'B3']);
});

test('the latest valid mark decides full or lost; saved answers wait; blank marks do not count', () => {
  const states = questionStates([
    attempt('retaken', 1, 4, '2026-11-01T10:00:00Z'), attempt('retaken', 4, 4, '2026-11-20T10:00:00Z'),
    attempt('slipped', 3, 3, '2026-11-01T10:00:00Z'), attempt('slipped', 1, 3, '2026-11-21T10:00:00Z'),
    { question_id: 'blank', marks_awarded: null, max_marks: 4, timestamp: '2026-11-22T10:00:00Z' },
  ], ['saved', 'slipped']);
  assert.equal(statusOf('retaken', states), 'full');
  assert.equal(statusOf('slipped', states), 'lost', 'a mark beats a saved answer, and the latest mark wins');
  assert.equal(statusOf('saved', states), 'waiting');
  assert.equal(statusOf('blank', states), 'new');
  assert.equal(statusOf('never', states), 'new');
  assert.equal(states.first.get('retaken'), '2026-11-01T10:00:00Z');
});

test('counts credit each topic and section once per question; excluded topics remove every question that needs them', () => {
  const index = geographyIndex();
  const units = [
    { question_id: 'c1', primary_spec_points: ['COAST_1'] },
    { question_id: 'c2', primary_spec_points: ['COAST_1', 'COAST_2'] },
    { question_id: 'c3', primary_spec_points: ['COAST_2', 'SK_1'] },
    { question_id: 'g1', primary_spec_points: ['GLAC_1'] },
    { question_id: 'g2', primary_spec_points: ['GLAC_1', 'SK_1'] },
    { question_id: 'n1', primary_spec_points: [] },
  ];
  const states = questionStates([attempt('c1', 2, 2, '2026-11-01T10:00:00Z'), attempt('c2', 1, 4, '2026-11-02T10:00:00Z')], ['c3']);
  const all = subjectCompletion({ units, specIndex: index, states });
  assert.deepEqual(all.totals, { total: 6, answered: 2, full: 1, lost: 1, waiting: 1, new: 3 });
  assert.equal(all.nodes.get('COAST').total, 3, 'c2 has two Coastal points but counts once for the topic');
  assert.equal(all.nodes.get('COAST_1').total, 2);
  assert.equal(all.nodes.get('P1').total, 5);
  assert.equal(all.nodes.get('SKILLS').total, 2);

  const course = subjectCompletion({ units, specIndex: index, states, excluded: ['GLAC'] });
  assert.equal(course.excludedCount, 2, 'g2 is a skills question too, but it needs Glacial');
  assert.equal(course.totals.total, 4);
  assert.equal(course.nodes.get('SKILLS').total, 1);
  assert.equal(course.nodes.has('GLAC'), false);
  assert.equal(needsExcluded(units[4], new Set(['GLAC']), index), true);
  assert.equal(needsExcluded(units[2], new Set(['GLAC']), index), false);
  assert.equal(needsExcluded(units[0], new Set(['COAST_1']), index), true, 'a single excluded spec point works too');
});

test('sums, shares and milestones', () => {
  assert.deepEqual(sumCounts([{ total: 3, answered: 1, full: 1 }, { total: 2, answered: 2, full: 0, lost: 2 }]),
    { total: 5, answered: 3, full: 1, lost: 2, waiting: 0, new: 0 });
  assert.equal(share(1, 4), 25);
  assert.equal(share(0, 0), null);
  assert.deepEqual(nextMilestone(0, 605), { percent: 10, more: 61 });
  assert.deepEqual(nextMilestone(61, 605), { percent: 20, more: 60 });
  assert.deepEqual(nextMilestone(599, 605), { percent: 100, more: 6 });
  assert.equal(nextMilestone(605, 605), null);
});

test('events: first answers, and when questions now at full marks were last marked', () => {
  const states = questionStates([
    attempt('a', 1, 2, '2026-11-01T10:00:00Z'), attempt('a', 2, 2, '2026-11-05T10:00:00Z'), attempt('b', 0, 3, '2026-11-03T10:00:00Z'),
  ]);
  const counted = ['a', 'b', 'c'].map((id) => ({ question: { question_id: id }, status: statusOf(id, states) }));
  assert.deepEqual(progressEvents(counted, states), {
    answered: ['2026-11-01T10:00:00Z', '2026-11-03T10:00:00Z'],
    full: ['2026-11-05T10:00:00Z'],
  });
});

test('pace: what each day needs, and whether the recent pace gets there in time', () => {
  const now = new Date(2026, 11, 3, 15, 0); // 3 Dec 2026, local time
  const daysAgo = (n) => new Date(2026, 11, 3 - n, 12).toISOString();
  // 90 left with 30 days to go (3 Dec to 1 Jan inclusive) is 3 a day.
  const behind = pace({ remaining: 90, target: '2027-01-01', events: [daysAgo(1), daysAgo(3), daysAgo(40)], now });
  assert.equal(behind.daysLeft, 30);
  assert.equal(behind.perDay, 3);
  assert.equal(behind.todayTarget, 3);
  assert.equal(behind.span, 28);
  assert.equal(behind.recent, 2, 'an answer from 40 days ago is outside the four-week window');
  assert.equal(behind.status, 'behind');

  const steady = pace({ remaining: 10, target: '2027-01-01', events: Array.from({ length: 28 }, (_, i) => daysAgo(i)), now });
  assert.equal(steady.status, 'on_track');
  assert.equal(steady.projected, '2026-12-12', '1 a day: 10 days including today');

  // A student who started three days ago is measured over those three days, not four weeks.
  const fresh = pace({ remaining: 30, target: '2027-01-01', events: [daysAgo(0), daysAgo(1), daysAgo(2), daysAgo(2)], now });
  assert.equal(fresh.span, 3);
  assert.ok(Math.abs(fresh.recentPerWeek - (4 / 3) * 7) < 1e-9);

  // Today's target is fixed at the start of the day: doing questions counts towards it.
  const today = (n) => Array.from({ length: n }, () => new Date(2026, 11, 3, 9 + n % 5).toISOString());
  const working = pace({ remaining: 85, target: '2027-01-01', events: today(5), now });
  assert.deepEqual([working.todayTarget, working.doneToday, working.moreToday], [3, 5, 0]);
  const started = pace({ remaining: 89, target: '2027-01-01', events: today(1), now });
  assert.deepEqual([started.todayTarget, started.doneToday, started.moreToday], [3, 1, 2]);

  assert.equal(pace({ remaining: 5, target: '2027-01-01', events: [], now }).status, 'no_pace');
  assert.equal(pace({ remaining: 0, target: '2027-01-01', events: [], now }).status, 'done');
  const late = pace({ remaining: 5, target: '2026-12-01', events: [], now });
  assert.equal(late.status, 'overdue');
  assert.equal(late.todayTarget, 5);
});

test('pace counts calendar days across the clocks changing', () => {
  const now = new Date(2027, 2, 20, 9, 0); // 20 Mar 2027; clocks go forward on 28 Mar in the UK
  assert.equal(pace({ remaining: 12, target: '2027-04-01', now }).daysLeft, 13);
});

test('suggested and saved target dates', () => {
  assert.deepEqual(defaultTargets(new Date(2026, 11, 3)), { answeredBy: '2027-09-01', fullBy: '2028-05-01' });
  assert.deepEqual(defaultTargets(new Date(2027, 5, 15)), { answeredBy: '2027-09-01', fullBy: '2028-05-01' });
  assert.deepEqual(defaultTargets(new Date(2027, 8, 1)), { answeredBy: '2028-09-01', fullBy: '2029-05-01' });
  assert.deepEqual(resolveTargets({ answeredBy: '2027-07-31', fullBy: 'soon' }, new Date(2026, 11, 3)),
    { answeredBy: '2027-07-31', fullBy: '2028-05-01' });
  assert.equal(parseDay('2027-02-30'), null);
  assert.equal(parseDay('not a date'), null);
});

test('road to 100%: plan line, today, earlier days, ahead or behind, and the projection', async () => {
  const { roadPlan, dayKey } = await import('../js/engine/completion.js');
  const now = new Date(2026, 11, 3, 18, 0); // Thursday 3 Dec 2026
  const at = (day, count) => Array.from({ length: count }, (_, i) => new Date(2026, 11, day, 9, i).toISOString());
  // 100 questions by Sunday 13 Dec. Work started Monday 30 Nov: 10, then 11, 12, and 5 so far today.
  const plan = roadPlan({
    total: 100, target: '2026-12-13', now,
    events: [...Array.from({ length: 10 }, (_, i) => new Date(2026, 10, 30, 9, i).toISOString()), ...at(1, 11), ...at(2, 12), ...at(3, 5)],
  });
  assert.equal(dayKey(plan.start), '2026-11-30');
  assert.equal(dayKey(plan.end), '2026-12-13');
  assert.equal(plan.done, 38);
  assert.equal(plan.doneToday, 5);
  assert.equal(plan.daysLeft, 11);
  // 67 were left this morning, with 11 days to go: 7 today, 2 more after the 5 done.
  assert.deepEqual([plan.targetToday, plan.moreToday], [7, 2]);
  // Earlier days were judged the same way on the day: 1 Dec had 90 left over 13 days, 2 Dec 79 over 12.
  assert.deepEqual(plan.lastDays.map((d) => [dayKey(d.day), d.done, d.target]), [
    ['2026-12-01', 11, 7], ['2026-12-02', 12, 7], ['2026-12-03', 5, 7],
  ]);
  // The plan spreads 100 over 14 days; by the end of 2 Dec it wanted 3/14 of them (21.4).
  assert.ok(Math.abs(plan.planned - 300 / 14) < 1e-9);
  assert.equal(plan.ahead, 17);
  assert.equal(plan.planBy(plan.end), 100);
  assert.deepEqual(plan.points.map((p) => p.done), [10, 21, 33, 38]);
  // Monday to Thursday: 10 + 11 + 12 + 5 over 4 days.
  assert.equal(plan.weekAverage, 9.5);
  // Last 7 days' pace (38 in 7 days) carried a week forward, capped at the total.
  assert.equal(dayKey(plan.projection.day), '2026-12-10');
  assert.ok(Math.abs(plan.projection.done - (38 + 38)) < 1e-9);
});

test('road to 100%: no work yet, finished, and a goal date that has passed', async () => {
  const { roadPlan } = await import('../js/engine/completion.js');
  const now = new Date(2026, 11, 3, 18, 0);
  const fresh = roadPlan({ total: 50, target: '2026-12-12', now, events: [] });
  assert.equal(fresh.start, fresh.today);
  assert.deepEqual([fresh.targetToday, fresh.moreToday, fresh.ahead, fresh.done], [5, 5, 0, 0]);
  assert.equal(fresh.points.length, 1);
  const finished = roadPlan({ total: 2, target: '2026-12-12', now, events: [new Date(2026, 11, 1).toISOString(), new Date(2026, 11, 2).toISOString()] });
  assert.deepEqual([finished.left, finished.targetToday, finished.moreToday], [0, 0, 0]);
  const late = roadPlan({ total: 10, target: '2026-12-01', now, events: [new Date(2026, 10, 20).toISOString()] });
  assert.deepEqual([late.daysLeft, late.targetToday, late.moreToday], [-1, 9, 9]);
  assert.equal(late.projection.day, late.today, 'no projection past a goal date that has gone');
});

test('nearly finished is never reported as 100%', () => {
  const now = new Date(2026, 11, 3, 15, 0);
  const almost = { total: 1000, answered: 996, full: 996, waiting: 0, lost: 0, new: 4 };
  const text = completionText({
    asOf: '3 Dec 2026', targets: { answeredBy: '2027-09-01', fullBy: '2028-05-01' }, overall: almost,
    answeredPace: pace({ remaining: 4, target: '2027-09-01', now }), fullPace: pace({ remaining: 4, target: '2028-05-01', now }), subjects: [],
  });
  assert.match(text, /answered 996\/1000 \(99%\), full marks 996\/1000 \(99%\)/);
});

test('text for the planning assistant lists every subject, topic and spec point', () => {
  const now = new Date(2026, 11, 3, 15, 0);
  const counts = (total, answered, full, waiting = 0) => ({ total, answered, full, waiting, lost: answered - full, new: total - answered - waiting });
  const text = completionText({
    asOf: '3 Dec 2026',
    targets: { answeredBy: '2027-09-01', fullBy: '2028-05-01' },
    overall: counts(10, 4, 1, 1),
    answeredPace: pace({ remaining: 6, target: '2027-09-01', events: [], now }),
    fullPace: pace({ remaining: 9, target: '2028-05-01', events: [new Date(2026, 11, 2).toISOString()], now }),
    subjects: [{
      name: 'A-Level Geography', totals: counts(10, 4, 1, 1), excluded: ['3.1.4 Glacial systems'],
      topics: [{ label: '3.1.3 Coastal systems', counts: counts(6, 4, 1, 1) }],
      points: [{ label: '3.1.3.1 Coastal processes', counts: counts(3, 2, 0) }],
    }],
  });
  assert.match(text, /^# PurePastPapers 100% progress\n/);
  assert.match(text, /Overall: answered 4\/10 \(40%\), full marks 1\/10 \(10%\), waiting to mark 1\./);
  assert.match(text, /Answer everything by 2027-09-01: 6 left, 273 days, need 0\.0 a day \(1 a week\); today: target 1, done 0, 1 more; no progress in the last 28 days\./);
  assert.match(text, /Everything at full marks by 2028-05-01: 9 left, .*projected finish/);
  assert.match(text, /## A-Level Geography\nanswered 4\/10 .*\nNot in my course \(not counted\): 3\.1\.4 Glacial systems\.\nTopics:\n- 3\.1\.3 Coastal systems: 4\/6 answered, 1 full, 1 waiting\nSpec points:\n- 3\.1\.3\.1 Coastal processes: 2\/3 answered, 0 full\n$/);
});

test('Year 12 content: reviewed years, Edexcel History Papers 1 and 2, or no split', () => {
  const tagged = [{ question_id: 'a', introduced_year: 12 }, { question_id: 'b', introduced_year: 13 }, { question_id: 'c' }];
  assert.deepEqual(yearTwelveUnits(tagged, { subjectId: 'AQA_ALEVEL_GEOG_7037' }).map((q) => q.question_id), ['a']);
  const history = [{ question_id: 'p1', paper_id: 'X_1H' }, { question_id: 'p2', paper_id: 'X_2H' }, { question_id: 'p3', paper_id: 'X_33' }];
  const code = { X_1H: '1H', X_2H: '2H.2', X_33: '33' };
  assert.deepEqual(yearTwelveUnits(history, { subjectId: 'EDX_ALEVEL_HIST_9HI0', paperCodeOf: (q) => code[q.paper_id] }).map((q) => q.question_id), ['p1', 'p2']);
  assert.equal(yearTwelveUnits([{ question_id: 'z' }], { subjectId: 'OTHER' }), null);
  assert.equal(defaultMockDate(new Date(2026, 11, 7)), '2027-06-01');
  assert.equal(defaultMockDate(new Date(2027, 3, 1)), '2027-06-01');
  assert.equal(defaultMockDate(new Date(2027, 6, 1)), '2028-06-01');
});

test('completionText names Year 12 content when asked', () => {
  const counts = { total: 2, answered: 1, full: 0, lost: 1, waiting: 0, new: 1 };
  const p = { status: 'on_track', remaining: 1, daysLeft: 10, perDay: 0.1, perWeek: 0.7, todayTarget: 1, doneToday: 0, moreToday: 1, recentPerWeek: 0, span: 28, projected: null };
  const text = completionText({ asOf: 'today', targets: { answeredBy: '2027-06-01', fullBy: '2027-06-01' }, overall: counts, answeredPace: p, fullPace: p, subjects: [], yearTwelve: true });
  assert.match(text, /^# PurePastPapers 100% progress: Year 12 content only/);
  assert.match(text, /answer every Year 12 past paper question by 2027-06-01/);
});

test('stock market view: green and red days, the run, mini goals and 4% levels', async () => {
  const { roadPlan, marketView, dayKey } = await import('../js/engine/completion.js');
  const now = new Date(2026, 11, 3, 18, 0); // Thursday 3 Dec 2026
  const at = (day, count) => Array.from({ length: count }, (_, i) => new Date(2026, 11, day, 9, i).toISOString());
  const plan = roadPlan({
    total: 100, target: '2026-12-13', now,
    events: [...Array.from({ length: 10 }, (_, i) => new Date(2026, 10, 30, 9, i).toISOString()), ...at(1, 11), ...at(2, 12), ...at(3, 5)],
  });
  const market = marketView(plan, { now });
  // Targets 8, 7, 7, 7: three days beaten, today still open at 5 of 7.
  assert.deepEqual(market.days.map((d) => [d.that, d.target, d.state]), [[10, 8, 'up'], [11, 7, 'up'], [12, 7, 'up'], [5, 7, 'open']]);
  assert.deepEqual([market.run, market.green, market.closedDays], [3, 3, 3]);
  assert.equal(dayKey(market.best.day), '2026-12-02');
  assert.equal(market.trend, 'new', 'under 8 days of history');
  assert.equal(market.days[1].average, 10.5);
  // First week: no full week yet, so the growth goal is the plan's weekly need (7 a day).
  assert.deepEqual([market.goals.growth.target, market.goals.growth.done, market.goals.growth.hit], [49, 38, false]);
  assert.equal(market.goals.growth.totalGrowth, null);
  assert.deepEqual([market.goals.streak.target, market.goals.streak.cleared, market.goals.streak.hit], [7, 3, false]);
  assert.equal(market.goals.week.hit, false, 'no last week to beat');
  // 38% done: next level 40%, 2 more questions, a day at 38 a week.
  assert.deepEqual([market.goals.level.level, market.goals.level.left, market.goals.level.days], [40, 2, 1]);
  assert.equal(market.levels.crossed.length, 9);
  assert.equal(dayKey(market.levels.crossed[0].day), '2026-11-30');
  assert.deepEqual(market.levels.upcoming.map((u) => [u.level, u.left]), [[40, 2], [44, 6], [48, 10]]);
});

test('stock market view: a missed day breaks the run, and today counts once beaten', async () => {
  const { roadPlan, marketView } = await import('../js/engine/completion.js');
  const now = new Date(2026, 11, 3, 18, 0);
  const at = (day, count) => Array.from({ length: count }, (_, i) => new Date(2026, 11, day, 9, i).toISOString());
  const plan = roadPlan({ total: 100, target: '2026-12-13', now, events: [...at(1, 10), ...at(2, 1), ...at(3, 9)] });
  const market = marketView(plan, { now });
  assert.deepEqual(market.days.map((d) => d.state), ['up', 'down', 'up']);
  assert.equal(market.run, 1);
});
