// Whole-class Data Hub for teachers: class averages per spec point and per question, and the
// mistakes the class keeps making. Homework marks are always included. Practice from a pupil's
// own Data Hub is included only for pupils who chose to share it with this class.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { plural } from '../../core/utils.js';
import { RAG } from '../../config/app.config.js';
import { getBundle, specIndex } from '../../data/content-repository.js';
import { observeExaminerReports, reportFold, reportQuestionLabel } from '../../data/examiner-reports.js';
import { classMastery, classSummary, filterRecords, gaps, latestPerPupil, questionStats } from '../../engine/class-hub.js';
import { emptyState, fmtPercent, meter, ragBadge } from '../ui.js';
import { coverHeader } from './terminal-book.js';
import { icon } from '../icons.js';

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'mistakes', label: 'Mistakes' },
  { id: 'spec', label: 'Spec points' },
  { id: 'questions', label: 'Questions' },
  { id: 'pupils', label: 'Pupils' },
];
const PERIODS = [
  { id: '4w', label: 'Last 4 weeks', days: 28 },
  { id: 'term', label: 'This term', days: 120 },
  { id: 'all', label: 'All time', days: null },
];
const MARKED_BY = { self: 'self-marked', teacher: 'teacher marked', ai: 'AI marked' };

/** A row of small dots, one per pupil, coloured by how they did. Shows spread at a glance. */
function dots(byPupil, names) {
  const sorted = [...byPupil].sort((a, b) => a[1] - b[1]);
  return html`<span class="classhub-dots" role="img" aria-label="${sorted.map(([id, value]) => `${names.get(id) || 'Pupil'} ${Math.round(value)}%`).join(', ')}">
    ${sorted.map(([, value]) => html`<i data-rag="${value >= RAG.green ? 'green' : value >= RAG.amber ? 'amber' : 'red'}"></i>`)}</span>`;
}

const spreadText = (entry) => entry.kind === 'whole_class' ? `${entry.below} of ${entry.pupils} pupils below ${RAG.amber}%`
  : entry.below ? `${entry.below} of ${entry.pupils} below ${RAG.amber}%` : `All ${entry.pupils} at ${RAG.amber}% or more`;

export async function mount(element, context) {
  const { classId } = context.params;
  const query = context.query || {};
  const tab = TABS.some((t) => t.id === query.tab) ? query.tab : 'overview';
  const period = PERIODS.find((p) => p.id === query.period) || PERIODS[1];
  const includePractice = query.from !== 'homework';
  const layout = query.layout === 'report' ? 'report' : 'tabs';

  const data = await api.teacherClassHub(classId);
  const bundle = await getBundle(data.subject_id);
  const title = 'Class data hub';
  context.setTitle(`${data.name}: ${title}`);
  const names = new Map(data.pupils.map((p) => [p.student_id, p.display_name]));
  const since = period.days ? new Date(Date.now() - period.days * 86400000).toISOString() : null;
  const records = filterRecords(data.records, { includePractice, since });
  const perPupil = latestPerPupil(records);
  const mastery = classMastery(perPupil, bundle.questionsById, specIndex);
  const questions = questionStats(perPupil, records).filter((q) => bundle.questionsById.has(q.question_id));
  const summary = classSummary(perPupil, records, data.pupils);
  const found = gaps(mastery, specIndex);
  const classHref = `#/teacher/class/${encodeURIComponent(classId)}`;
  const pupilHref = (id) => `${classHref}/pupil/${encodeURIComponent(id)}`;
  const href = (next) => {
    const q = { tab, period: period.id, from: includePractice ? null : 'homework', layout: layout === 'report' ? 'report' : null, ...next };
    const params = new URLSearchParams(Object.entries(q).filter(([, v]) => v));
    return `${classHref}/hub${params.size ? `?${params}` : ''}`;
  };

  const questionName = (id) => {
    const q = bundle.questionsById.get(id);
    const paper = bundle.papersById.get(q?.paper_id);
    return { label: q ? reportQuestionLabel(q) : id, paper: paper?.title || paper?.paper_code || '', q, paperRecord: paper };
  };
  const shortName = (id) => { const { label, q } = questionName(id); return q?.year ? `${label} ${q.series || ''} ${q.year}`.replace(/\s+/g, ' ') : label; };
  const pointsOf = (id) => (bundle.questionsById.get(id)?.primary_spec_points || []);
  const questionsOn = (pointId) => questions.filter((q) => pointsOf(q.question_id).some((p) => specIndex.lineage(p).some((n) => n.id === pointId)));

  // ───────────────────────────── shared pieces ─────────────────────────────
  const questionRow = (q, { open = false } = {}) => {
    const { label, paper, q: question, paperRecord } = questionName(q.question_id);
    return html`<details class="fold fold--row classhub-q" ${open ? 'open' : ''}>
      <summary>
        <span class="fold__title"><strong>${label}</strong> <span class="small muted">${paper}</span></span>
        <span class="small muted nowrap">${q.averageMarks.toFixed(1)} / ${q.max_marks} average</span>
        <span class="topicbar">${meter(q.average, q.rag, `${label}: ${fmtPercent(q.average)}`)}</span>
        <span class="topicbar__value">${ragBadge(q.rag, q.average, { label: false })}</span>
      </summary>
      <div class="stack stack--sm classhub-q__body">
        <p class="small">${pointsOf(q.question_id).map((id) => html`<span class="tag">${specIndex.label(id)}</span> `)}</p>
        <p class="small muted">${plural(q.pupils, 'pupil')} answered · ${q.full} full marks · ${q.zero} scored 0 · ${spreadText(q)}</p>
        <div class="classhub-marks">${[...q.byPupil].sort((a, b) => a[1].marks_awarded - b[1].marks_awarded).map(([id, attempt]) => html`<a class="classhub-mark" href="${pupilHref(id)}" data-rag="${(attempt.marks_awarded / attempt.max_marks) * 100 >= RAG.green ? 'green' : (attempt.marks_awarded / attempt.max_marks) * 100 >= RAG.amber ? 'amber' : 'red'}">
          <span>${names.get(id)}</span><b>${attempt.marks_awarded}/${attempt.max_marks}</b><small>${MARKED_BY[attempt.marked_by]}</small></a>`)}</div>
        ${q.feedback.length ? html`<div class="classhub-notes"><p class="small"><strong>Your feedback on this question</strong></p>${q.feedback.map((f) => html`<blockquote class="small">“${f.text}” <span class="muted">to ${names.get(f.student_id)}</span></blockquote>`)}</div>` : ''}
        ${question && paperRecord ? reportFold({ key: `classhub:${q.question_id}`, units: [question], paper: paperRecord }) : ''}
        <p class="row"><a class="btn btn--sm btn--ghost" href="${classHref}/homework?questions=${encodeURIComponent(q.question_id)}">Set as homework</a></p>
      </div>
    </details>`;
  };

  const gapCard = (gap, { names: showNames = false } = {}) => {
    const worst = questionsOn(gap.id).slice(0, 2);
    return html`<li class="classhub-gap">
      <div class="classhub-gap__head"><span class="pointlist__title">${specIndex.label(gap.id)}</span>${ragBadge(gap.rag, gap.average, { label: false })}</div>
      <div class="classhub-gap__meta small muted">${dots(gap.byPupil, names)} ${spreadText(gap)}</div>
      ${showNames ? html`<p class="small">Struggling: ${gap.struggling.map((id, i) => html`${i ? ', ' : ''}<a href="${pupilHref(id)}">${names.get(id)}</a>`)}</p>` : ''}
      ${worst.length ? html`<p class="small muted">Lowest: ${worst.map((q, i) => html`${i ? ' · ' : ''}${shortName(q.question_id)} (${fmtPercent(q.average)})`)}</p>` : ''}
    </li>`;
  };

  // ───────────────────────────── sections ─────────────────────────────
  const stats = () => html`<section class="grid grid--stats" aria-label="Summary">
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Class average</span>
      <span class="stat__value">${fmtPercent(summary.average)}</span><span class="stat__note">${ragBadge(summary.rag)}</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Pupils with marks</span>
      <span class="stat__value">${summary.pupilsWithData}<span class="stat__of"> / ${summary.pupils}</span></span>
      <span class="stat__note">${summary.sharing} share their revision too</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Answers marked</span>
      <span class="stat__value">${summary.answers}</span><span class="stat__note">${plural(questions.length, 'different question')}</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">How they were marked</span>
      <span class="classhub-mix">${Object.entries(summary.markedBy).filter(([, n]) => n).map(([k, n]) => html`<span><b>${Math.round((n / Math.max(1, summary.answers)) * 100)}%</b> ${MARKED_BY[k]}</span>`)}</span></div>
  </section>`;

  const overview = () => html`<div class="stack stack--lg">
    ${stats()}
    <div class="grid grid--2 classhub-pair">
      <section class="card ruled tilt-2"><i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Reteach to the whole class</h2><span class="small muted">Most pupils below ${RAG.amber}%</span></div>
        ${found.wholeClass.length ? html`<ul class="classhub-gaps">${found.wholeClass.slice(0, 4).map((g) => gapCard(g))}</ul>` : html`<p class="muted">No spec point is weak across the whole class.</p>`}
        <p><a class="btn btn--sm" href="${href({ tab: 'mistakes' })}">See common mistakes</a></p>
      </section>
      <section class="card ruled tilt-4"><i class="tape tape--l" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Support a few pupils</h2><span class="small muted">Some pupils below ${RAG.amber}%</span></div>
        ${found.somePupils.length ? html`<ul class="classhub-gaps">${found.somePupils.slice(0, 4).map((g) => gapCard(g, { names: true }))}</ul>` : html`<p class="muted">Nothing to flag.</p>`}
      </section>
    </div>
    <section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Questions the class found hardest</h2><a class="small" href="${href({ tab: 'questions' })}">All ${questions.length} questions</a></div>
      ${questions.slice(0, 5).map((q) => questionRow(q))}
    </section>
  </div>`;

  const specTab = () => html`<div class="stack">
    <p class="small muted">Class average is the mean of each pupil's score, using each pupil's latest attempt at every question. The dots show every pupil from lowest to highest.
      ${ragBadge('green')} ${RAG.green}% or more ${ragBadge('amber')} ${RAG.amber}–${RAG.green - 1}% ${ragBadge('red')} below ${RAG.amber}%</p>
    ${bundle.spec.sections.map((section) => html`<section class="card ruled tilt-4"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">${section.title}</h2>
        ${mastery.get(section.id) ? ragBadge(mastery.get(section.id).rag, mastery.get(section.id).average) : html`<span class="small muted">No marks yet</span>`}</div>
      ${section.topics.map((topic) => {
        const entry = mastery.get(topic.id);
        return html`<details class="fold fold--row">
          <summary>
            <span class="fold__title"><span class="tree__code">${topic.code}</span> ${topic.title}</span>
            <span class="small muted nowrap">${entry ? spreadText(entry) : 'No marks yet'}</span>
            <span class="topicbar">${entry ? meter(entry.average, entry.rag, `${topic.title}: ${fmtPercent(entry.average)}`) : meter(0, 'none', 'No marks')}</span>
            <span class="topicbar__value">${entry ? ragBadge(entry.rag, entry.average, { label: false }) : html`<span class="small muted">—</span>`}</span>
          </summary>
          <ul class="pointlist classhub-points">${topic.points.map((point) => {
            const p = mastery.get(point.id);
            return html`<li><span class="tree__code">${point.code}</span><span class="pointlist__title">${point.title}</span>
              <span class="nowrap">${p ? dots(p.byPupil, names) : ''}</span>
              <span class="nowrap">${p ? ragBadge(p.rag, p.average, { label: false }) : html`<span class="small muted">No marks</span>`}</span></li>`;
          })}</ul>
        </details>`;
      })}
    </section>`)}
  </div>`;

  const questionsTab = () => html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
    <div class="card__head"><h2 class="card__title">Every question the class has answered</h2><span class="small muted">Lowest average first</span></div>
    ${questions.length ? questions.map((q) => questionRow(q)) : emptyState({ title: 'No marked answers yet', text: 'Questions appear here once pupils hand in homework.' })}
  </section>`;

  const pupilsTab = () => {
    const topics = bundle.spec.sections.flatMap((s) => s.topics).filter((t) => mastery.has(t.id));
    return html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Each pupil by topic</h2><span class="small muted">Tap a name for their progress</span></div>
      <div class="table-wrap classhub-grid"><table class="table table--compact">
        <thead><tr><th>Pupil</th><th class="num">Overall</th>${topics.map((t) => html`<th class="num" title="${t.title}">${t.code}</th>`)}</tr></thead>
        <tbody>${data.pupils.map((pupil) => {
          const latest = perPupil.get(pupil.student_id);
          const list = latest ? [...latest.values()] : [];
          const max = list.reduce((s, a) => s + a.max_marks, 0);
          const overall = max ? (list.reduce((s, a) => s + a.marks_awarded, 0) / max) * 100 : null;
          return html`<tr><td><a href="${pupilHref(pupil.student_id)}">${pupil.display_name}</a>${pupil.sharing ? '' : html` <span class="small muted classhub-hwonly" title="Homework only">(homework only)</span>`}</td>
            <td class="num">${overall == null ? html`<span class="muted">—</span>` : ragBadge(overall >= RAG.green ? 'green' : overall >= RAG.amber ? 'amber' : 'red', overall, { label: false })}</td>
            ${topics.map((t) => {
              const value = mastery.get(t.id).byPupil.get(pupil.student_id);
              return html`<td class="num classhub-cell" data-rag="${value == null ? 'none' : value >= RAG.green ? 'green' : value >= RAG.amber ? 'amber' : 'red'}">${value == null ? '—' : Math.round(value)}</td>`;
            })}</tr>`;
        })}</tbody>
        <tfoot><tr><th>Class</th><th class="num">${fmtPercent(summary.average)}</th>${topics.map((t) => html`<th class="num">${Math.round(mastery.get(t.id).average)}</th>`)}</tr></tfoot>
      </table></div>
      <p class="small muted">${topics.map((t, i) => html`${i ? ' · ' : ''}<b>${t.code}</b> ${t.title}`)}</p>
    </section>`;
  };

  const aiCard = () => {
    const summary = data.ai_summary;
    if (!data.ai_enabled) return html`<section class="card ruled classhub-ai"><div class="card__head"><h2 class="card__title">${icon('sparkle', { size: 18 })} Patterns in written answers</h2></div>
      <p class="small muted">Turn on AI marking in <a href="${classHref}/settings">classroom settings</a> to get a short summary of the mistakes that keep coming up in pupils' written answers.</p></section>`;
    return html`<section class="card ruled classhub-ai" data-ai-card><i class="tape tape--l" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">${icon('sparkle', { size: 18 })} Patterns in written answers</h2>${summary ? html`<span class="tag">AI summary · ${plural(summary.answers || 0, 'answer')} read</span>` : ''}</div>
      ${summary?.points?.length ? html`<ol class="classhub-ai__list">${summary.points.map((p) => html`<li><strong>${p.title}</strong><p class="small">${p.detail}</p><p class="small muted">${plural(p.pupils, 'pupil')} · ${(p.question_ids || []).map(shortName).join(', ')}</p></li>`)}</ol>`
        : summary ? html`<p class="small">No mistake came up in more than one pupil's answers.</p>`
          : html`<p class="small muted">AI reads the typed homework answers on the questions the class scored lowest on and lists the mistakes that come up more than once. Pupils' names are not sent.</p>`}
      ${summary ? html`<p class="small muted">Written by AI from pupils' typed homework answers. Check it against the answers before reteaching. Made ${new Date(summary.updated_at).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })}.</p>` : ''}
      <p class="row"><button class="btn btn--sm ${summary ? 'btn--ghost' : 'btn--primary'}" type="button" data-summarise>${summary ? 'Make a new summary' : 'Summarise mistakes in written answers'}</button><span class="small muted" data-ai-status role="status"></span></p>
    </section>`;
  };

  const mistakesTab = () => {
    const all = [...found.wholeClass.map((g) => ({ ...g, scope: 'whole' })), ...found.somePupils.map((g) => ({ ...g, scope: 'some' }))];
    return html`<div class="stack stack--lg">
      ${aiCard()}
      ${all.length ? all.slice(0, 4).map((gap) => {
        const worst = questionsOn(gap.id).filter((q) => q.average < RAG.green).slice(0, 3);
        return html`<section class="card ruled tilt-2 classhub-mistake"><i class="tape tape--l" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">${specIndex.label(gap.id)}</h2>${ragBadge(gap.rag, gap.average)}</div>
          <p class="small"><span class="tag ${gap.scope === 'whole' ? 'classhub-tag--whole' : ''}">${gap.scope === 'whole' ? 'Whole-class misunderstanding' : 'A few pupils'}</span>
            ${dots(gap.byPupil, names)} ${spreadText(gap)}${gap.scope === 'some' ? html`: ${gap.struggling.map((id, i) => html`${i ? ', ' : ''}<a href="${pupilHref(id)}">${names.get(id)}</a>`)}` : ''}</p>
          ${worst.length ? html`<h3 class="small">Where marks were lost</h3>${worst.map((q, i) => questionRow(q, { open: i === 0 && gap.scope === 'whole' }))}` : ''}
          <p class="row"><a class="btn btn--sm btn--primary" href="${classHref}/homework?spec=${encodeURIComponent(gap.id)}${gap.scope === 'some' ? `&pupils=${gap.struggling.join(',')}` : ''}">Set homework on this${gap.scope === 'some' ? ` for ${plural(gap.struggling.length, 'pupil')}` : ''}</a></p>
        </section>`;
      }) : emptyState({ title: 'No common mistakes yet', text: 'Mistakes show here once at least two pupils have answered questions on the same spec point.' })}
    </div>`;
  };

  const SECTIONS = { overview, mistakes: mistakesTab, spec: specTab, questions: questionsTab, pupils: pupilsTab };
  const hasData = records.length > 0;
  const body = !hasData ? emptyState({ iconName: 'chart', title: 'No marks yet', text: 'The class data hub fills in once pupils hand in homework, or share their revision with this class.', action: html`<a class="btn btn--primary" href="${classHref}/homework">Set homework</a>` })
    : layout === 'report'
      ? html`<div class="stack stack--lg">${stats()}${mistakesTab()}<h2>Spec points</h2>${specTab()}${pupilsTab()}${questionsTab()}</div>`
      : SECTIONS[tab]();

  // Same exercise-book cover as the class page, so the hub reads as part of the class.
  setHtml(element, html`<nav class="crumbs" aria-label="Breadcrumb"><a href="#/teacher">Teacher terminal</a><span aria-hidden="true">/</span><a href="${classHref}">${data.name}</a><span aria-hidden="true">/</span><span>${title}</span></nav>
    ${coverHeader({ id: classId, name: data.name, teachers: data.teachers }, bundle.subject, html`<a class="btn btn--primary" href="${classHref}/homework">${icon('plus', { size: 16 })}<span>Set homework</span></a><a class="btn" href="${classHref}">Back to class</a>`)}
    <h1 class="classhub-title">${title}</h1>
    <div class="classhub-filters">
      <nav class="seg" aria-label="Which marks to include">
        <a class="seg__opt ${includePractice ? '' : 'is-on'}" href="${href({ from: 'homework' })}">Homework only</a>
        <a class="seg__opt ${includePractice ? 'is-on' : ''}" href="${href({ from: null })}">Homework and shared revision</a>
      </nav>
      <nav class="seg" aria-label="Time period">${PERIODS.map((p) => html`<a class="seg__opt ${p.id === period.id ? 'is-on' : ''}" href="${href({ period: p.id })}">${p.label}</a>`)}</nav>
    </div>
    ${includePractice ? html`<p class="small muted classhub-note">${icon('info', { size: 14 })} Revision outside homework is included for the ${plural(summary.sharing, 'pupil')} who share their Data Hub with this class. Most marks are self-marked, so treat them as a guide.</p>` : ''}
    ${layout === 'tabs' && hasData ? html`<nav class="seg hub-tabs classhub-tabs" aria-label="Class data hub sections">${TABS.map((t) => html`<a class="seg__opt ${t.id === tab ? 'is-on' : ''}" href="${href({ tab: t.id })}" aria-current="${t.id === tab ? 'page' : 'false'}">${t.label}</a>`)}</nav>` : ''}
    ${body}`);
  observeExaminerReports(element);

  element.querySelector('[data-summarise]')?.addEventListener('click', async (event) => {
    const button = event.currentTarget;
    const status = element.querySelector('[data-ai-status]');
    button.disabled = true;
    status.textContent = 'Reading answers. This can take up to a minute.';
    // Short, public descriptions of each question help the model read the answers.
    const questionsAbout = Object.fromEntries(questions.slice(0, 40).map((q) => {
      const { label, paper, q: question } = questionName(q.question_id);
      return [q.question_id, { label: `${label} ${paper}`, about: question?.preview_text || '', spec: pointsOf(q.question_id).map((id) => specIndex.label(id)).join('; ') }];
    }));
    const result = await api.teacherClassMistakes(classId, questionsAbout);
    if (!element.isConnected) return;
    if (result.status === 'ok') { await context.refresh(); return; }
    button.disabled = false;
    status.textContent = {
      too_soon: 'A summary was made in the last 10 minutes. Try again shortly.',
      ai_off: 'AI marking is off for this class.',
      not_enough: 'There are not enough typed homework answers yet. At least two pupils need to have answered the same low-scoring question.',
    }[result.status] || 'The summary could not be made. Please try again later.';
  });
}

