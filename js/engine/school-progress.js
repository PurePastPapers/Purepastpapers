// Whole-school progress for senior leaders (#/teacher/school/progress). Pure functions, no DOM.
//
// Input is public.slt_school_summary: one row per pupil and subject with the marks on that
// pupil's latest attempt at each question (homework and practice), plus the school's pupils
// and classes. A pupil's score in a subject is marks / max over those latest attempts, the
// same figure the class data hub uses. Every average below is a mean of pupils, so one busy
// pupil cannot outweigh everyone else.

import { CATEGORY_GROUPS, RAG } from '../config/app.config.js';
import { ragFor } from './analytics.js';

const mean = (values) => values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : null;
const pct = (row) => row.max > 0 ? (row.marks / row.max) * 100 : null;
const OTHER = { id: 'other', label: 'Other' };

/** subject_id -> { subject_id, pupils, average, rag, answers, homework, week, activeWeek, scores: Map(student -> %) } */
export function subjectStats(rows) {
  const bySubject = new Map();
  for (const row of rows || []) {
    const value = pct(row);
    if (value == null) continue;
    const entry = bySubject.get(row.subject_id) || { subject_id: row.subject_id, scores: new Map(), answers: 0, homework: 0, week: 0, activeWeek: 0 };
    entry.scores.set(row.student_id, value);
    entry.answers += row.answers || 0;
    entry.homework += row.homework || 0;
    entry.week += row.week || 0;
    if (row.week > 0) entry.activeWeek += 1;
    bySubject.set(row.subject_id, entry);
  }
  for (const entry of bySubject.values()) {
    entry.pupils = entry.scores.size;
    entry.average = mean([...entry.scores.values()]);
    entry.rag = ragFor(entry.average);
    entry.below = [...entry.scores.values()].filter((value) => value < RAG.amber).length;
  }
  return bySubject;
}

/**
 * Subjects grouped into departments (the site's subject groups), largest first within each.
 * A department's average is the mean over every pupil score in its subjects.
 * @param subjectsById Map(subject_id -> subject from data/subjects.json)
 */
export function departments(stats, subjectsById) {
  const groups = new Map();
  for (const entry of stats.values()) {
    const subject = subjectsById.get(entry.subject_id);
    const id = subject && CATEGORY_GROUPS[subject.category_group] ? subject.category_group : OTHER.id;
    if (!groups.has(id)) groups.set(id, { id, label: CATEGORY_GROUPS[id]?.label || OTHER.label, slot: CATEGORY_GROUPS[id]?.slot ?? 99, subjects: [] });
    groups.get(id).subjects.push(entry);
  }
  return [...groups.values()].map((group) => {
    const scores = group.subjects.flatMap((entry) => [...entry.scores.values()]);
    const pupils = new Set(group.subjects.flatMap((entry) => [...entry.scores.keys()]));
    group.subjects.sort((a, b) => b.pupils - a.pupils || String(a.subject_id).localeCompare(b.subject_id));
    const average = mean(scores);
    return { ...group, average, rag: ragFor(average), pupils: pupils.size };
  }).sort((a, b) => a.slot - b.slot);
}

/** One entry per included pupil, with each subject's score and their overall (mean of subjects). */
export function pupilStats(rows, pupils) {
  const byPupil = new Map((pupils || []).map((pupil) => [pupil.student_id, { ...pupil, subjects: [], answers: 0, week: 0, last_at: null }]));
  for (const row of rows || []) {
    const entry = byPupil.get(row.student_id);
    const value = pct(row);
    if (!entry || value == null) continue;
    entry.subjects.push({ subject_id: row.subject_id, average: value, rag: ragFor(value), questions: row.questions });
    entry.answers += row.answers || 0;
    entry.week += row.week || 0;
    if (row.last_at && (!entry.last_at || row.last_at > entry.last_at)) entry.last_at = row.last_at;
  }
  return [...byPupil.values()].map((entry) => {
    const overall = mean(entry.subjects.map((s) => s.average));
    entry.subjects.sort((a, b) => a.average - b.average);
    return { ...entry, overall, rag: ragFor(overall) };
  });
}

/** Sort pupils: 'low' (lowest overall first, no marks last), 'active' (most answers this week), or by name. */
export function sortPupils(list, order) {
  const copy = [...list];
  const byName = (a, b) => String(a.display_name).localeCompare(String(b.display_name), 'en-GB', { sensitivity: 'base' });
  if (order === 'low') return copy.sort((a, b) => (a.overall ?? Infinity) - (b.overall ?? Infinity) || byName(a, b));
  if (order === 'active') return copy.sort((a, b) => b.week - a.week || b.answers - a.answers || byName(a, b));
  return copy.sort(byName);
}

/** The school's classes in one subject, each with its pupils' average in that subject. */
export function classStats(classes, pupils, stats, subjectId) {
  const scores = stats.get(subjectId)?.scores || new Map();
  return (classes || []).filter((klass) => klass.subject_id === subjectId).map((klass) => {
    const members = (pupils || []).filter((pupil) => (pupil.classes || []).includes(klass.class_id)).map((pupil) => pupil.student_id);
    const values = members.filter((id) => scores.has(id)).map((id) => scores.get(id));
    const average = mean(values);
    return { ...klass, members, withMarks: values.length, average, rag: ragFor(average) };
  });
}

/**
 * Records for the class-hub engine from public.slt_school_subject's compact form:
 * { pupils: [student_id], records: [[pupil index, question_id, marks, max, 'h' | 'p']] }.
 * Each is already the pupil's latest attempt at that question. Optionally keep only some pupils.
 */
export function expandSubjectRecords(payload, onlyPupils = null) {
  const ids = payload?.pupils || [];
  const keep = onlyPupils ? new Set(onlyPupils) : null;
  const records = [];
  for (const row of payload?.records || []) {
    if (!Array.isArray(row) || row.length < 5) continue;
    const studentId = ids[row[0]];
    if (!studentId || (keep && !keep.has(studentId))) continue;
    records.push({ student_id: studentId, question_id: row[1], marks_awarded: row[2], max_marks: row[3],
      timestamp: '', source: row[4] === 'h' ? 'homework' : 'practice', marked_by: 'self' });
  }
  return records;
}

/** How many pupils are red, amber and green on a node: { red, amber, green, total }. */
export function ragCounts(byPupil, thresholds = RAG) {
  const counts = { red: 0, amber: 0, green: 0, total: 0 };
  for (const value of byPupil.values()) {
    counts[ragFor(value, thresholds)] += 1;
    counts.total += 1;
  }
  return counts;
}

const round1 = (value) => value == null ? null : Math.round(value * 10) / 10;
const dateOnly = (iso) => iso ? String(iso).slice(0, 10) : null;

/**
 * Spreadsheet of every included pupil (8 Dec 2026), for SLT. Two layouts:
 *  - 'wide': one row per pupil, a % column for each subject studied at the school, then
 *    overall %, questions answered, answers this week and last answer date.
 *  - 'long': one row per pupil and subject, with questions, marks, homework answers and dates.
 * @param summary public.slt_school_summary
 * @param subjectName (subject_id) => label
 * @returns {{ name: string, headers: string[], rows: any[][] }}
 */
export function schoolPupilsTable(summary, subjectName, { layout = 'wide' } = {}) {
  const pupils = sortPupils(pupilStats(summary?.rows, summary?.pupils), 'name');
  const classNames = new Map((summary?.classes || []).map((c) => [c.class_id, c.name]));
  const classesOf = (pupil) => (pupil.classes || []).map((id) => classNames.get(id)).filter(Boolean).join(', ');
  const school = summary?.school || 'School';
  if (layout === 'long') {
    const byKey = new Map((summary?.rows || []).map((row) => [`${row.student_id}|${row.subject_id}`, row]));
    const rows = [];
    for (const pupil of pupils) {
      for (const s of [...pupil.subjects].sort((a, b) => subjectName(a.subject_id).localeCompare(subjectName(b.subject_id)))) {
        const row = byKey.get(`${pupil.student_id}|${s.subject_id}`) || {};
        rows.push([pupil.display_name, classesOf(pupil), subjectName(s.subject_id), round1(s.average), row.questions ?? null,
          row.marks ?? null, row.max ?? null, row.answers ?? null, row.homework ?? null, row.week ?? null, dateOnly(row.last_at)]);
      }
      if (!pupil.subjects.length) rows.push([pupil.display_name, classesOf(pupil), null, null, null, null, null, null, null, null, null]);
    }
    return { name: `${school} pupils by subject`, rows,
      headers: ['Pupil', 'Classes', 'Subject', 'Score %', 'Questions answered', 'Marks', 'Out of', 'Answers', 'Homework answers', 'Answers this week', 'Last answer'] };
  }
  const subjects = [...new Set(pupils.flatMap((p) => p.subjects.map((s) => s.subject_id)))]
    .sort((a, b) => subjectName(a).localeCompare(subjectName(b)));
  const rows = pupils.map((pupil) => {
    const scores = new Map(pupil.subjects.map((s) => [s.subject_id, round1(s.average)]));
    return [pupil.display_name, classesOf(pupil), round1(pupil.overall), ...subjects.map((id) => scores.get(id) ?? null),
      pupil.subjects.reduce((n, s) => n + (s.questions || 0), 0), pupil.week, dateOnly(pupil.last_at)];
  });
  return { name: `${school} pupils`, rows,
    headers: ['Pupil', 'Classes', 'Overall %', ...subjects.map((id) => `${subjectName(id)} %`), 'Questions answered', 'Answers this week', 'Last answer'] };
}

/**
 * One pupil's marks (public.slt_pupil records: [subject_id, question_id, marks, max, answered_at,
 * 'h' | 'p', marked_by]) per subject: latest attempt at each question, like the school figures.
 * @returns Map(subject_id -> { subject_id, questions, marks, max, average, rag, answers, homework, week, last_at, latest: Map(question_id -> record) })
 */
export function pupilSubjects(records, now = Date.now()) {
  const bySubject = new Map();
  const weekAgo = now - 7 * 86_400_000;
  for (const row of records || []) {
    if (!Array.isArray(row) || row.length < 5) continue;
    const [subjectId, questionId, marks, max, at, source, markedBy] = row;
    const entry = bySubject.get(subjectId) || { subject_id: subjectId, answers: 0, homework: 0, week: 0, last_at: null, latest: new Map() };
    entry.answers += 1;
    if (source === 'h') entry.homework += 1;
    if (at && Date.parse(at) > weekAgo) entry.week += 1;
    if (at && (!entry.last_at || at > entry.last_at)) entry.last_at = at;
    const seen = entry.latest.get(questionId);
    if (!seen || String(at || '') > String(seen.timestamp || '')) {
      entry.latest.set(questionId, { question_id: questionId, marks_awarded: marks, max_marks: max, timestamp: at,
        source: source === 'h' ? 'homework' : 'practice', marked_by: markedBy || 'self' });
    }
    bySubject.set(subjectId, entry);
  }
  for (const entry of bySubject.values()) {
    const latest = [...entry.latest.values()];
    entry.questions = latest.length;
    entry.marks = latest.reduce((n, r) => n + (r.marks_awarded || 0), 0);
    entry.max = latest.reduce((n, r) => n + (r.max_marks || 0), 0);
    entry.average = entry.max > 0 ? (entry.marks / entry.max) * 100 : null;
    entry.rag = ragFor(entry.average);
  }
  return bySubject;
}

/** Spreadsheet of one pupil: a row per answer, newest first. */
export function pupilRecordsTable(pupil, subjectName) {
  const rows = (pupil?.records || []).filter((r) => Array.isArray(r)).map(([subjectId, questionId, marks, max, at, source, markedBy]) =>
    [subjectName(subjectId), questionId, marks, max, max > 0 ? round1((marks / max) * 100) : null, dateOnly(at),
      source === 'h' ? 'Homework' : 'Practice', markedBy === 'teacher' ? 'Teacher' : markedBy === 'ai' ? 'AI' : 'Self']);
  return { name: `${pupil?.display_name || 'Pupil'} marks`, rows,
    headers: ['Subject', 'Question', 'Marks', 'Out of', '%', 'Date', 'From', 'Marked by'] };
}
