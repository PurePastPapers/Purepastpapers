// One pupil, for a school's senior leaders (#/teacher/school/pupil/:studentId): their classes,
// their score in every subject with the spec sections and weakest topics, their homework at the
// school, and a spreadsheet of every mark. public.slt_pupil decides who can be seen (pupils
// linked to the school who agreed to the 2026-12-03 privacy policy) and returns marks only.
import * as api from '../../data/api.js';
import { html, on, setHtml } from '../../core/dom.js';
import { plural } from '../../core/utils.js';
import { getBundle, getSubjects, specIndex } from '../../data/content-repository.js';
import { classMastery } from '../../engine/class-hub.js';
import { pupilRecordsTable, pupilSubjects } from '../../engine/school-progress.js';
import { icon } from '../icons.js';
import { emptyState, fmtPercent, meter, pageHead, ragBadge, toast } from '../ui.js';

const day = (iso) => iso ? new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : '—';
const subjectName = (subject, id) => subject ? `${subject.level} ${subject.subject}` : id;
const subjectBoard = (subject) => subject ? `${subject.board} ${subject.spec_code}` : '';
const mean = (values) => values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;
const ragOf = (value) => value == null ? 'none' : value >= 70 ? 'green' : value >= 50 ? 'amber' : 'red';

export async function mount(element, context) {
  context.setTitle('Pupil');
  const query = context.query || {};
  const school = query.school || null;
  const back = `#/teacher/school/progress?tab=pupils${school ? `&school=${encodeURIComponent(school)}` : ''}`;
  const crumbs = [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'Your school', href: back }, { label: 'Pupil' }];
  let pupil;
  try {
    if (typeof api.sltPupil !== 'function') throw new Error('This page has been updated. Please refresh the page and try again.');
    pupil = await api.sltPupil(context.params.studentId, school);
  }
  catch (error) {
    setHtml(element, html`${pageHead({ title: 'Pupil', crumbs })}<p class="card ruled muted">${error.message || 'This pupil is not available.'}</p>`);
    return;
  }
  context.setTitle(pupil.display_name);
  crumbs[2].label = pupil.display_name;
  const subjects = await getSubjects();
  const byId = new Map(subjects.map((s) => [s.subject_id, s]));
  const labelOf = (id) => { const s = byId.get(id); return s ? `${subjectName(s, id)} (${subjectBoard(s)})` : id; };
  const stats = [...pupilSubjects(pupil.records).values()].sort((a, b) => (a.average ?? 101) - (b.average ?? 101));
  const overall = mean(stats.map((s) => s.average).filter((v) => v != null));
  const week = stats.reduce((n, s) => n + s.week, 0);
  const last = stats.map((s) => s.last_at).filter(Boolean).sort().at(-1);

  // Spec sections and weakest topics per subject, from the same maths as the class data hub.
  const breakdown = new Map();
  await Promise.all(stats.map(async (s) => {
    try {
      const bundle = await getBundle(s.subject_id);
      const mastery = classMastery(new Map([['p', s.latest]]), bundle.questionsById, specIndex);
      const sections = bundle.spec.sections.map((section) => ({ section, entry: mastery.get(section.id) })).filter((x) => x.entry);
      const topics = bundle.spec.sections.flatMap((section) => section.topics).map((topic) => ({ topic, entry: mastery.get(topic.id) }))
        .filter((x) => x.entry).sort((a, b) => a.entry.average - b.entry.average);
      breakdown.set(s.subject_id, { sections, weakest: topics.slice(0, 3) });
    } catch { /* the subject still shows its score */ }
  }));

  const homework = pupil.homework || [];
  const hwStatus = (h) => h.submitted_at ? (h.max_marks ? html`<b>${h.marks ?? 0}</b><span class="small muted"> / ${h.max_marks}</span>` : 'Handed in')
    : Date.parse(h.due_at) < Date.now() ? html`<span class="tb-mb__missing">missing</span>` : h.started_at ? 'Started' : html`<span class="muted">Not started</span>`;

  setHtml(element, html`${pageHead({ title: pupil.display_name, crumbs,
      sub: (pupil.classes || []).length ? (pupil.classes || []).map((c) => `${c.name} (${(c.teachers || []).join(', ')})`).join(' · ') : 'No classes at the school',
      actions: html`<button type="button" class="btn" data-export>${icon('download', { size: 16 })}<span>Export to spreadsheet</span></button>` })}
    <p class="small muted sp-note">Marks from homework at the school and from their own practice in every subject. Never their answers. Most practice is self-marked, so treat it as a guide.</p>
    <section class="grid grid--stats" aria-label="Summary">
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Overall</span>
        <span class="stat__value">${fmtPercent(overall)}</span><span class="stat__note">${ragBadge(ragOf(overall))}</span></div>
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Subjects</span>
        <span class="stat__value">${stats.length}</span><span class="stat__note">with marks</span></div>
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">Homework</span>
        <span class="stat__value">${homework.filter((h) => h.submitted_at).length}<span class="stat__of"> / ${homework.length}</span></span>
        <span class="stat__note">${homework.filter((h) => !h.submitted_at && Date.parse(h.due_at) < Date.now()).length} missing</span></div>
      <div class="stat ruled"><i class="tape tape--c" aria-hidden="true"></i><span class="stat__label">This week</span>
        <span class="stat__value">${week}</span><span class="stat__note">answers · last ${day(last)}</span></div>
    </section>
    ${stats.length ? html`<section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Subjects</h2><span class="small muted">Weakest first</span></div>
      <div class="stack">${stats.map((s) => {
        const b = breakdown.get(s.subject_id);
        return html`<details class="fold fold--row sp-subject" ${stats.length === 1 ? 'open' : ''}>
          <summary><span class="fold__title"><b>${labelOf(s.subject_id)}</b></span>
            <span class="small muted nowrap">${plural(s.questions, 'question')} · ${s.homework} from homework</span>
            <span class="topicbar">${meter(s.average ?? 0, s.rag, `${labelOf(s.subject_id)}: ${fmtPercent(s.average)}`)}</span>
            <span class="topicbar__value">${ragBadge(s.rag, s.average, { label: false })}</span></summary>
          ${b ? html`<div class="sp-pupil-detail">
            ${b.weakest.length ? html`<p class="small"><b>Weakest topics:</b> ${b.weakest.map((x) => html`${x.topic.title} (${fmtPercent(x.entry.average)})`).reduce((a, n, i) => i ? html`${a}, ${n}` : n, '')}</p>` : ''}
            <ul class="pointlist">${b.sections.map(({ section, entry }) => html`<li><span class="pointlist__title">${section.title}</span>
              <span class="topicbar">${meter(entry.average, entry.rag, `${section.title}: ${fmtPercent(entry.average)}`)}</span>
              <span class="nowrap">${ragBadge(entry.rag, entry.average, { label: false })}</span></li>`)}</ul>
            <p class="small muted">Last answer ${day(s.last_at)} · ${s.week} answers this week</p></div>` : ''}
        </details>`;
      })}</div></section>` : emptyState({ iconName: 'chart', title: 'No marks yet', text: 'Marks appear here once this pupil hands in homework or practises questions.' })}
    <section class="card ruled"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="card__head"><h2 class="card__title">Homework at the school</h2><span class="small muted">${plural(homework.length, 'piece', 'pieces')}</span></div>
      ${homework.length ? html`<div class="table-wrap"><table class="table table--compact sp-table">
        <thead><tr><th>Homework</th><th>Class</th><th class="num">Due</th><th>Result</th></tr></thead>
        <tbody>${homework.map((h) => html`<tr><td>${h.title}</td><td class="small">${h.class_name}</td><td class="num nowrap">${day(h.due_at)}</td><td>${hwStatus(h)}</td></tr>`)}</tbody>
      </table></div>` : html`<p class="muted">No homework set to this pupil yet.</p>`}
    </section>`);

  return on(element, 'click', '[data-export]', async () => {
    try {
      const { download } = await import('../markbook-export.js');
      download(pupilRecordsTable(pupil, labelOf), 'xlsx');
    } catch (error) { toast(error?.message || 'The export did not work. Please try again.', { type: 'error' }); }
  });
}
