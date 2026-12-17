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
`tests/examki-quota.test.mjs`, `tests/examki-domain.test.mjs`, `tests/examki-memory.test.mjs`, `tests/examki-memory-browser.test.mjs`, `tests/examki-review-edge.test.mjs`, `tests/examki-browser.test.mjs`,
`tests/examki-plan-browser.test.mjs`, `supabase/tests/examki*.sql`.

## 1. What is assessed (inputs)

| Input | Source | Used for |
| --- | --- | --- |
| Graded question attempts | `progress.question_attempts`, read by the `examki_capture_progress` trigger | creating cards |
| Cards | `examki_queue().cards` | `question_id`, `subject_id`, `max_marks`, `revision`, `due_at` for the queue; `stability`, `last_review`, `phase`, `reps`, `lapses` for the memory charts (6a) |
| Target retention | `examki_queue().retention` (60 to 90, default 75) | scheduling |
| Review marks | the pupil's mark for the target part, the "without help" box and the optional "that felt easy" tick | the rating |
| Question bank | subject bundles from `loadStudent` | resolving and showing a card |
| Subject filter | `?subject=` | limiting the queue to one subject |
| Test and exam dates | `examki_queue().exam_dates` (subject id to a list of `{exam_on, kind}`); the Edge Function reads `exams` from `prepare_review` | shaping due times (5a) |
| Daily goal | `preferences.examki.dailyQuestions` (5 to 10, default 5); extra "Do more" questions in this device's storage for today | the daily goal (3a) |
| Review history | `examki_queue().reviews`: `question_id`, `marks`, `max_marks`, `unaided`, `rating`, `reviewed_at`, last 120 days, newest 2,000 at most (`20261212140000_examki_planner_queue.sql`); else this device's log of today's reviews | counting the daily goal (today only) and the memory charts (6a) |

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
- **Review history for scheduling.** The queue and the daily goal read only due times and today's
  reviews. The 120-day history is read only by the memory charts (6a), which are feedback and
  change nothing.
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
met every due review is offered; after it, only today’s questions", and the browser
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
- **Rating (four levels):** a *pass* is `passesMarks` in `pass.js`: full marks, or
  `marks * 4 >= max * 3` when `max >= 9`. A pass on the target with the unaided attestation (and
  every other part reaching its own pass mark, enforced by the page) = Good, or Easy if the pupil
  also ticked "that felt easy"; half the marks or more, or a pass with help = Hard; under half the
  marks = Again. Easy is only accepted with an unaided pass (the page, the Edge Function and
  `prepare_review` all refuse it otherwise). `prepare_review` derives the same rating
  (`20261217120000_examki_grades_dates_big_pass.sql`, which also keeps the exam dates) and the Edge
  Function refuses a mismatch. Charts, the weekly counts and "Copy for Claude" treat Good and Easy
  as a pass and Hard and Again as short of it. Reviews saved before a rating rule changed keep their
  stored rating when replayed, never re-graded from marks.
- **Steps:** none. `LEARNING_STEPS` and `RELEARNING_STEPS` are empty. Examki used `1m` and `5m`
  steps from 12 December 2026 until the next-day change, and none before PR 517.
- **Miss rule:** any Again or Hard is due no later than `MISS_RETRY_DAYS` = 1 day after the review
  (`min(FSRS due, review + 1 day)`), because with no relearning step FSRS can send a lapsed
  established card out for 11 days or more, and Hard keeps an established card in Review. Only ever shortens a due time; applied before exam
  shaping (5a).
- **Maximum interval:** `MAX_INTERVAL_DAYS` = 180 (ts-fsrs `maximum_interval`; its default is
  36,500). ts-fsrs can add one day so that Good stays longer than Hard, so the longest gap is 181
  days. Stability keeps growing past the cap; only the due date is capped.
- **Measured at 75%** (`scheduler.js`, fuzz off): a new miss is due in 1 day, then after a
  Good about 11 days, 74, then the cap (181). A first-ever Good is 13 days, then 156, then the cap.
  A lapse on a known card is due in 1 day (FSRS alone: 11); a Good after it gives 38 days. A first-ever Easy is 46 days.
- **Why a review passed or not** (`result.js`, `whyAgain`): the page names what was missing: the
  score on this question (with its pass mark), the other parts below their pass mark, or the
  unticked box. It is shown for Again and Hard. It
  mirrors `gradeFromMarks` and is pinned to it by `tests/examki-result.test.mjs`.

Tests: "no question waits much longer than 180 days, at any retention, however many Goods",
"grades four levels: under half is Again, half or more and aided passes are Hard, unaided pass is Good,
ticked is Easy", "a question
worth 9 marks or more passes at 75%; a smaller one still needs full marks", "the pass rule: full marks
below 9, 75% from 9 up, exact at every boundary", "the Edge endpoint grades a 20-mark question at 75%,
in step with the database rating", `supabase/tests/examki_big_question_pass.sql`,
"a miss comes back tomorrow, however well the card was known, and full unaided marks push it
out", "the miss rule only shortens" and "persisted minute-step states and day-scheduled review
cards remain usable"; the Edge tests check the stored
mark range and that a result is not committed twice.

### 5a. Test and exam dates (`exam.js`, `examTarget`, `shapeDueForExam`)

Applied after FSRS has chosen a due time, inside `rateExamkiCard` (so the Edge Function does it
on the server). With reviewed time R and a date D (00:00 UTC on the day), latest slot L = D minus
12 hours:

1. **Target.** Of the subject's dates, keep those with R < L and, for a `test`, D - R at most 14
   days, for a `mock`, at most 42 days (an `exam` has no limit). The target is the earliest of
   those. None: nothing changes.
2. **Shape.** gap = max(2 days, (D - R) / 2); step = R + gap; if L - step is under 2 days,
   step = L. Due = min(FSRS due, step, L).

It never makes a due time later, never touches memory state, grade or log (only `due` and
`scheduled_days`), and applies after the miss rule, so a miss is due tomorrow or sooner. `scheduled_days` is rounded to the
shaped interval when a date binds. The database repeats the same arithmetic in
`ppp_examki_private.exam_shaped_due` and `exam_target` to pull in existing cards when dates are
saved, and `commit_review` refuses a due time later than L while a date counts for R. A date is
valid from today (UTC) to 1,100 days ahead; kinds are `test`, `mock`, `exam`; 10 dates a subject,
60 in all.

Tests: `tests/examki-exam.test.mjs` (the rule and its limits, the lead windows, earliest date
wins and the next takes over, expanding steps ending on the last slot, a mock then an exam, no
effect on state or log, a miss comes back tomorrow whatever the dates say), "the Edge endpoint shapes the due time with the
dates the database reports, not one the browser sends", the browser test "Examki saves topic test,
mock and exam dates...", and `supabase/tests/examki_exam_dates.sql` (the SQL matches the
JavaScript, windows, saving reshapes existing cards, privacy, the server limit on commits).

## 6. Outputs shown to the pupil

| Output | Rule |
| --- | --- |
| Daily goal | "N of goal questions" today; "Daily goal done" with "Do 5 more" once met while reviews are due |
| Due count | Cards due now that can be opened and are within the goal, for all subjects or the chosen one |
| Next review | Earliest future due time of any card, including ones that could not be opened. The study screen reloads itself then; Home does not |
| Answer editor | The shared Individual Questions editor sits below each prompt. The marks set the initial writing space and have no effect on an already saved sheet |
| Session dots | One per review this session, filled for Good |
| Spec points | Shown only after marking |
| AI suggested mark | Only when entitled and the part is covered; fills the picker, never saves |
| Practice attempt | Each saved review also adds the target part's mark to `progress.question_attempts` (`origin: 'examki'`), so it counts in the coin league and Data Hub; it never adds a card |

Examki starts the availability lookup on the answer screen and keeps its result in memory for
up to 60 seconds within the same account's study view. Each score requires an explicit request
and the scoring endpoint checks access and evidence again. The Examki browser test covers the
early lookup, reuse on the next card, typed and Pencil requests, and the separate review save.

### 6a. Memory charts (`js/examki/memory.js`, "How well you remember it")

**Misses are drawn as 0%.** FSRS gives R = 1 straight after any review, including Again, because
the pupil has just read the scheme. On a chart labelled "chance of full marks" that made a miss
look like it helped, so after a review rated Again the line, the subject average, "Predicted
recall today" and the 30-day curve use 0 for that question until its next review. The step at a
miss goes down to 0; the next full-marks review steps it back up. A card whose history cannot be
replayed is treated as last missed when its `phase` is Learning or Relearning (minute-step era)
or when it is due within a day of its last review (only a miss comes back that soon; the rare
pass that short is drawn as a miss, never the reverse).

Home screen only, below the due-reviews card, one subject at a time (subject chips; a subject tab shows only that subject). Feedback only: nothing in the queue or the daily goal reads it. Every number is either the server's stored FSRS state or a real review result.

| Output | Exactly what it is |
| --- | --- |
| Deck | The subject's cards from `examki_queue().cards`, latest `revision` of each. Cards exist only for questions the pupil dropped marks on, so nothing here describes the whole subject |
| Reviewed card | A card with numeric `stability` > 0 and a valid `last_review`. Cards never reviewed have no FSRS state and are counted only as "Not reviewed yet" |
| Predicted recall today | Mean over reviewed cards of R (0 for a card whose latest review was a miss) = ts-fsrs `forgetting_curve(default_w, elapsed days, stability)`: the same FSRS-6 curve and default weights `scheduler.js` used to set each due date. Elapsed days are continuous (ts-fsrs schedules in whole days), so a card's R on its due date is within about 3 points of the target retention (test pins this at 60, 75 and 90%) |
| Memory over time (sawtooth) | Each reviewed card's review records (`examki_queue().reviews`: `marks`, `max_marks`, `unaided`, `reviewed_at`) are replayed in time order with ts-fsrs and each review's stored rating, using the scheduler's settings (each review's stored rating, falling back to `gradeFromMarks` only when there is none). Stability does not depend on the target retention, so a correct replay ends exactly at the stored `stability` and `last_review`. Because the learning steps changed twice (none, then one- and five-minute steps from PR 517, then none again with next-day retries), the replay tries every stretch of reviews that could have been made under the minute steps, and keeps the first combination that matches exactly. If none does (reviews older than the 120-day window, or a missing record) only the stored last segment is drawn and the caption says so. The chart works in days: retries on the same local day share one marker (the day's first result, with the number of tries, so a miss followed by a passed retry shows as a miss), a curve that lasted under 12 hours gets no grey line, and dates carry no times. Between reviews the line is R from that review's stability, starting at 1 after a Good; after an Again it is 0 (see above). **One question:** solid line up to now, a dashed step at each later review, a grey line continuing each superseded segment until it falls below the chart floor, and markers above (filled = full marks, hollow = missed; the first is labelled "First review", not "first learned", because the dropped-marks attempt that created the card is not an FSRS review). **Subject average (default):** at each moment, the mean R over the cards whose first review has happened, sampled every 6 hours plus exactly at each review, so the line steps at every review and when a card enters. No grey lines in the average. Window: from the first review in view (at most 56 days back) to 30 days ahead; everything after now is dotted and is a prediction assuming no more reviews. The picker lists questions by paper reference only, never topic |
| Average below target | The day the subject average first falls below the pupil's target retention if nothing is reviewed |
| How long your memory lasts | Deck by FSRS stability (days until predicted recall falls to 90%): not reviewed; under 7; 7 to under 28; 28 to under 90; 90 or more. "Memory lasts a week or more" counts the last three bands |
| Reviews each week | Real `examki_queue().reviews`, matched to the subject through their card (reviews carry no subject), in 8 local Monday-start weeks: `rating` Good or Easy = passed, Hard or Again = not yet. Only the first review of each question per local day counts (the rule the daily goal uses), so the 1- and 5-minute retries straight after reading the scheme do not inflate the pass rate. Future-dated reviews are ignored |

Not shown on purpose: any curve for questions never reviewed, and any time of day (the chart works in days, in line with the daily goal counting questions, not minutes).

Known limits: the FSRS weights are the library defaults, not fitted to this pupil or to whole exam questions, so the predicted recall is only as good as those defaults. Comparing the weekly pass rate with the prediction is the honest check.

Tests: `tests/examki-memory.test.mjs` (curve matches the scheduler, replay reproduces stored stability at any retention and across both step changes (none, minute steps, none), refuses truncated history, same-day retries share a marker, sawtooth shape and grey lines, subject averaging, bands, weekly matching and first-try-per-day counting, "a miss drops the line to 0% and keeps it there until the next full marks, never back up to 100%") and `tests/examki-memory-browser.test.mjs` (home section numbers match the model, single-question view with first-review marker and grey lines, subject switching, no sideways scroll on a phone).

## 7. How to verify

```bash
node --test tests/examki-quota.test.mjs tests/examki-memory.test.mjs tests/examki-domain.test.mjs tests/examki-review-edge.test.mjs
node --test tests/examki-browser.test.mjs tests/examki-plan-browser.test.mjs tests/examki-memory-browser.test.mjs   # needs Playwright
npm test && npm run validate
# SQL, against a disposable local PostgreSQL only (never a hosted project):
PGHOST=<socket dir> PGPORT=<port> PGUSER=postgres node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql
```

## 8. Known judgement calls (challenge these)

- **Half the time left, minimum 2 days, last review 12 hours before the day.** All three are
  judgement calls, not fitted to outcomes. They make a question that always goes well come back
  about 7 times in the last 60 days, which can overload the daily goal near an exam.
- **Lead windows of 14 days (topic test), 42 days (mock), none (exam).** Also guesses. They exist
  because a card knows its subject but not its topic, so a topic test cannot be aimed at its topic.
- **A mock or topic test shapes the whole subject**, so the real exam's revision can be pulled
  forward by a nearer, lower-stakes date.

- **Next-day retries.** A miss returns tomorrow rather than in 1 or 5 minutes, which ended
  retries that only tested memory of the scheme just read. Whether tomorrow is the right gap is
  not tested; it is the shortest gap that is not the same sitting.
- **Near misses are Hard, not Again.** Half the marks or more no longer resets a card like a blank
  answer, but Hard still comes back tomorrow (the miss rule) and counts as not yet remembered on
  the charts. From 9 marks up a pass is 75%, which is a bar chosen to match the Mistake log, not a
  fitted one; 9 is where "nobody gets full marks" starts to be true, not a measured line.
- **Improving a last answer** (`BIG_QUESTION_MARKS`, `EDIT_READ_MS`): the 2 minutes and the
  skip button are guesses, and a typed answer is the only kind that can be edited.
- **180-day cap.** Chosen for GCSE and A-level courses of one to two years, so every question
  returns at least twice a year. Not fitted to outcomes. It is the only limit for a subject with no
  dates, and after the last date has passed (see 5a).
- **Default weights.** The FSRS-6 defaults were fitted to Anki flashcard reviews, not to
  multi-mark exam questions marked by the pupil, and are not optimised per pupil.
- **Goal of 5 to 10 questions.** The range and the default of 5 are judgement calls, not tested
  against outcomes. A backlog larger than the goal clears over several days, oldest first.
- **Self-marks are trusted.** They are taken at face value.
- **No topic filters.** Excluded or untaught topics still appear if the pupil missed a question on
  them.
