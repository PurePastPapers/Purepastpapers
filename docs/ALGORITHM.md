# Examki algorithm: what is assessed, and how to verify it

For agents reviewing the Examki daily planner. This states exactly what the code reads, what it
ignores, every formula and constant, and which test pins each claim. If anything here disagrees
with the code, the code wins: report the mismatch. The product overview and release steps are in
[EXAMKI.md](EXAMKI.md).

> **Out of date (12 December 2026).** PR 517 removed the daily planner (`js/examki/planner.js`,
> its tests, minute budgets, fresh questions and cooldowns): Examki now serves due mistake cards
> only, oldest due first (`orderExamkiQueue`). Sections 1 to 4, section 6's planner outputs and
> section 8 describe the removed planner and no longer match the code. Sections 5 and 6a are current.

Code: `js/examki/planner.js` (pure: no DOM, storage or network; time and randomness injected),
`js/examki/scheduler.js` (per-question FSRS), `js/examki/queue.js` (which questions can be shown),
`js/ui/views/examki.js` (page wiring). Tests: `tests/examki-planner.test.mjs`,
`tests/examki-domain.test.mjs`, `tests/examki-review-edge.test.mjs`,
`tests/examki-browser.test.mjs`, `tests/examki-plan-browser.test.mjs`, `supabase/tests/examki*.sql`.

## 1. What is assessed (inputs)

| Input | Source | Fields actually used |
| --- | --- | --- |
| Practice, test and paper question marks | `progress.question_attempts` (owner's synced progress document) | `question_id`, `marks_awarded`, `max_marks`, `timestamp`, `source_type`, `attempt_id`, `origin` |
| Examki review marks | `examki_queue().reviews` (last 120 days, newest 2,000) | `question_id`, `marks`, `max_marks`, `reviewed_at`, `rating` |
| Examki cards (missed questions) | `examki_queue().cards` | `question_id`, `subject_id`, `max_marks`, `due_at`, `last_review`, `stability`, `lapses` |
| Question bank | Subject bundles, filtered to the pupil's tier, module route and eligible units (`questionAvailability` then `completionUnits`) | `primary_spec_points`, `crossover_spec_points`, `marks`, `difficulty`, `estimated_minutes`, `year`, `series`, `paper_id`, `source_type`, `is_sample`, `textbook_requirements` |
| Spec trees | `specIndex` | point to topic parent; topic tags expand to leaf points |
| Covered topics | `api.learnedSet()` | gate only (see 4.4) |
| Excluded topics | `preferences.completion.excluded[subject]` (100% page) | gate only |
| Plan settings | `preferences.examki` | `dailyMinutes` (5 to 180, default 25), `examDates[subject]` (YYYY-MM-DD) |
| Per-device records (localStorage) | the view | parts shown with a scheme in the last 48 h; extra minutes added today; review log used only if the server sends no `reviews` |

**Evidence filter** (`collectEvidence`). Kept only when all of these hold:
- the question exists in a loaded bundle, has `source_type: 'real_past_paper'`, and is not a sample;
- the attempt's own `source_type`, if present, is `real_past_paper`;
- marks and max are integers with 0 ≤ marks ≤ max and max > 0;
- the time parses and is not more than 5 minutes in the future;
- it is not a duplicate `attempt_id`.

Test: "evidence keeps only valid, official, readable marks and flags re-attempts".

## 2. What is NOT assessed

A verifier should not assume any of these influence the plan:

- **Time taken**, answer text, handwriting, confidence and error type: none are read.
- **Whole-paper single totals** (`paper_attempts`), unmarked saved answers and ungraded work.
- **Who awarded the mark.** Self marks and AI-suggested marks saved to progress are treated the same, because `marked_by` is not read.
- **Prerequisite parts inside an Examki review.** Only the target part's mark reaches the server, so prerequisite marks from a review are not evidence. Prerequisite parts answered as a fresh question are saved as separate attempts and are evidence.
- **Teacher homework reviews** and class data.
- **Question difficulty as evidence.** `difficulty` only steers which question is picked, never mastery.
- **Grade boundaries and target grades.**
- **Other pupils' data.** Everything is per pupil; there is no cross-user calibration.

## 3. Per-point model (`analyseSubject`)

Each attempt is spread over leaf points by `tagShares`:
- primary points share 1 equally;
- crossover points not also primary share `crossoverShare` (0.5) equally;
- a topic-level tag expands to its leaves.

Attempt weight w = 0.5^(age days / 60) × (1 if first evidence on that question, else 0.5) × share.

Per point, summed over its evidence:
- G = Σ w × marks
- A = Σ w × max
- L = Σ w × [marks < max]
- C = Σ w

| Quantity | Formula | Constant(s) |
| --- | --- | --- |
| Subject prior | (G_s + 10 × 0.6) / (A_s + 10), on unshared attempt weights | `subjectPriorMarks`, `defaultMastery` |
| Topic prior | (G_t + 6 × subject prior) / (A_t + 6), summing the topic's points | `topicPriorMarks` |
| Mastery | (G + 4 × topic prior) / (A + 4) | `pointPriorMarks` |
| Loss rate | (L + 1 × (1 − topic prior)) / (C + 1) | `lossPriorAttempts` |
| Weakness | 0.6 × (1 − mastery) + 0.4 × loss rate, clamped to [0, 1] | `lossWeight` |
| Stability S (days) | latest evidence full marks: min(180, 3 × 2.5^(full-mark UTC days − 1)); otherwise 1. Equal-time ties take the worse result | `stabilityBaseDays`, `stabilityGrowth`, `stabilityMaxDays`, `missStabilityDays` |
| Retention | R = (1 + (19/81) × (days since last + horizon) / S)^−0.5 | horizon = 7, or days to exam clamped to 1 to 14 |
| Need | seen: 1 − (1 − weakness) × R. Never seen: weakness, which equals 1 − topic prior | |
| Importance | sqrt(marks per series / subject median), clamped to 0.5 to 2. Series = year and series, else paper id | `importanceMin`, `importanceMax` |
| Urgency | 1 + 0.5 × clamp((60 − days to exam) / 60, 0, 1). 1 if no date or the date has passed | `urgencyWindowDays`, `urgencyMax` |
| Score | need × importance × urgency | |
| Status (display only) | new if no evidence; weak if weakness ≥ 0.35; fading if R < 0.7; otherwise secure | `weakThreshold`, `fadingThreshold` |

Claims and their tests:
- One mark lost on every question ranks the point weak, above a point with one blank among full marks (mastery > 0.6, loss rate > 0.75): "dropping one mark on every question makes a point weak even with a high mark share".
- Recency and the re-attempt discount: "recent work outweighs old work, and a repeated question counts less than a fresh one".
- Shrinkage (one 1/2 attempt reads 0.5 to 0.6; an untried point in a strong topic beats one in a weak topic): "thin evidence is shrunk towards the topic, and the topic towards the subject".
- Forgetting and resets: "memory fades between practice and resets after a miss".
- Importance bounds and tag splitting: "exam weight comes from marks per series in the bank and is bounded".
- Urgency and ignored dates: "a near exam raises urgency; past or invalid dates are ignored".

## 4. The daily plan (`buildPlan`)

### 4.1 Budget

The budget is the pupil's daily minutes, plus extra minutes added today, minus Examki work done today (`workDone`). Work done today counts:
- attempts with `origin: 'examki'`, grouped by `group_attempt_id`;
- Examki reviews since local midnight.

Each is sized by `estimated_minutes`, or max(1, round(marks × 1.2)), including prerequisite parts. If the remainder is 0 or less, there are no items ("Done for today").

### 4.1a Subject sessions (`onlySubject`)

The study screen and the home accept `?subject=<subject_id>` (on the home, the forecast uses that subject's cards and calibration that subject's reviews). When that subject is one of the pupil's loaded subjects, `buildPlan` is called with `onlySubject`:
- only that subject is analysed, so fresh-question candidates and `points` come from it alone;
- cards from other subjects are skipped before they are resolved, so they are neither planned nor counted in `unavailableCards`, `waitingCards` or `readyReviews`;
- the budget is unchanged: same daily minutes, extra minutes and work done today. A subject session spends today's minutes; it does not add to them.

An unknown or unloaded subject id is ignored (the full plan is built, with a notice). Every plan also returns `readyBySubject` (ready review candidates per subject), used only for the counts on the home screen's subject cards.

Test: "a subject session plans only that subject, reviews included, and counts ready reviews per subject".

### 4.2 Candidates

- **Review:** a card whose `due_at` ≤ now (server `as_of` is used as now) and that resolves through `selectExamkiQuestion`. A card is resting (counted in `waitingCards`) if the question was attempted, reviewed or shown on this device in the last 16 hours. Unresolvable cards go to `unavailableCards`.
  - Score: lead primary point's score × 1.15 × (1 + 0.25 × (1 − card R) when FSRS stability and last review exist, else 1 + 0.25 × min(days overdue / 14, 1)).
  - Lead point = the target's highest-scoring primary point. Fallback base = 0.5 × urgency.
- **Weak:** every point with evidence and at least one eligible primary unit, scored by point score.
- **New:** every point without evidence and with at least one eligible primary unit.

### 4.3 Selection

- **Buckets:** review 50%, weak 30%, new 20% of the remaining minutes, filled in that order. Unused allowance carries forward. A final pass spends any leftover across all buckets, and may pick a point a second time with a different question.
- **Each step** takes the highest of score × 0.2^(picks on that point) × 0.5^(picks on that topic) × 0.85^(picks on that subject).
- **Ties:** among reviews, the earliest due goes first; otherwise a seeded random order.
- **Seed:** account id plus local date, so the plan is stable on refresh within a day.
- **Limits:** at most 2 items per point and 40 items per day. An item may overrun its bucket by max(3 minutes, 25%). The very first item is always allowed even if it is longer than the whole budget.
- **Choosing a question for a weak or new point**, in this order:
  - exclude questions already used in the plan, questions that are cards (cards follow their own schedule), resting questions, and questions failing the gate (4.4);
  - unseen before seen;
  - closest difficulty to the target: new points or mastery below 0.45 → easy to medium (target level 0.5); mastery below 0.75 → 1.25; otherwise hard (2);
  - fits the time left;
  - newest year;
  - seeded tie-break;
  - at most 25 candidates are resolved per point.

Tests:
- Cold start (all new items, three different topics first, most-examined points first, no hard questions, unique questions, stable on refresh): "a new student gets a spread of never-practised, high-weight topics within the budget".
- Backlog of more than 150 cards (capped by budget, weak point before an older known one, fresh questions still included): "a backlog of due reviews is capped by the budget and ordered by need, not age".
- 16-hour rest: "a question seen in the last few hours is never served, as a review or a fresh pick", and "parts shown on this device rest like any other recent attempt".
- Budget behaviour: "budget, extra time and work already done shape the plan".
- Robustness: "unavailable cards are reported, not planned, and bad input does not throw".
- Review ties: "reviews with equal priority go longest-due first".

### 4.4 Gate

Applied per subject:
- **Covered topics:** if the pupil has ticked any covered point, or any textbook section referenced by the subject's units, a question is offered only when every required point is covered (`isUnlocked`, the same rule as Practice).
- **Excluded topics:** a unit needing an excluded topic or point is never offered (`needsExcluded`), and points in excluded topics are dropped from the plan's point list.

Test: "covered topics and excluded topics limit what is served".

### 4.5 Which questions can appear at all

`selectExamkiQuestion` requires:
- an official real paper;
- genuine prerequisites only, in printed order;
- an official scheme, with no scheme fallback, document-kind scheme or tariff discrepancy;
- a printable prompt;
- no part held in `evidenceHolds`;
- for cards, `max_marks` matching the current tariff.

Tests: "Examki shows only questions with exact schemes and matching tariffs" and the two "question selection" tests in `examki-domain.test.mjs`.

## 5. Per-question scheduler (`scheduler.js`)

- **Library:** ts-fsrs 5.2.3, FSRS-6 preset weights, fuzz off.
- **Retention:** 60 to 90%, default 75, stored server-side.
- **Rating:** full marks with the unaided attestation = Good; everything else, including one mark short, = Again. The database derives the same rating, and the Edge function refuses a mismatch.
- **Steps:** since PR 517, one-minute learning and five-minute relearning steps (`LEARNING_STEPS = ['1m']`, `RELEARNING_STEPS = ['5m']`), so a miss can be retried minutes later. Before PR 517 both were empty and a first miss returned in 1 day.
- **Why no Hard rating:** measured with this library at 75% retention, a learned card rated Hard returns after about 99 days, which would hide a dropped mark. This is the reason partial credit is not Hard.

Tests: "zero, partial and aided full marks become Again; only unaided full marks become Good", "a miss returns the next day at the earliest and full unaided marks grow the interval", and "cards saved under the old minute steps still schedule in days". The Edge test checks a miss is due 24 hours later.

## 6. Outputs shown to the pupil

| Output | Exactness |
| --- | --- |
| "Why this question" (`describeReason`) | Shown only after marking. Built from the point's mastery, loss rate, days since practised and series appearances |
| Forecast (`dueForecast`) | Cards per local day for 14 days. Ready time = max(due, last seen + 16 h). Exact only for each card's next due date |
| Calibration (`reviewCalibration`) | Share of reviews rated Good in 30 days. Shown after 10 reviews |
| Subject cards | Per subject: `readyBySubject`, and how many of its servable points have status `solid` or `weak`. Counts only, no topic names. Shown when the pupil has two or more subjects |
| Streak (`studyStreak`) | Consecutive local days with an Examki review or an `origin: 'examki'` attempt, ending today or yesterday. Shown from 2 days. Feedback only: the planner never reads it |
| Session dots and summary | This visit's answers on the study screen: full marks (for reviews, a Good rating) or not, and planned minutes. Not stored |
| Priorities | Top 10 points by score. Rendered only when opened, so no topic name sits beside an unanswered question |

### 6a. Memory charts (`js/examki/memory.js`, "How well you remember it")

Home screen only, one subject at a time (subject chips; a page about one subject shows only that subject). Feedback only: the planner never reads any of it. Every number is either the server's stored FSRS state or a real review result.

| Output | Exactly what it is |
| --- | --- |
| Deck | The subject's cards from `examki_queue().cards`, latest `revision` of each. Cards exist only for questions the pupil dropped marks on, so nothing here describes the whole subject |
| Reviewed card | A card with numeric `stability` > 0 and a valid `last_review`. Cards never reviewed have no FSRS state and are counted only as "Not reviewed yet" |
| Predicted recall today | Mean over reviewed cards of R = ts-fsrs `forgetting_curve(default_w, elapsed days, stability)`: the same FSRS-6 curve and default weights `scheduler.js` used to set each due date. Elapsed days are continuous (ts-fsrs schedules in whole days), so a card's R on its due date is within about 3 points of the target retention (test pins this at 60, 75 and 90%) |
| Memory over time (sawtooth) | Each reviewed card's review records (`examki_queue().reviews`: `marks`, `max_marks`, `unaided`, `reviewed_at`) are replayed in time order with ts-fsrs and `gradeFromMarks`, using the scheduler's settings. Stability does not depend on the target retention, so a correct replay ends exactly at the stored `stability` and `last_review`. Because the learning steps changed in PR 517, the replay tries the current steps, the old empty steps, and every switch point between two reviews, and keeps the first that matches exactly. If none does (reviews older than the 120-day window, or a missing record) only the stored last segment is drawn and the caption says so. The chart works in days: retries on the same local day share one marker (the day's last result, with the number of tries), a curve that lasted under 12 hours gets no grey line, and dates carry no times. Between reviews the line is R from that review's stability; just after a review R = 1 by the FSRS formula, including after a miss (the pupil has just read the scheme). **One question:** solid line up to now, a dashed step at each later review, a grey line continuing each superseded segment until it falls below the chart floor, and markers above (filled = full marks, hollow = missed; the first is labelled "First review", not "first learned", because the dropped-marks attempt that created the card is not an FSRS review). **Subject average (default):** at each moment, the mean R over the cards whose first review has happened, sampled every 6 hours plus exactly at each review, so the line steps at every review and when a card enters. No grey lines in the average. Window: from the first review in view (at most 56 days back) to 30 days ahead; everything after now is dotted and is a prediction assuming no more reviews. The picker lists questions by paper reference only, never topic |
| Average below target | The day the subject average first falls below the pupil's target retention if nothing is reviewed |
| How long your memory lasts | Deck by FSRS stability (days until predicted recall falls to 90%): not reviewed; under 7; 7 to under 28; 28 to under 90; 90 or more. "Memory lasts a week or more" counts the last three bands |
| Reviews each week | Real `examki_queue().reviews`, matched to the subject through their card (reviews carry no subject), in 8 local Monday-start weeks: `rating` Good = passed, Again = not yet. Future-dated reviews are ignored |

Not shown on purpose: the planner's per-point "stability" and retention (section 3), because they come from an unfitted heuristic, not FSRS; and any curve for questions never reviewed.

Known limits: the FSRS weights are the library defaults, not fitted to this pupil or to whole exam questions, so the predicted recall is only as good as those defaults. Comparing the weekly pass rate with the prediction is the honest check.

Tests: `tests/examki-memory.test.mjs` (curve matches the scheduler, replay reproduces stored stability at any retention and across the learning-step change, refuses truncated history, same-day retries share a marker, sawtooth shape and grey lines, subject averaging, bands, weekly matching) and `tests/examki-memory-browser.test.mjs` (home section numbers match the model, single-question view with first-review marker and grey lines, subject switching, no sideways scroll on a phone).

## 7. How to verify

```bash
node --test tests/examki-planner.test.mjs tests/examki-domain.test.mjs tests/examki-review-edge.test.mjs
node --test tests/examki-browser.test.mjs tests/examki-plan-browser.test.mjs   # needs Playwright
npm test && npm run validate
# SQL, against a disposable local PostgreSQL only (never a hosted project):
PGHOST=<socket dir> PGPORT=<port> PGUSER=postgres node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql
```

Spot-check on real data: load a subject's packs from `data/packs/index.json`, link groups (`linkGroups`), build `units` with `testPool`, resolve with `selectExamkiQuestion`, simulate attempts, and call `buildPlan`. On the A-level Maths, Biology, OCR Chemistry and GCSE Combined Science banks with 400 simulated attempts this took under 30 ms per plan.

## 8. Known judgement calls (challenge these)

- **Unvalidated constants.** Every constant in `MODEL` was chosen by reasoning, not fitted to data. Nothing here is validated against exam outcomes.
- **Loss-rate weight.** `lossWeight` 0.4 decides how strongly consistent small losses outrank occasional big ones.
- **Prior from the pupil's record.** The topic prior makes an untried point inherit the pupil's record in that topic. A pupil weak in one point of a topic therefore gets every untried point in it flagged as needier.
- **Stability heuristic.** The stability rule is simpler than FSRS and is not fitted.
- **Exam weight is historical.** It is how often a point has been examined, not a prediction.
- **Self-marks are trusted.** They are taken at face value.
- **Thin banks repeat.** They fall back to questions already seen.
- **Per-device memory.** The 16-hour rest for parts shown inside a review relies on this device's storage.

A suggested effectiveness test: compare each point's predicted need with the pupil's next score there on an unseen question. Higher need should predict lower scores.
