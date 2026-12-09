// The coin league: friends race each other as "coins" on the 100% page
// (js/ui/views/complete-league.js). The database (public.coin_league) returns each joined
// member's total marks per London day; everything here is worked out from those totals.
//
// Price = marks earned in the last 7 days. Earning marks pushes the price up; stopping lets
// it drain as old days roll out of the week. So a 20-mark answer moves it as much as twenty
// 1-mark answers. Each daily candle opens at yesterday's price, dips at midnight as the day
// from a week ago drops out (the low wick), and closes after the day's marks: green when it
// closed higher than yesterday, red when lower.

export const PRICE_DAYS = 7;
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

/**
 * One coin's daily series from its per-day totals, from day `start` to `today` (numbers).
 * Returns [{ day, marks, answers, open, close, high, low, state, average }].
 */
export function coinSeries(days, start, today) {
  const marks = new Map();
  const answers = new Map();
  for (const item of days || []) {
    const day = dayNumber(item.day);
    marks.set(day, (marks.get(day) || 0) + (Number(item.marks) || 0));
    answers.set(day, (answers.get(day) || 0) + (Number(item.answers) || 0));
  }
  const on = (day) => marks.get(day) || 0;
  const priceAt = (day) => {
    let sum = 0;
    for (let back = 0; back < PRICE_DAYS; back += 1) sum += on(day - back);
    return sum;
  };
  const series = [];
  for (let day = start; day <= today; day += 1) {
    const open = priceAt(day - 1);
    const close = priceAt(day);
    const dip = open - on(day - PRICE_DAYS);
    series.push({
      day, marks: on(day), answers: answers.get(day) || 0, open, close,
      high: Math.max(open, close), low: Math.min(dip, close),
      state: close > open ? 'up' : close < open ? 'down' : 'flat',
    });
  }
  series.forEach((item, index) => {
    const window = series.slice(Math.max(0, index - 6), index + 1);
    item.average = window.reduce((sum, point) => sum + point.close, 0) / window.length;
  });
  return series;
}

const change = (now, before) => ({ value: now - before, percent: before > 0 ? (100 * (now - before)) / before : null });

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
    const ago = (days) => series[series.length - 1 - days]?.close ?? 0;
    const allTime = member.days.reduce((sum, d) => sum + (Number(d.marks) || 0), 0);
    const best = series.reduce((top, item) => (item.marks > (top?.marks ?? 0) ? item : top), null);
    const high = series.reduce((top, item) => Math.max(top, item.close), 0);
    let run = 0; // green days in a row; today only counts once it is green
    for (let index = series.length - 1; index >= 0; index -= 1) {
      if (index === series.length - 1 && series[index].state !== 'up') continue;
      if (series[index].state !== 'up') break;
      run += 1;
    }
    return {
      ...member, series, price: last.close, today: last.marks, todayAnswers: last.answers,
      day: change(last.close, ago(1)), week: change(last.close, ago(7)),
      allTime, best, high, atHigh: last.close > 0 && last.close >= high, run,
    };
  });
  const ranked = [...coins].sort((a, b) => b.price - a.price || b.allTime - a.allTime || a.slot - b.slot);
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
    coins, ranked, wins7: wins(7), wins30: wins(30),
  };
}
