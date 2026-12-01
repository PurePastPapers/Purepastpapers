// Whole-class Data Hub: class averages per spec point and per question, and where the class
// loses marks. Pure functions, no DOM or storage. Each pupil's own mastery comes from the same
// masteryByNode the pupil Data Hub uses; the class figure is the mean of pupils, so one busy
// pupil cannot outweigh the rest of the class.
//
// A record: { student_id, question_id, marks_awarded, max_marks, timestamp,
//             source: 'homework' | 'practice', marked_by: 'self' | 'teacher' | 'ai',
//             homework_id?, feedback? }
// 'practice' records exist only for pupils who share their Data Hub with the class.

import { RAG } from '../config/app.config.js';
import { hasValidMark, latestByQuestion, masteryByNode, ragFor } from './analytics.js';

const mean = (values) => values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : null;

/** Keep only the records the teacher chose to include. */
export function filterRecords(records, { includePractice = true, since = null } = {}) {
  return (records || []).filter((record) => hasValidMark(record) &&
    (includePractice || record.source === 'homework') &&
    (!since || !record.timestamp || record.timestamp >= since));
}

/** student_id -> Map(question_id -> latest attempt). */
export function latestPerPupil(records) {
  const byPupil = new Map();
  for (const record of records || []) {
    if (!byPupil.has(record.student_id)) byPupil.set(record.student_id, []);
    byPupil.get(record.student_id).push(record);
  }
  return new Map([...byPupil].map(([id, list]) => [id, latestByQuestion(list)]));
}

/** How the pupils' scores on one node or question spread out. */
export function spread(percentages, thresholds = RAG) {
  const below = percentages.filter((value) => value < thresholds.amber).length;
  const secure = percentages.filter((value) => value >= thresholds.green).length;
  const pupils = percentages.length;
  // Whole-class gap: at least two pupils and at least two thirds of them below amber.
  const kind = pupils === 0 ? 'none'
    : below >= 2 && below / pupils >= 2 / 3 ? 'whole_class'
      : below > 0 ? 'some_pupils' : 'secure';
  return { pupils, below, secure, kind };
}

/**
 * Class mastery per spec node (section, topic, point).
 * @returns Map(nodeId -> { average, rag, pupils, below, secure, kind, byPupil: Map(student -> percentage) })
 */
export function classMastery(perPupil, questionsById, specIndex) {
  const byNode = new Map();
  for (const [studentId, latest] of perPupil) {
    for (const [nodeId, entry] of masteryByNode(latest, questionsById, specIndex)) {
      if (entry.percentage == null) continue;
      if (!byNode.has(nodeId)) byNode.set(nodeId, new Map());
      byNode.get(nodeId).set(studentId, entry.percentage);
    }
  }
  const result = new Map();
  for (const [nodeId, byPupil] of byNode) {
    const values = [...byPupil.values()];
    const average = mean(values);
    result.set(nodeId, { average, rag: ragFor(average), byPupil, ...spread(values) });
  }
  return result;
}

/** Per question: class average, who answered it, full and zero marks, and teacher feedback. */
export function questionStats(perPupil, records = []) {
  const stats = new Map();
  for (const [studentId, latest] of perPupil) {
    for (const attempt of latest.values()) {
      const entry = stats.get(attempt.question_id) || { question_id: attempt.question_id, max_marks: attempt.max_marks, scores: [], byPupil: new Map(), feedback: [] };
      const percentage = (attempt.marks_awarded / attempt.max_marks) * 100;
      entry.scores.push(percentage);
      entry.byPupil.set(studentId, attempt);
      stats.set(attempt.question_id, entry);
    }
  }
  for (const record of records) {
    if (record.feedback && stats.has(record.question_id)) stats.get(record.question_id).feedback.push({ student_id: record.student_id, text: record.feedback });
  }
  return [...stats.values()].map((entry) => {
    const average = mean(entry.scores);
    const attempts = [...entry.byPupil.values()];
    return {
      question_id: entry.question_id,
      max_marks: entry.max_marks,
      average,
      averageMarks: mean(attempts.map((attempt) => attempt.marks_awarded)),
      rag: ragFor(average),
      full: attempts.filter((attempt) => attempt.marks_awarded === attempt.max_marks).length,
      zero: attempts.filter((attempt) => attempt.marks_awarded === 0).length,
      byPupil: entry.byPupil,
      feedback: entry.feedback,
      ...spread(entry.scores),
    };
  }).sort((a, b) => a.average - b.average);
}

/** Headline figures for the top of the page. */
export function classSummary(perPupil, records, pupils) {
  const pupilAverages = [...perPupil.values()].map((latest) => {
    const list = [...latest.values()];
    const max = list.reduce((sum, attempt) => sum + attempt.max_marks, 0);
    return max ? (list.reduce((sum, attempt) => sum + attempt.marks_awarded, 0) / max) * 100 : null;
  }).filter((value) => value != null);
  const markedBy = { self: 0, teacher: 0, ai: 0 };
  for (const record of records) markedBy[record.marked_by] = (markedBy[record.marked_by] || 0) + 1;
  const average = mean(pupilAverages);
  return {
    average,
    rag: ragFor(average),
    pupilsWithData: perPupil.size,
    pupils: pupils.length,
    sharing: pupils.filter((pupil) => pupil.sharing).length,
    answers: records.length,
    markedBy,
  };
}

/**
 * Where the class is going wrong. Whole-class gaps are spec points most pupils are below
 * amber on (reteach to everyone); small-group gaps name the pupils who are struggling.
 * Only leaf spec points are listed, so one weak point is not repeated as its topic.
 */
export function gaps(mastery, specIndex, { minPupils = 2 } = {}) {
  const points = [...mastery].filter(([id, entry]) => specIndex.get(id)?.type === 'point' && entry.pupils >= minPupils);
  const pick = (kind) => points.filter(([, entry]) => entry.kind === kind)
    .sort((a, b) => a[1].average - b[1].average)
    .map(([id, entry]) => ({ id, ...entry, struggling: [...entry.byPupil].filter(([, value]) => value < RAG.amber).map(([student]) => student) }));
  return { wholeClass: pick('whole_class'), somePupils: pick('some_pupils') };
}
