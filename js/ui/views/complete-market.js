// The Road to 100% drawn like a stock (owner request, 9 Dec 2026): a ticker tape, the
// "price" (questions done), daily candles against each day's target, the running total
// against the plan, mini goals that reset each week, and the big goal in 4% levels.
// The numbers come from roadPlan and marketView in js/engine/completion.js.

import { $, html, setHtml } from '../../core/dom.js';
import { fmtDayMonth, plural } from '../../core/utils.js';
import { dayKey, parseDay } from '../../engine/completion.js?v=complete-4';

const WEEKDAY = new Intl.DateTimeFormat('en-GB', { weekday: 'short' });
const count = (value) => Math.round(value).toLocaleString('en-GB');
const dateOf = (day) => parseDay(dayKey(day));
const dayLabel = (day) => fmtDayMonth(dateOf(day));
const one = (value) => (value >= 10 ? String(Math.round(value)) : (Math.round(value * 10) / 10).toString());
const arrow = (dir) => (dir === 'up' ? '▲' : dir === 'down' ? '▼' : '■');
const RANGES = [['1W', 7], ['1M', 30], ['3M', 90], ['ALL', Infinity]];
export const MARKET_MIN_DAYS = 7;

/** The visible window of the daily chart, in day indexes: at least a week, at most everything. */
export function clampWindow(length, from, to) {
  const size = Math.min(length, Math.max(Math.min(length, MARKET_MIN_DAYS), to - from));
  const start = Math.min(length - size, Math.max(0, from));
  return { from: start, to: start + size };
}

const niceStep = (range, ticks) => {
  const raw = Math.max(1e-9, range / ticks);
  const power = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10].map((m) => m * power).find((step) => step >= raw);
};
const path = (points) => points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');

/** Daily candles (answers against that day's target) over the running total against the plan. */
export function candleSvg(market, width, view) {
  const narrow = width < 560;
  const topH = narrow ? 190 : 240;
  const botH = narrow ? 90 : 118;
  const gap = 18;
  const m = { l: 10, r: narrow ? 44 : 52, t: 22, b: 26 };
  const height = m.t + topH + gap + botH + m.b;
  const plotW = Math.max(1, width - m.l - m.r);
  const { days } = market;
  const { from, to } = view;
  const cw = plotW / (to - from);
  const x = (index) => m.l + (index + 0.5 - from) * cw;
  const shown = days.map((day, index) => ({ ...day, index })).filter((day) => day.index + 1 > from && day.index < to);
  const topMax = (() => {
    const peak = Math.max(4, ...shown.map((day) => Math.max(day.that, day.target, day.average)));
    const step = niceStep(peak * 1.15, 4);
    return Math.ceil((peak * 1.15) / step) * step;
  })();
  const yTop = (value) => m.t + topH * (1 - value / topMax);
  const top = m.t + topH + gap;
  const totals = shown.flatMap((day) => [day.total, day.plan]);
  let lo = Math.min(...totals);
  let hi = Math.max(...totals);
  const pad = Math.max(2, (hi - lo) * 0.12);
  lo = Math.max(0, lo - pad);
  hi += pad;
  const yBot = (value) => top + botH * (1 - (value - lo) / (hi - lo || 1));
  const today = days[days.length - 1];
  const todayIn = today && days.length - 1 + 1 > from && days.length - 1 < to;
  const steps = niceStep(topMax, 4);
  const grid = [];
  for (let value = 0; value <= topMax + 1e-9; value += steps) grid.push(value);
  const labelEvery = Math.max(1, Math.ceil(shown.length / (narrow ? 4 : 6)));
  const bodyW = Math.max(2, Math.min(28, cw * 0.62));
  const best = market.best && market.best.that > 0 && market.best.state === 'up' ? days.findIndex((day) => day.day === market.best.day) : -1;
  const stepLine = shown.map((day) => `M${(x(day.index) - cw / 2).toFixed(1)} ${yTop(day.target).toFixed(1)} H${(x(day.index) + cw / 2).toFixed(1)}`).join(' ');
  const titleFor = (day) => `${day.day === today.day ? 'Today' : dayLabel(day.day)}: ${count(day.that)} answered, target ${count(day.target)}${day.state === 'up' ? ' (beaten)' : day.state === 'down' ? ' (missed)' : ' (still open)'}. ${count(day.total)} done in total; the plan wanted ${count(day.plan)}.`;
  return html`<svg class="mkt-chart" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img"
      aria-label="${`Daily answers against each day's target, and the running total against the plan, ${dayLabel(shown[0]?.day ?? today.day)} to ${dayLabel(shown[shown.length - 1]?.day ?? today.day)}.`}">
    <defs>
      <clipPath id="mkt-clip"><rect x="${m.l}" y="0" width="${plotW}" height="${height}"></rect></clipPath>
      <linearGradient id="mkt-area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--mkt-up);stop-opacity:.34"></stop><stop offset="1" style="stop-color:var(--mkt-up);stop-opacity:0"></stop></linearGradient>
    </defs>
    ${grid.map((value) => html`<line class="mkt-chart__grid" x1="${m.l}" x2="${width - m.r}" y1="${yTop(value)}" y2="${yTop(value)}"></line>
      <text class="mkt-chart__axis" x="${width - m.r + 8}" y="${yTop(value) + 4}">${count(value)}</text>`)}
    <text class="mkt-chart__label" x="${m.l + 4}" y="${m.t - 8}">Daily: questions answered vs that day’s target</text>
    <line class="mkt-chart__split" x1="${m.l}" x2="${width - m.r}" y1="${top}" y2="${top}"></line>
    <text class="mkt-chart__label" x="${m.l + 4}" y="${top + 14}">Total: questions done vs the plan (dashed)</text>
    <g clip-path="url(#mkt-clip)">
      <path class="mkt-chart__target" d="${stepLine}"></path>
      ${shown.map((day) => {
        const high = Math.max(day.that, day.target);
        const low = Math.min(day.that, day.target);
        const y1 = yTop(high);
        return html`<rect class="mkt-chart__candle" data-state="${day.state}" x="${x(day.index) - bodyW / 2}" y="${y1}" width="${bodyW}" height="${Math.max(2, yTop(low) - y1)}" rx="2"><title>${titleFor(day)}</title></rect>`;
      })}
      <path class="mkt-chart__average" d="${path(shown.map((day) => [x(day.index), yTop(day.average)]))}"></path>
      ${best >= 0 && best + 1 > from && best < to
        ? html`<text class="mkt-chart__best" x="${x(best)}" y="${Math.max(m.t + 14, yTop(days[best].that) - 10)}" text-anchor="${x(best) > width - m.r - 60 ? 'end' : x(best) < m.l + 60 ? 'start' : 'middle'}">best day ever!</text>`
        : ''}
      <path class="mkt-chart__plan" d="${path(shown.map((day) => [x(day.index), yBot(day.plan)]))}"></path>
      <path class="mkt-chart__area" d="${path(shown.map((day) => [x(day.index), yBot(day.total)]))} L${x(shown[shown.length - 1].index).toFixed(1)} ${top + botH} L${x(shown[0].index).toFixed(1)} ${top + botH} Z"></path>
      <path class="mkt-chart__total" d="${path(shown.map((day) => [x(day.index), yBot(day.total)]))}"></path>
      ${todayIn ? html`<line class="mkt-chart__today" x1="${x(days.length - 1)}" x2="${x(days.length - 1)}" y1="${m.t}" y2="${top + botH}"></line>
        <circle class="mkt-chart__dot" cx="${x(days.length - 1)}" cy="${yBot(today.total)}" r="5"></circle>` : ''}
    </g>
    ${todayIn ? html`<g class="mkt-chart__tag" data-state="${today.state}"><rect x="${width - m.r + 2}" y="${yTop(today.that) - 10}" width="${m.r - 4}" height="20" rx="4"></rect><text x="${width - m.r / 2}" y="${yTop(today.that) + 4}" text-anchor="middle">${count(today.that)}</text></g>
      <g class="mkt-chart__tag" data-state="up"><rect x="${width - m.r + 2}" y="${yBot(today.total) - 10}" width="${m.r - 4}" height="20" rx="4"></rect><text x="${width - m.r / 2}" y="${yBot(today.total) + 4}" text-anchor="middle">${count(today.total)}</text></g>` : ''}
    ${shown.filter((day, k) => k % labelEvery === 0 || day.index === days.length - 1).map((day) => html`<text class="mkt-chart__axis" x="${x(day.index)}" y="${height - 7}" text-anchor="middle">${day.index === days.length - 1 ? 'Today' : dayLabel(day.day)}</text>`)}
  </svg>`;
}

/** The big goal in 4% levels: percent done over time, cleared levels, and where the pace leads. */
export function levelsSvg(market, plan, width) {
  const narrow = width < 560;
  const height = narrow ? 230 : 290;
  const m = { l: 44, r: narrow ? 58 : 76, t: 18, b: 28 };
  const plotW = Math.max(1, width - m.l - m.r);
  const plotH = height - m.t - m.b;
  const { days, levels, percent } = market;
  const step = levels.step;
  const future = levels.upcoming.filter((item) => item.day !== null);
  const endDay = Math.min(plan.today + 240, Math.max(plan.today + 7, ...future.map((item) => item.day)));
  const topLevel = Math.min(100, Math.max(step * 2, (Math.floor(Math.max(percent, ...future.map((item) => item.level)) / step) + 1) * step));
  const x = (day) => m.l + (plotW * (day - plan.start)) / Math.max(1, endDay - plan.start);
  const y = (value) => m.t + plotH * (1 - value / topLevel);
  const series = [[plan.start - 1, 0], ...days.map((day) => [day.day, (100 * day.total) / (plan.total || 1)])];
  const line = path(series.map(([day, value]) => [x(Math.max(plan.start, day)), y(value)]));
  const lines = [];
  for (let level = 0; level <= topLevel; level += step) lines.push(level);
  const every = lines.length > (narrow ? 8 : 13) ? 2 : 1;
  const nowX = x(plan.today);
  const nowY = y(percent);
  const last = future[future.length - 1];
  const ticks = [plan.start, plan.start + Math.round((plan.today - plan.start) / 2), plan.today, endDay].filter((day, i, all) => all.indexOf(day) === i);
  return html`<svg class="mkt-chart" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img"
      aria-label="${`${one(percent)}% of the questions done. Levels every ${step}%: ${plural(levels.crossed.length, 'level')} cleared.${future.length ? ` At the last 7 days' pace: ${future.map((item) => `${item.level}% by ${dayLabel(item.day)}`).join(', ')}.` : ''}`}">
    <defs><linearGradient id="mkt-area-2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--mkt-up);stop-opacity:.3"></stop><stop offset="1" style="stop-color:var(--mkt-up);stop-opacity:0"></stop></linearGradient></defs>
    ${lines.map((level, k) => {
      const cleared = level > 0 && level <= percent;
      return html`<line class="mkt-chart__level" data-cleared="${cleared}" x1="${m.l}" x2="${width - m.r}" y1="${y(level)}" y2="${y(level)}"></line>
        ${k % every === 0 || cleared ? html`<text class="mkt-chart__axis" data-cleared="${cleared}" x="${m.l - 8}" y="${y(level) + 4}" text-anchor="end">${level}%</text>` : ''}`;
    })}
    <path class="mkt-chart__area" style="fill:url(#mkt-area-2)" d="${line} L${nowX.toFixed(1)} ${y(0)} L${x(plan.start).toFixed(1)} ${y(0)} Z"></path>
    <path class="mkt-chart__total" d="${line}"></path>
    ${levels.crossed.map((item) => html`<circle class="mkt-chart__cleared" cx="${x(item.day)}" cy="${y(item.level)}" r="5"><title>${`${item.level}% on ${dayLabel(item.day)}`}</title></circle>`)}
    ${last ? html`<path class="mkt-chart__projection" d="${path([[nowX, nowY], [x(last.day), y(last.level)]])}"></path>` : ''}
    ${future.map((item) => html`<circle class="mkt-chart__next" cx="${x(item.day)}" cy="${y(item.level)}" r="5"></circle>
      <text class="mkt-chart__next-label" x="${x(item.day) - 9}" y="${y(item.level) - 9}" text-anchor="end">${item.level}% by ${dayLabel(item.day)}</text>`)}
    <line class="mkt-chart__today" x1="${nowX}" x2="${nowX}" y1="${m.t}" y2="${height - m.b}"></line>
    <circle class="mkt-chart__dot" cx="${nowX}" cy="${nowY}" r="6"></circle>
    <g class="mkt-chart__tag" data-state="up"><rect x="${width - m.r + 6}" y="${nowY - 11}" width="${m.r - 8}" height="22" rx="5"></rect><text x="${width - m.r / 2 + 2}" y="${nowY + 4}" text-anchor="middle">${one(percent)}%</text></g>
    ${ticks.map((day) => html`<text class="mkt-chart__axis" x="${x(day)}" y="${height - 7}" text-anchor="${day === plan.start ? 'start' : day === endDay ? 'end' : 'middle'}">${day === plan.today ? 'Today' : dayLabel(day)}</text>`)}
  </svg>`;
}

function goalCard({ name, pay, how, value, max, left, right, hit, state = 'up' }) {
  const width = max > 0 ? Math.min(100, (100 * value) / max) : 0;
  return html`<div class="mkt-goal" data-hit="${hit}">
    <p class="mkt-goal__top"><span class="mkt-goal__name">${name}</span><span class="mkt-goal__pay" data-state="${hit ? 'hit' : state}">${pay}</span></p>
    <p class="mkt-goal__how">${how}</p>
    <span class="mkt-goal__bar" role="img" aria-label="${`${count(value)} of ${count(max)}`}"><i style="width:${width.toFixed(1)}%"></i></span>
    <p class="mkt-goal__nums"><span>${left}</span><span>${right}</span></p>
  </div>`;
}

/**
 * The card. `data.road` holds { plan, market, name, scope, streak, tape }; `data.yearTwelve`,
 * `data.targets` and the mock date fields come from the 100% page's model.
 */
export function marketCard(data, scopeChips) {
  const { plan, market, name, streak, tape } = data.road;
  if (!plan.total) return '';
  const state = plan.left === 0 ? 'finished' : plan.daysLeft <= 0 ? 'late' : plan.moreToday > 0 ? 'todo' : 'done';
  const base = plan.done - plan.doneToday;
  const change = plan.doneToday > 0 ? (base > 0 ? ` (+${one((100 * plan.doneToday) / base)}%)` : ' (first day)') : '';
  const symbol = `PPP:${data.yearTwelve ? 'Y12' : 'ALL'}`;
  const needPerDay = plan.daysLeft > 0 ? plan.left / plan.daysLeft : null;
  const trendText = {
    up: `Uptrend: 7-day average ${one(market.last7)}/day, up from ${one(market.prev7)} the week before`,
    down: `Cooling off: 7-day average ${one(market.last7)}/day, down from ${one(market.prev7)}. One strong day turns it.`,
    flat: `Steady: 7-day average ${one(market.last7)}/day, level with the week before`,
    new: `Building your chart: ${plural(market.historyDays, 'day')} of history so far`,
  }[market.trend];
  const bestRecent = market.best && market.best.that > 0 && plan.today - market.best.day < 7;
  const vsPlan = plan.ahead > 0 ? `+${count(plan.ahead)} ahead` : plan.ahead < 0 ? `${count(-plan.ahead)} behind` : 'On plan';
  const lastFive = market.days.slice(-5).reverse();
  const topFive = Math.max(1, ...lastFive.map((day) => Math.max(day.that, day.target)));
  const goals = market.goals;
  const recent = market.days.slice(-14).reverse();
  const levelChips = [];
  for (let level = market.levels.step; level <= 100; level += market.levels.step) {
    const nextLevel = goals.level.level;
    if (level > nextLevel + 2 * market.levels.step && level !== 100) continue;
    if (level === 100 && nextLevel + 3 * market.levels.step < 100) levelChips.push(html`<span class="mkt-lvl" aria-hidden="true">…</span>`);
    const kind = level <= market.percent ? 'done' : level === nextLevel ? 'next' : '';
    levelChips.push(html`<span class="mkt-lvl" data-kind="${kind}">${kind === 'done' ? '★ ' : kind === 'next' ? '▶ ' : ''}${level}%</span>`);
  }
  return html`
    ${scopeChips}
    <section class="mkt" aria-labelledby="mkt-title">
      <div class="mkt__tape" aria-label="Today by subject">
        ${tape.map((item) => html`<span><b>${item.code}</b><span data-dir="${item.today > 0 ? 'up' : 'flat'}">${item.today > 0 ? `▲ +${count(item.today)}` : '■ 0'}</span> ${count(item.done)}/${count(item.total)}</span>`)}
        <span title="Days in a row with at least one question answered"><b>ACTIVE</b><span data-dir="${streak > 0 ? 'up' : 'flat'}">${streak > 0 ? '▲' : '■'} ${plural(streak, 'day')}</span></span>
        <span title="Days in a row that beat the day's target"><b>GREEN RUN</b><span data-dir="${market.run > 0 ? 'up' : 'flat'}">${market.run > 0 ? '▲' : '■'} ${plural(market.run, 'day')}</span></span>
      </div>
      <div class="mkt__head">
        <div>
          <p class="mkt__sym"><span class="mkt__tick">${symbol}</span> <span id="mkt-title">${data.yearTwelve ? 'Year 12 mocks' : 'Road to 100%'} · ${name}</span> <span class="mkt__live">Live</span></p>
          <p class="mkt__price"><b>${count(plan.done)}</b><small>/ ${count(plan.total)} questions</small>
            <span class="mkt__chg" data-dir="${plan.doneToday > 0 ? 'up' : 'flat'}">${plan.doneToday > 0 ? `▲ +${count(plan.doneToday)} today${change}` : '■ 0 today so far'}</span></p>
          <p class="mkt__sub">Goal: every ${data.yearTwelve ? 'Year 12 ' : ''}question by <b>${dayLabel(plan.end)} ${dateOf(plan.end).getFullYear()}</b>${data.yearTwelve ? ' (your mocks)' : ''} · ${plan.daysLeft > 0 ? `${plural(plan.daysLeft, 'day')} left · need ${one(needPerDay)}/day` : 'that date has passed'}</p>
          ${data.yearTwelve ? html`<form class="mkt__mock" data-mock>
            <label class="field"><span class="field__label">My Year 12 mocks start on</span><input class="input" type="date" name="year12By" required value="${data.mockDate}" /></label>
            <button type="submit" class="btn btn--sm btn--primary">Save mock date</button>
            ${data.mockSaved ? '' : html`<span class="small mkt__mock-hint">Not set yet: 1 June is a placeholder. Put in your real date.</span>`}
          </form>` : ''}
        </div>
        <div class="mkt__tf" role="group" aria-label="Time range" data-market-range>
          ${RANGES.map(([label]) => html`<button type="button" data-range="${label}" aria-pressed="false">${label}</button>`)}
        </div>
      </div>
      <p class="mkt__badges">
        ${market.run >= 2 ? html`<span class="mkt-badge" data-kind="bull">▲ ${market.run}-day bull run: beat your target ${market.run} days in a row</span>` : ''}
        ${bestRecent ? html`<span class="mkt-badge" data-kind="ath">★ New all-time high: ${count(market.best.that)} questions on ${market.best.day === plan.today ? 'today' : WEEKDAY.format(dateOf(market.best.day))}</span>` : ''}
        <span class="mkt-badge" data-kind="${market.trend === 'down' ? 'down' : 'trend'}">${market.trend === 'up' ? '↗' : market.trend === 'down' ? '↘' : '→'} ${trendText}</span>
      </p>
      <div class="mkt__chart" data-road-chart></div>
      <div class="mkt__stats">
        <div><span>vs plan</span><b data-dir="${plan.ahead >= 0 ? 'up' : 'down'}">${vsPlan}</b></div>
        <div><span>Today</span><b>${count(plan.doneToday)} / ${count(plan.targetToday)}</b></div>
        <div><span>7-day avg</span><b data-dir="${market.trend === 'down' ? 'down' : market.trend === 'up' ? 'up' : ''}">${one(market.last7)}${market.trend === 'up' ? ' ▲' : market.trend === 'down' ? ' ▼' : ''}</b></div>
        <div><span>Best day</span><b>${count(market.best?.that ?? 0)}</b></div>
        <div><span>Green days</span><b data-dir="up">${count(market.green)} / ${count(market.closedDays)}</b></div>
        <div><span>Complete</span><b>${one(market.percent)}%</b></div>
      </div>
      <div class="mkt__order">
        <div class="mkt__today" data-state="${state}">
          <h3>Today’s target</h3>
          ${state === 'finished'
            ? html`<p class="mkt__big"><b>All done</b><span data-dir="up">${count(plan.total)} of ${count(plan.total)} ▲</span></p>`
            : state === 'late'
              ? html`<p class="mkt__big"><b>${count(plan.left)} left</b><span data-dir="down">goal date passed ▼</span></p>`
              : html`<p class="mkt__big"><b>Target ${count(plan.targetToday)}</b>${plan.doneToday >= plan.targetToday
                ? html`<span data-dir="up">Filled: ${count(plan.doneToday)} ▲ ${plan.doneToday > plan.targetToday ? `+${count(plan.doneToday - plan.targetToday)} over` : 'exactly'}</span>`
                : html`<span>Filled: ${count(plan.doneToday)} · ${count(plan.moreToday)} to go</span>`}</p>`}
          <span class="mkt__meter" role="img" aria-label="${`Done ${plan.doneToday} of today's target of ${plan.targetToday}`}"><i style="width:${(plan.targetToday > 0 ? Math.min(100, (100 * plan.doneToday) / plan.targetToday) : 100).toFixed(1)}%"></i></span>
          <p>${state === 'late' ? (data.yearTwelve ? 'Pick a new mock date above.' : 'Pick a new date under Change my dates.') : 'Target is locked for the day: questions left ÷ days left. Beat it and tomorrow’s target drops. Miss a day and it rises.'}</p>
        </div>
        <div class="mkt__book">
          <h3>Last 5 days</h3>
          ${lastFive.map((day) => html`<p class="mkt__row"><span>${day.day === plan.today ? 'Today' : WEEKDAY.format(dateOf(day.day))}</span>
            <span class="mkt__rowbar" data-state="${day.state}" style="width:${Math.max(3, (100 * day.that) / topFive).toFixed(1)}%"></span>
            <em data-state="${day.state}">${count(day.that)}/${count(day.target)} ${day.state === 'up' ? '▲' : day.state === 'down' ? '▼' : '…'}</em></p>`)}
        </div>
      </div>
      <div class="mkt__sec">
        <h3>Mini goals</h3>
        <p class="mkt__lede">Short targets that reset every Monday. Hit one and it turns gold.</p>
        <div class="mkt__goals">
          ${goalCard({
            name: goals.growth.average > 0 ? 'Grow 20% this week' : 'Hit the weekly pace',
            pay: goals.growth.hit ? '★ Hit' : goals.growth.totalGrowth !== null ? `▲ total +${one(100 * goals.growth.totalGrowth)}% since Monday` : '▲ your first week',
            how: goals.growth.average > 0
              ? `${count(goals.growth.target)} questions this week: 20% more than your average of ${one(goals.growth.average)} a week over the last ${plural(goals.growth.weeks, 'week')}.`
              : `${count(goals.growth.target)} questions this week: the plan's weekly pace, until you have a full week to grow from.`,
            value: goals.growth.done, max: goals.growth.target,
            left: `${count(goals.growth.done)} this week`, right: goals.growth.hit ? 'Done. Anything extra is a bonus.' : `${count(goals.growth.target - goals.growth.done)} to go`,
            hit: goals.growth.hit,
          })}
          ${goalCard({
            name: goals.streak.hit ? `${goals.streak.target} green days in a row` : '7 green days in a row',
            pay: goals.streak.hit ? `★ ${goals.streak.cleared}-day level hit` : `▲ ${plural(goals.streak.run, 'day')} so far`,
            how: 'Beat your daily target every day. A missed day restarts the run.',
            value: goals.streak.run, max: goals.streak.hit ? goals.streak.target : 7,
            left: plural(goals.streak.run, 'day'), right: `Next: ${plural(goals.streak.hit ? goals.streak.target : 7, 'day')}`,
            hit: goals.streak.hit,
          })}
          ${goalCard({
            name: 'Beat last week',
            pay: goals.week.hit ? '★ Beaten' : `▲ ${count(goals.week.done)} of ${count(goals.week.last)}`,
            how: goals.week.last > 0 ? `Answer more this week than last week's ${count(goals.week.last)}.` : 'No questions last week, so any this week counts as a win next week.',
            value: goals.week.done, max: Math.max(1, goals.week.last + 1),
            left: `${count(goals.week.done)} this week`, right: goals.week.hit ? `+${count(goals.week.done - goals.week.last)} over` : `${count(goals.week.last + 1 - goals.week.done)} to go`,
            hit: goals.week.hit,
          })}
          ${goalCard({
            name: goals.level.hit ? 'Every question done' : `Reach ${goals.level.level}% complete`,
            pay: `▲ ${one(market.percent)}% now`,
            how: goals.level.hit ? 'The whole goal is done.' : `The next ${market.levels.step}% level of the big goal (${count(goals.level.needed)} questions).`,
            value: plan.done - Math.ceil(((goals.level.level - market.levels.step) * plan.total) / 100), max: Math.max(1, goals.level.needed - Math.ceil(((goals.level.level - market.levels.step) * plan.total) / 100)),
            left: `${count(plan.done)} / ${count(goals.level.needed)}`,
            right: goals.level.days !== null ? `about ${plural(Math.max(1, goals.level.days), 'day')} at your pace` : `${count(goals.level.left)} to go`,
            hit: goals.level.hit,
          })}
        </div>
      </div>
      <div class="mkt__sec">
        <h3>The big goal: every ${market.levels.step}% level</h3>
        <p class="mkt__lede">Every ${market.levels.step}% of the questions is a level. Gold dots are levels you’ve cleared; the dotted line is where your last 7 days’ pace takes you, with the date you’d reach each next level.</p>
        <div class="mkt__chart" data-levels-chart></div>
        <p class="mkt__levels">${levelChips}</p>
      </div>
      <details class="mkt__table"><summary>View the last 14 days as a table</summary>
        <div class="table-wrap"><table class="table table--compact">
          <thead><tr><th>Day</th><th class="num">Answered</th><th class="num">Target</th><th>Result</th><th class="num">Done in total</th><th class="num">Plan by then</th></tr></thead>
          <tbody>${recent.map((day) => html`<tr><td>${day.day === plan.today ? 'Today' : dayLabel(day.day)}</td><td class="num">${count(day.that)}</td><td class="num">${count(day.target)}</td><td>${day.state === 'up' ? 'Beaten' : day.state === 'down' ? 'Missed' : 'Open'}</td><td class="num">${count(day.total)}</td><td class="num">${count(day.plan)}</td></tr>`)}</tbody>
        </table></div>
      </details>
      <p class="mkt__foot">Green candle = beat that day’s target · Red = missed it · Hollow = today, still open · Candle height = how far over or under · Gold line = 7-day average. Scroll on the chart to zoom, drag to move along.</p>
    </section>`;
}

/** Draw both charts at the card's width and wire the range buttons, wheel zoom and drag. */
/**
 * memory: an object the page keeps between redraws, so the range you picked survives
 * switching subject or mode. memory.range is '1W' | '1M' | '3M' | 'ALL', or null after a wheel zoom.
 */
export function mountMarket(root, data, memory = {}) {
  const box = $('[data-road-chart]', root);
  const levelsBox = $('[data-levels-chart]', root);
  const range = $('[data-market-range]', root);
  const { plan, market } = data.road;
  if (!box || !plan.total || !market.days.length) return () => {};
  const length = market.days.length;
  // A range only differs from ALL once there is more history than it covers.
  const usable = (label) => label === 'ALL' || length > RANGES.find(([name]) => name === label)[1];
  const windowFor = (label) => clampWindow(length, length - RANGES.find(([name]) => name === label)[1], length);
  for (const button of range?.querySelectorAll('[data-range]') || []) {
    const [, days] = RANGES.find(([name]) => name === button.dataset.range);
    button.disabled = !usable(button.dataset.range);
    button.title = button.disabled ? `Unlocks once you have more than ${days} days of history (${plural(length, 'day')} so far)` : `Show the last ${button.dataset.range === 'ALL' ? 'everything' : plural(days, 'day')}`;
  }
  memory.range = memory.range === undefined ? '1M' : memory.range;
  let view = windowFor(memory.range && usable(memory.range) ? memory.range : memory.range ? 'ALL' : '1M');
  let width = 0;
  const marginLeft = 10;
  const marginRight = () => (width < 560 ? 44 : 52);
  const draw = () => {
    setHtml(box, candleSvg(market, width, view));
    box.classList.toggle('is-zoomed', view.to - view.from < length - 0.01);
    // Light one button: the widest range that matches the view (3M and ALL match when there's less than 90 days).
    const same = (label) => { const want = windowFor(label); return Math.abs(want.from - view.from) < 0.01 && Math.abs(want.to - view.to) < 0.01; };
    const matches = RANGES.map(([label]) => label).filter((label) => usable(label) && same(label));
    const lit = memory.range && matches.includes(memory.range) ? memory.range : matches[matches.length - 1];
    for (const button of range?.querySelectorAll('[data-range]') || []) button.setAttribute('aria-pressed', String(button.dataset.range === lit));
  };
  const drawLevels = () => { if (levelsBox) setHtml(levelsBox, levelsSvg(market, plan, Math.floor(levelsBox.clientWidth))); };
  const render = () => {
    const next = Math.floor(box.clientWidth);
    if (!next || next === width) return;
    width = next;
    draw();
    drawLevels();
  };
  const indexAt = (clientX) => {
    const rect = box.getBoundingClientRect();
    const plotW = Math.max(1, rect.width - marginLeft - marginRight());
    const share = Math.min(1, Math.max(0, (clientX - rect.left - marginLeft) / plotW));
    return view.from + share * (view.to - view.from);
  };
  const zoom = (factor, anchor) => {
    const share = (anchor - view.from) / (view.to - view.from);
    const size = (view.to - view.from) * factor;
    const next = clampWindow(length, anchor - share * size, anchor - share * size + size);
    if (Math.abs(next.from - view.from) < 1e-6 && Math.abs(next.to - view.to) < 1e-6) return false;
    view = next;
    draw();
    return true;
  };
  // The page only stops scrolling when the chart zooms, so at either limit the wheel scrolls the page.
  const onWheel = (event) => {
    const delta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
    if (!delta) return;
    if (zoom(Math.min(1.6, Math.max(0.6, Math.exp(delta * 0.004))), indexAt(event.clientX))) { memory.range = null; event.preventDefault(); }
  };
  let drag = null;
  const onDown = (event) => {
    if (view.to - view.from >= length - 0.01 || event.button > 0) return;
    drag = { x: event.clientX, view, id: event.pointerId };
    box.setPointerCapture?.(event.pointerId);
    box.classList.add('is-dragging');
  };
  const onMove = (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    const perPixel = (drag.view.to - drag.view.from) / Math.max(1, width - marginLeft - marginRight());
    const shift = (drag.x - event.clientX) * perPixel;
    view = clampWindow(length, drag.view.from + shift, drag.view.to + shift);
    draw();
  };
  const onUp = () => { drag = null; box.classList.remove('is-dragging'); };
  const onRange = (event) => {
    const button = event.target.closest('[data-range]');
    if (!button) return;
    if (button.disabled) return;
    memory.range = button.dataset.range;
    view = windowFor(memory.range);
    draw();
  };
  box.addEventListener('wheel', onWheel, { passive: false });
  box.addEventListener('pointerdown', onDown);
  box.addEventListener('pointermove', onMove);
  box.addEventListener('pointerup', onUp);
  box.addEventListener('pointercancel', onUp);
  range?.addEventListener('click', onRange);
  const observer = new ResizeObserver(() => {
    const next = Math.floor(box.clientWidth);
    if (next && next !== width) render();
  });
  observer.observe(box);
  render();
  return () => {
    observer.disconnect();
    box.removeEventListener('wheel', onWheel);
    box.removeEventListener('pointerdown', onDown);
    box.removeEventListener('pointermove', onMove);
    box.removeEventListener('pointerup', onUp);
    box.removeEventListener('pointercancel', onUp);
    range?.removeEventListener('click', onRange);
  };
}
