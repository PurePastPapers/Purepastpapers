// Markup for Examki Design A:
// 1. Base screen (#/complete/examki): clean graph-free subject tiles + taped Today sidebar + Daily goal & Review settings.
// 2. Subject screen (#/complete/examki?subject=<id>): dedicated subject header + FSRS memory charts + spec-point toggles.
import { html, raw } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { plural } from '../../core/utils.js';
import { EXAM_KINDS } from '../../examki/exam.js?v=exam-2';
import { QUOTA } from '../../examki/quota.js?v=examki-quota-1';
import { icon } from '../icons.js';
import { pppMark } from '../logo.js';
import { patternMark } from '../patterns.js';

const n = (value) => Number(value || 0).toLocaleString('en-GB');
const TILTS = [1, 3, 2, 4];
const stamp = html`<span class="ek-stamp" aria-hidden="true">${pppMark()}</span>`;
const pattern = (subject) => patternMark(subject, 'ek-pat');
const dateFormat = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short' });

/** "Mock in 12 days" for the next date still to come; nothing when there is none. */
export function examLine(exam) {
  if (!exam || exam.days < 0) return '';
  const label = EXAM_KINDS[exam.kind]?.label || EXAM_KINDS.exam.label;
  if (exam.days === 0) return `${label} today`;
  return exam.days === 1 ? `${label} tomorrow` : `${label} in ${n(exam.days)} days`;
}

export function dueMessage(value) {
  const when = value == null ? null : new Date(value);
  return when && Number.isFinite(+when) ? html`<time datetime="${when.toISOString()}">${dateFormat.format(when)}</time>` : '';
}

function progressBar(scheduled, due) {
  const active = scheduled + due;
  const pct = (value) => (active ? (100 * value) / active : 0);
  return html`<div class="ek-prog">
    <p class="small"><b>${n(scheduled)}</b> of ${n(active)} on track · ${Math.round(pct(scheduled))}%</p>
    <span class="ek-prog__bar" role="img" aria-label="${n(scheduled)} scheduled, ${n(due)} due">
      <i class="is-known" style="width:${pct(scheduled).toFixed(2)}%"></i><i class="is-due" style="width:${pct(due).toFixed(2)}%"></i>
    </span>
  </div>`;
}

/** One-click copy of every Examki fact about the pupil's questions, to paste into Claude. */
export function copyForClaude(subjectId = '') {
  return html`<div class="ek-copy">
    <button type="button" class="btn btn--sm" data-copy-claude="${subjectId}">${icon('sparkle', { size: 14 })} Copy for Claude</button>
    <span class="small muted" role="status" aria-live="polite" data-copy-status></span>
  </div>`;
}

function filterNote(item) {
  if (!item.total) return 'No questions yet';
  if (item.choice.mode === 'all') return `all ${n(item.total)} in play`;
  const kind = item.choice.mode === 'choose' ? 'chosen topics' : 'what you’ve learnt';
  return `${n(item.active)} of ${n(item.total)} in play (${kind})`;
}

function goalBlock(quota) {
  const { goal, done } = quota;
  const capped = Math.min(done, goal);
  const pct = goal ? Math.round((100 * capped) / goal) : 0;
  return html`<div class="examki-goal">
    <p class="small"><strong>${capped} of ${plural(goal, 'question')}</strong> today</p>
    <span class="ek-goal-bar" role="progressbar" aria-label="Questions reviewed today" aria-valuemin="0" aria-valuemax="${goal}" aria-valuenow="${capped}"><i style="width:${pct}%"></i></span>
  </div>`;
}

function subjectTile(item, index, quotaMet) {
  const { id, name, board, code, colour, subject, due, scheduled, active, total, nextDue, recallPct } = item;
  const quiet = due === 0;
  const meta = [board, code].filter(Boolean).join(' ');
  const canStudy = due > 0 && !quotaMet;
  return html`<article class="card ek-tile tilt-${TILTS[index % 4]} ${quiet ? 'ek-tile--quiet' : ''}" style="--sc:${colour}">
    <header class="ek-tile__band">${pattern(subject)}<h3>${name}</h3>${stamp}</header>
    <div class="ek-tile__body">
      <p class="small muted">${meta ? `${meta} · ` : ''}${filterNote(item)}</p>
      ${examLine(item.exam) ? html`<p class="small ek-exam"><b>${examLine(item.exam)}</b></p>` : ''}
      ${active > 0 ? progressBar(scheduled, due) : ''}
      ${total > 0 ? html`<div class="ek-counts" aria-label="Question counts">
        <span><b>${n(due)}</b> due now</span>
        <span><b>${n(scheduled)}</b> scheduled</span>
        ${recallPct != null ? html`<span><b>${recallPct}%</b> recall</span>` : ''}
      </div>` : html`<p class="small muted">Questions appear here after you drop marks in a past-paper attempt.</p>`}
      ${total > 0 && due === 0 && nextDue ? html`<p class="small muted">Caught up · next due ${dueMessage(nextDue)}</p>` : ''}
      ${total > 0 && active === 0 ? html`<p class="small muted">All questions paused by your topic filter.</p>` : ''}
      <footer class="ek-actions">
        ${canStudy
          ? html`<a class="btn btn--primary btn--sm" href="${links.examkiStudy(id)}">${icon('play', { size: 14 })} Study</a>`
          : due > 0 && quotaMet
            ? html`<a class="btn btn--sm" href="${links.examki(id)}">Goal done</a>`
            : total > 0
              ? html`<button type="button" class="btn btn--sm" disabled>${active === 0 ? 'Paused' : 'Caught up'}</button>`
              : html`<a class="btn btn--sm" href="${links.practice({ subject: id })}">Open Practice</a>`}
        ${total > 0 ? html`<a class="btn btn--sm" href="${links.examki(id)}">Topics &amp; memory →</a>` : ''}
      </footer>
    </div>
  </article>`;
}

/** Base Examki screen (#/complete/examki): Design A tiles + Today sidebar (no memory graph). */
export function examkiHomeScreen({
  completionAllowed, subjects, quota, totalDue, itemsCount, nextDue, hasMarked, unavailableCount,
  dailyGoalHtml, examDatesHtml = '', retentionHtml, noticeHtml,
}) {
  const met = quota.met && itemsCount === 0;
  const waiting = Math.max(0, totalDue - itemsCount);
  const withDue = subjects.filter((item) => item.due > 0);
  const crumbs = html`<nav class="crumbs small muted" aria-label="Breadcrumb">
    <a href="${links.home()}">Home</a> › ${completionAllowed ? html`<a href="${links.complete()}">100%</a> › ` : ''}<span>Examki</span>
  </nav>`;

  return html`<div class="ek">
    ${crumbs}
    <header class="ek-head">
      <div>
        <h1 tabindex="-1">Examki</h1>
        <p class="hand">rework past-paper questions where you dropped marks</p>
      </div>
      ${itemsCount > 0 ? html`<a class="btn btn--primary" href="${links.examkiStudy()}">${icon('play', { size: 15 })} Start all due (${n(itemsCount)})</a>` : ''}
    </header>
    ${subjects.length ? copyForClaude() : ''}
    ${noticeHtml}
    <section class="ek-panel">
      <div class="ek-panel__main">
        ${subjects.length
          ? html`<div class="ek-grid">${subjects.map((item, index) => subjectTile(item, index, met))}</div>`
          : html`<section class="card ruled ek-empty" data-empty tabindex="-1"><i class="tape tape--c" aria-hidden="true"></i>
              <h2 class="h3">No subjects yet</h2>
              <p class="small muted">${hasMarked
                ? 'You have no missed questions to review. Examki will add a question when you next drop marks.'
                : 'Mark your first eligible past-paper question in Practice. Questions you miss will appear here.'}</p>
              <a class="btn btn--primary btn--sm" href="${links.practice()}">Go to Practice</a>
            </section>`}
      </div>
      <div class="ek-side-wrap">
        <aside class="card ruled ek-side tilt-2" aria-labelledby="examki-today-title"><i class="tape tape--c" aria-hidden="true"></i>
          <h2 class="h3" id="examki-today-title">Today</h2>
          <p class="ek-side__big">${n(totalDue)} <span class="small muted">due</span></p>
          ${totalDue > 0 || quota.done > 0 ? goalBlock(quota) : ''}
          ${withDue.length ? html`<ul class="ek-side__list">${withDue.map((item) => html`<li>
            <span class="ek-dot" style="--sc:${item.colour}" aria-hidden="true"></span>
            <a class="linkbtn" href="${links.examki(item.id)}">${item.name}</a>
            <span class="small muted">${n(item.due)} due · ${n(item.active)} in play</span>
          </li>`)}</ul>` : ''}
          ${met
            ? html`<p class="small">Daily goal done.${waiting ? ` ${plural(waiting, 'more review is', 'more reviews are')} due, and will wait for tomorrow.` : ''}</p>
              ${waiting ? html`<button type="button" class="btn btn--sm" data-more>Do ${QUOTA.more} more</button>` : ''}`
            : itemsCount > 0
              ? html`<a class="btn btn--primary btn--sm" href="${links.examkiStudy()}" data-start>${icon('play', { size: 14 })} Start reviews</a>`
              : nextDue
                ? html`<p class="small muted">No reviews due. Next review ${dueMessage(nextDue)}.</p>`
                : unavailableCount
                  ? ''
                  : html`<p class="small muted">${hasMarked
                    ? 'You have no missed questions to review. Examki will add a question when you next drop marks.'
                    : 'Mark your first eligible past-paper question in Practice. Questions you miss will appear here.'}</p>
                    <a class="btn btn--sm" href="${links.practice()}">Go to Practice</a>`}
        </aside>
        ${dailyGoalHtml}
        ${examDatesHtml}
        ${retentionHtml}
      </div>
    </section>
    <footer class="ek-footer-help"><button type="button" class="linkbtn" data-examki-help>${icon('book', { size: 15 })} How it works</button></footer>
  </div>`;
}

function topicList(item) {
  const { topics, choice } = item;
  const editable = choice.mode === 'choose';
  if (!topics.length) {
    return html`<p class="small muted">These questions aren’t mapped to individual specification points yet.</p>`;
  }
  return html`<div class="card ek-points">
    ${topics.map((topic) => {
      const checkedCount = topic.points.filter((point) => point.included).length;
      const state = checkedCount === 0 ? 'none' : checkedCount === topic.points.length ? 'all' : 'part';
      const open = topic.due > 0 || state !== 'none';
      return html`<details class="ek-topic" ${open ? raw('open') : ''}>
        <summary>
          <span class="ek-topic__caret" aria-hidden="true">▸</span>
          ${editable
            ? html`<input type="checkbox" data-topic-toggle="${topic.id}" ${state === 'all' ? raw('checked') : ''} data-indeterminate="${state === 'part' ? '1' : '0'}" aria-label="Include ${topic.title}" />`
            : html`<span class="ek-tick" data-state="${state}" aria-hidden="true">${state === 'all' ? '✓' : state === 'part' ? '–' : ''}</span>`}
          <span class="${state === 'none' ? 'muted' : ''}">${topic.title}${state === 'none' ? ' (paused)' : ''}</span>
          <span class="small muted">${n(topic.due)} due · ${n(topic.total)} in deck</span>
        </summary>
        <div class="ek-topic__pts">
          ${topic.points.map((point) => html`<label class="ek-pt ${point.included ? '' : 'is-off'}">
            ${editable
              ? html`<input type="checkbox" data-point-toggle="${point.id}" ${point.included ? raw('checked') : ''} />`
              : html`<span class="ek-tick" data-state="${point.included ? 'all' : 'none'}" aria-hidden="true">${point.included ? '✓' : ''}</span>`}
            <span class="ek-pt__code">${point.code || '–'}</span>
            <span class="ek-pt__t">${point.title}</span>
            <span class="small muted">${n(point.due)} due · ${n(point.total)}</span>
          </label>`)}
        </div>
      </details>`;
    })}
  </div>`;
}

/** Subject-specific screen (#/complete/examki?subject=<id>): dedicated header, memory charts, spec-point toggles. */
export function examkiSubjectScreen({
  item, quota, itemsCount, memoryHtml, noticeHtml,
}) {
  const { id, name, board, code, colour, subject, due, scheduled, active, total, paused, nextDue, choice, counts } = item;
  const meta = [board, code].filter(Boolean).join(' ');
  const met = quota.met && itemsCount === 0;
  const waiting = Math.max(0, due - itemsCount);
  const option = (mode, title, note, count) => html`<label class="ek-opt ${choice.mode === mode ? 'is-on' : ''}">
    <input type="radio" name="ek-which" value="${mode}" data-choice-mode ${choice.mode === mode ? raw('checked') : ''} />
    <span><b>${title}</b><span class="small muted">${note}</span></span>
    <span class="ek-opt__n">${n(count)}</span>
  </label>`;

  return html`<div class="ek">
    <a class="linkbtn ek-back" href="${links.examki()}">← All subjects</a>
    ${noticeHtml}
    <header class="card ek-sethead" style="--sc:${colour}">
      <div class="ek-sethead__band">${pattern(subject)}${stamp}<span>Examki · ${name}${meta ? ` · ${meta}` : ''}</span></div>
      <div class="ek-sethead__body">
        <div>
          <h1 class="ek-sethead__title" tabindex="-1">${name}</h1>
          <p class="small muted">Past-paper questions where you dropped marks, brought back when you are about to forget them.</p>
          ${examLine(item.exam) ? html`<p class="small ek-exam"><b>${examLine(item.exam)}</b></p>` : ''}
          <div class="ek-stats">
            <span><b>${n(due)}</b>due now</span>
            <span><b>${n(scheduled)}</b>scheduled</span>
            <span><b>${n(active)}</b>in play</span>
            <span><b>${n(paused)}</b>paused</span>
          </div>
        </div>
        <div class="ek-sethead__go">
          ${met
            ? html`<p class="small">Daily goal done.</p>
              ${waiting ? html`<button type="button" class="btn btn--primary" data-more>Do ${QUOTA.more} more</button>` : ''}`
            : itemsCount > 0
              ? html`<a class="btn btn--primary ek-big" href="${links.examkiStudy(id)}" data-start>${icon('play', { size: 16 })} Start reviews (${n(itemsCount)})</a>`
              : html`<button type="button" class="btn ek-big" disabled>${active === 0 && total > 0 ? 'All paused' : 'Caught up'}</button>`}
          ${due > 0 || quota.done > 0 ? html`<p class="small muted">Daily goal: ${Math.min(quota.done, quota.goal)} of ${plural(quota.goal, 'question')} today</p>` : ''}
          ${due === 0 && nextDue ? html`<p class="small muted">Next review ${dueMessage(nextDue)}</p>` : ''}
        </div>
      </div>
    </header>
    ${total > 0 ? copyForClaude(id) : ''}

    ${memoryHtml}

    ${total > 0 ? html`<section class="card ruled ek-which" aria-labelledby="ek-which-title">
      <h2 class="h3" id="ek-which-title">Which ${name} questions do you want?</h2>
      <div class="ek-opts" role="radiogroup" aria-labelledby="ek-which-title">
        ${option('all', 'Everything in deck', `Every ${name} question you dropped marks on`, counts.all)}
        ${option('learnt', 'Only what I’ve learnt', 'Spec points you’ve ticked in My subjects. Updates when you tick more.', counts.learnt)}
        ${option('choose', 'Choose spec points', 'Turn individual topics or spec points on and off for Examki', counts.choose)}
      </div>
      ${choice.mode === 'learnt' ? html`<p class="small"><a class="hand" href="${links.subject(id)}">tick spec points in My subjects →</a></p>` : ''}
      ${topicList(item)}
    </section>` : ''}

    <footer class="ek-footer-help"><button type="button" class="linkbtn" data-examki-help>${icon('book', { size: 15 })} How it works</button></footer>
  </div>`;
}
