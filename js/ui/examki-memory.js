// Examki home: "How well you remember it", one subject at a time.
// Every number comes from js/examki/memory.js: the FSRS state the server stores for each review
// card, or the pupil's real review results. Predictions are labelled as predictions.

import { $, $$, html } from '../core/dom.js';
import { plural } from '../core/utils.js';
import { daysUntilBelow, subjectMemory } from '../examki/memory.js';
import { curveChart, stackedColumnChart } from './charts.js?v=memory-1';
import { scStyle } from './subject-colours.js';
import { subjectName } from './ui.js';

const weekFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
const dayFormat = new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
const pct = (value) => `${Math.round(value * 100)}%`;
const DAY_MS = 86_400_000;

/** Subjects in display order, each with its memory summary. */
export function memoryModel({ subjects, cards, reviews, now }) {
  return subjects.filter(({ bundle }) => bundle?.subject)
    .map(({ subjectId, bundle }) => ({ subject: bundle.subject, memory: subjectMemory({ cards, reviews, subjectId, now }) }))
    .sort((a, b) => subjectName(a.subject).localeCompare(subjectName(b.subject)));
}

/** The subject to show first: the one asked for, else the one with the most reviewed cards. */
export function defaultMemorySubject(entries, asked = null) {
  if (asked && entries.some(({ memory }) => memory.subjectId === asked)) return asked;
  const best = [...entries].sort((a, b) => b.memory.reviewedCards - a.memory.reviewedCards || b.memory.cards - a.memory.cards)[0];
  return best?.memory.subjectId ?? null;
}

function stat(value, label) {
  return html`<div class="examki-memory__stat"><dt>${label}</dt><dd>${value}</dd></div>`;
}

function body(entry, retention) {
  const { memory, subject } = entry;
  const name = subjectName(subject);
  if (!memory.cards) {
    return html`<p class="small muted">No ${name} questions in your review deck yet. A question joins it when you drop marks on it in a past-paper attempt, and this page then shows how well you are holding on to it.</p>`;
  }
  const passed = memory.weekly.reduce((total, week) => total + week.good, 0);
  const done = passed + memory.weekly.reduce((total, week) => total + week.again, 0);
  const target = retention / 100;
  const below = memory.curve.length ? daysUntilBelow(memory.curve, target) : null;
  const strong = memory.bands.slice(2).reduce((total, band) => total + band.count, 0);
  const maxBand = Math.max(1, ...memory.bands.map((band) => band.count));

  return html`
    <dl class="examki-memory__stats">
      ${memory.recallNow == null ? stat('Not yet', 'Predicted recall today') : stat(pct(memory.recallNow), 'Predicted recall today')}
      ${stat(String(memory.cards), memory.cards === 1 ? 'Question in your deck' : 'Questions in your deck')}
      ${stat(String(strong), 'Memory lasts a week or more')}
      ${stat(done ? `${passed} of ${done}` : '0', 'Reviews passed, last 8 weeks')}
    </dl>

    <div class="examki-memory__block">
      <h3 class="examki-memory__title">Predicted recall over the next 30 days</h3>
      ${memory.curve.length ? html`<div class="examki-memory__chart" data-memory-curve></div>
        <p class="small muted">This is the scheduler’s prediction, not a measurement: the average chance of full marks without help on the
          ${plural(memory.reviewedCards, 'reviewed question')} if you did no reviews at all. Each review resets that question’s curve.
          ${below == null ? `It stays above your ${retention}% target for the whole 30 days.`
            : below === 0 ? `It is already below your ${retention}% target, so reviews are due.`
              : `It drops below your ${retention}% target in about ${plural(below, 'day')}.`}</p>`
        : html`<p class="small muted">Review a question once and the scheduler can start predicting how fast you forget it.</p>`}
    </div>

    <div class="examki-memory__block">
      <h3 class="examki-memory__title">How long your memory lasts</h3>
      <p class="small muted">Memory strength (FSRS stability) is how many days the scheduler expects before your chance of full marks on a question falls to 90%. It grows each time you get full marks without help.</p>
      <ul class="examki-memory__bands">${memory.bands.map((band) => html`<li>
        <span class="examki-memory__band-label">${band.label}</span>
        <span class="examki-memory__band-track" aria-hidden="true"><span class="examki-memory__band-fill" data-band="${band.id}" style="width:${((band.count / maxBand) * 100).toFixed(1)}%"></span></span>
        <span class="examki-memory__band-count">${band.count}</span>
      </li>`)}</ul>
    </div>

    <div class="examki-memory__block">
      <h3 class="examki-memory__title">Your reviews each week</h3>
      ${done ? html`<div class="examki-memory__chart" data-memory-weekly></div>
        <p class="small muted">Real results from your ${name} reviews. Full marks without help count as passed.</p>`
        : html`<p class="small muted">No ${name} reviews in the last 8 weeks yet.</p>`}
    </div>`;
}

/** The section's markup. `selected` is a subject id from `entries`. `fixed` hides the subject picker, for a page already about one subject. */
export function memorySection(entries, selected, retention, { fixed = false } = {}) {
  if (!entries.length || !entries.some(({ memory }) => memory.cards)) return '';
  const entry = entries.find(({ memory }) => memory.subjectId === selected) || entries[0];
  return html`<section class="card examki-memory" aria-labelledby="examki-memory-title" style="${scStyle(entry.subject)}" data-memory>
    <div class="examki-memory__head">
      <h2 id="examki-memory-title" class="card__title">How well you remember it</h2>
      <p class="small muted">From the questions you dropped marks on and then reviewed.</p>
    </div>
    ${entries.length > 1 && !fixed ? html`<div class="examki-memory__tabs" role="group" aria-label="Choose a subject">${entries.map(({ subject, memory }) => html`
      <button type="button" class="examki-memory__tab" style="${scStyle(subject)}" data-memory-subject="${memory.subjectId}"
        aria-pressed="${memory.subjectId === entry.memory.subjectId ? 'true' : 'false'}">${subjectName(subject)}</button>`)}</div>` : ''}
    <div data-memory-body>${body(entry, retention)}</div>
  </section>`;
}

/** Draws the charts inside a rendered section. Returns a cleanup function. */
export function drawMemoryCharts(root, entries, selected, retention, now = Date.now()) {
  const entry = entries.find(({ memory }) => memory.subjectId === selected) || entries[0];
  const stops = [];
  if (!entry) return () => {};
  const curve = $('[data-memory-curve]', root);
  if (curve) {
    stops.push(curveChart(curve, {
      label: 'Predicted recall',
      reference: { value: retention, label: `Your target ${retention}%` },
      points: entry.memory.curve.map(({ day, recall }) => ({ day, value: recall * 100, detail: dayFormat.format(new Date(now + day * DAY_MS)) })),
    }));
  }
  const weekly = $('[data-memory-weekly]', root);
  if (weekly) {
    stops.push(stackedColumnChart(weekly, {
      unit: 'reviews', tableLabel: 'Week',
      series: [{ name: 'Passed', slot: 3 }, { name: 'Not yet', slot: 7 }],
      data: entry.memory.weekly.map((week) => ({
        label: weekFormat.format(week.start), detail: `Week of ${weekFormat.format(week.start)}`, values: [week.good, week.again],
      })),
    }));
  }
  return () => stops.forEach((stop) => stop());
}

/** Subject buttons switch the section in place. `onSelect` re-renders it. */
export function bindMemoryTabs(root, onSelect) {
  for (const button of $$('[data-memory-subject]', root)) {
    button.addEventListener('click', () => onSelect(button.dataset.memorySubject));
  }
}
