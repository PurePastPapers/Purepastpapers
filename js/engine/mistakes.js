// The mistake log: rules only, no DOM or storage. A marked answer under 75% of its marks
// becomes a mistake the student must describe; it then shows on later attempts at that
// question (and, when the student says it could happen elsewhere, on questions sharing a
// spec point) until the student ticks it fixed.
//
// Entry (progress.mistakes[]):
//   mistake_id, source_id (the attempt it came from), source ('practice' | 'test' | 'homework' | 'examki'),
//   question_id, subject_id, spec_points[], marks_awarded, max_marks,
//   status ('pending' until written, then 'open', then 'fixed'), note, wider (bool),
//   repeats (times "made it again"), not_relevant[] (question ids), created_at, written_at, fixed_at

export const MISTAKE_THRESHOLD = 0.75;
export const NOTE_MIN = 3;
export const NOTE_MAX = 2000;

/** Strictly under 75% of the marks: 0/1, 1/2, 2/3 and 2/4 count; 3/4 does not. */
export function isMistake(marks, max) {
  if (marks == null || marks === '' || max == null) return false;
  const awarded = Number(marks), total = Number(max);
  return Number.isFinite(awarded) && Number.isFinite(total) && total > 0 && awarded >= 0 && awarded / total < MISTAKE_THRESHOLD;
}

const when = record => record.edited_at || record.timestamp || record.answered_at || '';

/**
 * Turn marked records into new pending mistakes. Only records marked since the log was
 * switched on count, each source once. A pending (unwritten) mistake whose record has since
 * been re-marked to 75% or more is dropped. Returns { add, drop } (drop: mistake ids).
 * records: { source_id, source, question_id, subject_id, marks_awarded, max_marks, timestamp, edited_at? }
 */
export function mistakeChanges(records, log = [], since = '') {
  const known = new Map(log.map(entry => [entry.source_id, entry]));
  const add = [], drop = [];
  for (const record of records) {
    if (!record?.source_id || !record.question_id || record.waiting) continue;
    const existing = known.get(record.source_id);
    const missed = isMistake(record.marks_awarded, record.max_marks);
    if (existing) {
      if (existing.status === 'pending' && !missed) drop.push(existing.mistake_id);
      continue;
    }
    if (!missed || !since || when(record) < since) continue;
    known.set(record.source_id, true);
    add.push({
      mistake_id: `mis_${record.source_id}`,
      source_id: record.source_id,
      source: record.source || 'practice',
      question_id: record.question_id,
      subject_id: record.subject_id || null,
      spec_points: [],
      marks_awarded: Number(record.marks_awarded),
      max_marks: Number(record.max_marks),
      status: 'pending',
      note: '',
      wider: false,
      repeats: 0,
      not_relevant: [],
      created_at: when(record) || new Date().toISOString(),
    });
  }
  return { add, drop };
}

/** A progress question attempt as a mistake source record. */
export function attemptRecord(attempt) {
  return {
    source_id: attempt.attempt_id,
    source: attempt.origin === 'examki' ? 'examki' : attempt.session_id ? 'test' : 'practice',
    question_id: attempt.question_id,
    subject_id: attempt.subject_id,
    marks_awarded: attempt.marks_awarded,
    max_marks: attempt.max_marks,
    timestamp: attempt.timestamp,
    edited_at: attempt.edited_at,
  };
}

/** Check a note before saving it; returns an error message or null. */
export function noteProblem(note) {
  const text = String(note ?? '').trim();
  if (text.length < NOTE_MIN) return 'Write a few words about what went wrong.';
  if (text.length > NOTE_MAX) return `Keep it under ${NOTE_MAX} characters.`;
  return null;
}

/**
 * Open mistakes to show while answering a question.
 * same: written on this question. related: marked "could happen on other questions",
 * from another question sharing a spec point, and not dismissed for this question.
 */
export function mistakesForQuestion(log = [], questionId, specPoints = []) {
  const points = new Set(specPoints || []);
  const open = log.filter(entry => entry.status === 'open');
  const same = open.filter(entry => entry.question_id === questionId);
  const related = open.filter(entry => entry.question_id !== questionId && entry.wider
    && !(entry.not_relevant || []).includes(questionId)
    && (entry.spec_points || []).some(point => points.has(point)));
  return { same, related };
}

/** Counts for the Data Hub: pending, open, fixed, and how many written mistakes are fixed. */
export function mistakeSummary(log = []) {
  const count = status => log.filter(entry => entry.status === status).length;
  const pending = count('pending'), open = count('open'), fixed = count('fixed');
  return { pending, open, fixed, written: open + fixed };
}
