import assert from 'node:assert/strict';
import test from 'node:test';
import { coinSeries, dayKeyOf, dayNumber, leagueView, suggestTicker } from '../js/engine/coin-league.js';

const days = (list) => list.map(([day, marks, answers = 1]) => ({ day, marks, answers }));

test('price is the marks of the last 7 days; candles dip as a week-old day leaves', () => {
  const start = dayNumber('2026-12-01');
  const series = coinSeries(days([['2026-12-01', 20], ['2026-12-02', 1], ['2026-12-08', 5]]), start, dayNumber('2026-12-09'));
  assert.deepEqual(series.map((d) => d.close), [20, 21, 21, 21, 21, 21, 21, 6, 5]);
  // 8 Dec: opens at 21, the 20 from 1 Dec leaves at midnight (low 1), then 5 marks close it at 6.
  const eighth = series[7];
  assert.deepEqual([eighth.open, eighth.low, eighth.close, eighth.high, eighth.state], [21, 1, 6, 21, 'down']);
  assert.equal(series[0].state, 'up');
  assert.equal(series[2].state, 'flat');
  // A 20-mark answer moves the price as much as twenty 1-mark answers.
  const many = coinSeries(days([['2026-12-01', 20, 20]]), start, start);
  assert.equal(many[0].close, series[0].close);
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
  assert.deepEqual(league.ranked.map((c) => [c.ticker, c.price, c.rank]), [['BO', 45, 1], ['CY', 45, 2], ['ALEX', 40, 3]]);
  assert.equal(league.coins[2].icon, 'bolt', 'unknown icons fall back');
  // 9 Dec: ALEX won outright; 8 Dec was a tie, so nobody won it.
  assert.deepEqual([...league.wins7.values()], [1, 0, 0]);
  assert.deepEqual([league.coins[0].day.value, league.coins[0].today], [30, 30]);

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
});
