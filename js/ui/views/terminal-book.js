// Exercise-book look for the teacher terminal: a shelf of class books on the terminal home and an
// open book (overview + mark book) on each class page.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { icon } from '../icons.js';
import { patternMark } from '../patterns.js';
import { SUBJECT_SWATCHES } from '../subject-colours.js';
import { fmtPercent } from '../ui.js';

const DAY = 86400000;
const PERSONALISED = ['topic', 'mistakes'];
// The mark book shows this many of the latest homework and scrolls sideways when they do not fit.
const MARKBOOK_COLUMNS = 30;
export const classUrl = id => '#/teacher/class/' + encodeURIComponent(id);
export const pupilUrl = (classId, studentId) => classUrl(classId) + '/pupil/' + encodeURIComponent(studentId);
const homeworkHref = h => '#/teacher/' + (PERSONALISED.includes(h.kind) ? 'personalised' : 'results') + '/' + encodeURIComponent(h.homework_id);
const kindLabel = kind => ({ paper: 'Past paper', test: 'Test', questions: 'Questions', topic: 'Personalised: new topic', mistakes: 'Personalised: mistakes' })[kind] || 'Homework';
const dayLabel = d => new Date(d).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
export const subjectLine = s => s ? `${s.level} ${s.subject}` : 'No subject yet';
export const specLine = s => s ? `${s.board} ${s.spec_code}` : 'Choose one in Settings';
// Each class book keeps one colour, picked from its id, so two classes in one subject still look different.
const classColour = c => {
  let h = 0;
  for (const ch of String(c?.id ?? '')) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return SUBJECT_SWATCHES[h % SUBJECT_SWATCHES.length].hex;
};
export const coverStyle = c => `--sc:${classColour(c)}`;
const ragOf = pct => pct == null ? 'none' : pct >= 70 ? 'green' : pct >= 50 ? 'amber' : 'red';
const partsOf = snapshot => (snapshot?.groups || []).flatMap(g => g.parts || []);
// Shared classes: "you and Ms Hart".
export const teacherNames = (teachers = []) => {
  const names = [...teachers].sort((a, b) => b.is_me - a.is_me).map(t => t.is_me ? 'you' : t.display_name);
  return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names.at(-1);
};
const shared = c => (c.teachers || []).length > 1;
const isCurrent = h => new Date(h.due_at) >= Date.now() - DAY;

/** The subject a class is for: its own setting, else the subject of its homework. */
export function classSubject(c, subjects, homework = []) {
  const id = c.subject_id || homework.find(h => h.subject_id)?.subject_id;
  return id ? subjects.find(s => s.subject_id === id) || null : null;
}

const resultsFor = h => PERSONALISED.includes(h.kind)
  ? api.teacherPersonalisedResults({ p_homework_id: h.homework_id })
  : api.teacherHomeworkResults({ p_homework_id: h.homework_id });
const rowsOf = r => r?.students || r?.recipients || [];

/**
 * A class's homework with hand-in counts. Uses the class overview RPC; while that is not
 * deployed, counts come from each homework's results.
 * @returns {Promise<{homework: object[], results: Map}>}
 */
export async function classHomework(classId) {
  try {
    const overview = await api.teacherClassOverview(classId);
    if (Array.isArray(overview?.homework)) return { homework: overview.homework, results: new Map() };
  } catch { /* fall back below */ }
  const list = await api.teacherListHomework({ p_class_id: classId });
  const results = new Map();
  const homework = await Promise.all(list.map(async h => {
    const r = await resultsFor(h).catch(() => null);
    results.set(h.homework_id, r);
    const rows = rowsOf(r).filter(s => !s.empty);
    return { ...h, recipients: rows.length, submitted: rows.filter(s => s.submitted_at).length,
      started: rows.filter(s => s.started_at && !s.submitted_at).length, to_review: h.to_review ?? 0 };
  }));
  return { homework, results };
}

// ── Terminal home: the shelf ────────────────────────────────────────────────

function book(c, subject, homework, tilt) {
  const toMark = homework.reduce((n, h) => n + (h.to_review || 0), 0);
  const live = homework.filter(isCurrent).length;
  return html`<a class="tb-book tilt-${tilt}" href="${classUrl(c.id)}" style="${coverStyle(c)}">
    ${subject ? patternMark(subject) : ''}
    <span class="tb-label"><span class="tb-label__name">${c.name}</span><span class="tb-label__line">${subjectLine(subject)}</span><span class="tb-label__line">${specLine(subject)}</span>${shared(c) ? html`<span class="tb-label__with">with ${teacherNames(c.teachers.filter(t => !t.is_me))}</span>` : ''}</span>
    <span class="tb-book__foot"><span>${(c.members || []).length} ${(c.members || []).length === 1 ? 'pupil' : 'pupils'}${live ? ` · ${live} live` : ''}</span>${toMark ? html`<span class="tb-flag">${toMark} to mark</span>` : ''}</span>
  </a>`;
}

function weekDays() {
  const start = new Date(); start.setHours(0, 0, 0, 0);
  const dow = start.getDay();
  start.setDate(start.getDate() + (dow === 6 ? 2 : dow === 0 ? 1 : 1 - dow)); // Monday of this school week
  return Array.from({ length: 7 }, (_, i) => new Date(start.getTime() + i * DAY));
}

function weekPlanner(entries) {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const dueOn = day => entries.filter(e => { const d = new Date(e.h.due_at); d.setHours(0, 0, 0, 0); return d.getTime() === day.getTime(); });
  // Saturday and Sunday only appear when something is due on them.
  const days = weekDays().filter((day, i) => i < 5 || dueOn(day).length);
  return html`<section class="card ruled tb-planner"><i class="tape tape--c" aria-hidden="true"></i>
    <h2 class="card__title">This week’s hand-ins</h2>
    <div class="tb-week" style="--days:${days.length}">${days.map(day => {
      const due = dueOn(day);
      const isToday = day.getTime() === today.getTime();
      return html`<div class="tb-day${isToday ? ' is-today' : ''}${due.length ? '' : ' is-empty'}">
        <span class="tb-day__d">${day.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric' })}${isToday ? ' · today' : ''}</span>
        ${due.length ? due.map(({ h, c }) => html`<a class="tb-chip" style="${coverStyle(c)}" href="${homeworkHref(h)}"><b>${h.title}</b>
          <span>${c.name} · ${h.submitted ?? 0}/${h.recipients ?? 0}${h.to_review ? html` · <b class="tb-chip__mark">${h.to_review} to mark</b>` : ''}</span></a>`) : html`<span class="small muted">nothing due</span>`}
      </div>`;
    })}</div></section>`;
}

/** Terminal home. `perClass` is [{ c, subject, homework }]; `newClass` is the new-class form. */
export function shelf(perClass, newClass) {
  const entries = perClass.flatMap(({ c, subject, homework }) => homework.map(h => ({ h, c, subject })));
  return html`<p class="hand tb-hand">${perClass.length ? 'pick up an exercise book' : 'make your first class to get its join code'}</p>
    <div class="tb-shelf">
      ${perClass.map(({ c, subject, homework }, i) => book(c, subject, homework, [1, 3, 2, 4][i % 4]))}
      <button type="button" class="tb-book tb-book--new" data-new-class aria-expanded="${perClass.length ? 'false' : 'true'}" aria-controls="tb-new-class">
        <span class="tb-plus" aria-hidden="true">+</span><b>New class</b><span class="small">choose a subject</span></button>
    </div>
    <section class="card ruled tb-newclass" id="tb-new-class" ${perClass.length ? 'hidden' : ''}><h2 class="card__title">New class</h2>${newClass}</section>
    ${perClass.length ? weekPlanner(entries) : ''}`;
}

// ── Class page: the open book ──────────────────────────────────────────────

async function loadMarkbookColumns(columns) {
  return Promise.all(columns.map(async ({ h, r, grades }) => {
    const [result, reviewGrades] = await Promise.all([
      r ?? resultsFor(h).catch(() => null),
      grades ?? api.teacherHomeworkReviewGrades({ p_homework_id: h.homework_id }).catch(() => null),
    ]);
    return {
      h,
      r: Array.isArray(result?.students) || Array.isArray(result?.recipients) ? result : null,
      grades: Array.isArray(reviewGrades) ? reviewGrades : null,
    };
  }));
}

const columnUnavailable = ({ r, grades }) => r == null || grades == null;

function markbookData(loaded, members) {
  const now = Date.now();
  const cell = ({ h, r, grades }, studentId) => {
    if (r == null) return { status: 'unavailable' };
    const row = rowsOf(r).find(s => s.student_id === studentId);
    if (!row || row.empty) return { status: 'none' };
    if (!row.submitted_at) return { status: row.started_at ? 'started' : new Date(h.due_at) < now ? 'missing' : 'waiting' };
    if (grades == null) return { status: 'unavailable' };
    const parts = partsOf(row.snapshot || r.snapshot);
    const teacher = new Map(grades.filter(g => g.student_id === studentId).map(g => [g.question_id, g.mark]));
    const markOf = a => teacher.get(a.question_id) ?? a.mark;
    // Answers nobody has marked yet are not zeros: the cell asks the teacher to mark them instead.
    const unmarked = (row.answers || []).filter(a => markOf(a) == null).length;
    if (unmarked) return { status: 'tomark', unmarked, href: `#/teacher/review/${encodeURIComponent(h.homework_id)}/${encodeURIComponent(studentId)}${PERSONALISED.includes(h.kind) ? '?p=1' : ''}`, late: new Date(row.submitted_at) > new Date(h.due_at) };
    const mark = (row.answers || []).reduce((n, a) => n + (markOf(a) ?? 0), 0);
    const max = parts.reduce((n, p) => n + (p.maxMarks || 0), 0) || (row.answers || []).reduce((n, a) => n + (a.max_marks || 0), 0);
    return { status: 'done', mark, max, pct: max ? Math.round(100 * mark / max) : null, late: new Date(row.submitted_at) > new Date(h.due_at) };
  };
  const rows = [...members].sort((a, b) => a.display_name.localeCompare(b.display_name)).map(m => {
    const cells = loaded.map(col => cell(col, m.student_id));
    const done = cells.filter(x => x.status === 'done' && x.pct != null);
    const incomplete = cells.some(x => x.status === 'unavailable');
    const avg = !incomplete && done.length ? Math.round(done.reduce((n, x) => n + x.pct, 0) / done.length) : null;
    return { m, cells, avg, incomplete };
  });
  const max = ({ h, r }) => PERSONALISED.includes(h.kind) ? null : partsOf(r?.snapshot).reduce((n, p) => n + (p.maxMarks || 0), 0) || null;
  return {
    columns: loaded.map(col => ({ h: col.h, max: max(col), unavailable: columnUnavailable(col) })),
    rows,
    incomplete: loaded.some(columnUnavailable),
  };
}

function markCell(x) {
  if (x.status === 'done') return html`<td data-rag="${ragOf(x.pct)}" title="${x.pct}%">${x.mark}<span class="tb-mb__of">/${x.max}</span>${x.late ? html`<span class="tb-mb__late">late</span>` : ''}</td>`;
  if (x.status === 'tomark') return html`<td class="tb-mb__tomark"><a href="${x.href}">mark</a>${x.late ? html`<span class="tb-mb__late">late</span>` : ''}</td>`;
  const text = { started: 'started', missing: 'missing', waiting: '–', none: 'n/a', unavailable: 'Unavailable' }[x.status];
  return html`<td class="tb-mb__${x.status}">${text}</td>`;
}

function markbook(classId, data) {
  if (!data.rows.length) return html`<p>Pupils appear here after they join with your code.</p>`;
  return html`<div class="tb-mb-wrap" data-markbook tabindex="0" role="region" aria-label="Mark book, scrolls sideways"><table class="tb-mb">
    <thead><tr><th scope="col">Pupil</th>
      ${data.columns.map(({ h, max, unavailable }) => html`<th scope="col"><a href="${homeworkHref(h)}">${h.title}</a><span>${dayLabel(h.due_at)}${max ? ` · /${max}` : ''}</span>${unavailable ? html`<span>Marks unavailable</span>` : ''}</th>`)}
      <th scope="col" class="tb-mb__avg">Avg</th><th scope="col" class="tb-mb__act"><span class="sr-only">Actions</span></th></tr></thead>
    <tbody>${data.rows.map(({ m, cells, avg, incomplete }) => html`<tr>
      <th scope="row"><span class="tb-mb__who">${m.display_name}${m.sharing ? '' : html`<span class="tb-private" title="Their Data Hub is private">private</span>`}
        <button type="button" class="tb-remove" data-remove="${m.student_id}" aria-label="Remove ${m.display_name} from this class" title="Remove from class">${icon('x', { size: 14 })}</button></span></th>
      ${cells.map(markCell)}
      <td class="tb-mb__avg">${incomplete ? html`<span title="Average unavailable"><span aria-hidden="true">–</span><span class="sr-only">Unavailable</span></span>` : avg == null ? '–' : fmtPercent(avg)}</td>
      <td class="tb-mb__act"><a class="btn btn--sm" href="${pupilUrl(classId, m.student_id)}">Progress</a></td>
    </tr>`)}</tbody></table></div>
    <p class="small muted">Newest homework on the right${data.columns.length >= MARKBOOK_COLUMNS ? html`, up to the last ${MARKBOOK_COLUMNS} (Export has the rest)` : ''}. Green, amber and red use the same score colours as the Data Hub. Teacher marks replace self-marks where you have marked. <b>mark</b> means handed in and waiting for you.</p>`;
}

/** A class's exercise-book cover header, for any class page (class home, data hub, homework). */
export function coverHeader(c, subject, actions = '') {
  return html`<header class="tb-head" style="${coverStyle(c)}">
      <div class="tb-cover">${subject ? patternMark(subject) : ''}
        <div class="tb-label"><span class="tb-label__name">${c.name}</span><span class="tb-label__line">${subject ? `${subjectLine(subject)} · ${specLine(subject)}` : html`No subject yet. <a href="${classUrl(c.id)}/settings">Choose one in Settings</a>`}</span>
          ${shared(c) ? html`<span class="tb-label__with">Taught by ${teacherNames(c.teachers)}</span>` : ''}</div></div>
      ${actions ? html`<div class="tb-actions">${actions}</div>` : ''}</header>`;
}

const scheduled = h => h.visible_at && Date.parse(h.visible_at) > Date.now();

/** Class page header (cover + actions) and the open book. */
export async function openBook(c, subject, { homework, results }, hub) {
  const invitation = new URL('#/join/' + encodeURIComponent(c.join_code), location.href).href;
  const current = homework.filter(isCurrent).sort((a, b) => new Date(a.due_at) - new Date(b.due_at));
  const finished = homework.filter(h => !isCurrent(h)).sort((a, b) => new Date(b.due_at) - new Date(a.due_at)).slice(0, 2);
  const toMark = homework.reduce((n, h) => n + (h.to_review || 0), 0);
  const recent = [...homework].sort((a, b) => new Date(b.due_at) - new Date(a.due_at)).slice(0, MARKBOOK_COLUMNS).reverse();
  let columns = await loadMarkbookColumns(recent.map(h => ({ h, r: results.get(h.homework_id) })));
  let data = markbookData(columns, c.members);
  const classAverage = () => {
    if (hub?.average_pct != null) return fmtPercent(hub.average_pct);
    if (data.incomplete) return 'Unavailable';
    const scored = data.rows.filter(row => row.avg != null);
    return scored.length ? fmtPercent(scored.reduce((total, row) => total + row.avg, 0) / scored.length) : '–';
  };
  const hwRow = h => html`<a class="tb-hw" href="${homeworkHref(h)}"><span class="tb-due">${dayLabel(h.due_at)}</span>
    <span class="tb-grow"><b>${h.title}</b><span class="small muted">${kindLabel(h.kind)}${h.average_pct != null ? ` · average ${fmtPercent(h.average_pct)}` : ''}${h.set_by ? ` · set by ${h.set_by}` : ''}</span>
      ${scheduled(h) || h.extensions ? html`<span class="hm-item__tags">${scheduled(h) ? html`<span class="tag hm-tag hm-tag--sched">Appears ${dayLabel(h.visible_at)}</span>` : ''}${h.extensions ? html`<span class="tag hm-tag hm-tag--ext">${h.extensions} ${h.extensions === 1 ? 'extension' : 'extensions'}</span>` : ''}</span>` : ''}</span>
    ${h.to_review ? html`<span class="tb-flag tb-flag--mark">${h.to_review} to mark</span>` : ''}<span class="tb-count">${h.submitted ?? 0}/${h.recipients ?? 0}</span></a>`;
  const firstToMark = [...homework].filter(h => h.to_review).sort((a, b) => new Date(a.due_at) - new Date(b.due_at))[0];
  const content = html`${coverHeader(c, subject, html`
        <a class="btn btn--primary" href="${classUrl(c.id)}/homework">${icon('plus', { size: 16 })}<span>Set homework</span></a>
        <a class="btn" href="${classUrl(c.id)}/hub">Class data hub</a>
        <a class="btn" href="${classUrl(c.id)}/settings">${icon('sliders', { size: 16 })}<span>Settings</span></a>`)}
    <div class="tb-spread">
      <section class="tb-page ruled" aria-labelledby="tb-overview">
        <h2 class="card__title" id="tb-overview">Overview</h2>
        <div class="tb-facts"><p><b>${c.members.length}</b> ${c.members.length === 1 ? 'pupil' : 'pupils'}</p><p><b data-class-average>${classAverage()}</b> class average</p><p><b>${toMark}</b> answers to mark</p></div>
        ${toMark ? html`<a class="tb-markcall" href="${homeworkHref(firstToMark)}"><span class="hand tb-note">${toMark} ${toMark === 1 ? 'answer is' : 'answers are'} waiting for your mark</span><span class="btn btn--primary btn--sm">Start marking →</span></a>` : ''}
        <h3 class="tb-h">Live homework</h3>
        ${current.length ? current.map(hwRow) : html`<p class="muted">Nothing is due. Set some with the button above.</p>`}
        ${finished.length ? html`<h3 class="tb-h">Recently finished</h3>${finished.map(hwRow)}` : ''}
        ${hub?.weakest ? html`<p class="small">Weakest spec point: <b>${hub.weakest}</b> · <a href="${classUrl(c.id)}/hub">Class data hub</a></p>` : ''}
        <div class="tb-join"><span class="small muted">Join code</span> <b data-join-code>${c.join_code}</b>
          <button type="button" class="btn btn--sm" data-copy="${invitation}">Copy join link</button></div>
        ${c.teachers ? html`<div class="tb-teachers"><span class="small muted">Teachers</span>
          <span class="tb-teachers__names">${[...c.teachers].sort((a, b) => b.is_me - a.is_me).map(t => html`<span class="tb-teacher">${t.is_me ? 'You' : t.display_name}${t.role === 'owner' ? html` <span class="small muted">(owner)</span>` : ''}</span>`)}</span>
          <a class="small" href="${classUrl(c.id)}/settings#teachers">${shared(c) ? 'Add or remove' : 'Add a teacher'}</a></div>` : ''}
      </section>
      <section class="tb-page tb-page--r" aria-labelledby="tb-markbook" data-markbook-panel>
        ${markbookPanel(c.id, data)}
      </section>
    </div>`;

  function wireMarkbook(root) {
    const panel = root.querySelector('[data-markbook-panel]');
    let stopObserving = initMarkbook(panel);
    panel.addEventListener('click', async event => {
      const retry = event.target.closest('[data-retry-markbook]');
      if (!retry) return;
      retry.disabled = true;
      columns = await loadMarkbookColumns(columns);
      if (!panel.isConnected) return;
      data = markbookData(columns, c.members);
      const scrollLeft = panel.querySelector('[data-markbook]')?.scrollLeft;
      stopObserving?.();
      setHtml(panel, markbookPanel(c.id, data));
      stopObserving = initMarkbook(panel, scrollLeft);
      root.querySelector('[data-class-average]').textContent = classAverage();
      (panel.querySelector('[data-retry-markbook]') || panel.querySelector('#tb-markbook')).focus();
    });
    return () => stopObserving?.();
  }
  return { content, wireMarkbook };
}

function markbookPanel(classId, data) {
  const hasMarks = data.rows.length && data.columns.length;
  return html`<div class="tb-row"><h2 class="card__title" id="tb-markbook" tabindex="-1">Mark book</h2>
    ${hasMarks ? html`<span class="tb-mb-nav" data-markbook-nav hidden>
      <button type="button" class="btn btn--sm" data-scroll-markbook="-1" aria-label="Show older homework">← Older</button>
      <button type="button" class="btn btn--sm" data-scroll-markbook="1" aria-label="Show newer homework">Newer →</button></span>
      <button type="button" class="btn btn--sm" data-export>${icon('download', { size: 16 })}<span>Export</span></button>` : ''}</div>
    ${data.incomplete ? html`<div class="row"><p class="small" role="status">Some marks are temporarily unavailable. Averages that depend on those marks are hidden.</p>
      <button type="button" class="btn btn--sm" data-retry-markbook>Retry marks</button></div>` : ''}
    ${markbook(classId, data)}`;
}

/**
 * Wires the mark book's sideways scroll: starts at the newest homework (right end), shows the
 * Older/Newer buttons only when the grid is wider than the page, and keeps them in step with scrolling.
 */
function initMarkbook(root, scrollLeft) {
  const wrap = root.querySelector('[data-markbook]');
  const nav = root.querySelector('[data-markbook-nav]');
  if (!wrap) return;
  const [older, newer] = nav ? nav.querySelectorAll('button') : [];
  const update = () => {
    const overflow = wrap.scrollWidth - wrap.clientWidth > 2;
    wrap.classList.toggle('is-scrollable', overflow);
    wrap.classList.toggle('at-start', wrap.scrollLeft <= 2);
    wrap.classList.toggle('at-end', wrap.scrollLeft >= wrap.scrollWidth - wrap.clientWidth - 2);
    if (nav) nav.hidden = !overflow;
    if (older) older.disabled = wrap.scrollLeft <= 2;
    if (newer) newer.disabled = wrap.scrollLeft >= wrap.scrollWidth - wrap.clientWidth - 2;
  };
  // Start on the newest homework. On phones the average and Progress columns scroll with the grid,
  // so stop with the newest homework at the right edge rather than at the very end.
  const heads = wrap.querySelectorAll('thead th');
  const newest = heads[heads.length - 3];
  const avgSticky = getComputedStyle(heads[heads.length - 2]).position === 'sticky';
  wrap.scrollLeft = scrollLeft ?? (avgSticky || !newest ? wrap.scrollWidth : newest.offsetLeft + newest.offsetWidth - wrap.clientWidth);
  wrap.addEventListener('scroll', update, { passive: true });
  const observer = new ResizeObserver(update);
  observer.observe(wrap);
  nav?.addEventListener('click', event => {
    const button = event.target.closest('[data-scroll-markbook]');
    if (!button) return;
    const column = wrap.querySelector('thead th:nth-child(2)')?.offsetWidth || 120;
    wrap.scrollBy({ left: Number(button.dataset.scrollMarkbook) * column * 3, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  update();
  return () => observer.disconnect();
}
