// Small SVG charts for the Data Hub — no chart library.
// House rules: one y-axis, thin marks, hairline grid, text in ink (never in the series
// colour), a hover/focus tooltip on every mark, and a "View as table" twin for every chart.
// Series colours come from the validated --series-N tokens, assigned in fixed order.

import { esc } from '../core/dom.js';
import { fmtDate, fmtDayMonth } from '../core/utils.js';

const MARGIN = { top: 14, right: 16, bottom: 26, left: 34 };

function niceScale(maxValue, targetTicks = 4) {
  const max = Math.max(1, maxValue);
  const rough = max / targetTicks;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * power).find((s) => s >= rough) || 10 * power;
  const cleanStep = Math.max(1, Math.round(step * 100) / 100);
  const top = Math.ceil(max / cleanStep) * cleanStep;
  const ticks = [];
  for (let value = 0; value <= top + 1e-9; value += cleanStep) ticks.push(Math.round(value * 100) / 100);
  return { top, ticks };
}

function tableTwin(columns, rows) {
  return (
    `<details class="chart-table"><summary>View as table</summary><div class="table-wrap">` +
    `<table class="table table--compact"><thead><tr>${columns.map((c) => `<th${c.num ? ' class="num"' : ''}>${esc(c.label)}</th>`).join('')}</tr></thead>` +
    `<tbody>${rows
      .map((row) => `<tr>${row.map((cell, i) => `<td${columns[i].num ? ' class="num"' : ''}>${esc(cell)}</td>`).join('')}</tr>`)
      .join('')}</tbody></table></div></details>`
  );
}

/** Redraws when the container changes width. Returns a cleanup function. */
function responsive(container, draw) {
  let width = 0;
  const render = () => {
    const next = Math.floor(container.clientWidth);
    if (!next || next === width) return;
    width = next;
    draw(width);
  };
  const observer = new ResizeObserver(render);
  observer.observe(container);
  render();
  return () => observer.disconnect();
}

function tooltipFor(chart) {
  const tip = document.createElement('div');
  tip.className = 'chart-tip';
  tip.hidden = true;
  chart.append(tip);
  return {
    show(x, y, markup) {
      tip.innerHTML = markup;
      tip.hidden = false;
      const half = tip.offsetWidth / 2;
      tip.style.left = `${Math.min(Math.max(x, half + 4), chart.clientWidth - half - 4)}px`;
      tip.style.top = `${Math.max(y, tip.offsetHeight + 12)}px`;
    },
    hide() {
      tip.hidden = true;
    },
  };
}

/**
 * Single-series column chart.
 * @param {HTMLElement} container
 * @param {{ data: {label: string, value: number, detail?: string}[], unit: string, height?: number, tableLabel?: string }} options
 */
export function columnChart(container, { data, unit, height = 190, tableLabel = 'Period' }) {
  container.classList.add('chart');
  return responsive(container, (width) => {
    const plotW = width - MARGIN.left - MARGIN.right;
    const plotH = height - MARGIN.top - MARGIN.bottom;
    const { top, ticks } = niceScale(Math.max(...data.map((d) => d.value), 0));
    const y = (value) => MARGIN.top + plotH - (value / top) * plotH;
    const band = plotW / data.length;
    const barW = Math.min(24, band * 0.6);
    const labelEvery = band < 44 ? 2 : 1;
    const baseline = MARGIN.top + plotH;
    const lastIndex = data.length - 1;

    const grid = ticks
      .map(
        (tick) =>
          `<line x1="${MARGIN.left}" x2="${width - MARGIN.right}" y1="${y(tick)}" y2="${y(tick)}" stroke="${tick === 0 ? 'var(--axis)' : 'var(--grid)'}" stroke-width="1"/>` +
          `<text class="tick-num" x="${MARGIN.left - 8}" y="${y(tick) + 4}" text-anchor="end">${tick}</text>`,
      )
      .join('');

    const bars = data
      .map((d, i) => {
        const x = MARGIN.left + band * i + (band - barW) / 2;
        const barTop = y(d.value);
        const r = Math.min(4, (baseline - barTop) / 2);
        const path =
          d.value > 0
            ? `<path class="chart__bar" fill="var(--series-1)" style="pointer-events:none" d="M${x},${baseline}V${barTop + r}Q${x},${barTop} ${x + r},${barTop}H${x + barW - r}Q${x + barW},${barTop} ${x + barW},${barTop + r}V${baseline}Z"/>`
            : '';
        const label =
          (lastIndex - i) % labelEvery === 0
            ? `<text x="${x + barW / 2}" y="${height - 8}" text-anchor="middle">${esc(d.label)}</text>`
            : '';
        // Label selectively: only the most recent period carries its value.
        const direct =
          i === lastIndex && d.value > 0
            ? `<text class="direct-label" x="${x + barW / 2}" y="${barTop - 6}" text-anchor="middle">${d.value}</text>`
            : '';
        return (
          `<rect class="chart__hit" data-i="${i}" x="${MARGIN.left + band * i}" y="${MARGIN.top}" width="${band}" height="${plotH}" tabindex="0" role="img" aria-label="${esc(`${d.label}: ${d.value} ${unit}`)}"/>` +
          path + label + direct
        );
      })
      .join('');

    container.innerHTML =
      `<svg class="chart__svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="group" aria-label="${esc(`${unit} by ${tableLabel.toLowerCase()}`)}">${grid}${bars}</svg>` +
      tableTwin([{ label: tableLabel }, { label: unit, num: true }], data.map((d) => [d.detail || d.label, d.value]));

    const tip = tooltipFor(container);
    for (const hit of container.querySelectorAll('.chart__hit')) {
      const d = data[Number(hit.dataset.i)];
      const show = () => {
        const x = Number(hit.getAttribute('x')) + band / 2;
        tip.show(x, y(d.value), `<strong>${d.value}</strong> ${esc(unit)}<br>${esc(d.detail || d.label)}`);
      };
      hit.addEventListener('pointerenter', show);
      hit.addEventListener('focus', show);
      hit.addEventListener('pointerleave', tip.hide);
      hit.addEventListener('blur', tip.hide);
    }
  });
}

const LOW_MARKS = 5;
/** Dot radius from the paper's total marks: a 4-mark test stays visible, a 100-mark paper does not swamp. */
export function dotRadius(max) {
  return Number.isFinite(max) && max > 0 ? Math.min(9, Math.max(3.5, 2.5 + Math.sqrt(max) * 0.55)) : 5;
}
const hasMarks = (point) => Number.isFinite(point.max) && point.max > 0 && Number.isFinite(point.marks);
const scoreText = (point) => (hasMarks(point) ? `${point.marks}/${point.max} (${Math.round(point.value)}%)` : `${Math.round(point.value)}%`);
const isLow = (point) => Number.isFinite(point.max) && point.max > 0 && point.max <= LOW_MARKS;

/**
 * Percentage-over-time line chart, one line per series.
 * @param {HTMLElement} container
 * @param {{ series: {name: string, slot: number, points: {t: string, value: number, title?: string, marks?: number, max?: number}[]}[], height?: number }} options
 *   `slot` is the fixed categorical slot (1–8) for the series — colour follows the entity.
 *   `marks` / `max` (optional) are the raw marks. Dot size follows `max`; dots with `max` at or
 *   under LOW_MARKS are hollow; the tooltip, direct label and table show "3/4 (75%)".
 */
export function lineChart(container, { series, height = 230 }) {
  container.classList.add('chart');
  const all = series.flatMap((s) => s.points.map((point) => ({ ...point, time: new Date(point.t).getTime(), series: s })));
  const tMin = Math.min(...all.map((p) => p.time));
  const tMax = Math.max(...all.map((p) => p.time));
  const span = Math.max(tMax - tMin, 1);

  return responsive(container, (width) => {
    const plotW = width - MARGIN.left - MARGIN.right - 8;
    const plotH = height - MARGIN.top - MARGIN.bottom;
    const x = (time) => MARGIN.left + (tMax === tMin ? plotW / 2 : ((time - tMin) / span) * plotW);
    const y = (value) => MARGIN.top + plotH - (Math.min(100, Math.max(0, value)) / 100) * plotH;

    const grid = [0, 25, 50, 75, 100]
      .map(
        (tick) =>
          `<line x1="${MARGIN.left}" x2="${width - MARGIN.right}" y1="${y(tick)}" y2="${y(tick)}" stroke="${tick === 0 ? 'var(--axis)' : 'var(--grid)'}" stroke-width="1"/>` +
          (tick % 50 === 0 ? `<text class="tick-num" x="${MARGIN.left - 8}" y="${y(tick) + 4}" text-anchor="end">${tick}${tick === 100 ? '%' : ''}</text>` : ''),
      )
      .join('');

    const dates =
      tMax === tMin
        ? `<text x="${x(tMin)}" y="${height - 8}" text-anchor="middle">${esc(fmtDayMonth(tMin))}</text>`
        : `<text x="${x(tMin)}" y="${height - 8}" text-anchor="start">${esc(fmtDayMonth(tMin))}</text>` +
          `<text x="${x(tMax)}" y="${height - 8}" text-anchor="end">${esc(fmtDayMonth(tMax))}</text>`;

    const lines = series
      .map((s) => {
        const colour = `var(--series-${s.slot})`;
        const points = s.points.map((point) => [x(new Date(point.t).getTime()), y(point.value)]);
        const dots = s.points
          .map((point, i) => {
            const low = isLow(point);
            return `<circle class="chart__dot${low ? ' chart__dot--low' : ''}" cx="${points[i][0]}" cy="${points[i][1]}" r="${dotRadius(point.max)}" fill="${low ? 'var(--surface)' : colour}" stroke="${low ? colour : 'var(--surface)'}" stroke-width="2" style="pointer-events:none"/>`;
          })
          .join('');
        const path = points.length > 1 ? `<path d="M${points.map((p) => p.join(',')).join('L')}" fill="none" stroke="${colour}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>` : '';
        const [endX, endY] = points[points.length - 1];
        const endR = dotRadius(s.points[s.points.length - 1].max);
        const direct =
          series.length === 1
            ? `<text class="direct-label" x="${Math.min(endX, width - 30)}" y="${endY - endR - 6}" text-anchor="middle">${esc(scoreText(s.points[s.points.length - 1]))}</text>`
            : '';
        return path + dots + direct;
      })
      .join('');

    const legend =
      series.length > 1
        ? `<div class="legend">${series.map((s) => `<span class="legend__item"><span class="legend__key" style="background:var(--series-${s.slot})"></span>${esc(s.name)}</span>`).join('')}</div>`
        : '';

    const note = all.some(isLow)
      ? `<p class="small muted chart__note">Bigger dots are worth more marks. Hollow dots are tests of ${LOW_MARKS} marks or fewer, so one mark moves them a long way: read them with care.</p>`
      : '';
    container.innerHTML =
      `<svg class="chart__svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Scores over time, as a percentage of the marks available. Dot size shows the marks available.">` +
      `${grid}${dates}<line class="chart__cross" y1="${MARGIN.top}" y2="${MARGIN.top + plotH}" stroke="var(--axis)" stroke-width="1" visibility="hidden"/>${lines}` +
      `<circle class="chart__focus" r="5" fill="none" stroke="var(--ink)" stroke-width="2" visibility="hidden"/>` +
      `<rect class="chart__hit" x="${MARGIN.left}" y="${MARGIN.top}" width="${width - MARGIN.left - MARGIN.right}" height="${plotH}"/></svg>` +
      legend +
      note +
      tableTwin(
        [{ label: 'Date' }, { label: 'Subject' }, { label: 'Paper or test' }, { label: 'Score', num: true }],
        [...all].sort((a, b) => b.time - a.time).map((p) => [fmtDate(p.t), p.series.name, p.title || '', scoreText(p)]),
      );

    const tip = tooltipFor(container);
    const cross = container.querySelector('.chart__cross');
    const focus = container.querySelector('.chart__focus');
    const hit = container.querySelector('.chart__hit');
    const hide = () => {
      tip.hide();
      cross.setAttribute('visibility', 'hidden');
      focus.setAttribute('visibility', 'hidden');
    };
    hit.addEventListener('pointermove', (event) => {
      const bounds = container.querySelector('svg').getBoundingClientRect();
      const px = event.clientX - bounds.left;
      const py = event.clientY - bounds.top;
      // Snap to the nearest point: the reader aims at a date, never at a 2px line.
      let nearest = null;
      let distance = Infinity;
      for (const point of all) {
        const d = Math.abs(x(point.time) - px) + Math.abs(y(point.value) - py) * 0.35;
        if (d < distance) {
          distance = d;
          nearest = point;
        }
      }
      if (!nearest) return;
      const cx = x(nearest.time);
      const cy = y(nearest.value);
      cross.setAttribute('x1', cx);
      cross.setAttribute('x2', cx);
      cross.setAttribute('visibility', 'visible');
      focus.setAttribute('cx', cx);
      focus.setAttribute('cy', cy);
      focus.setAttribute('r', dotRadius(nearest.max) + 2);
      focus.setAttribute('visibility', 'visible');
      tip.show(
        cx,
        cy,
        `<strong>${esc(scoreText(nearest))}</strong><br>` +
          `<span class="chart-tip__key" style="background:var(--series-${nearest.series.slot})"></span>${esc(nearest.series.name)}<br>` +
          `${nearest.title ? `${esc(nearest.title)}<br>` : ''}${esc(fmtDate(nearest.t))}`,
      );
    });
    hit.addEventListener('pointerleave', hide);
  });
}

/**
 * Stacked column chart of counts: one column per period, one segment per series, bottom first.
 * @param {HTMLElement} container
 * @param {{ data: {label: string, detail?: string, values: number[]}[], series: {name: string, slot: number}[],
 *   unit: string, height?: number, tableLabel?: string }} options
 */
export function stackedColumnChart(container, { data, series, unit, height = 190, tableLabel = 'Period' }) {
  container.classList.add('chart');
  const total = (d) => d.values.reduce((sum, value) => sum + value, 0);
  return responsive(container, (width) => {
    const plotW = width - MARGIN.left - MARGIN.right;
    const plotH = height - MARGIN.top - MARGIN.bottom;
    const { top, ticks } = niceScale(Math.max(...data.map(total), 0));
    const y = (value) => MARGIN.top + plotH - (value / top) * plotH;
    const band = plotW / data.length;
    const barW = Math.min(24, band * 0.6);
    const labelEvery = band < 44 ? 2 : 1;
    const baseline = MARGIN.top + plotH;
    const lastIndex = data.length - 1;

    const grid = ticks
      .map(
        (tick) =>
          `<line x1="${MARGIN.left}" x2="${width - MARGIN.right}" y1="${y(tick)}" y2="${y(tick)}" stroke="${tick === 0 ? 'var(--axis)' : 'var(--grid)'}" stroke-width="1"/>` +
          `<text class="tick-num" x="${MARGIN.left - 8}" y="${y(tick) + 4}" text-anchor="end">${tick}</text>`,
      )
      .join('');

    const columns = data
      .map((d, i) => {
        const x = MARGIN.left + band * i + (band - barW) / 2;
        let floor = 0;
        const shown = d.values.map((value, s) => ({ value, s })).filter(({ value }) => value > 0);
        const segments = shown
          .map(({ value, s }, k) => {
            const bottom = y(floor);
            floor += value;
            // A 2px surface gap between stacked segments; only the top segment is rounded.
            const segTop = y(floor) + (k < shown.length - 1 ? 1 : 0);
            const segBottom = bottom - (k > 0 ? 1 : 0);
            const r = k === shown.length - 1 ? Math.min(4, (segBottom - segTop) / 2) : 0;
            return `<path fill="var(--series-${series[s].slot})" style="pointer-events:none" d="M${x},${segBottom}V${segTop + r}Q${x},${segTop} ${x + r},${segTop}H${x + barW - r}Q${x + barW},${segTop} ${x + barW},${segTop + r}V${segBottom}Z"/>`;
          })
          .join('');
        const label = (lastIndex - i) % labelEvery === 0
          ? `<text x="${x + barW / 2}" y="${height - 8}" text-anchor="middle">${esc(d.label)}</text>` : '';
        const summary = series.map((s, k) => `${d.values[k]} ${s.name.toLowerCase()}`).join(', ');
        return `<rect class="chart__hit" data-i="${i}" x="${MARGIN.left + band * i}" y="${MARGIN.top}" width="${band}" height="${plotH}" tabindex="0" role="img" aria-label="${esc(`${d.detail || d.label}: ${summary}`)}"/>` +
          segments + label;
      })
      .join('');

    const legend = `<div class="legend">${series.map((s) => `<span class="legend__item"><span class="legend__key" style="background:var(--series-${s.slot})"></span>${esc(s.name)}</span>`).join('')}</div>`;
    container.innerHTML =
      `<svg class="chart__svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="group" aria-label="${esc(`${unit} by ${tableLabel.toLowerCase()}`)}">${grid}${columns}</svg>` +
      legend +
      tableTwin([{ label: tableLabel }, ...series.map((s) => ({ label: s.name, num: true }))], data.map((d) => [d.detail || d.label, ...d.values]));

    const tip = tooltipFor(container);
    for (const hit of container.querySelectorAll('.chart__hit')) {
      const d = data[Number(hit.dataset.i)];
      const show = () => {
        const x = Number(hit.getAttribute('x')) + band / 2;
        const rows = series.map((s, k) => `<span class="chart-tip__key" style="background:var(--series-${s.slot})"></span>${d.values[k]} ${esc(s.name.toLowerCase())}`).join('<br>');
        tip.show(x, y(total(d)), `<strong>${total(d)}</strong> ${esc(unit)}<br>${rows}<br>${esc(d.detail || d.label)}`);
      };
      hit.addEventListener('pointerenter', show);
      hit.addEventListener('focus', show);
      hit.addEventListener('pointerleave', tip.hide);
      hit.addEventListener('blur', tip.hide);
    }
  });
}

/**
 * Forgetting-curve sawtooth: predicted recall decays, steps up at each review, and each
 * superseded curve continues in grey as if that review had not happened. Values are 0 to 1.
 * Everything after `now` is drawn as a dotted prediction.
 * @param {HTMLElement} container
 * @param {{ from: number, to: number, now: number, solid: {t: number, value: number}[][], projection: {t: number, value: number}[],
 *   ghosts?: {t: number, value: number}[][], jumps?: {t: number, from: number, to: number}[],
 *   reviews?: {t: number, rating: string|null, first?: boolean}[], reference?: {value: number, label: string},
 *   label: string, height?: number }} options
 */
export function sawtoothChart(container, { from, to, now, solid, projection, ghosts = [], jumps = [], reviews = [], reference, label, height = 260 }) {
  container.classList.add('chart');
  const values = [...solid.flat(), ...projection].map((p) => p.value);
  if (reference) values.push(reference.value / 100);
  const low = Math.min(...values);
  const yMin = Math.max(0, Math.min(0.6, Math.floor((low - 0.02) * 10) / 10));
  const ticks = [];
  for (let tick = 1; tick >= yMin - 1e-9; tick -= yMin >= 0.5 ? 0.1 : 0.2) ticks.push(Math.round(tick * 100) / 100);
  const fullDay = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
  // Days only: retries minutes apart are not shown as separate times.
  const stamp = new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
  const top = 34;
  const margin = { ...MARGIN, top, left: 40 };

  return responsive(container, (width) => {
    const plotW = width - margin.left - margin.right - 8;
    const plotH = height - margin.top - margin.bottom;
    const x = (t) => margin.left + ((t - from) / (to - from)) * plotW;
    const y = (value) => margin.top + plotH - ((Math.max(yMin, Math.min(1, value)) - yMin) / (1 - yMin)) * plotH;
    const line = (points) => points.length > 1 ? `M${points.map((p) => `${x(p.t).toFixed(1)},${y(p.value).toFixed(1)}`).join('L')}` : '';
    const clipId = `saw-${Math.random().toString(36).slice(2)}`;

    const grid = ticks
      .map((tick) => `<line x1="${margin.left}" x2="${width - margin.right}" y1="${y(tick)}" y2="${y(tick)}" stroke="${tick === yMin ? 'var(--axis)' : 'var(--grid)'}" stroke-width="1"/>` +
        `<text class="tick-num" x="${margin.left - 8}" y="${y(tick) + 4}" text-anchor="end">${Math.round(tick * 100)}%</text>`)
      .join('');
    // Date ticks: about one every 90px, on whole days.
    const span = to - from;
    const every = Math.max(1, Math.ceil((span / 86_400_000) / Math.max(3, Math.floor(plotW / 80))));
    const first = new Date(from);
    first.setHours(0, 0, 0, 0);
    if (first.getTime() < from) first.setDate(first.getDate() + 1);
    let dateTicks = '';
    for (let day = new Date(first); day.getTime() <= to; day.setDate(day.getDate() + every)) {
      const t = day.getTime();
      if (t < from || x(t) > width - margin.right - 18) continue;
      dateTicks += `<line x1="${x(t)}" x2="${x(t)}" y1="${margin.top}" y2="${margin.top + plotH}" stroke="var(--grid)" stroke-width="1"/>` +
        `<text x="${x(t)}" y="${height - 8}" text-anchor="middle">${esc(fullDay.format(day))}</text>`;
    }
    const nowLine = `<line x1="${x(now)}" x2="${x(now)}" y1="${margin.top}" y2="${margin.top + plotH}" stroke="var(--ink-3, var(--axis))" stroke-width="1"/>` +
      `<text class="direct-label" x="${x(now) + 4}" y="${margin.top + plotH - 6}" text-anchor="start">Now</text>`;
    const ref = reference
      ? `<line x1="${margin.left}" x2="${width - margin.right}" y1="${y(reference.value / 100)}" y2="${y(reference.value / 100)}" stroke="var(--ink-3, var(--axis))" stroke-width="1" stroke-dasharray="2 4"/>` +
        `<text class="direct-label" x="${width - margin.right}" y="${y(reference.value / 100) + 14}" text-anchor="end">${esc(reference.label)}</text>`
      : '';
    const ghostPaths = ghosts.map((points) => `<path d="${line(points)}" fill="none" stroke="var(--line-strong)" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>`).join('');
    const jumpPaths = jumps.map((jump) => `<line x1="${x(jump.t)}" x2="${x(jump.t)}" y1="${y(jump.from)}" y2="${y(jump.to)}" stroke="var(--series-1)" stroke-width="2" stroke-dasharray="3 3"/>`).join('');
    const solidPaths = solid.map((points) => `<path d="${line(points)}" fill="none" stroke="var(--series-1)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`).join('');
    const projectionPath = `<path d="${line(projection)}" fill="none" stroke="var(--series-1)" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>`;
    // Review markers above the plot: filled for full marks, hollow for a miss. Only a few are labelled.
    const shown = reviews.filter((review) => review.t >= from && review.t <= to);
    const labelled = shown.length <= 6;
    let lastLabelX = -Infinity;
    const markers = shown.map((review, index) => {
      const cx = x(review.t);
      const good = review.rating === 'Good' || review.rating === 'Easy';
      const fill = review.rating == null ? 'var(--line-strong)' : good ? 'var(--series-2)' : 'var(--surface)';
      const arrow = `<line x1="${cx}" x2="${cx}" y1="${top - 12}" y2="${margin.top - 2}" stroke="var(--series-2)" stroke-width="1.5"/>` +
        `<path d="M${cx - 5},${top - 14}L${cx + 5},${top - 14}L${cx},${top - 6}Z" fill="${fill}" stroke="var(--series-2)" stroke-width="1.5"/>`;
      let text = '';
      const name = review.first ? 'First review' : good ? 'Reviewed' : review.rating ? 'Missed' : 'Last review';
      const label = review.count > 1 ? `${name} (${review.count} tries)` : name;
      if ((labelled || index === 0 || index === shown.length - 1) && cx - lastLabelX > 96) {
        text = `<text class="direct-label" x="${Math.min(Math.max(cx, margin.left + 40), width - margin.right - 40)}" y="${top - 20}" text-anchor="middle">${esc(label)}</text>`;
        lastLabelX = cx;
      }
      return arrow + text;
    }).join('');

    const all = [...solid.flat(), ...projection].sort((a, b) => a.t - b.t);
    container.innerHTML =
      `<svg class="chart__svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${esc(label)}">` +
      `<defs><clipPath id="${clipId}"><rect x="${margin.left}" y="${margin.top - 1}" width="${plotW + 2}" height="${plotH + 2}"/></clipPath></defs>` +
      `${grid}${dateTicks}${ref}${nowLine}<g clip-path="url(#${clipId})">${ghostPaths}${jumpPaths}${solidPaths}${projectionPath}</g>${markers}` +
      `<line class="chart__cross" y1="${margin.top}" y2="${margin.top + plotH}" stroke="var(--axis)" stroke-width="1" visibility="hidden"/>` +
      `<circle class="chart__focus" r="5" fill="var(--surface)" stroke="var(--ink)" stroke-width="2" visibility="hidden"/>` +
      `<rect class="chart__hit" x="${margin.left}" y="${margin.top}" width="${plotW}" height="${plotH}"/></svg>` +
      `<div class="legend"><span class="legend__item"><span class="legend__key" style="background:var(--series-1)"></span>Predicted recall</span>` +
      (ghosts.length ? `<span class="legend__item"><span class="legend__key" style="background:var(--line-strong);opacity:.55"></span>Without that review</span>` : '') +
      `<span class="legend__item"><span class="legend__key legend__key--dotted" style="color:var(--series-1)"></span>Ahead: prediction</span></div>` +
      tableTwin([{ label: 'When' }, { label: 'Event' }, { label: 'Predicted recall', num: true }], [
        ...jumps.map((jump) => [stamp.format(jump.t), 'Review: before → after', `${Math.round(jump.from * 100)}% → ${Math.round(jump.to * 100)}%`]),
        [stamp.format(now), 'Now', `${Math.round(projection[0].value * 100)}%`],
        [stamp.format(to), 'If no reviews until then', `${Math.round(projection[projection.length - 1].value * 100)}%`],
      ]);

    const tip = tooltipFor(container);
    const cross = container.querySelector('.chart__cross');
    const focus = container.querySelector('.chart__focus');
    const hit = container.querySelector('.chart__hit');
    hit.addEventListener('pointermove', (event) => {
      const bounds = container.querySelector('svg').getBoundingClientRect();
      const t = from + ((event.clientX - bounds.left - margin.left) / plotW) * (to - from);
      let nearest = all[0];
      for (const point of all) if (Math.abs(point.t - t) < Math.abs(nearest.t - t)) nearest = point;
      const cx = x(nearest.t);
      const cy = y(nearest.value);
      cross.setAttribute('x1', cx);
      cross.setAttribute('x2', cx);
      cross.setAttribute('visibility', 'visible');
      focus.setAttribute('cx', cx);
      focus.setAttribute('cy', cy);
      focus.setAttribute('visibility', 'visible');
      tip.show(cx, cy, `<strong>${Math.round(nearest.value * 100)}%</strong>${nearest.t > now ? ' predicted' : ''}<br>${esc(stamp.format(nearest.t))}`);
    });
    hit.addEventListener('pointerleave', () => {
      tip.hide();
      cross.setAttribute('visibility', 'hidden');
      focus.setAttribute('visibility', 'hidden');
    });
  });
}
