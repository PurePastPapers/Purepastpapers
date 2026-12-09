// The coin league tab on the 100% page: each friend is a coin whose price is the marks they
// ever earned (js/engine/coin-league.js). Same dark trading-screen look as the
// Road to 100% card (css/complete.css, .mkt), kept simpler: daily candles with a 7-day
// average and volume, every coin head to head, and a leaderboard.

import { html, setHtml } from '../../core/dom.js';
import { plural } from '../../core/utils.js';
import { COIN_ICONS, dayKeyOf, suggestTicker } from '../../engine/coin-league.js?v=league-5';

const RANGES = [['1W', 7], ['1M', 30], ['3M', 90], ['ALL', Infinity]];
const DAY_FMT = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const dateOf = (day) => new Date(`${dayKeyOf(day)}T12:00:00Z`);
const dayLabel = (day) => DAY_FMT.format(dateOf(day));
const count = (n) => Math.round(n).toLocaleString('en-GB');
const dir = (value) => (value === null || value === undefined || Math.abs(value) < 0.05 ? 'flat' : value > 0 ? 'up' : 'down');
const arrow = (value) => ({ up: '▲', down: '▼', flat: '■' })[dir(value)];
const pts = (value) => (value === null ? '–' : `${arrow(value)} ${value > 0 ? '+' : value < 0 ? '−' : ''}${Math.abs(value).toFixed(1)} pts`);
const pctText = (change) => (change.percent === null ? (change.value > 0 ? 'new' : '0%') : `${change.percent > 0 ? '+' : change.percent < 0 ? '−' : ''}${Math.abs(change.percent).toFixed(1)}%`);

// Glyphs drawn in a 24 by 24 box, white on the coin's colour.
const GLYPHS = {
  bolt: 'M13.2 2.5 5 13.6h5.6l-1.1 7.9 8.3-11.2h-5.7z',
  flame: 'M12.4 2.6c.6 3.3 4.9 5.4 4.9 10.2a5.3 5.3 0 0 1-10.6 0c0-2.4 1.3-3.8 2.3-5.2.4 1.7 1.2 2.8 2.3 3.3-.6-3.1-.1-5.8 1.1-8.3z',
  star: 'm12 2.8 2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z',
  diamond: 'M7 4h10l4.2 5.4L12 20.6 2.8 9.4zm-1.6 5.6L12 18l-3.1-8.4zm5.8 0L12 18l.8-8.4zm4.8 0L12 18l6.6-8.4z',
  crown: 'M3.2 7.6 8 11.3l4-6.6 4 6.6 4.8-3.7-1.7 10.6H4.9zM5 19.6h14v1.8H5z',
  rocket: 'M12 2.4c3.6 2.4 5.2 6.6 4.4 12.3H7.6C6.8 9 8.4 4.8 12 2.4zm0 5.1a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM7.3 15.7l-2.6 4.2 3.8-1.2zm9.4 0 2.6 4.2-3.8-1.2zM10.3 16.3h3.4L12 21.2z',
};

/** A coin: a round badge in the coin's colour with its glyph. */
export function coinIcon(icon, color, size = 22) {
  return html`<svg class="coin-icon" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true">
    <circle cx="12" cy="12" r="11.5" fill="${color}"></circle>
    <circle cx="12" cy="12" r="9.6" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1"></circle>
    <g transform="translate(12 12) scale(.62) translate(-12 -12)"><path d="${GLYPHS[icon] || GLYPHS.bolt}" fill="#fff"></path></g>
  </svg>`;
}
/** The same, placed inside a chart's SVG. */
const coinMark = (icon, color, x, y, size) => html`<g transform="translate(${(x - size / 2).toFixed(1)} ${(y - size / 2).toFixed(1)}) scale(${size / 24})">
  <circle cx="12" cy="12" r="11.5" fill="${color}" style="stroke:var(--surface)" stroke-width="2"></circle>
  <g transform="translate(12 12) scale(.62) translate(-12 -12)"><path d="${GLYPHS[icon] || GLYPHS.bolt}" fill="#fff"></path></g>
</g>`;

const niceStep = (range, ticks) => {
  const raw = Math.max(1e-9, range / ticks);
  const power = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10].map((m) => m * power).find((step) => step >= raw);
};
const path = (points) => points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
const windowFor = (length, label) => {
  const days = RANGES.find(([name]) => name === label)[1];
  const size = Math.min(length, days);
  return { from: length - size, to: length };
};

/** Daily candles for one coin: each candle rises by that day's marks; a rest day is a flat dash. */
export function coinChart(coin, width, label) {
  const narrow = width < 560;
  const m = { l: 10, r: narrow ? 50 : 62, t: 26, b: 24 };
  const plotH = narrow ? 240 : 300;
  const height = m.t + plotH + m.b;
  const view = windowFor(coin.series.length, label);
  const shown = coin.series.slice(view.from, view.to);
  const plotW = width - m.l - m.r;
  const cw = plotW / Math.max(1, shown.length);
  const x = (i) => m.l + cw * (i + 0.5);
  // Zoomed in, the axis starts near the first day on show so each day's rise is visible.
  const first = shown[0].open;
  const last = shown[shown.length - 1];
  const span = Math.max(10, last.close - first);
  const step = niceStep(span * 1.15, 4);
  const lo = Math.max(0, step * Math.floor((first - span * 0.05) / step));
  const top = lo + step * Math.ceil((last.close + span * 0.1 - lo) / step);
  const y = (v) => m.t + plotH * (1 - (v - lo) / (top - lo || 1));
  const bodyW = Math.max(2, Math.min(18, cw * 0.64));
  const grid = [];
  for (let v = lo; v <= top + 1e-9; v += step) grid.push(v);
  const labelEvery = Math.max(1, Math.ceil(shown.length / (narrow ? 4 : 7)));
  const showGains = cw >= (narrow ? 20 : 16);
  const title = (d) => (d.marks
    ? `${dayLabel(d.day)}: +${plural(d.marks, 'mark')} from ${plural(d.answers, 'answer')}. Total ${count(d.open)} → ${count(d.close)}.`
    : `${dayLabel(d.day)}: no marks. Total stays at ${count(d.close)}.`);
  return html`<svg class="mkt-chart" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${coin.ticker}: every mark earned, now ${count(coin.price)}. Each candle is one day's marks.">
    ${grid.map((v) => html`<line class="mkt-chart__grid" x1="${m.l}" x2="${width - m.r}" y1="${y(v)}" y2="${y(v)}"></line><text class="mkt-chart__axis" x="${width - m.r + 8}" y="${y(v) + 4}">${count(v)}</text>`)}
    ${shown.map((d, i) => html`<g class="coin-candle" data-state="${d.state}"><title>${title(d)}</title>
      <rect x="${x(i) - bodyW / 2}" y="${y(d.close)}" width="${bodyW}" height="${Math.max(2, y(d.open) - y(d.close))}" rx="1.5"></rect>
      ${showGains && d.marks ? html`<text class="coin-candle__gain" x="${x(i)}" y="${y(d.close) - 6}" text-anchor="middle">+${count(d.marks)}</text>` : ''}
    </g>`)}
    <line class="coin-chart__last" x1="${m.l}" x2="${width - m.r}" y1="${y(last.close)}" y2="${y(last.close)}" data-state="up"></line>
    <g class="mkt-chart__tag" data-state="up"><rect x="${width - m.r + 2}" y="${y(last.close) - 11}" width="${m.r - 4}" height="22" rx="4"></rect><text x="${width - m.r / 2}" y="${y(last.close) + 4.5}" text-anchor="middle">${count(last.close)}</text></g>
    ${shown.map((d, i) => (i % labelEvery === (shown.length - 1) % labelEvery
      ? html`<text class="mkt-chart__axis" x="${x(i)}" y="${height - 6}" text-anchor="middle">${i === shown.length - 1 ? 'Today' : dayLabel(d.day)}</text>` : ''))}
  </svg>`;
}

const shareText = (value) => (value === null || value === undefined ? '–' : `${value.toFixed(1)}%`);

/** Every coin's market share, day by day: lines rise when a coin earns faster than the rest and fall when it doesn't. */
export function compareChart(league, width, label) {
  const narrow = width < 560;
  const longest = Math.max(...league.coins.map((coin) => `${coin.ticker} ${shareText(coin.share)}`.length));
  const m = { l: 10, r: 48 + longest * (narrow ? 7.6 : 8.2), t: 22, b: 24 };
  const h = narrow ? 200 : 240;
  const height = m.t + h + m.b;
  const length = league.coins[0].series.length;
  const view = windowFor(length, label);
  const n = view.to - view.from;
  const plotW = width - m.l - m.r;
  const x = (i) => m.l + (n > 1 ? (plotW * i) / (n - 1) : plotW);
  // The axis fits the shares on show (inside 0 to 100%), so small swings are visible.
  const values = league.coins.flatMap((coin) => coin.shareSeries.slice(view.from, view.to)).filter((v) => v !== null);
  const even = 100 / league.coins.length;
  const min = Math.min(even, ...values);
  const max = Math.max(even, ...values);
  const span = Math.max(10, max - min);
  const step = niceStep(span * 1.15, 4);
  const lo = Math.max(0, step * Math.floor((min - span * 0.05) / step));
  const top = Math.min(100, lo + step * Math.ceil((max + span * 0.08 - lo) / step));
  const y = (v) => m.t + h * (1 - (v - lo) / (top - lo || 1));
  const grid = [];
  for (let v = lo; v <= top + 1e-9; v += step) grid.push(v);
  // Lines only start once someone has a mark; a gap before that is left blank.
  const line = (coin) => path(coin.shareSeries.slice(view.from, view.to)
    .map((v, i) => (v === null ? null : [x(i), y(v)])).filter(Boolean));
  const ends = league.coins.map((coin) => ({ coin, at: y(coin.share ?? even), y: y(coin.share ?? even) })).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i += 1) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + 24);
  const overflow = ends.length ? ends[ends.length - 1].y - (m.t + h) : 0;
  if (overflow > 0) ends.forEach((end) => { end.y -= overflow; });
  const labelEvery = Math.max(1, Math.ceil(n / (narrow ? 4 : 7)));
  const dayAt = (i) => league.coins[0].series[view.from + i].day;
  return html`<svg class="mkt-chart" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Market share of all league marks: ${league.coins.map((c) => `${c.ticker} ${shareText(c.share)}`).join(', ')}.">
    ${grid.map((v) => html`<line class="mkt-chart__grid" x1="${m.l}" x2="${width - m.r}" y1="${y(v)}" y2="${y(v)}"></line><text class="mkt-chart__axis" x="${m.l + 2}" y="${y(v) - 4}">${Math.round(v)}%</text>`)}
    <line class="coin-share__even" x1="${m.l}" x2="${x(n - 1)}" y1="${y(even)}" y2="${y(even)}"><title>An even split: ${even.toFixed(1)}% each</title></line>
    ${league.coins.map((coin) => html`<path class="coin-line" style="stroke:${coin.color}" d="${line(coin)}"></path>`)}
    ${ends.map(({ coin, at, y: tagY }) => html`
      <line class="coin-line__lead" x1="${x(n - 1)}" x2="${x(n - 1) + 14}" y1="${at}" y2="${tagY}" style="stroke:${coin.color}"></line>
      ${coinMark(coin.icon, coin.color, x(n - 1) + 24, tagY, 22)}
      <text class="coin-line__tag" x="${x(n - 1) + 40}" y="${tagY + 4.5}" style="fill:${coin.color}">${coin.ticker} ${shareText(coin.share)}</text>`)}
    ${Array.from({ length: n }, (_, i) => (i % labelEvery === (n - 1) % labelEvery
      ? html`<text class="mkt-chart__axis" x="${x(i)}" y="${height - 6}" text-anchor="${i === 0 ? 'start' : 'middle'}">${i === n - 1 ? 'Today' : dayLabel(dayAt(i))}</text>` : ''))}
  </svg>`;
}

function joinForm(league, me) {
  const suggestion = me.ticker || suggestTicker(me.name);
  return html`<form class="coin-join" data-coin-join>
    <label class="field"><span class="field__label">Your coin's ticker (2 to 5 letters)</span>
      <input class="input" name="ticker" required minlength="2" maxlength="5" pattern="[A-Za-z]{2,5}" value="${suggestion}" autocomplete="off" /></label>
    <fieldset class="coin-join__icons"><legend class="field__label">Icon</legend>
      ${COIN_ICONS.map((name) => html`<label class="coin-join__icon"><input type="radio" name="icon" value="${name}" ${name === me.icon ? 'checked' : ''} />${coinIcon(name, me.color, 30)}<span class="sr-only">${name}</span></label>`)}
    </fieldset>
    <p class="row row--tight"><button type="submit" class="btn btn--primary">${league.joined ? 'Save my coin' : 'Join the league'}</button></p>
  </form>`;
}

/** The tab's content. memory: { slot, range } kept between redraws. */
export function leagueCard(league, memory) {
  const me = league.me;
  if (!league.joined) {
    return html`<section class="mkt coin" aria-labelledby="coin-title">
      <div class="mkt__head"><div>
        <p class="mkt__sym"><span class="mkt__tick">PPP:COIN</span> ${league.name}</p>
        <h2 class="coin__title" id="coin-title">You’re invited to the coin league</h2>
        <p class="mkt__sub">Race your friends: you’re a coin, and your price is every mark you’ve earned. It only goes up, and only when you earn marks: a 20-mark answer is worth twenty 1-mark answers.</p>
        ${league.hidden.length ? html`<p class="mkt__sub">Already in: ${league.hidden.map((m) => html`<span class="coin-chip">${coinIcon(m.icon, m.color, 18)} ${m.ticker} · ${m.name}</span>`)}</p>` : ''}
        <p class="mkt__sub"><b>What joining shares</b> with the league: your first name, your coin, and how many marks you earned each day. Not your questions, answers, subjects or email. You can leave at any time and your coin disappears straight away.</p>
      </div></div>
      <div class="mkt__sec">${joinForm(league, me)}</div>
    </section>`;
  }
  const coin = league.coins.find((c) => c.slot === memory.slot) || league.coins.find((c) => c.me) || league.coins[0];
  const length = coin.series.length;
  const usable = (label) => label === 'ALL' || length > RANGES.find(([name]) => name === label)[1];
  const label = usable(memory.range) ? memory.range : 'ALL';
  const leader = league.ranked[0];
  const alone = league.coins.length < 2;
  return html`<section class="mkt coin" aria-labelledby="coin-title">
    <div class="mkt__tape" aria-label="Every coin today">
      ${league.ranked.map((c) => html`<span>${coinIcon(c.icon, c.color, 16)} <b>${c.ticker}</b> ${count(c.price)} <span data-dir="${c.today ? 'up' : 'flat'}">${c.today ? `▲ ${pctText(c.day)}` : '■ 0.0%'}</span>${alone ? '' : html` <small class="coin-tape__share">${shareText(c.share)} share</small>`}</span>`)}
    </div>
    <div class="mkt__head">
      <div>
        <p class="mkt__sym"><span class="mkt__tick">PPP:COIN</span> ${league.name} <span class="mkt__live">Live</span></p>
        <nav class="coin-pick" aria-label="Coin to chart">
          ${league.ranked.map((c) => html`<button type="button" data-coin="${c.slot}" aria-pressed="${c.slot === coin.slot}">${coinIcon(c.icon, c.color, 20)} ${c.ticker}${c.me || c.name.toUpperCase() !== c.ticker ? html`<small>${c.me ? 'you' : c.name}</small>` : ''}</button>`)}
        </nav>
        <p class="mkt__price" id="coin-title"><span class="coin-price">${coinIcon(coin.icon, coin.color, 34)}<b>${count(coin.price)}</b></span>
          <small>${coin.ticker} · total marks</small>
          <span class="mkt__chg" data-dir="${coin.today ? 'up' : 'flat'}">${coin.today ? `▲ +${count(coin.today)} today (${pctText(coin.day)})` : '■ no marks yet today'}</span></p>
        <p class="mkt__sub">#${coin.rank} of ${league.coins.length} overall · 7d <b data-dir="${coin.week.value ? 'up' : 'flat'}">${coin.week.value ? '▲' : '■'} ${pctText(coin.week)}</b>${coin.momentum === null ? '' : html` · momentum <b data-dir="${dir(coin.momentum)}">${coin.momentum >= 0.05 ? 'speeding up' : coin.momentum <= -0.05 ? 'slowing down' : 'steady'}</b>`}${alone ? '' : html` · market share <b>${shareText(coin.share)}</b>`}</p>
      </div>
      <div class="mkt__tf" role="group" aria-label="Time range" data-coin-range>
        ${RANGES.map(([name, days]) => html`<button type="button" data-range="${name}" aria-pressed="${name === label}" ${usable(name) ? '' : 'disabled'} title="${usable(name) ? `Show ${name === 'ALL' ? 'everything' : `the last ${plural(days, 'day')}`}` : `Unlocks once the league has more than ${days} days of history`}">${name}</button>`)}
      </div>
    </div>
    <div class="mkt__chart" data-coin-chart></div>
    <div class="mkt__stats">
      <div><span>24h</span><b data-dir="${coin.today ? 'up' : 'flat'}">+${count(coin.today)} <small>${pctText(coin.day)}</small></b></div>
      <div><span>7 days</span><b data-dir="${coin.week.value ? 'up' : 'flat'}">+${count(coin.week.value)} <small>${pctText(coin.week)}</small></b></div>
      <div title="7-day growth compared with the 7 days before"><span>Momentum</span><b data-dir="${dir(coin.momentum)}">${pts(coin.momentum)}</b></div>
      <div title="Your slice of all the marks in the league, and its change over 7 days"><span>Market share</span><b data-dir="${dir(coin.shareChange)}">${alone ? '100%' : html`${shareText(coin.share)} <small>${pts(coin.shareChange)}</small>`}</b></div>
      <div><span>Best day</span><b>${count(coin.best?.marks ?? 0)}</b></div>
      <div><span>Streak</span><b data-dir="${coin.run ? 'up' : 'flat'}">${plural(coin.run, 'day')}</b></div>
    </div>
    ${alone ? '' : html`<div class="mkt__sec">
      <h3>Head to head: market share</h3>
      <p class="mkt__lede">${leader.share ? html`${coinIcon(leader.icon, leader.color, 18)} <b>${leader.ticker}</b> holds ${shareText(leader.share)} of every mark in the league. Your line rises on days you earn more than your share and falls on days others outpace you. The dashed line is an even split.` : 'Nobody has earned a mark yet. First mark takes the lead.'}</p>
      <div class="mkt__chart" data-coin-compare></div>
      <p class="coin-share__key">${league.ranked.map((c) => html`<span class="coin-chip">${coinIcon(c.icon, c.color, 16)} <b>${c.ticker}</b> ${shareText(c.share)} <span data-dir="${dir(c.shareChange)}">${pts(c.shareChange)}</span> this week · ${count(c.price)} marks</span>`)}</p>
    </div>`}
    ${alone ? '' : html`<div class="mkt__sec">
      <h3>This week’s race</h3>
      <p class="mkt__lede">Marks since Monday. It resets every Monday, so anyone can win the week.</p>
      <div class="coin-race">${(() => {
        const most = Math.max(1, ...league.coins.map((c) => c.thisWeek));
        return league.weekly.map((c, index) => html`<div class="coin-race__row">
          <span class="coin-chip">${index === 0 && c.thisWeek > 0 ? html`<span class="coin-first">★</span>` : ''}${coinIcon(c.icon, c.color, 18)} <b>${c.ticker}</b></span>
          <span class="coin-race__bar"><i style="width:${((100 * c.thisWeek) / most).toFixed(1)}%;background:${c.color}"></i></span>
          <b>${count(c.thisWeek)}</b></div>`);
      })()}</div>
    </div>`}
    <div class="mkt__sec">
      <h3>Markets</h3>
      <div class="coin-table-wrap"><table class="coin-table">
        <thead><tr><th>#</th><th>Coin</th><th>Total</th><th>24h</th><th>7d</th><th>Momentum</th><th>Share</th><th>Days won (7d)</th><th>Streak</th></tr></thead>
        <tbody>${league.ranked.map((c) => html`<tr data-me="${c.me}">
          <td>${c.rank === 1 && c.price > 0 ? html`<span class="coin-first">★ 1</span>` : c.rank}</td>
          <td><span class="coin-chip">${coinIcon(c.icon, c.color, 20)} <b>${c.ticker}</b> ${c.me || c.name.toUpperCase() !== c.ticker ? html`<small>${c.me ? 'you' : c.name}</small>` : ''}</span></td>
          <td><b>${count(c.price)}</b></td>
          <td data-dir="${c.today ? 'up' : 'flat'}">${c.today ? '▲' : '■'} ${pctText(c.day)}</td>
          <td data-dir="${c.week.value ? 'up' : 'flat'}">${c.week.value ? '▲' : '■'} ${pctText(c.week)}</td>
          <td data-dir="${dir(c.momentum)}">${pts(c.momentum)}</td>
          <td>${alone ? '100%' : html`${shareText(c.share)} <small data-dir="${dir(c.shareChange)}">${arrow(c.shareChange)}</small>`}</td>
          <td>${alone ? '–' : league.wins7.get(c.slot)}</td>
          <td>${plural(c.run, 'day')}</td>
        </tr>`)}</tbody>
      </table></div>
    </div>
    <details class="mkt__sec coin-me">
      <summary><b>My coin</b>: change ticker or icon, or leave</summary>
      ${joinForm(league, me)}
      <p class="small"><button type="button" class="btn btn--sm btn--ghost" data-coin-leave>Leave the league</button> Your coin disappears for everyone straight away. You can rejoin later.</p>
    </details>
    <p class="mkt__foot">24h and 7d = how much your total grew. Momentum = this week’s growth compared with the week before (it goes red if you slow down). Market share = your slice of all the league’s marks; the head to head chart tracks it day by day, so it goes up and down (it goes red when someone earns faster than you). Price = every mark you’ve earned. Each candle is one day: its height is that day’s marks (+N above it). A flat grey dash is a day with no marks. The price never drops. Every marked answer counts, including redoing a question.</p>
  </section>`;
}

/** Draws the charts at the container's width and redraws on resize. Returns a cleanup. */
export function mountLeague(root, league, memory) {
  if (!league?.joined || !league.coins.length) return () => {};
  const coin = league.coins.find((c) => c.slot === memory.slot) || league.coins.find((c) => c.me) || league.coins[0];
  const usable = (label) => label === 'ALL' || coin.series.length > RANGES.find(([name]) => name === label)[1];
  const label = usable(memory.range) ? memory.range : 'ALL';
  const chart = root.querySelector('[data-coin-chart]');
  const compare = root.querySelector('[data-coin-compare]');
  let width = 0;
  const draw = () => {
    const next = Math.floor(chart.clientWidth - 16);
    if (next <= 0 || next === width) return;
    width = next;
    setHtml(chart, coinChart(coin, width, label));
    if (compare) setHtml(compare, compareChart(league, width, label));
  };
  const observer = new ResizeObserver(draw);
  observer.observe(chart);
  draw();
  return () => observer.disconnect();
}

