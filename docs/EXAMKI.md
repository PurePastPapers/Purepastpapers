# Examki: review the questions you dropped marks on

For reviewers: [ALGORITHM.md](ALGORITHM.md) lists exactly what Examki reads, how it schedules and
which test pins each claim.

Examki is a mistakes-only review queue. When a pupil drops marks on an eligible official
past-paper question in Practice, Build a Test or a paper, that question becomes an Examki card.
Cards come back on a spaced-repetition schedule; full marks with no help push a card further
out, anything less brings it back within minutes. A daily goal in questions (default 5) limits
how many different questions are started each day. There is no fresh-question picking and no
topic model.

It is an allowlisted pilot (`ppp_examki_private.member`, checked by `examki_status`). The
Examki tab, dashboard link and page appear only for accounts the server allows; everyone else
gets "Page not found". Deploying any of this activates nobody.

| Part | File |
| --- | --- |
| Question scheduler (FSRS, one card per missed question) | `js/examki/scheduler.js`, `tests/examki-domain.test.mjs` |
| Queue order and which questions can be shown | `js/examki/queue.js` (`orderExamkiQueue`, `selectExamkiQuestion`) |
| Page | `js/ui/views/examki.js`, `css/examki.css`, `tests/examki-browser.test.mjs`, `tests/examki-plan-browser.test.mjs` |
| Daily goal (pure, tested) | `js/examki/quota.js`, `tests/examki-quota.test.mjs` |
| AI marking help on a review | `js/ui/examki-ai.js` |
| Review endpoint | `supabase/functions/examki-review/index.ts`, `tests/examki-review-edge.test.mjs` |
| Database | `supabase/migrations/20261210230023_examki.sql`, `20261212140000_examki_planner_queue.sql`, `supabase/tests/examki*.sql` |

## How a question becomes a card

The `examki_capture_progress` trigger on `user_progress` adds a card when a newly saved graded
attempt is official, has a subject and scored below full marks, and was changed after the pupil
joined the pilot. The card is due at once. One card per question; a later miss on the same
question does not add a second card.

## Reviews count as practice

After a review saves, the page also records the target part's mark in
`progress.question_attempts` (`origin: 'examki'`, one attempt per saved review, a retried save
updates it). That is what the coin league (`ppp_league_private.daily_marks`), the Data Hub and the
100% page total, so Examki marks count there like any other practice. Prerequisite parts are not
recorded, matching the server, which only grades the target part. The card already exists, so
this attempt never adds a card. Retries count each time, as reattempts do in normal practice.

## The queue

The page loads the pupil's cards (`examki_queue`), keeps the newest revision of each, and keeps
those due now. They are ordered oldest due first. Cards due at the same moment are shuffled,
preferring a different subject from the card before (`orderExamkiQueue`).

A card is shown only if `selectExamkiQuestion` can open it: an official real paper, genuine
prerequisite parts only, a printable prompt, an exact official scheme (no fallback, document-kind
scheme or tariff discrepancy), no part held from marking, and the card's `max_marks` matching
today's tariff. Anything else is counted as "could not be opened" and stays in the deck.

**Subject tabs:** with two or more subjects there is an "All subjects" tab and one per subject
(`?subject=`). A subject view and study session use only that subject's cards.

## The daily goal

The pupil picks 5 to 10 questions a day under Daily goal (default 5), saved as
`preferences.examki.dailyQuestions`. Progress is the number of **different** questions reviewed
since local midnight, across all subjects, so the 1-minute and 5-minute retries of a missed
question never use up the goal.

- Until the goal is met, every due review is offered, in queue order.
- Once it is met, only retries of questions already reviewed today are offered, so a miss can be
  finished. New reviews wait for tomorrow. "Do 5 more" raises today's goal by 5 on this device.
- Today's reviews come from `examki_queue().reviews` when the server returns them
  (`20261212140000_examki_planner_queue.sql`); otherwise from a per-device log of today's reviews.
- The goal line and the Daily goal setting appear on the home screen only, and the goal line
  only when something is due or done today.

## The scheduler

ts-fsrs 5.2.3 (FSRS-6 preset weights), fuzz off, target retention 60 to 90%, default 75%,
stored on the server per pupil.

- **Rating:** full marks with the "without help" box ticked is Good. Anything else, including
  one mark short or full marks with help, is Again. The database derives the same rating and
  the Edge Function refuses a mismatch.
- **Steps:** a new miss retries after 1 minute (learning step `1m`). A lapse on an established
  card retries after 5 minutes (relearning step `5m`). Measured with this code: Good after a
  learning retry schedules about 1 day; Good after a relearning retry about 38 days.
- **Intervals grow fast.** Measured at 75%: a first Good gives 13 days, then 156, then 1,294.
  No maximum interval is set.

## What the page shows

- **Home:** the subject tabs, today's goal (for example "3 of 5 questions"), the due reviews
  count and Start reviews (or "Daily goal done" with "Do 5 more"), Daily goal and review
  settings, and "How it works".
- **Study screen** (focus layout): Exit, subject, reviews due, and dots for this session's
  results. Answer by typing or handwriting (Pencil), open the official scheme and the examiner's
  report, award marks per part, tick "without help", save. The result shows Good or Again and
  the next due time. Spec points appear only after marking.
- **AI marking:** where the pupil is entitled and the part is covered, a suggested mark can fill
  the picker. It never saves a review on its own.
- When nothing is due, the page shows the next due time and checks again then. When the goal is
  met and reviews are still due, the study screen says "Done for today" with "Do 5 more".

## Release

Merge to main; Cloudflare Workers Builds deploys the page. Redeploy the `examki-review` Edge
Function whenever `js/examki/scheduler.js` changes, because the server imports it to compute due
times. `20261212140000_examki_planner_queue.sql` also returns review history, which the daily
goal uses to count today's questions on every device. Without it, the goal counts this device's
reviews only.

Checks: `npm test`; the SQL tests against a disposable database
(`PGHOST=... node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql`).

## Limits

- **Marks are self-awarded** (or accepted from an AI suggestion), so the schedule is only as
  good as the marks.
- **Same-session retries test memory of the scheme.** A 1-minute retry comes right after the
  pupil has read the mark scheme.
- **No topic filters.** Topics excluded on the 100% page and covered-topic ticks do not filter
  the review queue, and the page does not check the pupil's tier or module route itself.
