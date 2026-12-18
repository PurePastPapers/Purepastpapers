# Examki: review the questions you dropped marks on

For reviewers: [ALGORITHM.md](ALGORITHM.md) lists exactly what Examki reads, how it schedules and
which test pins each claim.
For agents changing Examki: start with [js/examki/AGENTS.md](../js/examki/AGENTS.md) (rules and
traps; `js/examki/CLAUDE.md` loads it for Claude Code).

Examki is a mistakes-only review queue. When a pupil drops marks on an eligible official
past-paper question in Practice, Build a Test or a paper, that question becomes an Examki card.
Cards come back on a spaced-repetition schedule; reaching the pass mark with no help pushes a card further
out, anything less brings it back tomorrow. A daily goal in questions (default 5) limits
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
| Test and exam dates (pure, tested; the server and the page share it) | `js/examki/exam.js`, `tests/examki-exam.test.mjs` |
| What passes (pure, tested; the server uses it too) | `js/examki/pass.js`, `tests/examki-result.test.mjs` |
| Why a review passed or not (pure, tested) | `js/examki/result.js`, `tests/examki-result.test.mjs` |
| Daily goal (pure, tested) | `js/examki/quota.js`, `tests/examki-quota.test.mjs` |
| AI marking help on a review | `js/ui/examki-ai.js` |
| Memory charts ("How well you remember it", feedback only) | `js/examki/memory.js`, `js/ui/examki-memory.js`, `js/ui/charts.js` (`sawtoothChart`), `tests/examki-memory.test.mjs`, `tests/examki-memory-browser.test.mjs` |
| Copy for Claude (text export of the pupil's own Examki data) | `js/examki/export.js`, `js/ui/views/examki.js` (`claudeExport`), `js/ui/views/examki-home.js` (`copyForClaude`), `tests/examki-export.test.mjs`, `tests/examki-memory-browser.test.mjs` |
| Review endpoint | `supabase/functions/examki-review/index.ts`, `tests/examki-review-edge.test.mjs` |
| Database | `supabase/migrations/20261210230023_examki.sql`, `20261212140000_examki_planner_queue.sql`, `20261214170000_examki_graded_rating.sql`, `supabase/tests/examki*.sql` |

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
since local midnight, across all subjects, so a question never uses up the goal twice in a day.

- Until the goal is met, every due review is offered, in queue order.
- Once it is met, only questions already reviewed today are offered (a card still due from the
  older minute-long retries can come up twice). New reviews wait for tomorrow. "Do 5 more" raises today's goal by 5 on this device.
- Today's reviews come from `examki_queue().reviews` when the server returns them
  (`20261212140000_examki_planner_queue.sql`); otherwise from a per-device log of today's reviews.
- The goal line and the Daily goal setting appear on the home screen only, and the goal line
  only when something is due or done today.

## The scheduler

ts-fsrs 5.2.3 (FSRS-6 preset weights), fuzz off, target retention 60 to 90%, default 75%,
stored on the server per pupil.

- **Rating:** four levels from the marks and two ticks. A **pass** is full marks, or 75% on a
  question worth 9 marks or more (`js/examki/pass.js`). A pass with the "without help" box ticked is
  Good, or Easy with the optional "that felt easy" tick. Half the marks or more, or a pass with
  help, is Hard. Under half the marks is Again. The database derives the same rating and the Edge
  Function refuses a mismatch.
- **No minute steps; a miss comes back tomorrow.** There are no learning or relearning steps
  (`LEARNING_STEPS`, `RELEARNING_STEPS` are empty), and any Again or Hard is due within a
  day (`MISS_RETRY_DAYS`). FSRS alone would send a lapsed, well-known card out for 11 days; Examki
  brings it back in 1. Examki used one-minute and five-minute steps from 12 December 2026 until
  this change, so the memory charts replay three eras of history (see ALGORITHM.md).
- **Why it passes or not.** A review is Good (or Easy) only when this question reaches its pass mark,
  every other part shown with it reaches its own, and the "worked out without help" box is ticked. When it
  comes back as Again or Hard the result screen says which of these was missing (`js/examki/result.js`).
  Measured at 75%: after a miss, a pass gives about 11 days, then 74, then the cap; a pass after a
  lapse on a known card gives 38.
- **Intervals grow fast, up to a cap.** Measured at 75%: a first Good gives 13 days, then 156,
  then the 180-day cap (`MAX_INTERVAL_DAYS`; ts-fsrs may make it 181). Without the cap it was
  1,294 days, then about 21 years.

## Test and exam dates

Plain FSRS knows nothing about a deadline: a question answered well a few times is pushed months
out, past the exam. A pupil can add several dates for each subject under Test and exam dates on
the home screen, each marked **Topic test**, **Mock** or **Exam** (up to 10 a subject, 60 in all).

**Which date a review aims at.** The earliest date that still has room for a review and is close
enough to count. A topic test counts from 14 days before, a mock from 42 days, an exam always.
When a date has gone, the next one takes over. Cards belong to a subject, not a topic, so a topic
test brings forward every question in the subject; the 14-day window is what stops that
distorting the schedule weeks early.

**What it does to the schedule:**

- A due time is never later than **half the time left to that date**, so a question that keeps
  going well is seen at about half, a quarter, an eighth of the time left. Reviews are not
  pulled closer together than 2 days.
- The last review is never later than **12 hours before the day starts** (00:00 UTC on the
  date). If another normal step would leave less than 2 days before that last slot, the question
  goes straight to it.
- FSRS still decides everything shorter than that: a miss still returns in a day, a new
  question in a day. A date only ever shortens a due time. It never changes a question's
  memory state, its grade or the charts.
- Once a date's day is within 12 hours, it stops applying and the next date (or just the 180-day
  cap) takes over.

Measured (always Good, one exam 60 days after the first miss): reviews land at about days 1, 12,
36, 48, 54, 57 and 59. With the exam 200 days away: 1, 12, 89, 144, 172, 186, 193, 196 and 199.
Without a date: 1, 12, 89, 270, 451. With a mock 100 days before the exam, reviews aim at the
mock once it is inside six weeks, then carry on towards the exam.

**Saving dates** replaces that subject's list, and also pulls in the due time of its existing
cards, in the database (`examki_set_exam_dates`, same rules), so a question already scheduled
after a test comes back before it. Each moved card gets a new revision. Removing a date takes it
out for future reviews but does not move cards back. Past dates are dropped on the next save.
Dates are private to the pupil (`ppp_examki_private.exam_date`, no policies, reached only through
RPCs). The Edge Function reads them from the database; the browser never sends one.
`commit_review` also refuses a due time later than the last slot while a date counts.

**Workload.** Reviews bunch up as a date nears: a question that always goes well is seen about 7
times in the last 60 days before an exam, and a topic test adds a burst in its last two weeks.
The daily goal (5 to 10) is not raised for this, so a large deck close to a date will back up.

## Big questions: improve your last answer

Nobody gets 20/20 on an extended answer, so a question worth **9 marks or more** has two
differences from a small one:

- **It passes at 75%** (see Rating above), so it is not stuck coming back every day. 15 out of 20
  passes; 14 does not, and the result screen says "pass at 15".
- **You improve your last answer instead of starting from blank.** If you have a typed answer to
  that question from before (`api.attemptsFor` in `js/data/api.js`), the study screen first shows
  it, read-only, with a bar that fills over **2 minutes** (`EDIT_READ_MS` in
  `js/ui/views/examki.js`; the bar shows no numbers). Then **Start editing** opens the answer box
  already holding that answer, and marking works as normal. Your "what went wrong" note from the
  Mistake log still shows on the question. **Skip reading** is always there; it is on purpose, so a
  pupil who needs longer or less time is never blocked.
- **The edited answer is kept.** A review now saves the typed answer on its attempt, so the next
  round starts from your latest version. Only typed answers can be edited. A question answered by
  hand (Pencil) or on paper has no text to edit, so it is answered as normal.

The 9-mark line and the 75% are judgement calls, as is the 2 minutes. Cards store `max_marks`, so
the rule needs no new data. Old reviews stay as they were rated.

## What the page shows

- **Home:** the subject tabs, today's goal (for example "3 of 5 questions"), the due reviews
  count and Start reviews (or "Daily goal done" with "Do 5 more"), Daily goal, Test and exam dates
  and review settings, "Mock in 12 days" on a subject (its next date), and "How it works".
- **Study screen** (focus layout): Exit, subject, reviews due, and dots for this session's
  results. The answer editor sits below each question, with the same typing and Pencil controls
  as Individual Questions. The writing area starts at a size suited to the marks available.
  Open the official scheme and the examiner's
  report, award marks per part, tick "without help", save. The result shows Again, Hard, Good or Easy and
  the next due time. Spec points appear only after marking.
- **How well you remember it** (Home, one subject at a time): predicted recall today, deck size,
  questions whose memory lasts a week or more, reviews passed in the last 8 weeks (first try per
  question per day only), a memory-over-time chart (subject average or one question; a miss
  drops the line to 0% until the next full marks) and weekly results. Exact rules:
  [ALGORITHM.md](ALGORITHM.md) 6a.
- **AI marking:** Examki checks availability while the pupil answers, and reuses a completed
  lookup briefly across cards in the same study view. An eligible pupil can then request a
  suggestion for a covered part. Using the suggestion only fills the mark picker. Saving the
  review remains a separate action.
- When nothing is due, the page shows the next due time. The study screen checks again then;
  Home does not refresh itself. The time can belong to a card that could not be opened. When the goal is
  met and reviews are still due, the study screen says "Done for today" with "Do 5 more".

## Copy for Claude

A "Copy for Claude" button sits on Home (every subject) and on each subject page (that subject
only). It builds one block of plain text in the browser and puts it on the clipboard, so the pupil
can paste it into a chat. Nothing is sent anywhere by the button, and no new database call is
made: it uses the queue the page already loaded and the pupil's own saved attempts.

Per question it lists the paper and question reference, deck status (due now, scheduled, paused
by the topic filter, or cannot be opened), marks available, due time, phase, review and lapse
counts, how long the memory lasts, predicted chance of full marks today (0% after a miss), spec
points, the shortened question text, every Examki review in the last 120 days (time, rating,
marks, help) and up to 12 earlier practice attempts. Questions are weakest first. It leaves out
written answers, handwriting, mark scheme text, the account id and the email. The server keeps
only the last 120 days and 2,000 reviews, so older reviews cannot be included.

## Release

Merge to main; Cloudflare Workers Builds deploys the page. Redeploy the `examki-review` Edge
Function whenever `js/examki/scheduler.js` changes, because the server imports it to compute due
times (the 180-day cap, next-day retries, exam dates and the 75% rule only take effect once it is redeployed). Apply, if
not already applied and in this order, `20261214120000_examki_exam_dates.sql`, `20261214170000_examki_graded_rating.sql`
and `20261217120000_examki_grades_dates_big_pass.sql`, and redeploy `examki-review` straight after the last: the
database and the function must agree on the rating rule or reviews are refused as a mismatch. The last one is the only
version of the review functions that has the four levels, the exam dates and the 75% rule together (the four-level
migration recreates them without the exam dates). Without the dates migration the page hides the dates form (the queue
has no `exam_dates`) and the Edge Function sees no dates. `20261212140000_examki_planner_queue.sql` also returns review history, which the daily
goal uses to count today's questions on every device. Without it, the goal counts this device's
reviews only.

For the four-rating release, have the owner apply
`20261214170000_examki_graded_rating.sql` and confirm it appears in the target project's
migration history before redeploying `examki-review`. The migration accepts the older call
shape. The new Edge Function always sends `p_easy`, even for an unchecked box, so deploying it
first makes the prepare RPC return 404 and Save review return 503. After redeploying the
function, merge the site change and verify a zero with both boxes unchecked and an unaided
full-mark review using an eligible QA account. Reload the queue to confirm the saves persisted.

Checks: `npm test`; the SQL tests against a disposable database
(`PGHOST=... node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql supabase/tests/examki_graded.sql supabase/tests/examki_exam_dates.sql supabase/tests/examki_big_question_pass.sql`).

## Limits

- **Midnight.** A review that crosses local midnight counts towards the next day's goal, and Home
  left open across midnight keeps yesterday's goal until reloaded.
- **Marks are self-awarded** (or accepted from an AI suggestion), so the schedule is only as
  good as the marks.
- **A next-day retry can still be a memory of the scheme.** It is far better than a retry a
  minute after reading it, but a miss tomorrow tests what stuck, not whether the skill is secure.
- **Only typed answers can be improved.** Handwriting and paper answers have no text, so a big
  question answered that way is answered fresh. The 2-minute read is a guess and can be skipped.
- **Dates are per subject, not per topic.** A topic test brings forward the whole subject. Examki
  cannot aim at one topic because the server does not know which topic a card is in.
- **Removing a date does not push cards back out.**
- **No topic filters.** Topics excluded on the 100% page and covered-topic ticks do not filter
  the review queue, and the page does not check the pupil's tier or module route itself.
