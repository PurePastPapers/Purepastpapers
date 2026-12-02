// "Export to spreadsheet": one homework, or the whole class as a mark book, as Excel or CSV.
import { html } from '../core/dom.js';
import * as api from '../data/api.js';
import { withTeacherMarks } from '../teacher/review-adapter.js';
import { homeworkTable, classMarkbook, toCsv, toXlsx, fileName } from '../engine/markbook-export.js';
import { openModal, toast } from './ui.js';

const list = (value) => (Array.isArray(value) ? value : []);
const partsOf = (snapshot) => list(snapshot?.groups).flatMap((group) => list(group.parts));
const isPersonalised = (h) => ['topic', 'mistakes'].includes(h.kind);

export function download(table, format) {
  const blob = format === 'csv'
    ? new Blob([toCsv(table)], { type: 'text/csv;charset=utf-8' })
    : new Blob([toXlsx(table)], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = fileName(table.name, format);
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 4000);
}

const radios = (name, options, checked) => html`<div class="stack" style="gap:.35rem">${options.map(([value, label, hint]) => html`
  <label class="check checkpoint"><input type="radio" name="${name}" value="${value}" ${value === checked ? 'checked' : ''} />
  <span>${label}${hint ? html`<br><span class="small muted">${hint}</span>` : ''}</span></label>`)}</div>`;

const formatField = radios('format', [
  ['xlsx', 'Excel (.xlsx)', 'Opens in Excel and Google Sheets.'],
  ['csv', 'CSV (.csv)', 'For importing into SIMS, Arbor, Bromcom or another school system.'],
], 'xlsx');

async function resultsWithMarks(homework) {
  if (isPersonalised(homework)) {
    const { normalisePersonalisedResults } = await import('./views/personalised-homework.js');
    const [result, grades] = await Promise.all([api.teacherPersonalisedResults({ p_homework_id: homework.homework_id }), api.teacherHomeworkReviewGrades({ p_homework_id: homework.homework_id })]);
    return withTeacherMarks(normalisePersonalisedResults(result), grades);
  }
  const [result, grades] = await Promise.all([api.teacherHomeworkResults({ p_homework_id: homework.homework_id }), api.teacherHomeworkReviewGrades({ p_homework_id: homework.homework_id })]);
  return withTeacherMarks(result, grades);
}

async function classData(classId) {
  const [klass, homework] = await Promise.all([api.teacherClass({ class_id: classId }), api.teacherListHomework({ p_class_id: classId })]);
  const names = new Map(list(klass.members).map((m) => [m.student_id, m.display_name || 'Pupil']));
  const results = await Promise.all(homework.map(async (h) => {
    const result = await resultsWithMarks(h);
    return { title: h.title, due_at: h.due_at, outOf: isPersonalised(h) ? null : partsOf(result.snapshot).reduce((s, p) => s + (Number(p.maxMarks) || 0), 0), result };
  }));
  return { klass, names, results };
}

/** The class page's "Export mark book" button. */
export async function exportClassMarkbook(classId) {
  const choice = await openModal({
    title: 'Export the mark book',
    body: html`<p>One row for each pupil and one column for each piece of homework set to this class. Teacher marks are used where you have marked an answer, and pupils' own marks everywhere else. Homework not handed in is left blank.</p>
      <h3>Show</h3>${radios('as', [['marks', 'Marks', 'For example 14'], ['percent', 'Percentages', 'For example 78%']], 'marks')}
      <h3>File type</h3>${formatField}`,
    actions: [{ label: 'Cancel', cancel: true }, { label: 'Download', variant: 'primary', collect: (d) => ({ as: d.querySelector('[name=as]:checked').value, format: d.querySelector('[name=format]:checked').value }) }],
  });
  if (!choice) return;
  try {
    const { klass, names, results } = await classData(classId);
    download({ ...classMarkbook(results, names, { as: choice.as }), name: `${klass.name || 'Class'} mark book` }, choice.format);
  } catch (error) { toast(error?.message || 'The mark book could not be exported. Please try again.', { type: 'error' }); }
}

/** The homework results page's "Export to spreadsheet" button. result already has teacher marks applied. */
export async function exportHomework({ result, names, classId, homeworkKind }) {
  const choice = await openModal({
    title: 'Export to spreadsheet',
    body: html`<h3>What to export</h3>${radios('scope', [
      ['one', `This homework: ${result.title}`, homeworkKind === 'personalised' ? 'One row for each pupil, with their total, percentage and status.' : 'One row for each pupil, with the mark for each question, total, percentage, status and time taken.'],
      ['class', 'Mark book for the whole class', 'Every homework set to this class, one column each.'],
    ], 'one')}
      <h3>File type</h3>${formatField}
      <p class="small muted">Teacher marks are used where you have marked an answer, and pupils' own marks everywhere else. Homework not handed in is left blank.</p>`,
    actions: [{ label: 'Cancel', cancel: true }, { label: 'Download', variant: 'primary', collect: (d) => ({ scope: d.querySelector('[name=scope]:checked').value, format: d.querySelector('[name=format]:checked').value }) }],
  });
  if (!choice) return;
  try {
    if (choice.scope === 'one') download(homeworkTable(result, names), choice.format);
    else {
      const data = await classData(classId);
      download({ ...classMarkbook(data.results, data.names), name: `${data.klass.name || 'Class'} mark book` }, choice.format);
    }
  } catch (error) { toast(error?.message || 'The results could not be exported. Please try again.', { type: 'error' }); }
}
