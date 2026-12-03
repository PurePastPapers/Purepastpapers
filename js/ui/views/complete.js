// The 100% page: progress towards answering every official past paper question a student
// can practise, then getting every one to full marks, by subject, topic and spec point,
// with the daily pace that finishes by the student's own dates. The counting rules are in
// js/engine/completion.js. Early access only until FEATURES.completion is switched on.

import { isEnabled } from '../../config/phases.js';
import { $, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { fmtDate, plural, startOfWeek } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { specIndex } from '../../data/content-repository.js';
import {
  completionText, completionUnits, nextMilestone, pace, parseDay, progressEvents, questionStates,
  resolveTargets, share, subjectCompletion, sumCounts,
} from '../../engine/completion.js?v=complete-1';
import { savedTier, specForTier } from '../../engine/tiers.js';
import { doodle } from '../doodles.js';
import { icon } from '../icons.js';
import { loadStudent, questionAvailability } from '../student.js';
import { emptyState, groupDot, pageHead, subjectName, toast } from '../ui.js';

const SORT_KEY = 'ppp:complete-sort';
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

function practiceHref(subjectId, status, topic = null) {
  return links.practice({ subject: subjectId, topic, mode: 'individual', status });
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
  const allowed = isEnabled('completion') || Boolean(await api.previewFeature?.('completion'));
  if (!element.isConnected) return;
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
  const openTopics = new Set();

  function model() {
    const now = new Date();
    const settings = progress.preferences.completion || {};
    const targets = resolveTargets(settings, now);
    const states = questionStates(progress.question_attempts, [...api.savedAnswers().keys()]);
    const subjects = [];
    const empty = [];
    for (const id of progress.enrolled_subjects) {
      const bundle = bundles.get(id);
      if (!bundle) continue;
      const tier = savedTier(bundle.subject, progress);
      const units = completionUnits(questionAvailability(bundle, tier).entries);
      if (!units.length) {
        empty.push(bundle.subject);
        continue;
      }
      const excluded = settings.excluded?.[id] || [];
      const result = subjectCompletion({ units, specIndex, states, excluded });
      const everything = excluded.length ? subjectCompletion({ units, specIndex, states }) : result;
      const spec = tier ? specForTier(bundle.spec, tier) : bundle.spec;
      subjects.push({ bundle, result, everything, excluded, spec, events: progressEvents(result.units, states) });
    }
    const overall = sumCounts(subjects.map((subject) => subject.result.totals));
    const answeredEvents = subjects.flatMap((subject) => subject.events.answered);
    const fullEvents = subjects.flatMap((subject) => subject.events.full);
    const weekStart = startOfWeek(now);
    return {
      now, targets, subjects, empty, overall,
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
          <p class="complete-goal__today"><span class="hand">today:</span> <b>${p.todayTarget}</b> ${todayWord}</p>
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
      <p class="row row--tight">
        ${counts.new ? html`<a class="btn btn--sm btn--primary" href="${practiceHref(id, 'unmarked')}">Answer new questions</a>` : ''}
        ${counts.lost ? html`<a class="btn btn--sm" href="${practiceHref(id, 'lost')}">Get lost marks back (${counts.lost})</a>` : ''}
      </p>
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
                    ${pointCounts.new ? html`<a href="${practiceHref(id, 'unmarked', point.id)}">${pointCounts.new} new</a>` : ''}
                    ${pointCounts.lost ? html`<a href="${practiceHref(id, 'lost', point.id)}">${pointCounts.lost} to fix</a>` : ''}
                    ${!pointCounts.new && !pointCounts.lost && !pointCounts.waiting ? html`${icon('check', { size: 14 })} 100%` : ''}
                  </span>
                </li>`)}
              </ul>
              ${(topic.points || []).length > points.length
                ? html`<p class="small muted">${plural((topic.points || []).length - points.length, 'spec point')} in this topic ${(topic.points || []).length - points.length === 1 ? 'has' : 'have'} no past paper questions here yet.</p>`
                : ''}
              <p class="row row--tight">
                ${topicCounts.new ? html`<a class="btn btn--sm btn--primary" href="${practiceHref(id, 'unmarked', topic.id)}">Answer new in this topic</a>` : ''}
                ${topicCounts.lost ? html`<a class="btn btn--sm" href="${practiceHref(id, 'lost', topic.id)}">Fix lost marks here</a>` : ''}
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

  function draw() {
    const data = model();
    const { overall, targets } = data;
    setHtml(element, html`
      ${pageHead({
        title: '100%',
        sub: html`<span class="hand">every past paper question, every mark</span>`,
        crumbs,
      })}
      ${!data.subjects.length
        ? emptyState({
            iconName: 'target',
            title: 'No questions to count yet',
            text: data.empty.length ? 'Your subjects don’t have past paper questions on PurePastPapers yet.' : 'Add your subjects first.',
            action: html`<a class="btn btn--primary" href="${links.subjects()}">My subjects</a>`,
          })
        : html`<div class="stack stack--lg complete">
          <section class="card ruled tilt-1 complete-hero">
            <i class="tape tape--c" aria-hidden="true"></i>
            ${doodle('papers', 'complete-hero__doodle')}
            <p class="complete-hero__pct"><b>${pct(overall.answered, overall.total)}</b> <span>answered</span></p>
            <p class="complete-hero__sub">${overall.answered} of ${overall.total} past paper questions across ${plural(data.subjects.length, 'subject')} · <b>${overall.full}</b> at full marks (${pct(overall.full, overall.total)})</p>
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
            ${goalCard({ stage: 1, title: 'Answer every question', target: targets.answeredBy, p: data.answeredPace, doneCount: overall.total, weekCount: data.thisWeek.answered, todayWord: 'new questions' })}
            ${goalCard({ stage: 2, title: 'Every question at full marks', target: targets.fullBy, p: data.fullPace, doneCount: overall.total, weekCount: data.thisWeek.full, todayWord: 'to full marks' })}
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
                  <label class="field"><span class="field__label">Answer every question by</span><input class="input" type="date" name="answeredBy" required value="${targets.answeredBy}" /></label>
                  <label class="field"><span class="field__label">Every question at full marks by</span><input class="input" type="date" name="fullBy" required value="${targets.fullBy}" /></label>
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
            </ul>
          </details>
        </div>`}`);
    return data;
  }

  let current = draw();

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
}
