// Examki home: "How well you remember it", one subject at a time.
// Every number comes from js/examki/memory.js: the FSRS state the server stores for each review
// card, or the pupil's real review results. Predictions are labelled as predictions.

import { $, $$, html } from '../core/dom.js';
import { plural } from '../core/utils.js';
import { daysUntilBelow, subjectMemory } from '../examki/memory.js?v=memory-6-nextday-1';
import { sawtoothChart, stackedColumnChart } from './charts.js?v=memory-3';
import { scStyle } from './subject-colours.js';
import { subjectName } from './ui.js';

const weekFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
const pct = (value) => `${Math.round(value * 100)}%`;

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

// The caption under the sawtooth says exactly what is drawn.
function sawNote(memory, view, retention, below) {
  const ahead = below == null ? `On average it stays above your ${retention}% target for the next 30 days without reviews.`
    : below === 0 ? `On average it is already below your ${retention}% target, so reviews are due.`
      : `On average it drops below your ${retention}% target in about ${plural(below, 'day')} without reviews.`;
  const entry = view ? memory.history.questions.find((question) => question.questionId === view) : null;
  if (entry) {
    const partial = entry.sawtooth?.complete ? '' : ' Its earlier reviews are outside the last 120 days, so only the latest one is drawn.';
    return `One question. The blue line is the scheduler’s predicted chance of full marks without help. After full marks without help it starts again at 100% and decays. After a miss it drops to 0% and stays there until you next get full marks without help. Grey lines show where it would have gone without that review. The dotted part ahead is a prediction if you stop reviewing. Retries on the same day share one marker, which shows that day’s first result.${partial}`;
  }
  const partial = memory.history.average?.complete ? '' : ' Some questions’ earlier reviews are outside the last 120 days, so they start at their latest review.';
  return `The average of your ${plural(memory.reviewedCards, 'reviewed question')} in this subject, each counted from its first review. A review with full marks lifts the line and a miss lowers it. It is the scheduler’s prediction, not a measurement, and the dotted part ahead assumes no more reviews. ${ahead}${partial} Pick one question to see its own curve.`;
}

function stat(value, label) {
  return html`<div class="examki-memory__stat"><dt>${label}</dt><dd>${value}</dd></div>`;
}

function body(entry, retention, view = null, labelOf = (id) => id) {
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
      <div class="examki-memory__title-row">
        <h3 class="examki-memory__title">Your memory over time</h3>
        ${memory.history && memory.history.questions.length > 1 ? html`<label class="examki-memory__pick small"><span class="sr-only">Show</span>
          <select class="select" data-memory-question>
            <option value="" ${view ? '' : 'selected'}>Average of ${plural(memory.history.questions.length, 'reviewed question')}</option>
            ${memory.history.questions.map((entry) => html`<option value="${entry.questionId}" ${view === entry.questionId ? 'selected' : ''}>${labelOf(entry.questionId)}${entry.reviews ? ` (${plural(entry.reviews, 'review')})` : ''}</option>`)}
          </select></label>` : ''}
      </div>
      ${memory.history ? html`<div class="examki-memory__chart examki-memory__chart--saw" data-memory-curve></div>
        <p class="small muted">${sawNote(memory, view, retention, below)}</p>`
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
        <p class="small muted">Real results from your ${name} reviews. Full marks without help count as passed. Only your first try at a question each day counts, not the quick retry after reading the mark scheme.</p>`
        : html`<p class="small muted">No ${name} reviews in the last 8 weeks yet.</p>`}
    </div>`;
}

/** The section's markup. `selected` is a subject id from `entries`. `fixed` hides the subject picker, for a page already about one subject. */
export function memorySection(entries, selected, retention, { fixed = false, view = null, labelOf } = {}) {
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

/** Subject buttons and the question picker switch the section in place. Each callback re-renders it. */
export function bindMemoryTabs(root, onSelect, onView = () => {}) {
  for (const button of $$('[data-memory-subject]', root)) {
    button.addEventListener('click', () => onSelect(button.dataset.memorySubject));
  }
  $('[data-memory-question]', root)?.addEventListener('change', (event) => onView(event.target.value || null));
}
