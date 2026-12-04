// Whole-school progress (#/teacher/school/progress) for a school's senior leaders (SLT) and
// site owners: every included pupil, every subject, grouped into departments, and the
// school's result on every spec point in each subject.
//
// public.slt_school_summary and public.slt_school_subject decide who is included: pupils
// linked to the school who have agreed to the 2026-12-03 privacy policy. They return marks
// only, never answers. Site owners can switch school; SLT only ever see their own.
import * as api from '../../data/api.js';
import { html, on, setHtml } from '../../core/dom.js';
import { plural } from '../../core/utils.js';
import { RAG } from '../../config/app.config.js';
import { getBundle, getSubjects, specIndex } from '../../data/content-repository.js';
import { classMastery, gaps, latestPerPupil } from '../../engine/class-hub.js';
import { classStats, departments, expandSubjectRecords, pupilStats, ragCounts, sortPupils, subjectStats } from '../../engine/school-progress.js';
import { emptyState, fmtPercent, meter, pageHead, ragBadge } from '../ui.js';

const TABS = [
  { id: 'subjects', label: 'Subjects' },
  { id: 'pupils', label: 'Pupils' },
  { id: 'spec', label: 'Spec points' },
];
const SORTS = [
  { id: 'name', label: 'A to Z' },
  { id: 'low', label: 'Lowest first' },
  { id: 'active', label: 'Most active this week' },
];
const PATH = '/teacher/school/progress';
const day = (iso) => iso ? new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : '—';
const subjectName = (subject, id) => subject ? `${subject.level} ${subject.subject}` : id;
const subjectBoard = (subject) => subject ? `${subject.board} ${subject.spec_code}` : '';
const ragOf = (value) => value == null ? 'none' : value >= RAG.green ? 'green' : value >= RAG.amber ? 'amber' : 'red';

/** A bar split into red, amber and green by how many pupils are in each. Scales to any school size. */
function ragBar(counts) {
  if (!counts.total) return html`<span class="small muted">No marks</span>`;
  const part = (rag) => counts[rag] ? html`<i data-rag="${rag}" style="flex-grow:${counts[rag]}"></i>` : '';
  return html`<span class="sp-bar" role="img" aria-label="${counts.red} below ${RAG.amber}%, ${counts.amber} between ${RAG.amber}% and ${RAG.green}%, ${counts.green} at ${RAG.green}% or more">${part('red')}${part('amber')}${part('green')}</span>`;
}

const names = (ids, nameOf, max = 8) => {
  const shown = ids.slice(0, max).map((id) => nameOf.get(id) || 'Pupil').join(', ');
  return ids.length > max ? `${shown} and ${ids.length - max} more` : shown;
};

export async function mount(element, context) {
  context.setTitle('School progress');
  const query = context.query || {};
  const tab = TABS.some((t) => t.id === query.tab) ? query.tab : 'subjects';
  const crumbs = [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'School progress' }];
  const refuse = (text) => setHtml(element, html`${pageHead({ title: 'School progress', crumbs })}<p class="card ruled muted">${text}</p>`);

  const me = typeof api.mySchool === 'function' ? await api.mySchool().catch(() => null) : null;
  if (!me || !(me.role === 'slt' || me.is_admin)) {
    refuse('Only your school’s senior leaders can see whole-school progress. Ask a site owner if you should have access.');
    return;
  }
  const schools = me.is_admin ? me.schools || [] : [];
  const schoolId = me.is_admin ? (schools.some((s) => s.id === query.school) ? query.school : me.school_id || schools[0]?.id || null) : null;
  if (me.is_admin && !schoolId) { refuse('There are no schools yet.'); return; }

  let summary;
  try {
    summary = await api.sltSchoolSummary(schoolId);
  } catch (error) {
    refuse(error.message || 'Could not load school progress. Try again.');
    return;
  }
  const subjects = await getSubjects();
  const subjectsById = new Map(subjects.map((s) => [s.subject_id, s]));
  const nameOf = new Map(summary.pupils.map((p) => [p.student_id, p.display_name]));
  const stats = subjectStats(summary.rows);
  const depts = departments(stats, subjectsById);
  const pupils = pupilStats(summary.rows, summary.pupils);
  const withMarks = pupils.filter((p) => p.subjects.length).length;

  const href = (next) => {
    const q = { tab, school: me.is_admin ? schoolId : null, subject: query.subject, class: query.class, sort: query.sort, ...next };
    const params = new URLSearchParams(Object.entries(q).filter(([, v]) => v));
    return `#${PATH}${params.size ? `?${params}` : ''}`;
  };
  const subjectHref = (id) => href({ tab: 'spec', subject: id, class: null });

  // ───────────────────────────── Subjects ─────────────────────────────
  const statsRow = () => html`<section class="grid grid--stats" aria-label="Summary">
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Pupils with marks</span>
      <span class="stat__value">${withMarks}<span class="stat__of"> / ${summary.pupils.length}</span></span>
      <span class="stat__note">${summary.waiting ? `${summary.waiting} more waiting to agree to the privacy policy` : 'Everyone linked is included'}</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Subjects studied</span>
      <span class="stat__value">${stats.size}</span><span class="stat__note">${plural(depts.length, 'department')}</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Answers marked</span>
      <span class="stat__value">${[...stats.values()].reduce((n, s) => n + s.answers, 0)}</span>
      <span class="stat__note">${[...stats.values()].reduce((n, s) => n + s.homework, 0)} from homework</span></div>
    <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Active this week</span>
      <span class="stat__value">${pupils.filter((p) => p.week > 0).length}</span><span class="stat__note">pupils who answered a question in the last 7 days</span></div>
  </section>`;

  const subjectsTab = () => html`<div class="stack stack--lg">
    ${statsRow()}
    ${depts.length ? depts.map((dept) => html`<section class="card ruled sp-dept" data-dept="${dept.id}"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">${dept.label}</h2>
        <span class="row row--tight"><span class="small muted">${plural(dept.pupils, 'pupil')}</span>${ragBadge(dept.rag, dept.average)}</span></div>
      <div class="table-wrap"><table class="table table--compact sp-table">
        <thead><tr><th>Subject</th><th class="num">Pupils</th><th>School average</th><th class="num">Below ${RAG.amber}%</th><th class="num">Answers this week</th></tr></thead>
        <tbody>${dept.subjects.map((entry) => {
          const subject = subjectsById.get(entry.subject_id);
          return html`<tr data-subject-row="${entry.subject_id}">
            <td><a href="${subjectHref(entry.subject_id)}">${subjectName(subject, entry.subject_id)}</a> <span class="small muted">${subjectBoard(subject)}</span></td>
            <td class="num">${entry.pupils}</td>
            <td><span class="sp-avg"><span class="topicbar">${meter(entry.average, entry.rag, `${subjectName(subject, entry.subject_id)}: ${fmtPercent(entry.average)}`)}</span>${ragBadge(entry.rag, entry.average, { label: false })}</span></td>
            <td class="num">${entry.below}</td>
            <td class="num">${entry.week}</td></tr>`;
        })}</tbody>
      </table></div>
    </section>`) : emptyState({ iconName: 'chart', title: 'No marks yet', text: 'This page fills in as pupils at your school hand in homework and practise questions.' })}
  </div>`;

  // ───────────────────────────── Pupils ─────────────────────────────
  const sort = SORTS.some((s) => s.id === query.sort) ? query.sort : 'name';
  const pupilsTab = () => html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
    <div class="card__head"><h2 class="card__title">Every pupil</h2><span class="small muted">${plural(summary.pupils.length, 'pupil')}</span></div>
    <div class="row sp-tools">
      <label class="field sp-search"><span class="sr-only">Find a pupil</span><input class="input" type="search" placeholder="Find a pupil" data-search autocomplete="off"></label>
      <nav class="seg" aria-label="Sort pupils">${SORTS.map((s) => html`<a class="seg__opt ${s.id === sort ? 'is-on' : ''}" href="${href({ sort: s.id === 'name' ? null : s.id })}">${s.label}</a>`)}</nav>
    </div>
    ${pupils.length ? html`<div class="table-wrap"><table class="table table--compact sp-table sp-pupils">
      <thead><tr><th>Pupil</th><th class="num">Overall</th><th>Subjects (weakest first)</th><th class="num">This week</th><th class="num">Last answer</th></tr></thead>
      <tbody>${sortPupils(pupils, sort).map((pupil) => html`<tr data-pupil-row data-name="${String(pupil.display_name).toLowerCase()}">
        <td>${pupil.display_name}</td>
        <td class="num">${pupil.overall == null ? html`<span class="muted">—</span>` : ragBadge(pupil.rag, pupil.overall, { label: false })}</td>
        <td>${pupil.subjects.length ? html`<span class="sp-chips">${pupil.subjects.map((s) => {
          const subject = subjectsById.get(s.subject_id);
          return html`<a class="sp-chip" data-rag="${s.rag}" href="${subjectHref(s.subject_id)}" title="${subjectName(subject, s.subject_id)} ${subjectBoard(subject)}: ${plural(s.questions, 'question')}">${subject ? subject.subject : s.subject_id} <b>${Math.round(s.average)}%</b></a>`;
        })}</span>` : html`<span class="small muted">No marks yet</span>`}</td>
        <td class="num">${pupil.week}</td>
        <td class="num nowrap">${day(pupil.last_at)}</td></tr>`)}</tbody>
    </table></div>
    <p class="small muted" data-search-empty hidden>No pupil matches that name.</p>`
    : emptyState({ title: 'No pupils yet', text: 'Pupils appear here once they join one of your school’s classes and agree to the privacy policy.' })}
    <p class="small muted">Overall is the mean of a pupil’s subject scores. A subject score uses their latest attempt at each question.</p>
  </section>`;

  // ───────────────────────────── Spec points ─────────────────────────────
  const studied = [...stats.keys()];
  const subjectId = studied.includes(query.subject) ? query.subject : depts[0]?.subjects[0]?.subject_id || null;
  const classes = subjectId ? classStats(summary.classes, summary.pupils, stats, subjectId) : [];
  const klass = classes.find((c) => c.class_id === query.class) || null;

  const picker = () => html`<form class="row sp-tools" data-spec-form>
    <label class="field"><span class="field__label">Subject</span>
      <select class="select" data-pick="subject">${depts.map((dept) => html`<optgroup label="${dept.label}">${dept.subjects.map((entry) => {
        const subject = subjectsById.get(entry.subject_id);
        return html`<option value="${entry.subject_id}" ${entry.subject_id === subjectId ? 'selected' : ''}>${subjectName(subject, entry.subject_id)} · ${subjectBoard(subject)} (${plural(entry.pupils, 'pupil')})</option>`;
      })}</optgroup>`)}</select></label>
    ${classes.length ? html`<label class="field"><span class="field__label">Pupils</span>
      <select class="select" data-pick="class"><option value="">Whole school</option>${classes.map((c) => html`<option value="${c.class_id}" ${klass?.class_id === c.class_id ? 'selected' : ''}>${c.name}${c.teachers?.length ? ` (${c.teachers.join(', ')})` : ''}</option>`)}</select></label>` : ''}
  </form>`;

  const specBody = async () => {
    if (!subjectId) return emptyState({ iconName: 'chart', title: 'No marks yet', text: 'Spec points show here once pupils have marks in a subject.' });
    let detail; let bundle;
    try {
      [detail, bundle] = await Promise.all([api.sltSchoolSubject(subjectId, schoolId), getBundle(subjectId)]);
    } catch (error) {
      return html`<p class="card ruled muted">${error.message || 'Could not load this subject. Try again.'}</p>`;
    }
    const records = expandSubjectRecords(detail, klass ? klass.members : null);
    const perPupil = latestPerPupil(records);
    const mastery = classMastery(perPupil, bundle.questionsById, specIndex);
    const found = gaps(mastery, specIndex);
    const known = records.filter((r) => bundle.questionsById.has(r.question_id));
    const scores = [...perPupil.values()].map((latest) => {
      const list = [...latest.values()];
      const max = list.reduce((s, a) => s + a.max_marks, 0);
      return max ? (list.reduce((s, a) => s + a.marks_awarded, 0) / max) * 100 : null;
    }).filter((v) => v != null);
    const average = scores.length ? scores.reduce((a, b) => a + b, 0) / scores.length : null;
    const who = klass ? klass.name : 'the school';
    const gapList = (list, struggling) => list.length ? html`<ul class="classhub-gaps">${list.slice(0, 6).map((gap) => html`<li class="classhub-gap">
      <div class="classhub-gap__head"><span class="pointlist__title">${specIndex.label(gap.id)}</span>${ragBadge(gap.rag, gap.average, { label: false })}</div>
      <div class="classhub-gap__meta">${ragBar(ragCounts(gap.byPupil))}<span class="small muted">${gap.below} of ${gap.pupils} pupils below ${RAG.amber}%</span></div>
      ${struggling ? html`<p class="small">${names(gap.struggling, nameOf)}</p>` : ''}
    </li>`)}</ul>` : html`<p class="muted">Nothing to flag.</p>`;

    if (!known.length) return emptyState({ iconName: 'chart', title: 'No marks on this spec yet', text: klass ? 'No pupil in this class has marks in this subject yet.' : 'No pupil has marks on questions from this spec yet.' });
    return html`<div class="stack stack--lg">
      <section class="grid grid--stats" aria-label="Subject summary">
        <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">${klass ? 'Class average' : 'School average'}</span>
          <span class="stat__value">${fmtPercent(average)}</span><span class="stat__note">${ragBadge(ragOf(average))}</span></div>
        <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Pupils with marks</span>
          <span class="stat__value">${perPupil.size}</span><span class="stat__note">${klass ? `of ${klass.members.length} in the class` : 'across the school'}</span></div>
        <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Questions answered</span>
          <span class="stat__value">${new Set(known.map((r) => r.question_id)).size}</span>
          <span class="stat__note">${Math.round((known.filter((r) => r.source === 'homework').length / known.length) * 100)}% of marks from homework</span></div>
      </section>
      ${classes.length && !klass ? html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">Classes</h2><span class="small muted">Pupils’ average in this subject</span></div>
        <div class="table-wrap"><table class="table table--compact sp-table">
          <thead><tr><th>Class</th><th>Teachers</th><th class="num">Pupils with marks</th><th>Average</th></tr></thead>
          <tbody>${classes.map((c) => html`<tr><td><a href="${href({ tab: 'spec', subject: subjectId, class: c.class_id })}">${c.name}</a></td>
            <td class="small">${(c.teachers || []).join(', ') || '—'}</td>
            <td class="num">${c.withMarks} / ${c.members.length}</td>
            <td>${c.average == null ? html`<span class="small muted">No marks yet</span>` : html`<span class="sp-avg"><span class="topicbar">${meter(c.average, c.rag, `${c.name}: ${fmtPercent(c.average)}`)}</span>${ragBadge(c.rag, c.average, { label: false })}</span>`}</td></tr>`)}</tbody>
        </table></div>
      </section>` : ''}
      <div class="grid grid--2 classhub-pair">
        <section class="card ruled tilt-2"><i class="tape tape--l" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Weak across ${who}</h2><span class="small muted">Most pupils below ${RAG.amber}%</span></div>
          ${gapList(found.wholeClass, false)}
        </section>
        <section class="card ruled tilt-4"><i class="tape tape--l" aria-hidden="true"></i>
          <div class="card__head"><h2 class="card__title">Some pupils struggling</h2><span class="small muted">Named below ${RAG.amber}%</span></div>
          ${gapList(found.somePupils, true)}
        </section>
      </div>
      <p class="small muted">Each figure is the mean of pupils’ scores, using each pupil’s latest attempt at every question. The bars show how many pupils are
        ${ragBadge('red')} below ${RAG.amber}%, ${ragBadge('amber')} ${RAG.amber}–${RAG.green - 1}% and ${ragBadge('green')} ${RAG.green}% or more.</p>
      ${bundle.spec.sections.map((section) => html`<section class="card ruled tilt-4" data-spec-section="${section.id}"><i class="tape tape--c" aria-hidden="true"></i>
        <div class="card__head"><h2 class="card__title">${section.title}</h2>
          ${mastery.get(section.id) ? ragBadge(mastery.get(section.id).rag, mastery.get(section.id).average) : html`<span class="small muted">No marks yet</span>`}</div>
        ${section.topics.map((topic) => {
          const entry = mastery.get(topic.id);
          return html`<details class="fold fold--row">
            <summary>
              <span class="fold__title"><span class="tree__code">${topic.code}</span> ${topic.title}</span>
              <span class="small muted nowrap">${entry ? plural(entry.pupils, 'pupil') : 'No marks yet'}</span>
              <span class="topicbar">${entry ? meter(entry.average, entry.rag, `${topic.title}: ${fmtPercent(entry.average)}`) : meter(0, 'none', 'No marks')}</span>
              <span class="topicbar__value">${entry ? ragBadge(entry.rag, entry.average, { label: false }) : html`<span class="small muted">—</span>`}</span>
            </summary>
            <ul class="pointlist classhub-points">${topic.points.map((point) => {
              const p = mastery.get(point.id);
              return html`<li data-point="${point.id}"><span class="tree__code">${point.code}</span><span class="pointlist__title">${point.title}</span>
                <span class="nowrap">${p ? ragBar(ragCounts(p.byPupil)) : ''}</span>
                <span class="nowrap">${p ? ragBadge(p.rag, p.average, { label: false }) : html`<span class="small muted">No marks</span>`}</span></li>`;
            })}</ul>
          </details>`;
        })}
      </section>`)}
    </div>`;
  };

  const body = tab === 'subjects' ? subjectsTab() : tab === 'pupils' ? pupilsTab()
    : html`${depts.length ? picker() : ''}${await specBody()}`;
  if (!element.isConnected) return;

  setHtml(element, html`${pageHead({ title: 'School progress', sub: summary.school, crumbs })}
    ${schools.length > 1 ? html`<label class="field sb-school"><span class="field__label">School</span>
      <select class="select" data-pick="school">${schools.map((s) => html`<option value="${s.id}" ${s.id === schoolId ? 'selected' : ''}>${s.name}</option>`)}</select></label>` : ''}
    <p class="small muted sp-note">Marks for ${plural(summary.pupils.length, 'pupil')} linked to ${summary.school}, from homework and their own practice in every subject. Never their answers.
      ${summary.waiting ? html`<b>${plural(summary.waiting, 'more pupil')} ${summary.waiting === 1 ? 'is' : 'are'} not included yet</b>: they appear after they next sign in and agree to the updated privacy policy.` : ''}
      Most practice is self-marked, so treat it as a guide.</p>
    <nav class="seg hub-tabs classhub-tabs" aria-label="School progress sections">${TABS.map((t) => html`<a class="seg__opt ${t.id === tab ? 'is-on' : ''}" href="${href({ tab: t.id })}" aria-current="${t.id === tab ? 'page' : 'false'}">${t.label}</a>`)}</nav>
    ${body}`);

  on(element, 'change', '[data-pick]', (_, select) => {
    const which = select.dataset.pick;
    const next = which === 'school' ? { school: select.value, subject: null, class: null }
      : which === 'subject' ? { tab: 'spec', subject: select.value, class: null }
        : { tab: 'spec', subject: subjectId, class: select.value || null };
    context.navigate(href(next).slice(1));
  });
  on(element, 'input', '[data-search]', (_, input) => {
    const term = input.value.trim().toLowerCase();
    let shown = 0;
    element.querySelectorAll('[data-pupil-row]').forEach((row) => {
      const match = !term || row.dataset.name.includes(term);
      row.hidden = !match;
      if (match) shown += 1;
    });
    const empty = element.querySelector('[data-search-empty]');
    if (empty) empty.hidden = shown > 0;
  });
}
