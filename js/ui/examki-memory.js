// Examki home: "How well you remember it", for the subject tab in view (or all subjects).
// Every number comes from js/examki/memory.js: the FSRS state the server stores for each review
// card, or the pupil's real review results. Predictions are labelled as predictions.

import { $, html } from '../core/dom.js';
import { plural } from '../core/utils.js';
import { daysUntilBelow, subjectMemory } from '../examki/memory.js?v=memory-5';
import { sawtoothChart, stackedColumnChart } from './charts.js?v=memory-5';
import { scStyle } from './subject-colours.js';
import { subjectName } from './ui.js';

const weekFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
const pct = (value) => `${Math.round(value * 100)}%`;

/** One entry per subject plus one for all subjects (subjectId null), each with its memory summary. */
export function memoryModel({ subjects, cards, reviews, now }) {
  const entries = subjects.filter(({ bundle }) => bundle?.subject)
    .map(({ subjectId, bundle }) => ({ subject: bundle.subject, memory: subjectMemory({ cards, reviews, subjectId, now }) }));
  return [{ subject: null, memory: subjectMemory({ cards, reviews, subjectId: null, now }) }, ...entries];
}

// The caption under the sawtooth says exactly what is drawn.
function sawNote(memory, view, retention, below) {
  const ahead = below == null ? `On average it stays above your ${retention}% target for the next 30 days without reviews.`
    : below === 0 ? `On average it is already below your ${retention}% target, so reviews are due.`
      : `On average it drops below your ${retention}% target in about ${plural(below, 'day')} without reviews.`;
  const entry = view ? memory.history.questions.find((question) => question.questionId === view) : null;
  if (entry) {
    const partial = entry.sawtooth?.complete ? '' : ' Its earlier reviews are outside the last 120 days, so only the latest one is drawn.';
    return `One question. The blue line is the scheduler’s predicted chance of full marks without help. It decays between reviews and goes back up to 100% after full marks without help. A miss never lifts it: the line keeps falling until you get the question right. Grey lines show where it would have gone without that review. The dotted part ahead is a prediction if you stop reviewing. Retries on the same day share one marker.${partial}`;
  }
  const partial = memory.history.average?.complete ? '' : ' Some questions’ earlier reviews are outside the last 120 days, so they start at their latest review.';
  return `The average of the ${plural(memory.trackedCards, 'question')} you have got fully right at least once ${memory.subjectId ? 'in this subject' : 'across your subjects'}, each counted from the first time you did. Full marks lift the line; a miss never does. It is the scheduler’s prediction, not a measurement, and the dotted part ahead assumes no more reviews. ${ahead}${partial} Pick one question to see its own curve.`;
}

function stat(value, label) {
  return html`<div class="examki-memory__stat"><dt>${label}</dt><dd>${value}</dd></div>`;
}

// Before any review there is nothing to measure: empty axes and a prompt, no zeros.
function emptyBody(memory, name) {
  const waiting = memory.reviewedCards
    ? `None of your ${plural(memory.reviewedCards, 'reviewed question')}${name ? ` in ${name}` : ''} has had full marks without help yet. The curve starts the first time you get one fully right.`
    : memory.cards
    ? `${plural(memory.cards, 'question')} ${memory.cards === 1 ? 'is' : 'are'} waiting for a first review${name ? ` in ${name}` : ''}.`
    : `Drop marks on a past-paper question${name ? ` in ${name}` : ''} and it joins your reviews.`;
  return html`
    <div class="examki-memory__block examki-memory__block--first">
      <h3 class="examki-memory__title">Your memory over time</h3>
      <div class="examki-memory__chart examki-memory__chart--saw" data-memory-curve data-empty-chart></div>
      <p class="small muted">${waiting}${memory.reviewedCards ? '' : ' After each review this shows how likely you are to still get full marks, day by day.'}</p>
    </div>`;
}

function body(entry, retention, view = null, labelOf = (id) => id) {
  const { memory, subject } = entry;
  const name = subject ? subjectName(subject) : '';
  if (!memory.trackedCards) return emptyBody(memory, name);
  const passed = memory.weekly.reduce((total, week) => total + week.good, 0);
  const done = passed + memory.weekly.reduce((total, week) => total + week.again, 0);
  const target = retention / 100;
  const below = memory.curve.length ? daysUntilBelow(memory.curve, target) : null;
  const strong = memory.bands.slice(2).reduce((total, band) => total + band.count, 0);
  const maxBand = Math.max(1, ...memory.bands.map((band) => band.count));

  return html`
    <div class="examki-memory__headline">
      <p class="examki-memory__big">${pct(memory.recallNow)}</p>
      <p class="small">Predicted chance of full marks today, on average, across the ${plural(memory.trackedCards, 'question')}${name ? ` in ${name}` : ''} you have got fully right at least once.</p>
    </div>
    <dl class="examki-memory__stats">
      ${stat(String(memory.cards), memory.cards === 1 ? 'Question in your reviews' : 'Questions in your reviews')}
      ${stat(String(strong), 'Sticking for a week or more')}
      ${stat(done ? `${passed} of ${done}` : '0', 'First tries passed, last 8 weeks')}
    </dl>

    <div class="examki-memory__block">
      <div class="examki-memory__title-row">
        <h3 class="examki-memory__title">Your memory over time</h3>
        ${memory.history.questions.length > 1 ? html`<label class="examki-memory__pick small"><span class="sr-only">Show</span>
          <select class="select" data-memory-question>
            <option value="" ${view ? '' : 'selected'}>Average of ${plural(memory.history.questions.length, 'question')}</option>
            ${memory.history.questions.map((entry) => html`<option value="${entry.questionId}" ${view === entry.questionId ? 'selected' : ''}>${labelOf(entry.questionId)}${entry.reviews ? ` (${plural(entry.reviews, 'review')})` : ''}</option>`)}
          </select></label>` : ''}
      </div>
      <div class="examki-memory__chart examki-memory__chart--saw" data-memory-curve></div>
      <p class="small muted">${sawNote(memory, view, retention, below)}</p>
    </div>

    <div class="examki-memory__block">
      <h3 class="examki-memory__title">How long your questions stick</h3>
      <p class="small muted">Days until your chance of full marks on a question is expected to drop to 90%. It grows each time you get full marks without help.</p>
      <ul class="examki-memory__bands">${memory.bands.map((band) => html`<li>
        <span class="examki-memory__band-label">${band.label}</span>
        <span class="examki-memory__band-track" aria-hidden="true"><span class="examki-memory__band-fill" data-band="${band.id}" style="width:${((band.count / maxBand) * 100).toFixed(1)}%"></span></span>
        <span class="examki-memory__band-count">${band.count}</span>
      </li>`)}</ul>
    </div>

    <div class="examki-memory__block">
      <h3 class="examki-memory__title">Your reviews each week</h3>
      ${done ? html`<div class="examki-memory__chart" data-memory-weekly></div>
        <p class="small muted">Real results from your reviews${name ? ` in ${name}` : ''}. Only your first try at a question each day counts; full marks without help count as passed.</p>`
        : html`<p class="small muted">No reviews in the last 8 weeks yet.</p>`}
    </div>`;
}

/** The section's markup for one subject id, or null for all subjects. The page's subject tabs choose it. */
export function memorySection(entries, selected, retention, { view = null, labelOf } = {}) {
  const entry = entries.find(({ memory }) => memory.subjectId === selected) || entries[0];
  if (!entry) return '';
  return html`<section class="card examki-memory" aria-labelledby="examki-memory-title" ${entry.subject ? html`style="${scStyle(entry.subject)}"` : ''} data-memory>
    <div class="examki-memory__head">
      <h2 id="examki-memory-title" class="card__title">How well you remember it</h2>
      <p class="small muted">${entry.subject ? subjectName(entry.subject) : 'All subjects'} · from the questions you dropped marks on and then reviewed.</p>
    </div>
    <div data-memory-body>${body(entry, retention, view, labelOf)}</div>
  </section>`;
}

/** Draws the charts inside a rendered section. `view` is a question id, or null for the subject average. Returns a cleanup function. */
export function drawMemoryCharts(root, entries, selected, retention, view = null) {
  const entry = entries.find(({ memory }) => memory.subjectId === selected) || entries[0];
  const stops = [];
  if (!entry) return () => {};
  const curve = $('[data-memory-curve]', root);
  const history = entry.memory.history;
  if (curve && !history) {
    const now = Date.now();
    stops.push(sawtoothChart(curve, {
      from: now - 14 * 86_400_000, to: now + 30 * 86_400_000, now,
      reference: { value: retention, label: `Your target ${retention}%` },
      label: 'Predicted recall over time', emptyText: entry.memory.reviewedCards ? 'Your memory curve starts after your first full marks' : 'Your memory curve starts after your first review',
    }));
  }
  const chosen = view ? history?.questions.find((question) => question.questionId === view)?.sawtooth : history?.average;
  if (curve && chosen) {
    stops.push(sawtoothChart(curve, {
      ...chosen, from: history.from, to: history.to, now: history.now,
      reference: { value: retention, label: `Your target ${retention}%` },
      label: view ? 'Predicted recall of one question over time' : 'Average predicted recall over time',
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

/** The question picker switches the section in place. The callback re-renders it. */
export function bindMemoryPicker(root, onView) {
  $('[data-memory-question]', root)?.addEventListener('change', (event) => onView(event.target.value || null));
}
