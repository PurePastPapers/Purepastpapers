# Examki algorithm: what is assessed, and how to verify it

For agents reviewing Examki. This states exactly what the code reads, what it ignores, every rule
and constant, and which test pins each claim. If anything here disagrees with the code, the code
wins: report the mismatch. The product overview and release steps are in [EXAMKI.md](EXAMKI.md).

Examki is mistakes-only: it schedules each missed official past-paper question as its own FSRS
card and shows due cards in order, up to a daily goal in questions. There is no planner or
priority model (the planner in `js/examki/planner.js` was removed in #517).

Code: `js/examki/scheduler.js` (per-question FSRS), `js/examki/queue.js` (order and which
questions can be shown), `js/examki/quota.js` (daily goal), `js/ui/views/examki.js` (page wiring), `js/ui/examki-ai.js` (optional AI
marking), `supabase/functions/examki-review/index.ts` (saves a review). Tests:
`tests/examki-quota.test.mjs`, `tests/examki-domain.test.mjs`, `tests/examki-review-edge.test.mjs`, `tests/examki-browser.test.mjs`,
`tests/examki-plan-browser.test.mjs`, `supabase/tests/examki*.sql`.

## 1. What is assessed (inputs)

| Input | Source | Used for |
| --- | --- | --- |
| Graded question attempts | `progress.question_attempts`, read by the `examki_capture_progress` trigger | creating cards |
| Cards | `examki_queue().cards` | `question_id`, `subject_id`, `max_marks`, `revision`, `due_at` |
| Target retention | `examki_queue().retention` (60 to 90, default 75) | scheduling |
| Review marks | the pupil's mark for the target part and the "without help" box | the rating |
| Question bank | subject bundles from `loadStudent` | resolving and showing a card |
| Subject filter | `?subject=` | limiting the queue to one subject |
| Daily goal | `preferences.examki.dailyQuestions` (5 to 10, default 5); extra "Do more" questions in this device's storage for today | the daily goal (3a) |
| Today's reviews | `examki_queue().reviews`, else this device's log of today's reviews | counting the daily goal |

**Card creation** (`capture_progress`, `20261210230023_examki.sql`). A card is added when a newly
saved graded attempt is official, has a subject, scored below full marks and was changed after the
pupil's pilot activation. It is due at once. `on conflict do nothing`: one card per question.

## 2. What is NOT assessed

- **Topic or spec-point performance.** No mastery, weakness, importance or urgency is computed.
- **Questions not yet missed.** Examki never serves a fresh question.
- **Topic filters.** Excluded topics (100% page) and covered-topic ticks are not read. Tier and
  module route are not checked by Examki.
- **Prerequisite parts of a review.** Only the target part's mark reaches the server.
- **Time taken, answer text and handwriting.** They are kept as a local draft and can be sent for
  an AI suggestion, but never affect the schedule.
- **Review history beyond today.** Only today's reviews are read, to count the daily goal.
- **Minutes.** There is no time budget; the goal counts questions.

## 3. Queue (`orderExamkiQueue`)

- Keep the highest `revision` of each card, then only cards with due time at or before now
  (server `as_of`).
- Order by due time, oldest first.
- Cards with exactly equal due times are shuffled, then reordered so a card's subject differs from
  the one before where possible.

Tests: "the due queue protects oldest-first order, interleaves siblings among ties and skips future cards" and "the newest persisted revision wins after refresh and good reviews become due again".

## 3a. Daily goal (`quota.js`)

- Goal = `normaliseDailyQuestions(dailyQuestions)` + today's extra (each "Do more" adds 5).
- Done = distinct `question_id`s with `reviewed_at` from local midnight to now (+5 minutes clock
  skew). A question retried several times counts once.
- Met = done ≥ goal. Before that, every due item is offered. After it, only due items whose
  question was reviewed today (`withinQuota`).
- The goal spans all subjects; a subject session spends the same goal.

Tests: "the daily goal is a whole number of questions from 5 to 10, default 5", "a question counts
once a day however often it is retried; other days and bad times do not count", "until the goal is
met every due review is offered; after it, only retries of today’s questions", and the browser
test "Examki keeps a daily goal in questions, lets a pupil do more and saves the goal".

## 4. Which questions can appear (`selectExamkiQuestion`)

Requires: a subject with a written exam; an official real paper; genuine prerequisites only, in
printed order; every part official and not historical-only; every part in the test pool; a
printable prompt; an exact official scheme (no scheme fallback, document-kind scheme or tariff
discrepancy); no part held in `evidenceHolds`; the card's `max_marks` equal to the target's
current tariff. A card failing any of these is counted as "could not be opened" and stays in the
deck.

Tests: "question selection uses printed order and follows only the target’s genuine prerequisites" and "question selection holds missing, hidden, unsafe or conflicting sources".

## 5. Scheduler (`scheduler.js`)

- **Library:** ts-fsrs 5.2.3, FSRS-6 preset weights, fuzz off, `request_retention` = retention / 100.
- **Rating:** full marks on the target with the unaided attestation (and full marks on every part,
  enforced by the page) = Good; everything else = Again. `prepare_review` derives the same rating
  and the Edge Function refuses a mismatch.
- **Steps:** learning `1m`, relearning `5m`.
- **Measured at 75%:** a new miss is due in 1 minute; Good on that retry about 1 day. A first Good
  13 days, then 156, then 1,294 (no maximum interval). A lapse is due in 5 minutes; Good on that
  retry about 38 days.

Tests: "zero, partial and aided full marks become Again; only unaided full marks become Good",
"learning and relearning repeat at their original steps until full unaided marks" and "persisted
learning states and day-scheduled review cards remain usable"; the Edge tests check the stored
mark range and that a result is not committed twice.

## 6. Outputs shown to the pupil

| Output | Rule |
| --- | --- |
| Daily goal | "N of goal questions" today; "Daily goal done" with "Do 5 more" once met while reviews are due |
| Due count | Cards due now that can be opened and are within the goal, for all subjects or the chosen one |
| Next review | Earliest future due time; the page reloads itself then |
| Session dots | One per review this session, filled for Good |
| Spec points | Shown only after marking |
| AI suggested mark | Only when entitled and the part is covered; fills the picker, never saves |

## 7. How to verify

```bash
node --test tests/examki-quota.test.mjs tests/examki-domain.test.mjs tests/examki-review-edge.test.mjs
node --test tests/examki-browser.test.mjs tests/examki-plan-browser.test.mjs   # needs Playwright
npm test && npm run validate
# SQL, against a disposable local PostgreSQL only (never a hosted project):
PGHOST=<socket dir> PGPORT=<port> PGUSER=postgres node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql
```

## 8. Known judgement calls (challenge these)

- **Minute retries.** A retry 1 or 5 minutes after reading the scheme mostly tests memory of the
  scheme, not the skill.
- **Near misses are Again.** One mark short resets the card like a blank answer.
- **Unbounded intervals.** Two or three Goods push a question years out, past any exam.
- **Goal of 5 to 10 questions.** The range and the default of 5 are judgement calls, not tested
  against outcomes. A backlog larger than the goal clears over several days, oldest first.
- **Self-marks are trusted.** They are taken at face value.
- **No topic filters.** Excluded or untaught topics still appear if the pupil missed a question on
  them.
