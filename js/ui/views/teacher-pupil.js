// Teacher view of one pupil's progress in the class subject: what they know, spec point by
// spec point, plus questions, papers, flashcards and this class's homework. Everything except
// homework comes from the pupil's own Data Hub and only shows while they share it with the class.

import { RAG } from '../../config/app.config.js';
import { html, setHtml } from '../../core/dom.js';
import { fmtDate, fmtRelative, plural } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { getBundle, specIndex } from '../../data/content-repository.js';
import { latestByQuestion, masteryByNode, paperHistory, ragFor, scoreOf, totals } from '../../engine/analytics.js';
import { questionRef } from '../question-view.js';
import { emptyState, fmtPercent, groupDot, meter, pageHead, ragBadge, subjectName } from '../ui.js';

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'topics', label: 'Spec points' },
  { id: 'questions', label: 'Questions' },
  { id: 'papers', label: 'Papers and tests' },
  { id: 'flashcards', label: 'Flashcards' },
  { id: 'homework', label: 'Homework' },
];
const MARKED_BY = { 'ai-suggested': 'AI marked', self: 'Self marked' };
const STATUS = { submitted: 'Handed in', late: 'Handed in late', in_progress: 'In progress', not_started: 'Not started', overdue: 'Overdue' };
const DAY_MS = 86400000;

function homeworkStatus(h, now = Date.now()) {
  if (h.status) return h.status;
  const due = h.due_at ? Date.parse(h.due_at) : Infinity;
  if (h.submitted_at) return Date.parse(h.submitted_at) > due ? 'late' : 'submitted';
  if (now > due) return 'overdue';
  return h.started_at ? 'in_progress' : 'not_started';
}
const n = value => Number(value || 0).toLocaleString('en-GB');

const stat = (label, value, note = '') => html`<div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i>
  <span class="stat__label">${label}</span><span class="stat__value">${value}</span>${note ? html`<span class="stat__note">${note}</span>` : ''}</div>`;
const card = (title, body, extra = '') => html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
  <div class="card__head"><h2 class="card__title">${title}</h2>${extra}</div>${body}</section>`;

export async function mount(element, context) {
  const { classId, studentId } = context.params;
  const data = await api.teacherPupilProgress({ p_class_id: classId, p_student_id: studentId });
  if (!data.subject_id) {
    context.setTitle(`${data.display_name}: progress`);
    setHtml(element, html`${pageHead({ title: data.display_name, crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: data.class_name, href: `#/teacher/class/${encodeURIComponent(classId)}` }, { label: 'Progress' }] })}
      ${emptyState({ title: 'Choose a subject for this class first', text: 'Progress shows what a pupil knows in the class subject. Set it in the classroom settings.' })}`);
    return;
  }
  const bundle = await getBundle(data.subject_id);
  const base = `#/teacher/class/${encodeURIComponent(classId)}/pupil/${encodeURIComponent(studentId)}`;
  const tab = TABS.some(t => t.id === context.query.tab) ? context.query.tab : 'overview';
  context.setTitle(`${data.display_name}: progress`);

  const shared = data.sharing;
  const attempts = (data.question_attempts || []).filter(a => bundle.questionsById.has(a.question_id));
  const latest = latestByQuestion(attempts);
  const latestList = [...latest.values()].sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1));
  const mastery = masteryByNode(latest, bundle.questionsById, specIndex);
  const subjectPoints = new Set(bundle.spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => p.id))));
  const learned = new Set((data.learned_spec_points || []).filter(id => subjectPoints.has(id)));
  const times = [...attempts, ...(data.paper_attempts || [])].map(a => Date.parse(a.timestamp)).filter(Number.isFinite);
  const lastPractised = data.last_practised || (times.length ? new Date(Math.max(...times)).toISOString() : null);
  const thisWeek = data.activity_last_7_days ?? times.filter(t => t >= Date.now() - 7 * DAY_MS).length;
  const papers = paperHistory(data.paper_attempts || [], { subjectId: data.subject_id });
  const score = totals(latestList);
  const points = bundle.spec.sections.flatMap(s => s.topics.flatMap(t => t.points));
  const covered = points.filter(p => mastery.has(p.id)).length;

  const weakest = points.map(p => ({ point: p, entry: mastery.get(p.id) })).filter(x => x.entry && x.entry.count >= 2)
    .sort((a, b) => a.entry.percentage - b.entry.percentage).slice(0, 5);
  const strongest = points.map(p => ({ point: p, entry: mastery.get(p.id) })).filter(x => x.entry && x.entry.count >= 2)
    .sort((a, b) => b.entry.percentage - a.entry.percentage).slice(0, 3);

  const pointRow = ({ point, entry }) => html`<span class="meterlist__name"><span class="tree__code">${point.code}</span> ${point.title}</span>
    ${meter(entry.percentage, entry.rag, `${point.title}: ${fmtPercent(entry.percentage)}`)}
    <span class="meterlist__value">${ragBadge(entry.rag, entry.percentage, { label: false })} · ${plural(entry.count, 'question')}</span>`;

  function overview() {
    return html`<div class="stack stack--lg">
      <section class="grid grid--stats" aria-label="Summary">
        ${stat('Average score', fmtPercent(score.percentage), score.count ? ragBadge(ragFor(score.percentage)) : 'No marked questions yet')}
        ${stat('Questions answered', n(latest.size), plural(attempts.length, 'attempt'))}
        ${stat('Spec covered', html`${covered}<span class="stat__of"> / ${points.length}</span>`, `${learned.size} marked as learned`)}
        ${stat('Flashcards known', n(data.flashcards?.known), `${n(data.flashcards?.reviews)} reviews`)}
        ${stat('Last practised', lastPractised ? fmtRelative(lastPractised) : 'Never', `${plural(thisWeek, 'activity', 'activities')} this week`)}
      </section>
      <div class="grid grid--2">
        ${card('Needs most help', weakest.length
          ? html`<div class="meterlist">${weakest.map(pointRow)}</div>`
          : html`<p class="muted small">Not enough answers yet. Spec points show here once a pupil has answered two questions on them.</p>`,
          html`<a class="small" href="${base}?tab=topics">All spec points</a>`)}
        ${card('Strongest', strongest.length ? html`<div class="meterlist">${strongest.map(pointRow)}</div>` : html`<p class="muted small">Nothing yet.</p>`)}
      </div>
      <div class="grid grid--2">
        ${card('Recent questions', html`<ul class="activity">${latestList.slice(0, 6).map(questionLine)}</ul>`, html`<a class="small" href="${base}?tab=questions">All questions</a>`)}
        ${card('Homework for this class', homeworkList((data.homework || []).slice(0, 4)), html`<a class="small" href="${base}?tab=homework">All homework</a>`)}
      </div>
    </div>`;
  }

  function questionLine(attempt) {
    const question = bundle.questionsById.get(attempt.question_id);
    return html`<li><span class="small muted nowrap">${fmtRelative(attempt.timestamp)}</span>
      <span class="activity__what">${questionRef(question, bundle.papersById)}</span>
      ${ragBadge(ragFor(scoreOf(attempt)), null, { label: false })}<span class="num small">${attempt.marks_awarded}/${attempt.max_marks}</span></li>`;
  }

  function topics() {
    return html`<div class="stack">
      <p class="muted small">${ragBadge('green')} ${RAG.green}% or more &nbsp; ${ragBadge('amber')} ${RAG.amber}–${RAG.green - 1}% &nbsp; ${ragBadge('red')} below ${RAG.amber}%.
        Uses ${data.display_name.split(' ')[0]}'s latest attempt at each question. "Learned" is what they ticked off themselves.</p>
      ${bundle.spec.sections.map(section => html`<section class="card ruled">
        <i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">${section.title}</h2>
          ${mastery.get(section.id) ? ragBadge(mastery.get(section.id).rag, mastery.get(section.id).percentage) : html`<span class="small muted">No attempts yet</span>`}</div>
        ${section.topics.map((topic, index) => {
          const entry = mastery.get(topic.id);
          const leaves = specIndex.leavesOf(topic.id);
          return html`<details class="fold fold--row" ${index === 0 && section === bundle.spec.sections[0] ? 'open' : ''}>
            <summary>
              <span class="fold__title"><span class="tree__code">${topic.code}</span> ${topic.title}</span>
              <span class="small muted nowrap">${leaves.filter(id => learned.has(id)).length}/${leaves.length} learned</span>
              <span class="topicbar">${entry ? meter(entry.percentage, entry.rag) : meter(0, 'none', 'No attempts')}</span>
              <span class="topicbar__value">${entry ? ragBadge(entry.rag, entry.percentage, { label: false }) : html`<span class="small muted">—</span>`}</span>
            </summary>
            <ul class="pointlist" style="padding:10px 0 4px">
              ${topic.points.map(point => {
                const pe = mastery.get(point.id);
                return html`<li><span class="tree__code">${point.code}</span><span class="pointlist__title">${point.title}</span>
                  <span class="small muted nowrap">${learned.has(point.id) ? 'Learned' : 'Not yet learned'}</span>
                  <span class="nowrap">${pe ? html`${ragBadge(pe.rag, pe.percentage, { label: false })} <span class="small muted">${plural(pe.count, 'question')}</span>` : html`<span class="small muted">No data</span>`}</span></li>`;
              })}
            </ul></details>`;
        })}</section>`)}
    </div>`;
  }

  function questions() {
    return card('Every question answered', html`<div class="table-wrap"><table class="table">
      <thead><tr><th>Date</th><th>Question</th><th>Spec point</th><th class="num">Mark</th><th>Result</th><th>Marked by</th><th class="num">Tries</th></tr></thead>
      <tbody>${latestList.map(attempt => {
        const question = bundle.questionsById.get(attempt.question_id);
        const tag = specIndex.get(question.primary_spec_points?.[0]);
        const tries = attempts.filter(a => a.question_id === attempt.question_id).length;
        return html`<tr><td class="nowrap">${fmtDate(attempt.timestamp)}</td>
          <td>${questionRef(question, bundle.papersById)}</td>
          <td class="small">${tag ? html`<span class="tree__code">${tag.code}</span> ${tag.title}` : '—'}</td>
          <td class="num">${attempt.marks_awarded}/${attempt.max_marks}</td>
          <td>${ragBadge(ragFor(scoreOf(attempt)), scoreOf(attempt), { label: false })}</td>
          <td class="small">${MARKED_BY[attempt.marked_by] || 'Self marked'}</td><td class="num">${tries}</td></tr>`;
      })}</tbody></table></div>
      <p class="small muted">Shows marks only. ${data.display_name.split(' ')[0]}'s written answers to practice questions stay private; homework answers are under Homework.</p>`);
  }

  function papersTab() {
    if (!papers.length) return emptyState({ title: 'No papers or tests yet' });
    return card('Papers and tests', html`<div class="table-wrap"><table class="table">
      <thead><tr><th>Date</th><th>Paper or test</th><th class="num">Score</th><th>Result</th></tr></thead>
      <tbody>${papers.map(p => html`<tr><td class="nowrap">${fmtDate(p.timestamp)}</td><td>${p.title}</td>
        <td class="num">${p.marks_awarded}/${p.max_marks}</td>
        <td class="nowrap">${ragBadge(ragFor(p.percentage), p.percentage, { label: false })} ${p.grade ? html`<span class="tag">Grade ${p.grade}</span>` : ''}</td></tr>`)}</tbody>
    </table></div>`);
  }

  function flashcardsTab() {
    const f = data.flashcards || { sets: [] };
    return html`<div class="stack stack--lg">
      <section class="grid grid--stats">
        ${stat('Cards studied', n(f.studied))}${stat('Cards known', n(f.known))}${stat('Reviews', n(f.reviews))}${stat('Days studied', n(f.days_last_30), 'last 30 days')}
      </section>
      ${card('By set', html`<div class="meterlist">${f.sets.map(s => html`<span class="meterlist__name">${s.title}</span>
        ${meter(100 * s.known / s.total, ragFor(100 * s.known / s.total), `${s.title}: ${s.known} of ${s.total} known`)}
        <span class="meterlist__value">${s.known} of ${s.total} known</span>`)}</div>`)}
    </div>`;
  }

  function homeworkList(items) {
    if (!items.length) return html`<p class="muted small">No homework set yet.</p>`;
    return html`<ul class="activity">${items.map(h => html`<li>
      <span class="activity__what" style="flex:1;width:auto;white-space:normal"><a href="#/teacher/${h.personalised ? 'personalised' : 'results'}/${encodeURIComponent(h.homework_id)}">${h.title}</a>
        <br /><span class="small muted">Due ${fmtDate(h.due_at)} · <span>${STATUS[homeworkStatus(h)]}</span></span></span>
      ${h.max_marks && h.marks != null ? html`${ragBadge(ragFor(100 * h.marks / h.max_marks), null, { label: false })}<span class="num small">${h.marks}/${h.max_marks}</span>` : ''}</li>`)}</ul>`;
  }

  const body = !shared && tab !== 'homework'
    ? html`<section class="card ruled stack"><h2 class="card__title">${data.display_name.split(' ')[0]} keeps their Data Hub private</h2>
        <p>You can still see their homework for this class. Their practice, spec points and flashcards show here once they switch on "Share my Data Hub with my teacher" in My classes.</p>
        <div><a class="btn" href="${base}?tab=homework">See homework</a></div></section>`
    : { overview, topics, questions, papers: papersTab, flashcards: flashcardsTab, homework: () => card('Homework for this class', homeworkList(data.homework || [])) }[tab]();

  setHtml(element, html`${pageHead({
    title: data.display_name,
    crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: data.class_name, href: `#/teacher/class/${encodeURIComponent(classId)}` }, { label: 'Progress' }],
    sub: html`${groupDot(bundle.subject)} ${subjectName(bundle.subject)} · ${shared ? 'Data Hub shared' : 'Data Hub private'}${data.target_grade ? ` · Target grade ${data.target_grade}` : ''}`,
  })}
    <nav class="seg" aria-label="Progress sections" style="margin-bottom:20px;flex-wrap:wrap">
      ${TABS.map(t => html`<a class="seg__opt ${t.id === tab ? 'is-on' : ''}" href="${base}?tab=${t.id}" aria-current="${t.id === tab ? 'page' : 'false'}">${t.label}</a>`)}
    </nav>
    ${body}`);
}
