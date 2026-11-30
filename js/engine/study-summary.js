import { hasValidMark, latestByQuestion, masteryByNode, totals } from './analytics.js';

const londonDay = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/London', year: 'numeric', month: '2-digit', day: '2-digit' });
export const studyDay = (instant) => londonDay.format(new Date(instant));

function shiftDay(day, offset) {
  const instant = new Date(day + 'T00:00:00Z');
  instant.setUTCDate(instant.getUTCDate() + offset);
  return instant.toISOString().slice(0, 10);
}

export function studyRange(days, now = new Date()) {
  const to = studyDay(now);
  return { from: days === 'month' ? to.slice(0, 8) + '01' : shiftDay(to, 1 - days), to };
}

export function activitySummary(rows) {
  const answered = rows.filter(row => row.in_activity_period && (row.waiting || hasValidMark(row)));
  const marks = rows.filter(row => row.in_mark_period && hasValidMark(row))
    .map(row => ({ ...row, timestamp: new Date(row.timestamp).toISOString() }));
  const latest = latestByQuestion(marks);
  const waiting = answered.filter(row => row.waiting).length;
  return {
    answered,
    distinct: new Set(answered.map(row => row.question_id)).size,
    marked: answered.length - waiting,
    waiting,
    latest,
    latestScore: totals(latest.values()),
    allScore: totals(marks),
  };
}

export function topicScores(bundles, latest, specIndex) {
  const topics = [];
  for (const bundle of bundles) {
    const scores = masteryByNode(latest, bundle.questionsById, specIndex);
    for (const topic of specIndex.subjectNodes(bundle.subject.subject_id)) {
      if (topic.type !== 'topic' || !scores.has(topic.id)) continue;
      const score = scores.get(topic.id);
      topics.push({ topic, ...score, dropped: score.max - score.awarded });
    }
  }
  return topics.sort((a, b) => b.dropped - a.dropped || a.percentage - b.percentage);
}

/** Every bank's questions in one lookup. */
export function questionLookup(bundles) {
  const questions = new Map();
  for (const bundle of bundles) for (const [id, question] of bundle.questionsById) questions.set(id, question);
  return questions;
}

/**
 * Latest answer date for each spec point and the topic and section above it, from any
 * answered row (marked or saved unmarked). Uses the question's primary spec points.
 * @returns Map(nodeId → ISO timestamp)
 */
export function lastPractised(rows, questions, specIndex) {
  const last = new Map();
  for (const row of rows) {
    const at = row.activity_at || row.timestamp;
    const question = questions.get(row.question_id);
    if (!at || !question) continue;
    const time = new Date(at).toISOString();
    for (const tag of question.primary_spec_points || []) {
      const chain = specIndex.lineage(tag);
      for (const id of chain.length ? chain.map(node => node.id) : [tag]) {
        if (!last.has(id) || last.get(id) < time) last.set(id, time);
      }
    }
  }
  return last;
}

/**
 * Latest marks per primary spec point: each question's latest mark counts once for every
 * primary spec point it is tagged with. Ordered by marks dropped, then lowest score.
 */
export function specPointScores(latest, questions, specIndex) {
  const points = new Map();
  for (const attempt of latest.values()) {
    const question = questions.get(attempt.question_id);
    if (!question) continue;
    for (const id of new Set(question.primary_spec_points || [])) {
      const entry = points.get(id) || {
        id, node: specIndex.get(id) || null, subject_id: specIndex.subjectOf(id) || question.subject_id || null,
        count: 0, awarded: 0, max: 0,
      };
      entry.count += 1;
      entry.awarded += attempt.marks_awarded;
      entry.max += attempt.max_marks;
      points.set(id, entry);
    }
  }
  return [...points.values()].map(entry => ({
    ...entry, percentage: entry.max ? (100 * entry.awarded) / entry.max : null, dropped: entry.max - entry.awarded,
  })).sort((a, b) => b.dropped - a.dropped || a.percentage - b.percentage || a.id.localeCompare(b.id));
}

/** Questions whose latest mark in the period is below full marks, most marks dropped first. */
export function lostMarks(latest) {
  return [...latest.values()]
    .filter(attempt => attempt.marks_awarded < attempt.max_marks)
    .map(attempt => ({ ...attempt, dropped: attempt.max_marks - attempt.marks_awarded }))
    .sort((a, b) => b.dropped - a.dropped || (a.timestamp < b.timestamp ? 1 : -1));
}

/**
 * Plain text of the whole summary for pasting into an assistant: every row of every
 * table, not just the page shown on screen.
 * @param {{ lines: string[], tables: { title: string, note?: string, headers: string[], rows: any[][], empty: string }[], footer?: string[] }} parts
 */
export function summaryText({ lines, tables, footer = [] }) {
  const cell = value => String(value ?? '').replace(/\s+/g, ' ').replace(/\|/g, '/').trim() || '—';
  const out = [...lines];
  for (const { title, note, headers, rows, empty } of tables) {
    out.push('', `## ${title} (${rows.length} ${rows.length === 1 ? 'row' : 'rows'})`);
    if (note) out.push(note);
    if (!rows.length) { out.push(empty); continue; }
    out.push(headers.map(cell).join(' | '));
    for (const row of rows) out.push(row.map(cell).join(' | '));
  }
  if (footer.length) out.push('', ...footer);
  return out.join('\n') + '\n';
}
