import assert from 'node:assert/strict';
import test from 'node:test';
import { buildClaudeExport, cardRecall, plainText } from '../js/examki/export.js';
import { rateExamkiCard } from '../js/examki/scheduler.js';

const NOW = new Date('2026-12-14T10:00:00Z').getTime();
const DAY = 86_400_000;

function review(at, marksAwarded) {
  return rateExamkiCard({ state: null, marksAwarded, maxMarks: 3, unaided: true, reviewedAt: new Date(at) }).card;
}

function queued(questionId, subjectId, state, extra = {}) {
  return {
    question_id: questionId, subject_id: subjectId, max_marks: 3, revision: 1, due_at: state.due,
    enrolled_at: new Date(NOW - 10 * DAY).toISOString(), phase: state.state, stability: state.stability,
    reps: state.reps, lapses: state.lapses, last_review: state.last_review, ...extra,
  };
}

const newCard = { question_id: 'Q9', subject_id: 'S', max_marks: 2, revision: 0, due_at: new Date(NOW).toISOString(),
  enrolled_at: new Date(NOW - DAY).toISOString(), phase: null, stability: null, reps: null, lapses: null, last_review: null };

function fixture() {
  const good = queued('Q1', 'S', review(NOW - 3 * DAY, 3));
  const missed = queued('Q2', 'S', review(NOW - 2 * DAY, 1));
  return {
    now: NOW,
    subjects: [{ id: 'S', name: 'Biology', board: 'AQA', code: '8461' }, { id: 'T', name: 'Empty', board: '', code: '' }],
    cards: [good, missed, newCard],
    reviews: [
      { question_id: 'Q1', marks: 3, max_marks: 3, rating: 'Good', unaided: true, reviewed_at: new Date(NOW - 3 * DAY).toISOString() },
      { question_id: 'Q2', marks: 1, max_marks: 3, rating: 'Again', unaided: true, reviewed_at: new Date(NOW - 2 * DAY).toISOString() },
    ],
    attempts: [
      { question_id: 'Q2', marks: 1, max_marks: 3, marked_at: new Date(NOW - 20 * DAY).toISOString() },
      { question_id: 'Q2', marks: 3, max_marks: 3, marked_at: new Date(NOW - 2 * DAY).toISOString(), origin: 'examki' },
      { question_id: 'Other', marks: 0, max_marks: 1, marked_at: new Date(NOW).toISOString() },
    ],
    rows: [
      { questionId: 'Q1', subjectId: 'S', reference: 'AQA Paper 1 · Q1', status: 'scheduled', text: 'Name the organelle.', specs: ['4.1.1 Cells'] },
      { questionId: 'Q2', subjectId: 'S', reference: 'AQA Paper 1 · Q2(b)', status: 'due', text: 'Explain osmosis.', specs: [], prerequisites: 1 },
      { questionId: 'Q9', subjectId: 'S', reference: 'AQA Paper 2 · Q4', status: 'paused' },
    ],
    retention: 75,
    dailyQuestions: 5,
  };
}

test('plainText strips markup, decodes entities and shortens', () => {
  assert.equal(plainText('<p>Cells &amp; <b>tissues</b></p><p>2 &lt; 3</p>'), 'Cells & tissues 2 < 3');
  assert.equal(plainText('<style>x{}</style>Hi'), 'Hi');
  const long = plainText('a'.repeat(900), 50);
  assert.equal(long.length, 50);
  assert.ok(long.endsWith('…'));
  assert.equal(plainText(null), '');
});

test('a missed question counts as 0% recall and an unreviewed card has none', () => {
  const data = fixture();
  assert.equal(cardRecall(data.cards[1], [data.reviews[1]], NOW), 0);
  assert.ok(cardRecall(data.cards[0], [data.reviews[0]], NOW) > 0.5);
  assert.equal(cardRecall(newCard, [], NOW), null);
});

test('Hard counts as a miss and Easy as full marks, in recall and in the review counts', () => {
  const data = fixture();
  const hard = { ...data.reviews[1], rating: 'Hard', marks: 2 };
  assert.equal(cardRecall(data.cards[1], [hard], NOW), 0, 'a Hard review is not full marks, so recall is 0');
  const easy = { ...data.reviews[0], rating: 'Easy' };
  assert.ok(cardRecall(data.cards[0], [easy], NOW) > 0.5, 'an Easy review is full marks');
  const text = buildClaudeExport({ ...data, reviews: [easy, hard] });
  assert.match(text, /\(1 Easy, 0 Good, 1 Hard, 0 Again; 1 earned full marks unaided\)/);
  assert.match(text, /Hard 2\/3/);
  assert.match(text, /Easy 3\/3/);
});

test('the export lists every question with its model state, reviews and attempts, weakest first', () => {
  const text = buildClaudeExport(fixture());
  assert.match(text, /^# My Examki data\n/);
  assert.match(text, /Exported 2026-12-14 10:00 UTC/);
  assert.match(text, /Questions in this export: 3 \(1 due now\)/);
  assert.match(text, /Reviews on record .*: 2 \(0 Easy, 1 Good, 0 Hard, 1 Again; 1 earned full marks unaided\)/);
  assert.match(text, /rated Again \(under half the marks\), Hard/);
  assert.match(text, /Target retention: 75%/);
  assert.match(text, /Daily goal: 5 questions/);
  assert.match(text, /## Biology · AQA 8461/);
  assert.doesNotMatch(text, /## Empty/);
  // Not reviewed first, then the miss (0%), then the question remembered.
  const order = ['Paper 2 · Q4', 'Paper 1 · Q2(b)', 'Paper 1 · Q1'].map((label) => text.indexOf(`### AQA ${label}`));
  assert.ok(order.every((index) => index > 0));
  assert.deepEqual([...order].sort((a, b) => a - b), order);
  assert.match(text, /predicted chance of full marks today: 0%/);
  assert.match(text, /not reviewed yet/);
  assert.match(text, /status: paused by the pupil's topic filter/);
  assert.match(text, /spec points: 4\.1\.1 Cells/);
  assert.match(text, /shown with 1 earlier part for context/);
  assert.match(text, /question text: Explain osmosis\./);
  assert.match(text, /2026-12-12 10:00 Again 1\/3/);
  // Practice attempts: only this question's own, and Examki's own saved reviews are not repeated.
  assert.match(text, /practice attempts \(oldest first\): 2026-11-24 1\/3\n/);
  assert.doesNotMatch(text, /Other/);
});

test('the export contains no accounts, emails or ids beyond what the pupil sees, and no em dashes', () => {
  const text = buildClaudeExport(fixture());
  assert.doesNotMatch(text, /—/);
  assert.doesNotMatch(text, /@|user_id|Bearer|request_id/i);
});

test('scope and an empty deck are handled', () => {
  const scoped = buildClaudeExport({ ...fixture(), scope: 'Biology' });
  assert.match(scoped, /^# My Examki data: Biology\n/);
  const empty = buildClaudeExport({ now: NOW, subjects: [], cards: [], reviews: [], rows: [] });
  assert.match(empty, /No questions yet/);
  assert.match(empty, /Questions in this export: 0 \(0 due now\)/);
  assert.throws(() => buildClaudeExport({ ...fixture(), now: 'nope' }), TypeError);
});

test('long practice histories are cut to the latest attempts', () => {
  const data = fixture();
  data.attempts = Array.from({ length: 20 }, (_, index) => ({
    question_id: 'Q1', marks: 1, max_marks: 3, marked_at: new Date(NOW - (30 - index) * DAY).toISOString(),
  }));
  const text = buildClaudeExport(data);
  assert.match(text, /\(and 8 older\)/);
});
