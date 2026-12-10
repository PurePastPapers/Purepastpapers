import assert from 'node:assert/strict';
import test from 'node:test';
import { coinSeries, dayKeyOf, dayNumber, leagueView, mondayOf, suggestTicker } from '../js/engine/coin-league.js';

const days = (list) => list.map(([day, marks, answers = 1]) => ({ day, marks, answers }));

test('price is every mark earned: each day rises by its marks, rest days stay flat', () => {
  const start = dayNumber('2026-12-01');
  const series = coinSeries(days([['2026-11-20', 7], ['2026-12-01', 20], ['2026-12-02', 1], ['2026-12-08', 5]]), start, dayNumber('2026-12-09'));
  // The 7 marks from before the chart starts still count.
  assert.deepEqual(series.map((d) => d.close), [27, 28, 28, 28, 28, 28, 28, 33, 33]);
  assert.deepEqual([series[7].open, series[7].close, series[7].state], [28, 33, 'up']);
  assert.equal(series[2].state, 'flat', 'a day off never goes down');
  assert.ok(series.every((d) => d.close >= d.open));
  // A 20-mark answer moves the price as much as twenty 1-mark answers.
  const many = coinSeries(days([['2026-12-01', 20, 20]]), start, start);
  assert.equal(many[0].close - many[0].open, 20);
});

test('league: ranks by price, days won, and nothing about members who have not joined', () => {
  const data = {
    today: '2026-12-09', joined: true, league: { name: 'Friends' },
    members: [
      { slot: 1, name: 'Alex', ticker: 'ALEX', icon: 'rocket', me: true, days: days([['2026-12-08', 10], ['2026-12-09', 30]]) },
      { slot: 2, name: 'Bo', ticker: 'BO', icon: 'flame', me: false, days: days([['2026-12-08', 40], ['2026-12-09', 5]]) },
      { slot: 3, name: 'Cy', ticker: 'CY', icon: 'nope', me: false, days: days([['2026-12-08', 40], ['2026-12-09', 5]]) },
    ],
  };
  const league = leagueView(data);
  assert.equal(league.start, dayNumber('2026-12-08'));
  // Totals: ALEX 40, BO 45, CY 45. BO and CY tie on total, then on this week (Mon 7 Dec on), then slot.
  assert.deepEqual(league.ranked.map((c) => [c.ticker, c.price, c.rank]), [['BO', 45, 1], ['CY', 45, 2], ['ALEX', 40, 3]]);
  assert.equal(league.coins[2].icon, 'bolt', 'unknown icons fall back');
  // 9 Dec: ALEX won outright; 8 Dec was a tie, so nobody won it.
  assert.deepEqual([...league.wins7.values()], [1, 0, 0]);
  assert.deepEqual([league.coins[0].today, league.coins[0].thisWeek, league.coins[0].last7, league.coins[0].run], [30, 40, 40, 2]);

  const invited = leagueView({ today: '2026-12-09', joined: false, members: [
    { slot: 1, name: 'Alex', me: true, days: days([['2026-12-09', 3]]) },
    { slot: 2, name: 'Bo', ticker: 'BO', icon: 'flame', me: false, days: null },
  ] });
  assert.equal(invited.coins.length, 1);
  assert.deepEqual(invited.hidden.map((m) => m.ticker), ['BO']);
  assert.equal(invited.me.ticker, 'ALEX', 'a suggested ticker before joining');
  assert.equal(leagueView(null), null);
});

test('helpers: day numbers and ticker suggestions', () => {
  assert.equal(dayKeyOf(dayNumber('2026-03-29')), '2026-03-29');
  assert.equal(dayNumber('2026-03-30') - dayNumber('2026-03-29'), 1, 'clocks changing do not matter');
  assert.equal(suggestTicker('Zoë-Ann'), 'ZOAN');
  assert.equal(suggestTicker(''), 'COIN');
  assert.equal(suggestTicker('J'), 'JX');
  assert.equal(dayKeyOf(mondayOf(dayNumber('2026-12-09'))), '2026-12-07', 'Wednesday 9 Dec is in the week of Monday 7 Dec');
  assert.equal(dayKeyOf(mondayOf(dayNumber('2026-12-07'))), '2026-12-07');
});

test('momentum and market share', () => {
  const run = (from, n, each) => Array.from({ length: n }, (_, i) => [dayKeyOf(dayNumber(from) + i), each]);
  // A: 10/day for 14 days (days 1-14), B: 5/day then 15/day.
  const league = leagueView({ today: '2026-12-14', joined: true, members: [
    { slot: 1, name: 'A', ticker: 'AA', icon: 'bolt', me: true, joined: true, days: days(run('2026-12-01', 14, 10)) },
    { slot: 2, name: 'B', ticker: 'BB', icon: 'star', me: false, joined: true, days: days([...run('2026-12-01', 7, 5), ...run('2026-12-08', 7, 15)]) },
  ] });
  const [a, b] = league.coins;
  assert.equal(a.price, 140);
  assert.equal(b.price, 140);
  assert.equal(a.share, 50);
  // A week ago: A 70, B 35, so A had 66.7% and has lost 16.7 pts.
  assert.ok(Math.abs(a.shareChange - (50 - 200 / 3)) < 1e-9);
  assert.ok(Math.abs(a.shareChange + b.shareChange) < 1e-9, 'share changes cancel out');
  // A grew 100% this week; the week before is not measurable from zero, so momentum is null.
  assert.equal(a.week.percent, 100);
  assert.equal(a.momentum, null);
  const solo = leagueView({ today: '2026-12-14', joined: true, members: [
    { slot: 1, name: 'A', ticker: 'AA', icon: 'bolt', me: true, joined: true, days: days(run('2026-11-23', 22, 10)) },
  ] });
  // 220 now, 150 a week ago, 80 two weeks ago: +46.7% vs +87.5%, so slowing.
  assert.ok(Math.abs(solo.coins[0].momentum - (70 / 1.5 - 87.5)) < 1e-9);
  assert.equal(solo.coins[0].share, 100);
  // Daily share: day 1 A 10 vs B 5 (66.7%); last day both 140 (50%). Shares add to 100 every day.
  assert.ok(Math.abs(a.shareSeries.at(-1) - 50) < 1e-9);
  const first = a.shareSeries.findIndex((v) => v !== null);
  assert.ok(Math.abs(a.shareSeries[first] - 200 / 3) < 1e-9);
  a.shareSeries.forEach((v, i) => { if (v !== null) assert.ok(Math.abs(v + b.shareSeries[i] - 100) < 1e-9); });
  assert.ok(a.shareSeries.slice(first).some((v, i, all) => i && v < all[i - 1]), 'share can fall');
});
