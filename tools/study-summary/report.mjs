// Turns two private study summaries (the last 7 and the last 30 London days) into a short
// plain-text revision brief. Pure: the caller loads the summaries and the subject bundles.
// Topic scores use the same rules as the /study-summary/ page and the Data Hub.

import { activitySummary, topicScores } from '../../js/engine/study-summary.js';

const SITE = 'https://purepastpapers.com/';
const pct = (score) => (score.percentage == null ? 'no marks' : `${Math.round(score.percentage)}%`);
const marks = (score) => `${score.awarded}/${score.max} (${pct(score)})`;

function practiceUrl(subjectId, topicId) {
  const query = new URLSearchParams({ subject: subjectId, topic: topicId, mode: 'individual' });
  return `${SITE}#/practice?${query}`;
}

function subjectName(bundles, subjectId) {
  const subject = bundles.get(subjectId)?.subject;
  return subject ? `${subject.level} ${subject.subject}` : subjectId || 'Unknown subject';
}

/** Rows grouped by subject, attributing legacy rows without a subject to the bank that owns the question. */
function bySubject(rows, bundles) {
  const owner = new Map();
  for (const [id, bundle] of bundles) for (const questionId of bundle.questionsById.keys()) owner.set(questionId, id);
  const groups = new Map();
  for (const row of rows) {
    const id = row.subject_id || owner.get(row.question_id) || null;
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push({ ...row, subject_id: id });
  }
  return groups;
}

/**
 * @param {{ week: object, month: object, bundles: Map<string, object>, specIndex: object, limit?: number }} input
 * @returns {{ text: string, topics: object[] }}
 */
export function buildReport({ week, month, bundles, specIndex, limit = 5 }) {
  const lines = [];
  const recent = activitySummary(week.activity);
  const longer = activitySummary(month.activity);
  const lastActive = month.activity.map((row) => row.activity_at).filter(Boolean).sort().at(-1) || null;

  lines.push(`PurePastPapers revision brief, data as of ${month.asOf} (progress last saved ${month.progressUpdatedAt || 'never'}).`);
  lines.push(`Last 7 days: ${recent.answered.length} answers to ${recent.distinct} questions, ${recent.marked} marked, ${recent.waiting} waiting to be marked; latest marks ${marks(recent.latestScore)}.`);
  lines.push(`Last 30 days: ${longer.answered.length} answers to ${longer.distinct} questions; latest marks ${marks(longer.latestScore)}.`);
  lines.push(`Last activity: ${lastActive || 'none in the last 30 days'}.`);
  lines.push(`Flashcards: ${month.flashcards?.due ?? 0} due now, ${week.flashcards?.reviews ?? 0} reviewed in the last 7 days.`);

  const groups = bySubject(month.activity, bundles);
  const subjectLines = [];
  for (const [id, rows] of groups) {
    const summary = activitySummary(rows);
    if (!summary.answered.length && !summary.latest.size) continue;
    subjectLines.push(`- ${subjectName(bundles, id)}: ${summary.distinct} questions, latest marks ${marks(summary.latestScore)}`);
  }
  const quiet = (month.enrolled || []).filter((id) => !groups.has(id)).map((id) => subjectName(bundles, id));
  lines.push('', 'Subjects (last 30 days):', ...(subjectLines.length ? subjectLines : ['- No marked work yet.']));
  if (quiet.length) lines.push(`Enrolled subjects with no practice in 30 days: ${quiet.join(', ')}.`);

  const topics = topicScores([...bundles.values()], longer.latest, specIndex)
    .filter((topic) => topic.dropped > 0)
    .slice(0, limit)
    .map((topic) => ({
      subject: subjectName(bundles, topic.topic.subject_id),
      topic: [topic.topic.code, topic.topic.title].filter(Boolean).join(' '),
      questions: topic.count,
      dropped: topic.dropped,
      score: marks(topic),
      url: practiceUrl(topic.topic.subject_id, topic.topic.id),
    }));
  lines.push('', 'Topics with the most marks dropped (latest mark per question, last 30 days):');
  if (topics.length) {
    topics.forEach((topic, index) => lines.push(
      `${index + 1}. ${topic.subject}: ${topic.topic}. Dropped ${topic.dropped} marks over ${topic.questions} questions, ${topic.score}. Practise: ${topic.url}`));
  } else {
    lines.push('- None yet. Marks are needed before weak topics show up.');
  }

  const papers = (month.results || []).slice(0, 3).map((result) => {
    const score = result.max_marks ? `${result.marks_awarded}/${result.max_marks}` : 'not marked';
    return `- ${result.title || result.paper_id} (${subjectName(bundles, result.subject_id)}): ${score}${result.grade ? `, grade ${result.grade}` : ''}, ${result.timestamp}`;
  });
  if (papers.length) lines.push('', 'Recent papers and tests:', ...papers);
  return { text: lines.join('\n'), topics };
}
