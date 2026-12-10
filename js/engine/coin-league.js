// The coin league: friends race each other as "coins" on the 100% page
// (js/ui/views/complete-league.js). The database (public.coin_league) returns each joined
// member's total marks per London day; everything here is worked out from those totals.
//
// Price = every mark you have ever earned. It only goes up, and only when you earn marks:
// a 20-mark answer moves it as much as twenty 1-mark answers. Each day is one candle from
// the total before that day to the total after it, so its height is that day's marks.
// A day with no marks is a flat grey dash. Nothing ever drops on a day off.

export const COIN_ICONS = ['bolt', 'flame', 'star', 'diamond', 'crown', 'rocket'];
export const COIN_COLORS = ['#f7931a', '#8c7bff', '#16c784', '#ff5fa2'];

const DAY_MS = 86400000;
/** 'YYYY-MM-DD' to a whole-day number (UTC based, so clock changes don't matter). */
export const dayNumber = (key) => {
  const [y, m, d] = String(key).split('-').map(Number);
  return Math.round(Date.UTC(y, m - 1, d) / DAY_MS);
};
export const dayKeyOf = (number) => new Date(number * DAY_MS).toISOString().slice(0, 10);

/** A ticker suggestion from a first name: up to 4 letters, upper case. */
export function suggestTicker(name) {
  const letters = String(name || '').toUpperCase().replace(/[^A-Z]/g, '');
  return (letters.slice(0, 4) || 'COIN').padEnd(2, 'X');
}

/** Monday of the week a day number falls in (day 0, 1 Jan 1970, was a Thursday). */
export const mondayOf = (day) => day - ((day + 3) % 7);

/**
 * One coin's daily series from its per-day totals, from day `start` to `today` (numbers).
 * Marks earned before `start` still count towards the total.
 * Returns [{ day, marks, answers, open, close, state }].
 */
export function coinSeries(days, start, today) {
  const marks = new Map();
  const answers = new Map();
  let total = 0;
  for (const item of days || []) {
    const day = dayNumber(item.day);
    const value = Number(item.marks) || 0;
    if (day < start) { total += value; continue; }
    marks.set(day, (marks.get(day) || 0) + value);
    answers.set(day, (answers.get(day) || 0) + (Number(item.answers) || 0));
  }
  const series = [];
  for (let day = start; day <= today; day += 1) {
    const earned = marks.get(day) || 0;
    series.push({ day, marks: earned, answers: answers.get(day) || 0, open: total, close: total + earned, state: earned > 0 ? 'up' : 'flat' });
    total += earned;
  }
  return series;
}

const change = (now, before) => ({ value: now - before, percent: before > 0 ? (100 * (now - before)) / before : null });
const sumFrom = (series, from) => series.reduce((sum, item) => sum + (item.day >= from ? item.marks : 0), 0);

/**
 * The whole league from public.coin_league's answer. `today` is the database's London date
 * ('YYYY-MM-DD'). Returns null when there is no league.
 */
export function leagueView(data, { span = 400 } = {}) {
  if (!data) return null;
  const today = dayNumber(data.today);
  const members = (data.members || []).map((member, index) => ({
    ...member,
    color: COIN_COLORS[(Number.isInteger(member.slot) && member.slot > 0 ? member.slot - 1 : index) % COIN_COLORS.length],
    icon: COIN_ICONS.includes(member.icon) ? member.icon : 'bolt',
    ticker: member.ticker || suggestTicker(member.name),
  }));
  const shown = members.filter((member) => Array.isArray(member.days));
  // The chart starts at the first day anyone in the league earned a mark (at most `span` days back).
  const firsts = shown.flatMap((member) => member.days.filter((d) => Number(d.marks) > 0).map((d) => dayNumber(d.day)));
  const start = Math.max(today - span, Math.min(today, ...firsts));
  const coins = shown.map((member) => {
    const series = coinSeries(member.days, start, today);
    const last = series[series.length - 1];
    const ago = (days) => series[series.length - 1 - days]?.close ?? series[0].open;
    const best = series.reduce((top, item) => (item.marks > (top?.marks ?? 0) ? item : top), null);
    let run = 0; // days in a row with marks; today only counts once it has some
    for (let index = series.length - 1; index >= 0; index -= 1) {
      if (index === series.length - 1 && !series[index].marks) continue;
      if (!series[index].marks) break;
      run += 1;
    }
    return {
      ...member, series, price: last.close, today: last.marks, todayAnswers: last.answers,
      day: change(last.close, ago(1)), week: change(last.close, ago(7)), weekBefore: change(ago(7), ago(14)),
      thisWeek: sumFrom(series, mondayOf(today)), last7: sumFrom(series, today - 6),
      best, run,
    };
  });
  // Momentum: is the total growing faster than the week before (percentage points)?
  for (const coin of coins) {
    coin.momentum = coin.week.percent !== null && coin.weekBefore.percent !== null ? coin.week.percent - coin.weekBefore.percent : null;
  }
  // Market share: each coin's slice of all the marks in the league, now and a week ago.
  const total = coins.reduce((sum, coin) => sum + coin.price, 0);
  const totalWeekAgo = coins.reduce((sum, coin) => sum + coin.price - coin.week.value, 0);
  for (const coin of coins) {
    const before = coin.price - coin.week.value;
    coin.share = total > 0 ? (100 * coin.price) / total : null;
    coin.shareChange = coin.share !== null && totalWeekAgo > 0 ? coin.share - (100 * before) / totalWeekAgo : null;
  }
  // Market share day by day (null on days before anyone in the league had a mark).
  const length = coins[0]?.series.length ?? 0;
  for (const coin of coins) coin.shareSeries = [];
  for (let i = 0; i < length; i += 1) {
    const dayTotal = coins.reduce((sum, coin) => sum + coin.series[i].close, 0);
    for (const coin of coins) coin.shareSeries.push(dayTotal > 0 ? (100 * coin.series[i].close) / dayTotal : null);
  }
  const ranked = [...coins].sort((a, b) => b.price - a.price || b.thisWeek - a.thisWeek || a.slot - b.slot);
  // This week's race resets every Monday, so a newer coin can still win a week.
  const weekly = [...coins].sort((a, b) => b.thisWeek - a.thisWeek || b.today - a.today || a.slot - b.slot);
  ranked.forEach((coin, index) => { coin.rank = index + 1; });
  // Days won: who earned the most marks each day (ties win for nobody), over the last 7 and 30 days.
  const wins = (days) => {
    const tally = new Map(coins.map((coin) => [coin.slot, 0]));
    if (coins.length < 2) return tally;
    for (let back = 0; back < days; back += 1) {
      const index = coins[0].series.length - 1 - back;
      if (index < 0) break;
      const scores = coins.map((coin) => coin.series[index].marks);
      const top = Math.max(...scores);
      if (top > 0 && scores.filter((score) => score === top).length === 1) tally.set(coins[scores.indexOf(top)].slot, tally.get(coins[scores.indexOf(top)].slot) + 1);
    }
    return tally;
  };
  return {
    name: data.league?.name || 'Coin league',
    today, start, joined: Boolean(data.joined),
    me: members.find((member) => member.me) || null,
    // Before you join: who is already in, without their marks.
    hidden: members.filter((member) => !member.me && !Array.isArray(member.days)),
    coins, ranked, weekly, wins7: wins(7), wins30: wins(30),
  };
}
