# Examki algorithm: what is assessed, and how to verify it

For agents reviewing Examki. This states exactly what the code reads, what it ignores, every rule
and constant, and which test pins each claim. If anything here disagrees with the code, the code
wins: report the mismatch. The product overview and release steps are in [EXAMKI.md](EXAMKI.md).

Examki is mistakes-only: it schedules each missed official past-paper question as its own FSRS
card and shows due cards in order, up to a daily goal in questions. There is no planner or
priority model (the planner in `js/examki/planner.js` was removed in #517).

Code: `js/examki/scheduler.js` (per-question FSRS), `js/examki/queue.js` (order and which
questions can be shown), `js/examki/quota.js` (daily goal), `js/ui/views/examki.js` (page wiring), `js/examki/memory.js` and `js/ui/examki-memory.js` (memory charts, 6a), `js/ui/examki-ai.js` (optional AI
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
- **Review history in the schedule.** The queue and the daily goal read only today's reviews. The
  memory charts (6a) read the last 120 days of `examki_queue().reviews`, for display only.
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
  13 days, then 156, then 1,294 (no maximum interval). A lapse is due in 5 minutes; the interval
  after Good on that retry depends on the card's history. Measured with full marks on every due
  date before the lapse: 4 days after 1 earlier pass, 11 after 2, 23 after 3, 39 after 4.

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

### 6a. Memory charts (`js/examki/memory.js`, "How well you remember it")

Home screen only, below the due-reviews card. The page's subject tabs are the only picker: "All subjects" combines every subject's cards (`subjectId` null), a subject tab shows only that subject. Before any review the section shows empty axes (60 to 100%, today and the target line) with "Your memory curve starts after your first review" and the number of questions waiting; no tiles, bands or curves. Wording is plain language: no "FSRS" or "stability" on the page. Feedback only: nothing in the queue or the daily goal reads it. Every number is either the server's stored FSRS state or a real review result.

| Output | Exactly what it is |
| --- | --- |
| Deck | The subject's cards from `examki_queue().cards`, latest `revision` of each. Cards exist only for questions the pupil dropped marks on, so nothing here describes the whole subject |
| Reviewed card | A card with numeric `stability` > 0 and a valid `last_review`. Cards never reviewed have no FSRS state and are counted only as "Not reviewed yet" |
| Predicted recall today (headline %) | Mean over reviewed cards of R = ts-fsrs `forgetting_curve(default_w, elapsed days, stability)`: the same FSRS-6 curve and default weights `scheduler.js` used to set each due date. Elapsed days are continuous (ts-fsrs schedules in whole days), so a card's R on its due date is within about 3 points of the target retention (test pins this at 60, 75 and 90%). A fully replayed card uses its replayed last step (below), so a card whose last review was a miss is not counted as 100%; for a card whose last review was full marks this equals the stored state |
| Memory over time (sawtooth) | Each reviewed card's review records (`examki_queue().reviews`: `marks`, `max_marks`, `unaided`, `reviewed_at`) are replayed in time order with ts-fsrs and `gradeFromMarks`, using the scheduler's settings. Stability does not depend on the target retention, so a correct replay ends exactly at the stored `stability` and `last_review`. Because the learning steps changed in PR 517, the replay tries the current steps, the old empty steps, and every switch point between two reviews, and keeps the first that matches exactly. If none does (reviews older than the 120-day window, or a missing record) only the stored last segment is drawn and the caption says so. The chart works in days: retries on the same local day share one marker (the day's last result, with the number of tries), a curve that lasted under 12 hours gets no grey line, and dates carry no times. Between reviews the line is R from that review's stability; just after a review R = 1 by the FSRS formula, including after a miss (the pupil has just read the scheme). Drawn as is, a miss would lift the line, which reads as "wrong answers help", so after a miss the line is the lower of the new curve and the curve the miss interrupted (`recallSince`): it never rises at a miss and only full marks lift it. Before a card's first full marks there is no line at all, and such a card is left out of the headline, the average and the question picker (the headline text says "questions you have got fully right at least once"); if no card qualifies, the section shows the empty graph with "Your memory curve starts after your first full marks". These are display rules; the schedule still uses the stored state. **One question:** solid line up to now, a dashed step at each later review, a grey line continuing each superseded segment until it falls below the chart floor, and markers above (filled = full marks, hollow = missed; the first is labelled "First review", not "first learned", because the dropped-marks attempt that created the card is not an FSRS review). **Subject average (default):** at each moment, the mean R over the cards whose first full marks has happened, sampled every 6 hours plus exactly at each review, so the line steps at every review and when a card enters. No grey lines in the average. Window: from the first review in view (at most 56 days back) to 30 days ahead; everything after now is dotted and is a prediction assuming no more reviews. The picker lists questions by paper reference only, never topic |
| Average below target | The day the subject average first falls below the pupil's target retention if nothing is reviewed |
| How long your questions stick | Deck by FSRS stability (days until predicted recall falls to 90%): not reviewed; under 7; 7 to under 28; 28 to under 90; 90 or more. "Sticking for a week or more" counts the last three bands |
| Reviews each week | Real `examki_queue().reviews`, matched to the subject through their card (reviews carry no subject), in 8 local Monday-start weeks: `rating` Good = passed, Again = not yet. Only the first try at a question on each local day counts (the daily goal's rule), so the 1 and 5 minute retries are not counted again. Future-dated reviews are ignored. The "First tries passed, last 8 weeks" tile sums these |

Not shown on purpose: any curve for questions never reviewed, and any time of day (the chart works in days, in line with the daily goal counting questions, not minutes).

Known limits: the FSRS weights are the library defaults, not fitted to this pupil or to whole exam questions, so the predicted recall is only as good as those defaults. Comparing the weekly pass rate with the prediction is the honest check.

Tests: `tests/examki-memory.test.mjs` (curve matches the scheduler, replay reproduces stored stability at any retention and across the learning-step change, refuses truncated history, same-day retries share a marker, sawtooth shape and grey lines, a miss never lifts the line, subject averaging, bands, weekly first tries) and `tests/examki-memory-browser.test.mjs` (empty graph before the first review, All subjects headline matches the model, subject tabs drive the card, single-question view with first-review marker and grey lines, no "FSRS" wording, no sideways scroll on a phone).

## 7. How to verify

```bash
node --test tests/examki-quota.test.mjs tests/examki-memory.test.mjs tests/examki-domain.test.mjs tests/examki-review-edge.test.mjs
node --test tests/examki-browser.test.mjs tests/examki-plan-browser.test.mjs tests/examki-memory-browser.test.mjs   # needs Playwright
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
