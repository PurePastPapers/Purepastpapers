// The 100% page: progress towards answering every official past paper question a student
// can practise, then getting every one to full marks, by subject, topic and spec point,
// with the daily pace that finishes by the student's own dates. The counting rules are in
// js/engine/completion.js. Early access only until FEATURES.completion is switched on.

import { isEnabled } from '../../config/phases.js';
import { $, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { fmtDate, fmtDayMonth, plural, startOfWeek } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { examkiAccess } from '../../data/examki.js';
import { specIndex } from '../../data/content-repository.js';
import { currentStreak } from '../../engine/analytics.js';
import {
  completionText, completionUnits, dayKey, nextMilestone, pace, parseDay, progressEvents, questionStates,
  resolveTargets, roadPlan, share, subjectCompletion, sumCounts, defaultMockDate, yearTwelveUnits,
} from '../../engine/completion.js?v=complete-3';
import { leagueView } from '../../engine/coin-league.js?v=league-5';
import { leagueCard, mountLeague } from './complete-league.js?v=league-5';
import { savedTier, specForTier } from '../../engine/tiers.js';
import { doodle } from '../doodles.js';
import { icon } from '../icons.js';
import { loadStudent, questionAvailability } from '../student.js';
import { emptyState, groupDot, pageHead, subjectName, toast } from '../ui.js';

const SORT_KEY = 'ppp:complete-sort';
const ROAD_KEY = 'ppp:complete-road';
const MODE_KEY = 'ppp:complete-mode';
const TAB_KEY = 'ppp:complete-tab';
const WEEKDAY = new Intl.DateTimeFormat('en-GB', { weekday: 'short' });
const count = (value) => Math.round(value).toLocaleString('en-GB');
const dateOfDay = (day) => parseDay(dayKey(day));

function savedMode() {
  try { return localStorage.getItem(MODE_KEY) === 'y12' ? 'y12' : 'all'; } catch { return 'all'; }
}

function savedRoad() {
  try { return localStorage.getItem(ROAD_KEY) || 'all'; } catch { return 'all'; }
}

/** Positions on the chart run in days from the start of the first day of work, so a day's
 * count sits at the end of that day. The zoom window is a range of positions; the closest
 * zoom shows a week, the widest the whole road. */
const ROAD_MIN_DAYS = 7;
const roadSpan = (plan) => Math.max(1, plan.end - plan.start + 1);
function clampView(plan, from, to) {
  const span = roadSpan(plan);
  const width = Math.min(span, Math.max(Math.min(span, ROAD_MIN_DAYS), to - from));
  const start = Math.min(span - width, Math.max(0, from));
  return { from: start, to: start + width };
}
const niceStep = (range, ticks) => {
  const raw = range / ticks;
  const power = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10].map((m) => m * power).find((step) => step >= raw) ?? 10 * power;
};

/**
 * The Road to 100% chart: the straight plan line from the first day of work to the goal
 * date, what has been done each day, today, and the last week's pace carried a week forward.
 * Drawn at the container's width, so the text stays readable on a phone. Zoomed in, the
 * y axis fits the days on show and each day gets a dot with what was done that day.
 */
function roadSvg(plan, width, view) {
  const height = width < 520 ? 230 : 270;
  const margin = { top: 22, right: 14, bottom: 30, left: 46 };
  const plotW = Math.max(1, width - margin.left - margin.right);
  const plotH = height - margin.top - margin.bottom;
  const span = roadSpan(plan);
  const { from, to } = view ?? { from: 0, to: span };
  const zoomed = to - from < span - 0.01;
  const at = (day) => day - plan.start + 1; // end of that day
  const planAt = (position) => (plan.total * Math.min(span, Math.max(0, position))) / span;
  const actualPoints = [[0, 0], ...plan.points.map((p) => [at(p.day), p.done])];
  const actualAt = (position) => {
    for (let i = 1; i < actualPoints.length; i += 1) {
      const [x0, y0] = actualPoints[i - 1];
      const [x1, y1] = actualPoints[i];
      if (position <= x1) return y0 + ((y1 - y0) * (position - x0)) / ((x1 - x0) || 1);
    }
    return null; // after today
  };
  // y range: the whole road, or (zoomed) the plan and your line on show, padded so lines don't
  // touch the edges. The dotted projection is left out so it can't squash the days flat.
  let lo = 0;
  let hi = plan.total || 1;
  if (zoomed) {
    const values = [planAt(from), planAt(to)];
    for (const position of [from, to]) { const v = actualAt(position); if (v !== null) values.push(v); }
    for (const [px, py] of actualPoints) if (px >= from && px <= to) values.push(py);
    const min = Math.min(...values);
    const max = Math.max(...values);
    const pad = Math.max(2, (max - min) * 0.12);
    lo = Math.max(0, min - pad);
    hi = Math.min(plan.total || 1, max + pad * 2); // room above for the day counts
    if (hi - lo < 4) hi = lo + 4;
  }
  const x = (position) => margin.left + (plotW * (position - from)) / (to - from);
  const y = (done) => margin.top + plotH * (1 - (done - lo) / (hi - lo));
  const path = (points) => points.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)} ${py.toFixed(1)}`).join(' ');
  const inView = (position) => position >= from - 1e-6 && position <= to + 1e-6;
  const todayPos = at(plan.today);
  const dotX = x(todayPos);
  const dotY = y(plan.done);
  const todayLabelLeft = dotX > width - 70;

  // Gridlines: quarters of the road, or (zoomed) round question counts.
  const grid = zoomed
    ? (() => {
      const step = niceStep(hi - lo, 4);
      const lines = [];
      for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) lines.push({ value: v, label: count(v) });
      return lines;
    })()
    : [0, 25, 50, 75, 100].map((percent) => ({ value: (plan.total * percent) / 100, label: `${percent}%` }));

  // x labels: start, middle and goal date, or (zoomed) days spaced to fit.
  const days = to - from;
  let xLabels;
  if (zoomed) {
    const every = [1, 2, 3, 7, 14, 30].find((step) => (plotW / days) * step >= 56) ?? 30;
    xLabels = [];
    const first = Math.ceil(from);
    for (let position = first; position <= to; position += 1) {
      if ((position - first) % every === 0 && position >= 1) xLabels.push({ position, day: plan.start + position - 1 });
    }
  } else {
    const mid = plan.start + Math.round((span - 1) / 2);
    xLabels = [{ position: 0, day: plan.start, anchor: 'start' }];
    if (span > 20) xLabels.push({ position: at(mid), day: mid });
    xLabels.push({ position: span, day: plan.end, anchor: 'end' });
  }

  // Day dots when zoomed in far enough to tell days apart, with what was done that day.
  const showDots = zoomed && days <= 45;
  const showCounts = zoomed && plotW / days >= 26;
  const dayDots = showDots
    ? plan.points.map((point, index) => ({ ...point, position: at(point.day), that: point.done - (index ? plan.points[index - 1].done : 0) }))
      .filter((point) => inView(point.position) && point.day !== plan.today)
    : [];

  return html`<svg class="road-chart" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img"
      aria-label="${`Plan line from ${fmtDayMonth(dateOfDay(plan.start))} to ${fmtDayMonth(dateOfDay(plan.end))}. ${count(plan.done)} of ${count(plan.total)} done; the plan wanted ${count(plan.planned)} by now.${zoomed ? ` Zoomed in on ${fmtDayMonth(dateOfDay(plan.start + Math.max(0, Math.ceil(from) - 1)))} to ${fmtDayMonth(dateOfDay(plan.start + Math.floor(to) - 1))}.` : ''}`}">
    <defs><clipPath id="road-clip"><rect x="${margin.left}" y="${margin.top - 10}" width="${plotW}" height="${plotH + 20}"></rect></clipPath></defs>
    ${grid.map((line) => html`<line class="road-chart__grid" x1="${margin.left}" x2="${width - margin.right}" y1="${y(line.value)}" y2="${y(line.value)}"></line>
      <text class="road-chart__axis" x="${margin.left - 10}" y="${y(line.value) + 4}" text-anchor="end">${line.label}</text>`)}
    ${xLabels.map((label) => html`<text class="road-chart__axis" x="${x(label.position)}" y="${height - 8}" text-anchor="${label.anchor ?? 'middle'}">${fmtDayMonth(dateOfDay(label.day))}</text>`)}
    <g clip-path="url(#road-clip)">
      <path class="road-chart__plan" d="${path([[x(0), y(0)], [x(span), y(plan.total)]])}"></path>
      ${inView(todayPos) ? html`<line class="road-chart__today" x1="${dotX}" x2="${dotX}" y1="${margin.top}" y2="${margin.top + plotH + 6}"></line>` : ''}
      ${plan.projection.day > plan.today
        ? html`<path class="road-chart__projection" d="${path([[dotX, dotY], [x(at(plan.projection.day)), y(plan.projection.done)]])}"></path>`
        : ''}
      <path class="road-chart__actual" d="${path(actualPoints.map(([px, py]) => [x(px), y(py)]))}"></path>
      ${dayDots.map((point) => html`<circle class="road-chart__day" cx="${x(point.position)}" cy="${y(point.done)}" r="4"><title>${`${fmtDayMonth(dateOfDay(point.day))}: ${count(point.that)} done that day, ${count(point.done)} in total (plan: ${count(plan.planBy(point.day))})`}</title></circle>
        ${showCounts ? html`<text class="road-chart__count" x="${x(point.position)}" y="${y(point.done) - 10}" text-anchor="middle">+${count(point.that)}</text>` : ''}`)}
      ${inView(todayPos) ? html`<circle class="road-chart__dot" cx="${dotX}" cy="${dotY}" r="7"><title>${`Today: ${count(plan.doneToday)} done so far, ${count(plan.done)} in total`}</title></circle>
        ${showCounts ? html`<text class="road-chart__count" x="${dotX}" y="${dotY - 13}" text-anchor="middle">+${count(plan.doneToday)}</text>` : ''}` : ''}
    </g>
    ${inView(span) && !zoomed ? html`<text class="road-chart__note" x="${x(span) - 6}" y="${y(plan.total) - 8}" text-anchor="end">Plan line</text>` : ''}
    ${inView(todayPos) ? html`<text class="road-chart__today-label" x="${todayLabelLeft ? dotX - 8 : dotX + 8}" y="${zoomed ? margin.top + plotH - 6 : margin.top + 14}" text-anchor="${todayLabelLeft ? 'end' : 'start'}">Today</text>` : ''}
  </svg>`;
}
const pct = (part, total) => {
  const value = share(part, total);
  return value === null ? 'n/a' : `${Math.floor(value)}%`; // floor: 99.6% is not 100% yet
};
const fmtDay = (day) => fmtDate(parseDay(day));
const nodeLabel = (node) => [node.code, node.title].filter(Boolean).join(' ');

function savedSort() {
  try { return localStorage.getItem(SORT_KEY) === 'least' ? 'least' : 'course'; } catch { return 'course'; }
}

/** Answered-at-full, answered-below-full and waiting, stacked on one bar. */
function cbar(counts, label, size = '') {
  const part = (value) => Math.max(0, share(value, counts.total) || 0).toFixed(2);
  return html`<span class="cbar ${size ? `cbar--${size}` : ''}" role="img" aria-label="${label}">
    <span class="cbar__full" style="width:${part(counts.full)}%"></span><span class="cbar__lost" style="width:${part(counts.lost)}%"></span><span class="cbar__waiting" style="width:${part(counts.waiting)}%"></span>
  </span>`;
}

const barLabel = (name, counts) =>
  `${name}: ${counts.answered} of ${counts.total} answered, ${counts.full} at full marks${counts.waiting ? `, ${counts.waiting} waiting to be marked` : ''}`;

function paceBadge(p) {
  const [rag, iconName, text] = {
    done: ['green', 'checkCircle', 'Done'],
    on_track: ['green', 'checkCircle', 'On track'],
    behind: ['amber', 'alert', 'Behind'],
    no_pace: ['none', 'clock', 'No recent progress'],
    overdue: ['red', 'alert', 'Date passed'],
  }[p.status];
  return html`<span class="rag" data-rag="${rag}">${icon(iconName, { size: 15 })}<span>${text}</span></span>`;
}

// year=12 ticks Practice's "Year 12 / AS content" filter, for subjects that have one.
function practiceHref(subjectId, status, topic = null, year = null) {
  return links.practice({ subject: subjectId, topic, mode: 'individual', status, year });
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.append(area);
    area.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch { copied = false; }
    area.remove();
    return copied;
  }
}

export async function mount(element, context) {
  context.setTitle('100%');
  const crumbs = [{ label: 'Home', href: links.home() }, { label: '100%' }];
  setHtml(element, html`<p class="muted" role="status">Counting every question…</p>`);
  const [allowed, examkiAllowed] = await Promise.all([
    isEnabled('completion') || api.previewFeature?.('completion'),
    examkiAccess(),
  ]);
  if (!element.isConnected) return;
  if (!allowed && examkiAllowed) {
    context.navigate('/complete/examki', { replace: true });
    return;
  }
  if (!allowed) {
    setHtml(element, html`${pageHead({ title: '100%', crumbs })}
      ${emptyState({
        iconName: 'lock',
        title: '100% mode isn’t open yet',
        text: 'It’s being tried out with a few students first.',
        action: html`<a class="btn btn--primary" href="${links.hub()}">Go to the Data Hub</a>`,
      })}`);
    return;
  }

  const student = await loadStudent();
  if (!element.isConnected) return;
  const { progress, bundles } = student;
  let sort = savedSort();
  let roadScope = savedRoad();
  let mode = savedMode(); // 'all', or 'y12': Year 12 content only, towards the mock date
  let chartCleanup = null;
  // The coin league tab: only for accounts an administrator has invited (public.coin_league).
  let leagueData = null;
  let tab = (() => { try { return localStorage.getItem(TAB_KEY) === 'league' ? 'league' : 'road'; } catch { return 'road'; } })();
  const leagueMemory = { slot: null, range: '1M' };
  let leagueCleanup = null;
  const openTopics = new Set();

  function model() {
    const now = new Date();
    const settings = progress.preferences.completion || {};
    const allTargets = resolveTargets(settings, now);
    const yearTwelve = mode === 'y12';
    const mockDate = parseDay(settings.year12By) ? settings.year12By : defaultMockDate(now);
    // Year 12: answer every Year 12 question, and get each to full marks, by the mocks.
    const targets = yearTwelve ? { answeredBy: mockDate, fullBy: mockDate } : allTargets;
    const noSplit = [];
    const states = questionStates(progress.question_attempts, [...api.savedAnswers().keys()]);
    const subjects = [];
    const empty = [];
    for (const id of progress.enrolled_subjects) {
      const bundle = bundles.get(id);
      if (!bundle) continue;
      const tier = savedTier(bundle.subject, progress);
      const allUnits = completionUnits(questionAvailability(bundle, tier).entries);
      const paperCode = new Map(bundle.papers.map((paper) => [paper.paper_id, paper.paper_code]));
      const units = yearTwelve
        ? yearTwelveUnits(allUnits, { subjectId: id, paperCodeOf: (unit) => paperCode.get(unit.paper_id) })
        : allUnits;
      if (!units) {
        noSplit.push(bundle.subject);
        continue;
      }
      if (!units.length) {
        empty.push(bundle.subject);
        continue;
      }
      const excluded = settings.excluded?.[id] || [];
      const result = subjectCompletion({ units, specIndex, states, excluded });
      const everything = excluded.length ? subjectCompletion({ units, specIndex, states }) : result;
      const spec = tier ? specForTier(bundle.spec, tier) : bundle.spec;
      // Practice can only filter to Year 12 where questions carry a year.
      const yearLink = yearTwelve && allUnits.some((unit) => Number(unit.introduced_year) === 12) ? '12' : null;
      subjects.push({ bundle, result, everything, excluded, spec, yearLink, events: progressEvents(result.units, states) });
    }
    const overall = sumCounts(subjects.map((subject) => subject.result.totals));
    const answeredEvents = subjects.flatMap((subject) => subject.events.answered);
    const fullEvents = subjects.flatMap((subject) => subject.events.full);
    const weekStart = startOfWeek(now);
    // Road to 100%: all subjects, or the one chosen, towards "answer every question".
    const scope = subjects.some((subject) => subject.bundle.subject.subject_id === roadScope) ? roadScope : 'all';
    const scoped = scope === 'all' ? subjects : subjects.filter((subject) => subject.bundle.subject.subject_id === scope);
    const roadIds = new Set(scoped.flatMap((subject) => subject.result.units.map((unit) => unit.question.question_id)));
    const road = {
      scope,
      name: scope === 'all' ? 'all subjects' : subjectName(scoped[0].bundle.subject),
      plan: roadPlan({
        total: sumCounts(scoped.map((subject) => subject.result.totals)).total,
        events: scoped.flatMap((subject) => subject.events.answered),
        target: targets.answeredBy,
        now,
      }),
      streak: currentStreak(progress.question_attempts.filter((attempt) => roadIds.has(attempt.question_id)), now),
    };
    return {
      now, targets, allTargets, yearTwelve, mockDate, mockSaved: Boolean(parseDay(settings.year12By)), noSplit, subjects, empty, overall, road,
      answeredPace: pace({ remaining: overall.total - overall.answered, target: targets.answeredBy, events: answeredEvents, now }),
      fullPace: pace({ remaining: overall.total - overall.full, target: targets.fullBy, events: fullEvents, now }),
      thisWeek: {
        answered: answeredEvents.filter((time) => Date.parse(time) >= weekStart).length,
        full: fullEvents.filter((time) => Date.parse(time) >= weekStart).length,
      },
    };
  }

  // Topics in course order, or least done first. Each topic keeps its section's heading.
  function topicRows(subject) {
    const rows = [];
    for (const section of subject.spec?.sections || []) {
      for (const topic of section.topics || []) {
        if (subject.excluded.includes(topic.id)) continue;
        const counts = subject.result.nodes.get(topic.id);
        if (counts?.total) rows.push({ section, topic, counts });
      }
    }
    if (sort === 'least') rows.sort((a, b) => (share(a.counts.answered, a.counts.total) - share(b.counts.answered, b.counts.total)) || b.counts.total - a.counts.total);
    return rows;
  }

  function pointRows(subject, topic) {
    const rows = (topic.points || [])
      .map((point) => ({ point, counts: subject.result.nodes.get(point.id) }))
      .filter((row) => row.counts?.total);
    if (sort === 'least') rows.sort((a, b) => (share(a.counts.answered, a.counts.total) - share(b.counts.answered, b.counts.total)) || b.counts.total - a.counts.total);
    return rows;
  }

  function goalCard({ stage, title, target, p, doneCount, weekCount, todayWord }) {
    return html`<section class="card ruled complete-goal ${stage === 1 ? 'tilt-2' : 'tilt-3'}">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">${title}</h2>
        ${paceBadge(p)}
      </div>
      <p class="complete-goal__by small muted">by ${fmtDay(target)}${p.daysLeft > 0 ? ` · ${plural(p.daysLeft, 'day')} left` : ''}</p>
      ${p.status === 'done'
        ? html`<p class="complete-goal__big">All done. ${doneCount} of ${doneCount}.</p>`
        : html`<p class="complete-goal__big"><b>${p.remaining}</b> to go</p>
          ${p.moreToday > 0
            ? html`<p class="complete-goal__today"><span class="hand">today:</span> <b>${p.moreToday}</b> more ${todayWord}</p>`
            : html`<p class="complete-goal__today"><span class="hand">today:</span> target done</p>`}
          <p class="small muted">Target today: ${p.todayTarget}. Done: ${p.doneToday}.</p>
          ${p.perDay !== null
            ? html`<p class="small">Needs ${p.perDay.toFixed(1)} a day, ${Math.ceil(p.perWeek)} a week. This week so far: <b>${weekCount}</b>.</p>`
            : html`<p class="small">This date has passed. Pick a new one below.</p>`}
          <p class="small muted">${p.status === 'no_pace'
            ? `Nothing new in the last ${plural(p.span, 'day')}, so there's no pace to project yet.`
            : p.projected
              ? html`Your last ${plural(p.span, 'day')}: ${p.recentPerWeek.toFixed(1)} a week, which finishes on <b>${fmtDay(p.projected)}</b>.`
              : ''}</p>`}
    </section>`;
  }

  // Road to 100% (the owner's mock, 3 Dec 2026): today's target, three tiles, the chart, and
  // the last three days against their targets.
  function roadCard(data) {
    const { plan, streak, name, scope } = data.road;
    if (!plan.total) return '';
    const state = plan.left === 0 ? 'finished' : plan.daysLeft <= 0 ? 'late' : plan.moreToday > 0 ? 'todo' : 'done';
    const barWidth = plan.targetToday > 0 ? Math.min(100, (100 * plan.doneToday) / plan.targetToday) : 100;
    const average = plan.weekAverage >= 10 ? Math.round(plan.weekAverage) : Math.round(plan.weekAverage * 10) / 10;
    const ahead = plan.ahead > 0 ? `+${count(plan.ahead)} ahead` : plan.ahead < 0 ? `${count(-plan.ahead)} behind` : 'On plan';
    const big = state === 'finished' ? icon('check', { size: 54 }) : count(state === 'late' ? plan.left : plan.moreToday);
    const title = {
      todo: `more question${plan.moreToday === 1 ? '' : 's'} today to stay on track`,
      done: 'Today’s target done. Anything extra puts you ahead.',
      late: `question${plan.left === 1 ? '' : 's'} left, and the goal date has passed`,
      finished: data.yearTwelve ? 'Every Year 12 question done. Next: every one at full marks.' : 'Every question done. Next: every question at full marks.',
    }[state];
    const sub = state === 'late'
      ? (data.yearTwelve ? 'Pick a new mock date above.' : 'Pick a new date under Change my dates.')
      : state === 'finished'
        ? `${count(plan.total)} of ${count(plan.total)} answered.`
        : `Target today: ${count(plan.targetToday)}. Done: ${count(plan.doneToday)}.`;
    // The last 14 days for the table, newest first, with what was done on each day.
    const shown = plan.points.slice(-14);
    const firstBefore = plan.points[plan.points.length - shown.length - 1]?.done ?? 0;
    const recent = shown.map((point, index) => ({ ...point, that: point.done - (index ? shown[index - 1].done : firstBefore) })).reverse();
    return html`
      <nav class="chips road-scope" aria-label="Road to 100% for">
        <span class="label">Road to 100% for</span>
        <button type="button" class="chip" data-road="all" aria-pressed="${scope === 'all'}">All subjects</button>
        ${data.subjects.map((subject) => html`<button type="button" class="chip" data-road="${subject.bundle.subject.subject_id}" aria-pressed="${scope === subject.bundle.subject.subject_id}">${groupDot(subject.bundle.subject)}${subject.bundle.subject.subject}</button>`)}
      </nav>
      <section class="road" aria-labelledby="road-title">
        <h2 class="road__title" id="road-title">${data.yearTwelve ? `Road to Year 12 mocks: ${name}` : `Road to 100%: ${name}`}</h2>
        <p class="road__sub">Goal: every ${data.yearTwelve ? 'Year 12 ' : ''}question done by ${fmtDay(data.targets.answeredBy)}${data.yearTwelve ? ', when your mocks start' : ''}. ${plan.daysLeft > 0 ? `${plural(plan.daysLeft, 'day')} left.` : 'That date has passed.'}</p>
        ${data.yearTwelve ? html`<form class="road__mock" data-mock>
          <label class="field"><span class="field__label">My Year 12 mocks start on</span><input class="input" type="date" name="year12By" required value="${data.mockDate}" /></label>
          <button type="submit" class="btn btn--sm btn--primary">Save mock date</button>
          ${data.mockSaved ? '' : html`<span class="small road__mock-hint">Not set yet: 1 June is a placeholder. Put in your real date.</span>`}
        </form>` : ''}
        <div class="road__today" data-state="${state}">
          <span class="road__big">${big}</span>
          <div class="road__today-text">
            <p class="road__today-title">${title}</p>
            <p class="road__today-sub">${sub}</p>
            ${state === 'late' ? '' : html`<span class="road__bar" role="img" aria-label="${`Done ${plan.doneToday} of today's target of ${plan.targetToday}`}"><span style="width:${barWidth.toFixed(1)}%"></span></span>`}
          </div>
        </div>
        <div class="road__tiles">
          <div class="road__tile"><b>${count(plan.done)} / ${count(plan.total)}</b><span>questions done (${pct(plan.done, plan.total)})</span></div>
          <div class="road__tile"><b>${ahead}</b><span>vs the plan: ${count(plan.planned)} planned by now</span></div>
          <div class="road__tile"><b>${streak} day streak</b><span>avg ${average} / day this week</span></div>
        </div>
        <p class="road__legend">
          <span><i class="road__key road__key--plan"></i>Plan (needed)</span>
          <span><i class="road__key road__key--you"></i>You (actual)</span>
          <span><i class="road__key road__key--today"></i>Today</span>
        </p>
        <div class="road__zoom" data-road-zoom>
          <span class="road__zoom-hint">Scroll on the chart (or use + and −) to zoom in on the days. Drag to move along.</span>
          <span class="road__zoom-buttons">
            <button type="button" class="btn btn--sm" data-zoom="out" aria-label="Zoom out">−</button>
            <button type="button" class="btn btn--sm" data-zoom="in" aria-label="Zoom in">+</button>
            <button type="button" class="btn btn--sm" data-zoom="all">Show all</button>
          </span>
        </div>
        <div class="road__chart" data-road-chart></div>
        <details class="chart-table road__table"><summary>View as table</summary>
          <div class="table-wrap"><table class="table table--compact">
            <thead><tr><th>Day</th><th class="num">Done that day</th><th class="num">Target that day</th><th class="num">Done in total</th><th class="num">Plan by then</th></tr></thead>
            <tbody>${recent.map((point) => html`<tr><td>${point.day === plan.today ? 'Today' : fmtDayMonth(dateOfDay(point.day))}</td><td class="num">${count(point.that)}</td><td class="num">${count(plan.targetFor(point.day))}</td><td class="num">${count(point.done)}</td><td class="num">${count(plan.planBy(point.day))}</td></tr>`)}</tbody>
          </table></div>
        </details>
        <div class="road__tiles road__days">
          ${plan.lastDays.map((day, index) => html`<div class="road__tile"><b>${count(day.done)} / ${count(day.target)}${index === 2 ? ' so far' : ''}</b><span>${index === 2 ? 'Today' : WEEKDAY.format(dateOfDay(day.day))}</span></div>`)}
        </div>
        <p class="road__note">Plan = remaining questions divided by remaining days. It recalculates every day from what you’ve done: miss a day and tomorrow’s target rises.</p>
      </section>`;
  }

  function mountRoadChart(data) {
    chartCleanup?.();
    chartCleanup = null;
    const box = $('[data-road-chart]', element);
    const plan = data.road.plan;
    if (!box || !plan.total) return;
    const span = Math.max(1, plan.end - plan.start + 1);
    const controls = $('[data-road-zoom]', element);
    let view = { from: 0, to: span };
    let width = 0;
    const draw = () => {
      setHtml(box, roadSvg(plan, width, view));
      const zoomed = view.to - view.from < span - 0.01;
      box.classList.toggle('is-zoomed', zoomed);
      if (controls) {
        $('[data-zoom="in"]', controls).disabled = view.to - view.from <= Math.min(span, ROAD_MIN_DAYS) + 0.01;
        $('[data-zoom="out"]', controls).disabled = !zoomed;
        $('[data-zoom="all"]', controls).disabled = !zoomed;
      }
    };
    const render = () => {
      const next = Math.floor(box.clientWidth);
      if (!next || next === width) return;
      width = next;
      draw();
    };
    // Zoom by a factor around a position (in days); returns whether anything changed.
    const zoom = (factor, anchor = (view.from + view.to) / 2) => {
      const share = (anchor - view.from) / (view.to - view.from);
      const size = (view.to - view.from) * factor;
      const next = clampView(plan, anchor - share * size, anchor - share * size + size);
      if (Math.abs(next.from - view.from) < 1e-6 && Math.abs(next.to - view.to) < 1e-6) return false;
      view = next;
      draw();
      return true;
    };
    const positionAt = (clientX) => {
      const rect = box.getBoundingClientRect();
      const plotW = Math.max(1, rect.width - 46 - 14);
      const share = Math.min(1, Math.max(0, (clientX - rect.left - 46) / plotW));
      return view.from + share * (view.to - view.from);
    };
    // The page only stops scrolling when the chart actually zooms, so at either limit the
    // wheel scrolls the page as normal.
    const onWheel = (event) => {
      const delta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
      if (!delta) return;
      const factor = Math.min(1.6, Math.max(0.6, Math.exp(delta * 0.004)));
      if (zoom(factor, positionAt(event.clientX))) event.preventDefault();
    };
    // Drag sideways to move along the road when zoomed in.
    let drag = null;
    const onDown = (event) => {
      if (view.to - view.from >= span - 0.01 || event.button > 0) return;
      drag = { x: event.clientX, view, id: event.pointerId };
      box.setPointerCapture?.(event.pointerId);
      box.classList.add('is-dragging');
    };
    const onMove = (event) => {
      if (!drag || event.pointerId !== drag.id) return;
      const rect = box.getBoundingClientRect();
      const perPixel = (drag.view.to - drag.view.from) / Math.max(1, rect.width - 60);
      const shift = (drag.x - event.clientX) * perPixel;
      view = clampView(plan, drag.view.from + shift, drag.view.to + shift);
      draw();
    };
    const onUp = () => {
      drag = null;
      box.classList.remove('is-dragging');
    };
    const onButton = (event) => {
      const button = event.target.closest('[data-zoom]');
      if (!button) return;
      const kind = button.dataset.zoom;
      if (kind === 'in') {
        // Zoom in on today, keeping the days before it in view.
        const size = (view.to - view.from) / 2;
        const today = plan.today - plan.start + 1;
        const next = clampView(plan, today - size * 0.8, today + size * 0.2);
        if (next.to - next.from < view.to - view.from - 1e-6) { view = next; draw(); }
      }
      else if (kind === 'out') zoom(2);
      else { view = { from: 0, to: span }; draw(); }
    };
    box.addEventListener('wheel', onWheel, { passive: false });
    box.addEventListener('pointerdown', onDown);
    box.addEventListener('pointermove', onMove);
    box.addEventListener('pointerup', onUp);
    box.addEventListener('pointercancel', onUp);
    controls?.addEventListener('click', onButton);
    const observer = new ResizeObserver(render);
    observer.observe(box);
    render();
    chartCleanup = () => {
      observer.disconnect();
      box.removeEventListener('wheel', onWheel);
      box.removeEventListener('pointerdown', onDown);
      box.removeEventListener('pointermove', onMove);
      box.removeEventListener('pointerup', onUp);
      box.removeEventListener('pointercancel', onUp);
      controls?.removeEventListener('click', onButton);
    };
  }

  function subjectCard(subject, index) {
    const { bundle, result, everything, excluded } = subject;
    const id = bundle.subject.subject_id;
    const counts = result.totals;
    const milestone = nextMilestone(counts.answered, counts.total);
    const rows = topicRows(subject);
    let lastSection = null;
    const excludedTopics = excluded.map((topicId) => ({ id: topicId, node: specIndex.get(topicId), questions: everything.nodes.get(topicId)?.total || 0 }));
    // No tilt: a subject card grows tall when topics open, and a rotated tall card sticks out
    // past the edge of a phone screen.
    return html`<section class="card ruled complete-subject" data-subject="${id}" data-index="${index}">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head">
        <h2 class="card__title">${groupDot(bundle.subject)} ${subjectName(bundle.subject)}</h2>
        <span class="complete-subject__pct" title="Answered">${pct(counts.answered, counts.total)}</span>
      </div>
      ${cbar(counts, barLabel(subjectName(bundle.subject), counts), 'lg')}
      <p class="small">
        <b>${counts.answered}</b> of ${counts.total} answered · <b>${counts.full}</b> at full marks (${pct(counts.full, counts.total)})${counts.waiting ? html` · ${counts.waiting} waiting to mark` : ''}
        ${milestone ? html`<span class="hand complete-subject__next">${milestone.more} more for ${milestone.percent}%</span>` : ''}
      </p>
      ${mode === 'y12' && !subject.yearLink
        ? html`<p class="small muted">Practice has no Year 12 filter for this subject, so use the topic buttons below: they only cover Year 12 topics.</p>`
        : html`<p class="row row--tight">
          ${counts.new ? html`<a class="btn btn--sm btn--primary" href="${practiceHref(id, 'unmarked', null, subject.yearLink)}">Answer new questions</a>` : ''}
          ${counts.lost ? html`<a class="btn btn--sm" href="${practiceHref(id, 'lost', null, subject.yearLink)}">Get lost marks back (${counts.lost})</a>` : ''}
        </p>`}
      <div class="complete-topics">
        ${rows.map(({ section, topic, counts: topicCounts }) => {
          const heading = sort === 'course' && section.id !== lastSection ? html`<h3 class="complete-section">${section.title}</h3>` : '';
          lastSection = section.id;
          const points = pointRows(subject, topic);
          return html`${heading}<details class="fold fold--row complete-topic" data-topic="${topic.id}" ${openTopics.has(topic.id) ? 'open' : ''}>
            <summary>
              <span class="fold__title"><span class="tree__code">${topic.code}</span> ${topic.title}</span>
              <span class="small muted nowrap">${topicCounts.answered}/${topicCounts.total}</span>
              <span class="topicbar">${cbar(topicCounts, barLabel(nodeLabel(topic), topicCounts))}</span>
              <span class="topicbar__value complete-topic__pct">${pct(topicCounts.answered, topicCounts.total)}</span>
            </summary>
            <div class="stack stack--sm complete-topic__body">
              <p class="small muted">${topicCounts.answered} of ${plural(topicCounts.total, 'question')} answered · ${topicCounts.full} at full marks${topicCounts.waiting ? ` · ${topicCounts.waiting} waiting to mark` : ''}</p>
              <ul class="pointlist complete-points">
                ${points.map(({ point, counts: pointCounts }) => html`<li>
                  <span class="tree__code">${point.code}</span>
                  <span class="pointlist__title">${point.title}</span>
                  <span class="small nowrap complete-points__count">${pointCounts.answered}/${pointCounts.total}${pointCounts.full ? html` · ${pointCounts.full} full` : ''}</span>
                  <span class="complete-points__bar">${cbar(pointCounts, barLabel(nodeLabel(point), pointCounts), 'sm')}</span>
                  <span class="nowrap complete-points__go">
                    ${pointCounts.new ? html`<a href="${practiceHref(id, 'unmarked', point.id, subject.yearLink)}">${pointCounts.new} new</a>` : ''}
                    ${pointCounts.lost ? html`<a href="${practiceHref(id, 'lost', point.id, subject.yearLink)}">${pointCounts.lost} to fix</a>` : ''}
                    ${!pointCounts.new && !pointCounts.lost && !pointCounts.waiting ? html`${icon('check', { size: 14 })} 100%` : ''}
                  </span>
                </li>`)}
              </ul>
              ${(topic.points || []).length > points.length
                ? html`<p class="small muted">${plural((topic.points || []).length - points.length, 'spec point')} in this topic ${(topic.points || []).length - points.length === 1 ? 'has' : 'have'} no past paper questions here yet.</p>`
                : ''}
              <p class="row row--tight">
                ${topicCounts.new ? html`<a class="btn btn--sm btn--primary" href="${practiceHref(id, 'unmarked', topic.id, subject.yearLink)}">Answer new in this topic</a>` : ''}
                ${topicCounts.lost ? html`<a class="btn btn--sm" href="${practiceHref(id, 'lost', topic.id, subject.yearLink)}">Fix lost marks here</a>` : ''}
                <button type="button" class="btn btn--sm btn--ghost" data-exclude="${topic.id}" data-subject-id="${id}">Not in my course</button>
              </p>
            </div>
          </details>`;
        })}
      </div>
      ${excludedTopics.length
        ? html`<div class="complete-excluded">
            <p class="small"><b>Not in my course</b> (not counted):</p>
            <ul class="complete-excluded__list">
              ${excludedTopics.map((topic) => html`<li class="small">
                ${topic.node ? nodeLabel(topic.node) : topic.id} <span class="muted">(${plural(topic.questions, 'question')})</span>
                <button type="button" class="btn btn--sm btn--ghost" data-include="${topic.id}" data-subject-id="${id}">Add back</button>
              </li>`)}
            </ul>
            ${result.excludedCount !== excludedTopics.reduce((total, topic) => total + topic.questions, 0)
              ? html`<p class="small muted">${plural(result.excludedCount, 'question')} left out in total: questions that need one of these topics are left out even if they also cover a topic you take.</p>`
              : ''}
          </div>`
        : ''}
    </section>`;
  }

  function tabs() {
    if (!leagueData && !examkiAllowed) return '';
    return html`<nav class="complete-tabs" aria-label="100% views">
      <button type="button" data-tab="road" aria-pressed="${tab !== 'league'}">Road to 100%</button>
      ${leagueData ? html`<button type="button" data-tab="league" aria-pressed="${tab === 'league'}">Coin league</button>` : ''}
      ${examkiAllowed ? html`<a href="${links.examki()}">Examki</a>` : ''}
    </nav>`;
  }

  function drawLeague() {
    const league = leagueView(leagueData);
    setHtml(element, html`
      ${pageHead({ title: '100%', sub: html`<span class="hand">race your friends, mark by mark</span>`, crumbs })}
      ${tabs()}
      <div class="stack stack--lg complete">${leagueCard(league, leagueMemory)}</div>`);
    leagueCleanup = mountLeague(element, league, leagueMemory);
    return current;
  }

  function draw() {
    chartCleanup?.();
    chartCleanup = null;
    leagueCleanup?.();
    leagueCleanup = null;
    if (tab === 'league' && leagueData) return drawLeague();
    const data = model();
    const { overall, targets } = data;
    setHtml(element, html`
      ${pageHead({
        title: '100%',
        sub: html`<span class="hand">every past paper question, every mark</span>`,
        crumbs,
      })}
      ${tabs()}
      <nav class="chips complete-mode" aria-label="What to count">
        <span class="label">Count</span>
        <button type="button" class="chip" data-mode="all" aria-pressed="${!data.yearTwelve}">Everything (A-level)</button>
        <button type="button" class="chip" data-mode="y12" aria-pressed="${data.yearTwelve}">Year 12 content (mocks)</button>
      </nav>
      ${data.yearTwelve && data.noSplit.length
        ? html`<p class="small muted complete-mode__note">No Year 12 split on the site yet for ${data.noSplit.map((subject) => subjectName(subject)).join(', ')}, so ${data.noSplit.length === 1 ? 'it isn’t' : 'they aren’t'} counted here.</p>`
        : ''}
      ${!data.subjects.length
        ? emptyState({
            iconName: 'target',
            title: 'No questions to count yet',
            text: data.yearTwelve ? 'None of your subjects has Year 12 questions marked on the site yet.' : data.empty.length ? 'Your subjects don’t have past paper questions on PurePastPapers yet.' : 'Add your subjects first.',
            action: html`<a class="btn btn--primary" href="${links.subjects()}">My subjects</a>`,
          })
        : html`<div class="stack stack--lg complete">
          ${roadCard(data)}
          <section class="card ruled tilt-1 complete-hero">
            <i class="tape tape--c" aria-hidden="true"></i>
            ${doodle('papers', 'complete-hero__doodle')}
            <p class="complete-hero__pct"><b>${pct(overall.answered, overall.total)}</b> <span>answered</span></p>
            <p class="complete-hero__sub">${overall.answered} of ${overall.total} ${data.yearTwelve ? 'Year 12 ' : ''}past paper questions across ${plural(data.subjects.length, 'subject')} · <b>${overall.full}</b> at full marks (${pct(overall.full, overall.total)})</p>
            ${cbar(overall, barLabel('All subjects', overall), 'xl')}
            <p class="complete-legend small">
              <span><i class="cbar-key cbar-key--full"></i>Full marks ${overall.full}</span>
              <span><i class="cbar-key cbar-key--lost"></i>Answered, marks lost ${overall.lost}</span>
              ${overall.waiting ? html`<span><i class="cbar-key cbar-key--waiting"></i>Waiting to mark ${overall.waiting}</span>` : ''}
              <span><i class="cbar-key"></i>Not answered ${overall.new}</span>
            </p>
            ${overall.waiting ? html`<p class="small"><a href="${links.hub({ tab: 'questions', show: 'waiting' })}">Mark your ${plural(overall.waiting, 'saved answer')}</a> so ${overall.waiting === 1 ? 'it counts' : 'they count'}.</p>` : ''}
          </section>

          <div class="grid grid--2 complete-goals">
            ${goalCard({ stage: 1, title: data.yearTwelve ? 'Answer every Year 12 question' : 'Answer every question', target: targets.answeredBy, p: data.answeredPace, doneCount: overall.total, weekCount: data.thisWeek.answered, todayWord: 'new questions' })}
            ${goalCard({ stage: 2, title: data.yearTwelve ? 'Year 12 at full marks' : 'Every question at full marks', target: targets.fullBy, p: data.fullPace, doneCount: overall.total, weekCount: data.thisWeek.full, todayWord: 'to full marks' })}
          </div>

          <section class="card complete-tools">
            <div class="complete-tools__row">
              <div class="stack stack--sm">
                <p class="row row--tight"><button type="button" class="btn btn--primary" data-copy>${icon('file', { size: 16 })} Copy for Claude</button>
                  <span class="small" role="status" aria-live="polite" data-copy-status></span></p>
                <p class="small muted">Copies every subject, topic and spec point with these counts and your pace, to paste into your revision planner.</p>
                <textarea class="input" data-copy-fallback readonly rows="6" hidden aria-label="100% progress text to copy"></textarea>
              </div>
              <details class="complete-dates">
                <summary class="btn btn--sm">${icon('edit', { size: 15 })} Change my dates</summary>
                <form class="stack stack--sm" data-targets>
                  <label class="field"><span class="field__label">Answer every question by</span><input class="input" type="date" name="answeredBy" required value="${data.allTargets.answeredBy}" /></label>
                  <label class="field"><span class="field__label">Every question at full marks by</span><input class="input" type="date" name="fullBy" required value="${data.allTargets.fullBy}" /></label>
                  <p class="row row--tight"><button type="submit" class="btn btn--sm btn--primary">Save dates</button></p>
                </form>
              </details>
            </div>
            <nav class="chips" aria-label="Order topics">
              <span class="label">Order</span>
              <button type="button" class="chip" data-sort="course" aria-pressed="${sort === 'course'}">Course order</button>
              <button type="button" class="chip" data-sort="least" aria-pressed="${sort === 'least'}">Least done first</button>
            </nav>
          </section>

          ${data.subjects.map(subjectCard)}

          ${data.empty.length
            ? html`<p class="small muted">No past paper questions here yet for ${data.empty.map((subject) => subjectName(subject)).join(', ')}, so ${data.empty.length === 1 ? 'it isn’t' : 'they aren’t'} counted.</p>`
            : ''}

          <details class="card complete-how">
            <summary><b>How this is counted</b></summary>
            <ul class="small">
              <li>Every official past paper question you can practise on PurePastPapers for your subjects, at your tier and options. Each separately marked part counts as one question, like the Data Hub.</li>
              <li>A question counts as <b>answered</b> once it has a mark: your own, AI or a teacher's. An answer saved without a mark waits until you mark it.</li>
              <li><b>Full marks</b> uses your latest mark, so redoing a question and dropping marks takes it off 100% until you get it back.</li>
              <li>Papers logged with only an overall score don't count question by question. Mark them by question to count them.</li>
              <li>Use <b>Not in my course</b> on topics you don't take, such as options you didn't choose. Any question that needs one of those topics is left out.</li>
              <li><b>Year 12 content</b> counts AS content only: questions tagged Year 12 on the site (AQA Geography and OCR Computer Science use the reviewed AS mapping), and Edexcel History Papers 1 and 2 (the papers in Edexcel's AS). Subjects without a Year 12 split aren't counted in that view.</li>
            </ul>
          </details>
        </div>`}`);
    mountRoadChart(data);
    return data;
  }

  let current = draw();

  async function loadLeague() {
    try {
      const data = await api.coinLeague?.();
      if (!element.isConnected) return;
      leagueData = data || null;
    } catch (error) {
      console.warn(error);
      leagueData = null;
    }
    current = draw();
  }
  loadLeague();

  on(element, 'click', '[data-tab]', (event, button) => {
    tab = button.dataset.tab === 'league' ? 'league' : 'road';
    try { localStorage.setItem(TAB_KEY, tab); } catch { /* the choice lasts for this visit */ }
    current = draw();
    element.querySelector(`[data-tab="${tab}"]`)?.focus({ preventScroll: true });
  });

  on(element, 'click', '[data-coin]', (event, button) => {
    leagueMemory.slot = Number(button.dataset.coin);
    current = draw();
    element.querySelector(`[data-coin="${leagueMemory.slot}"]`)?.focus({ preventScroll: true });
  });

  on(element, 'click', '[data-coin-range] [data-range]', (event, button) => {
    if (button.disabled) return;
    leagueMemory.range = button.dataset.range;
    current = draw();
    element.querySelector(`[data-coin-range] [data-range="${leagueMemory.range}"]`)?.focus({ preventScroll: true });
  });

  on(element, 'submit', 'form[data-coin-join]', async (event, form) => {
    event.preventDefault();
    const ticker = form.ticker.value.trim().toUpperCase();
    const chosen = form.querySelector('input[name="icon"]:checked')?.value || 'bolt';
    if (!/^[A-Z]{2,5}$/.test(ticker)) {
      toast('Your ticker needs 2 to 5 letters.', { type: 'error' });
      return;
    }
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const joined = leagueData?.joined;
      if (typeof api.joinCoinLeague !== 'function') throw new Error('Please refresh the page and try again.');
      leagueData = await api.joinCoinLeague({ ticker, icon: chosen });
      toast(joined ? 'Coin saved.' : 'You’re in. Every mark now moves your coin.');
      current = draw();
    } catch (error) {
      button.disabled = false;
      toast(error.message || 'Could not join the league.', { type: 'error' });
    }
  });

  on(element, 'click', '[data-coin-leave]', async () => {
    if (!window.confirm('Leave the coin league? Your coin disappears for everyone straight away.')) return;
    try {
      if (typeof api.leaveCoinLeague !== 'function') throw new Error('Please refresh the page and try again.');
      leagueData = await api.leaveCoinLeague();
      current = draw();
    } catch (error) {
      toast(error.message || 'Could not leave the league.', { type: 'error' });
    }
  });


  async function saveSettings(change) {
    const settings = structuredClone(progress.preferences.completion || {});
    change(settings);
    try {
      await api.setPreference('completion', settings);
    } catch (error) {
      toast(error.message || 'Could not save that change.', { type: 'error' });
    }
    current = draw();
  }

  on(element, 'toggle', 'details[data-topic]', (event, details) => {
    if (details.open) openTopics.add(details.dataset.topic);
    else openTopics.delete(details.dataset.topic);
  }, true);

  on(element, 'click', '[data-mode]', (event, button) => {
    mode = button.dataset.mode === 'y12' ? 'y12' : 'all';
    try { localStorage.setItem(MODE_KEY, mode); } catch { /* the choice lasts for this visit */ }
    current = draw();
    element.querySelector(`[data-mode="${mode}"]`)?.focus({ preventScroll: true });
  });

  on(element, 'submit', 'form[data-mock]', (event, form) => {
    event.preventDefault();
    const year12By = form.year12By.value;
    if (!parseDay(year12By)) {
      toast('Choose your mock date.', { type: 'error' });
      return;
    }
    saveSettings((settings) => Object.assign(settings, { year12By }));
  });

  on(element, 'click', '[data-road]', (event, button) => {
    roadScope = button.dataset.road;
    try { localStorage.setItem(ROAD_KEY, roadScope); } catch { /* the choice lasts for this visit */ }
    current = draw();
    element.querySelector(`[data-road="${CSS.escape(roadScope)}"]`)?.focus({ preventScroll: true });
  });

  on(element, 'click', '[data-sort]', (event, button) => {
    sort = button.dataset.sort === 'least' ? 'least' : 'course';
    try { localStorage.setItem(SORT_KEY, sort); } catch { /* the choice lasts for this visit */ }
    current = draw();
  });

  on(element, 'click', '[data-exclude]', (event, button) => {
    const { exclude: topicId, subjectId } = button.dataset;
    openTopics.delete(topicId);
    saveSettings((settings) => {
      settings.excluded ||= {};
      settings.excluded[subjectId] = [...new Set([...(settings.excluded[subjectId] || []), topicId])];
    });
  });

  on(element, 'click', '[data-include]', (event, button) => {
    const { include: topicId, subjectId } = button.dataset;
    saveSettings((settings) => {
      const kept = (settings.excluded?.[subjectId] || []).filter((id) => id !== topicId);
      settings.excluded ||= {};
      if (kept.length) settings.excluded[subjectId] = kept;
      else delete settings.excluded[subjectId];
    });
  });

  on(element, 'submit', 'form[data-targets]', (event, form) => {
    event.preventDefault();
    const answeredBy = form.answeredBy.value;
    const fullBy = form.fullBy.value;
    if (!parseDay(answeredBy) || !parseDay(fullBy)) {
      toast('Choose both dates.', { type: 'error' });
      return;
    }
    if (fullBy < answeredBy) {
      toast('The full marks date should be on or after the date for answering every question.', { type: 'error' });
      return;
    }
    saveSettings((settings) => Object.assign(settings, { answeredBy, fullBy }));
  });

  on(element, 'click', '[data-copy]', async () => {
    const data = current;
    const text = completionText({
      asOf: fmtDate(data.now.toISOString()),
      targets: data.targets,
      overall: data.overall,
      answeredPace: data.answeredPace,
      fullPace: data.fullPace,
      fmt: fmtDay,
      yearTwelve: data.yearTwelve,
      subjects: data.subjects.map((subject) => {
        const topics = [];
        const points = [];
        for (const section of subject.spec?.sections || []) {
          for (const topic of section.topics || []) {
            if (subject.excluded.includes(topic.id)) continue;
            const counts = subject.result.nodes.get(topic.id);
            if (!counts?.total) continue;
            topics.push({ label: nodeLabel(topic), counts });
            for (const point of topic.points || []) {
              const pointCounts = subject.result.nodes.get(point.id);
              if (pointCounts?.total) points.push({ label: nodeLabel(point), counts: pointCounts });
            }
          }
        }
        return {
          name: `${subjectName(subject.bundle.subject)} (${subject.bundle.subject.board} ${subject.bundle.subject.spec_code})`,
          totals: subject.result.totals,
          excluded: subject.excluded.map((topicId) => (specIndex.get(topicId) ? nodeLabel(specIndex.get(topicId)) : topicId)),
          topics,
          points,
        };
      }),
    });
    const status = $('[data-copy-status]', element);
    const fallback = $('[data-copy-fallback]', element);
    if (await copyText(text)) {
      fallback.hidden = true;
      status.textContent = 'Copied. Paste it into your revision planner.';
    } else {
      fallback.value = text;
      fallback.hidden = false;
      fallback.select();
      status.textContent = 'Copying was blocked. The text is selected below: press Ctrl+C (Cmd+C on a Mac).';
    }
  });

  return () => { chartCleanup?.(); leagueCleanup?.(); };
}
