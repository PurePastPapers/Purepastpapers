// "Copy for Claude": every Examki fact about one pupil, as plain text to paste into a chat.
// Pure: no DOM, storage or network; time is injected. Inputs are already resolved by the page
// (question reference, text, spec points, deck status), so this file only formats and computes.
// What is included, and what is not, is listed in docs/EXAMKI.md ("Copy for Claude").

import { modelled, recallAt } from './memory.js';
import { earnedFullMarks, missedRating } from './scheduler.js';

const TEXT_LIMIT = 700;
const ATTEMPT_LIMIT = 12;

const STATUS_LABEL = Object.freeze({
  due: 'due now',
  scheduled: 'scheduled',
  paused: 'paused by the pupil\'s topic filter',
  unavailable: 'cannot be opened right now (scheme or tariff problem)',
});

function instant(value) {
  const ms = value instanceof Date ? value.getTime()
    : typeof value === 'number' ? value
      : typeof value === 'string' && value ? Date.parse(value) : NaN;
  return Number.isFinite(ms) ? ms : NaN;
}

const stamp = (value) => {
  const ms = instant(value);
  return Number.isFinite(ms) ? new Date(ms).toISOString().slice(0, 16).replace('T', ' ') : 'unknown';
};
const day = (value) => stamp(value).slice(0, 10);
const percent = (value) => `${Math.round(value * 100)}%`;
const oneDecimal = (value) => (Math.round(value * 10) / 10).toString();

/** Question HTML as short plain text, so Claude can see what was asked. */
export function plainText(markup, limit = TEXT_LIMIT) {
  const text = String(markup ?? '')
    .replace(/<(script|style)[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<\s*(br|\/p|\/div|\/li|\/tr)\s*\/?>/gi, ' ')
    .replace(/<[^>]*>/g, '')
    .replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
    .replace(/&#39;/g, '\'').replace(/&amp;/g, '&')
    .replace(/\s+/g, ' ').trim();
  return text.length > limit ? `${text.slice(0, limit - 1).trimEnd()}…` : text;
}

/** Newest review last. The reviews the server keeps are the last 120 days, at most 2,000. */
function reviewsByQuestion(reviews) {
  const map = new Map();
  for (const review of Array.isArray(reviews) ? reviews : []) {
    if (!review?.question_id) continue;
    if (!map.has(review.question_id)) map.set(review.question_id, []);
    map.get(review.question_id).push(review);
  }
  for (const list of map.values()) list.sort((a, b) => instant(a.reviewed_at) - instant(b.reviewed_at));
  return map;
}

/** Chance of full unaided marks today, or null if the model has no state yet. A miss counts as 0. */
export function cardRecall(card, reviews, now) {
  if (!modelled(card, now)) return null;
  const last = reviews.at(-1);
  if (missedRating(last?.rating)) return 0;
  return recallAt(card, now, 0);
}

function reviewLine(review) {
  const marks = review.marks != null && review.max_marks != null ? ` ${review.marks}/${review.max_marks}` : '';
  const help = review.unaided === false ? ' (with help)' : '';
  return `${stamp(review.reviewed_at)} ${review.rating || '?'}${marks}${help}`;
}

function attemptLine(attempt) {
  const marks = attempt.marks != null && attempt.max_marks != null ? `${attempt.marks}/${attempt.max_marks}` : '?';
  return `${day(attempt.marked_at || attempt.changed_at)} ${marks}`;
}

function questionBlock(row, card, reviews, attempts, now) {
  const recall = cardRecall(card, reviews, now);
  const lines = [`### ${row.reference}`];
  const facts = [
    `status: ${STATUS_LABEL[row.status] || row.status}`,
    `worth ${card.max_marks} mark${card.max_marks === 1 ? '' : 's'}`,
    `due ${stamp(card.due_at)} UTC`,
  ];
  lines.push(`- ${facts.join(' | ')}`);

  const model = [`phase: ${card.phase || 'New'}`];
  if (card.reps != null) model.push(`reviews: ${card.reps}`);
  if (card.lapses != null) model.push(`lapses: ${card.lapses}`);
  if (modelled(card, now)) {
    model.push(`memory lasts about ${oneDecimal(Number(card.stability))} days`);
    model.push(`predicted chance of full marks today: ${percent(recall)}`);
    model.push(`last reviewed ${day(card.last_review)}`);
  } else {
    model.push('not reviewed yet');
  }
  model.push(`added to Examki ${day(card.enrolled_at)}`);
  lines.push(`- ${model.join(' | ')}`);

  if (row.specs?.length) lines.push(`- spec points: ${row.specs.join('; ')}`);
  if (row.prerequisites > 0) lines.push(`- shown with ${row.prerequisites} earlier part${row.prerequisites === 1 ? '' : 's'} for context`);
  if (row.text) lines.push(`- question text: ${row.text}`);
  lines.push(reviews.length
    ? `- Examki reviews (oldest first): ${reviews.map(reviewLine).join('; ')}`
    : '- Examki reviews: none in the last 120 days');
  if (attempts.length) {
    const shown = attempts.slice(-ATTEMPT_LIMIT);
    const more = attempts.length - shown.length;
    lines.push(`- practice attempts (oldest first): ${shown.map(attemptLine).join('; ')}${more > 0 ? ` (and ${more} older)` : ''}`);
  }
  return lines.join('\n');
}

function subjectSection(subject, rows, cardsById, reviewMap, attemptMap, now) {
  const due = rows.filter((row) => row.status === 'due').length;
  const scheduled = rows.filter((row) => row.status === 'scheduled').length;
  const paused = rows.filter((row) => row.status === 'paused').length;
  const unavailable = rows.filter((row) => row.status === 'unavailable').length;
  const recalls = rows.map((row) => cardRecall(cardsById.get(row.questionId), reviewMap.get(row.questionId) || [], now))
    .filter((value) => value != null);
  const average = recalls.length ? percent(recalls.reduce((sum, value) => sum + value, 0) / recalls.length) : 'n/a';
  const header = [subject.name, [subject.board, subject.code].filter(Boolean).join(' ')].filter(Boolean).join(' · ');
  const out = [`## ${header}`,
    `Questions in deck: ${rows.length} (${due} due now, ${scheduled} scheduled, ${paused} paused, ${unavailable} cannot be opened). `
    + `Average predicted chance of full marks today across ${recalls.length} reviewed question${recalls.length === 1 ? '' : 's'}: ${average}.`];
  // Weakest first: most useful for Claude to read, and still stable and testable.
  const ordered = [...rows].sort((a, b) => {
    const left = cardRecall(cardsById.get(a.questionId), reviewMap.get(a.questionId) || [], now);
    const right = cardRecall(cardsById.get(b.questionId), reviewMap.get(b.questionId) || [], now);
    return (left ?? -1) - (right ?? -1) || a.reference.localeCompare(b.reference);
  });
  for (const row of ordered) {
    out.push(questionBlock(row, cardsById.get(row.questionId), reviewMap.get(row.questionId) || [],
      attemptMap.get(row.questionId) || [], now));
  }
  return out.join('\n\n');
}

/**
 * @param {object} input
 * @param {number|string|Date} input.now
 * @param {{id:string,name:string,board?:string,code?:string}[]} input.subjects  subjects in scope
 * @param {object[]} input.cards    queue cards (examki_queue), latest revision of each question
 * @param {object[]} input.reviews  queue reviews (last 120 days)
 * @param {object[]} input.attempts progress.question_attempts (Examki's own saved reviews excluded here)
 * @param {{questionId:string,subjectId:string,reference:string,status:string,text?:string,specs?:string[],prerequisites?:number}[]} input.rows
 * @param {number} [input.retention]       target retention, whole percent
 * @param {number} [input.dailyQuestions]  daily goal in questions
 * @param {string|null} [input.scope]      subject name when only one subject is exported
 */
export function buildClaudeExport({ now, subjects, cards, reviews, attempts = [], rows, retention, dailyQuestions, scope = null }) {
  const at = instant(now);
  if (!Number.isFinite(at)) throw new TypeError('Examki export requires a valid timestamp.');
  const cardsById = new Map(cards.map((card) => [card.question_id, card]));
  const reviewMap = reviewsByQuestion(reviews);
  const inScope = new Set(rows.map((row) => row.questionId));

  const attemptMap = new Map();
  for (const attempt of Array.isArray(attempts) ? attempts : []) {
    if (!attempt?.question_id || !inScope.has(attempt.question_id) || attempt.origin === 'examki') continue;
    if (!attemptMap.has(attempt.question_id)) attemptMap.set(attempt.question_id, []);
    attemptMap.get(attempt.question_id).push(attempt);
  }
  for (const list of attemptMap.values()) {
    list.sort((a, b) => instant(a.marked_at || a.changed_at) - instant(b.marked_at || b.changed_at));
  }

  const dueNow = rows.filter((row) => row.status === 'due').length;
  const inWindow = (Array.isArray(reviews) ? reviews : []).filter((review) => inScope.has(review?.question_id));
  const reviewTimes = inWindow.map((review) => instant(review.reviewed_at)).filter(Number.isFinite);
  const count = (rating) => inWindow.filter((review) => review.rating === rating).length;
  const full = inWindow.filter((review) => earnedFullMarks(review.rating)).length;

  const lines = [
    `# My Examki data${scope ? `: ${scope}` : ''}`,
    '',
    `Exported ${stamp(at)} UTC. Times below are UTC.`,
    '',
    '## What this is',
    'Examki is a review queue on PurePastPapers. When I drop marks on an official past-paper question, it becomes a card. '
    + 'Cards come back on a spaced-repetition schedule (FSRS, ts-fsrs 5.2.3). Each review is rated Again (under half the marks), Hard (half the marks or more, '
    + 'or full marks with help), Good (full marks without help) or Easy (full marks without help, and I ticked that it felt easy). '
    + 'Good and Easy push the card further out. A miss (Again or Hard) is treated as 0% chance of full marks until my next full-marks review. '
    + 'Marks are self-awarded (or accepted from an AI suggestion), so they are only as reliable as my marking.',
    '',
    '## Overview',
    `- Questions in this export: ${rows.length} (${dueNow} due now)`,
    `- Reviews on record (last 120 days, up to 2,000): ${inWindow.length} (${count('Easy')} Easy, ${count('Good')} Good, ${count('Hard')} Hard, ${count('Again')} Again; ${full} earned full marks unaided)`
    + (reviewTimes.length ? `, from ${day(Math.min(...reviewTimes))} to ${day(Math.max(...reviewTimes))}` : ''),
    ...(retention != null ? [`- Target retention: ${retention}%`] : []),
    ...(dailyQuestions != null ? [`- Daily goal: ${dailyQuestions} question${dailyQuestions === 1 ? '' : 's'}`] : []),
    '- Questions are listed weakest first within each subject (lowest predicted chance of full marks first, not-yet-reviewed first of all).',
    '- Not included: my written answers, handwriting and the mark scheme text. Question text is shortened.',
    '',
    '## What I would like from you',
    'Look at the data below. Tell me honestly which topics and question types I am weakest on, where I am wasting time, '
    + 'and what I should revise this week. Back every claim with specific questions from the data. If the data is too thin to say something, say so.',
  ];

  const bySubject = new Map();
  for (const row of rows) {
    if (!bySubject.has(row.subjectId)) bySubject.set(row.subjectId, []);
    bySubject.get(row.subjectId).push(row);
  }
  const sections = subjects.filter((subject) => bySubject.has(subject.id))
    .map((subject) => subjectSection(subject, bySubject.get(subject.id), cardsById, reviewMap, attemptMap, at));
  lines.push('', sections.length ? sections.join('\n\n') : '## No questions yet\nNothing has been added to Examki yet.');
  return `${lines.join('\n')}\n`;
}
