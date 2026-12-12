# Examki: the daily revision planner

For reviewers: [ALGORITHM.md](ALGORITHM.md) lists exactly what is assessed, every formula and the test that pins it.

Examki tells a pupil what to revise today. It replaces "I don't know what to revise" with one
button: open Examki and work through today's plan. It is an allowlisted pilot (three verified
accounts, `ppp_examki_private.member`); deploying any of this activates nobody.

| Part | File |
| --- | --- |
| Priority model and daily plan (pure, tested) | `js/examki/planner.js`, `tests/examki-planner.test.mjs` |
| Question scheduler (FSRS, one card per missed question) | `js/examki/scheduler.js`, `tests/examki-domain.test.mjs` |
| Which questions Examki can show | `js/examki/queue.js` (`selectExamkiQuestion`) |
| Page | `js/ui/views/examki.js`, `css/examki.css`, `tests/examki-browser.test.mjs`, `tests/examki-plan-browser.test.mjs` |
| Review endpoint | `supabase/functions/examki-review/index.ts`, `tests/examki-review-edge.test.mjs` |
| Database | `supabase/migrations/20261210230023_examki.sql`, `20261212140000_examki_planner_queue.sql`, `supabase/tests/examki*.sql` |

## How a day's plan is built

The unit of decision is the **specification point**, not the question. A question the pupil
has already seen tests memory of its mark scheme as much as the skill, so the plan prefers a
fresh question on a weak point over repeating an old one.

### 1. Evidence

Every graded official attempt is evidence about the points its question is tagged with:
Practice, Build a Test, full papers and Examki reviews (`collectEvidence`). Demo, AI-written,
ungraded, unreadable or future-dated records are dropped. Each attempt is weighted:

- **Recency:** a mark 60 days old counts half as much as today's (`recencyHalfLifeDays`).
- **Re-attempts:** a second or later go at the same question counts half (`repeatWeight`),
  because the scheme was shown last time.
- **Tags:** primary points share the attempt equally. Crossover points share half an attempt
  between them (`crossoverShare`). A topic-level tag is split across its points.
- **Marks:** each mark counts equally, so a 6-mark question is more evidence than a 1-mark one.

### 2. Per-point state

For each point, all in [0, 1] (`analyseSubject`):

- **Mastery:** the weighted share of marks earned, shrunk towards the topic's record, which is
  shrunk towards the subject's (`pointPriorMarks` 4, `topicPriorMarks` 6, `subjectPriorMarks`
  10, default 0.6). One half-marked question therefore reads as about 55%, not 50%, and an
  untried point in a strong topic is expected to go better than one in a weak topic.
- **Loss rate:** the weighted share of attempts that dropped any mark at all.
- **Weakness** = 0.6 × (1 − mastery) + 0.4 × loss rate (`lossWeight`). This is the rule for
  consistent small mistakes. Four questions each one mark short give mastery around 80% but
  a loss rate around 85%, so the point is **weak**. Three full marks and one blank give a
  similar mark share but a low loss rate, so that point ranks below it. The test
  "dropping one mark on every question makes a point weak" pins this.
- **Retention:** an FSRS-style forgetting curve, R = (1 + 19/81 × t / S)^−0.5, where t is
  days since last practised plus the planning horizon. Stability S starts at 3 days after
  the first full-mark day and multiplies by 2.5 for each further full-mark day (capped at 180).
  If the latest attempt dropped marks, S is 1 day. The horizon is 7 days, or the days to the
  exam if sooner (at most 14).
- **Need** = 1 − (1 − weakness) × retention: the chance of losing marks there now. An untried
  point uses its expected weakness from the topic.
- **Importance:** the marks the point carries per exam series in the eligible bank, divided
  by the subject's median point, square-rooted and clamped to 0.5 to 2. This is weighted by
  how examined a point is, not a prediction of the next paper.
- **Urgency:** 1, rising to 1.5 as the subject's first exam date (Plan settings) comes within
  60 days. Past or invalid dates are ignored.
- **Score** = need × importance × urgency.

Status labels (display only): **Weak spot** if weakness ≥ 0.35, otherwise **Fading** if
retention < 0.7, otherwise **Secure**. A point with no evidence is **Not practised yet**.

### 3. The plan

`buildPlan` spends the pupil's daily minutes (Plan settings, default 25, 5 to 180) minus the
Examki work already done today:

| Bucket | Share | What |
| --- | --- | --- |
| Reviews | 50% | Due Examki cards, scored by their point's score × 1.15, plus up to 25% for long-overdue cards |
| Weak and fading | 30% | A fresh question on a practised point, by point score |
| New | 20% | A never-practised point, by expected need × importance |

Unused time flows to the next bucket, then any leftover goes to the best remaining work of
any kind. A large backlog of due reviews is therefore capped by the budget and ordered by
need, not age. Picks are penalised for repeating a point (× 0.2), topic (× 0.5) or subject
(× 0.85), so a session interleaves. A point appears at most twice a day.

The page rebuilds the plan after every answer and serves its first item, so these shares and
limits are kept for the day, not for one plan (`todayWork`). Work served since local midnight
is charged to its bucket: reviews to Reviews; a fresh question to Weak and fading if any point
it is tagged with had evidence before it, otherwise to New. Each bucket then gets its share of
the whole day less what it has used. Today's items also count towards the point, topic and
subject penalties and the two-a-day limit (once per tagged point). The plan's first item may
be longer than its allowance only when its bucket has time left.

For a chosen point the question is picked: unseen before seen; then the difficulty that suits
the pupil's mastery there (easy or medium below 45%, medium to hard up to 75%, hard above);
then a question that fits the time left; then newer papers. A question attempted, reviewed or
shown with its scheme in the last 16 hours is never served (`minGapHours`).

Coverage rules match Practice. If the pupil has ticked any covered topics for a subject, only
questions whose required points are all covered are offered. Topics excluded on the 100% page
are never offered. Tiers and module routes follow the pupil's saved choices. Due reviews pass
the same gate: every part must be in the subject's eligible questions and pass the covered and
excluded rules. A gated card stays in the deck, is not served and is left out of the forecast.

The plan is seeded by the account and the day, so it does not reshuffle on refresh. A new
pupil with no history gets a spread of the most examined points at easy or medium difficulty,
which works as a diagnostic.

## The question scheduler

Each missed question becomes an FSRS card (ts-fsrs 5.2.3, FSRS-6, fuzz off, retention 60–90%,
default 75%). Full marks earned without help is Good; anything else is Again.

- **Days, not minutes.** Learning and relearning steps are empty. A miss returns the next day
  and a lapse after a few days. The earlier 1-minute and 5-minute steps only tested memory of
  the scheme just read.
- **Near misses stay Again.** FSRS treats Hard as a pass. Measured with this library: a learned
  question rated Hard returns after about 99 days at 75% retention. That would hide a dropped
  mark, so partial credit stays Again and the planner's loss rate weights consistent small
  losses at the point level.

Cards saved under the old minute steps are still accepted and now schedule in days.

## What the page shows

Two screens. **Examki home** (`#/complete/examki`) holds today's plan with a Start or Continue
button, up next, the forecast, calibration, priorities and both settings panels. The **study
screen** (`#/complete/examki/study`) uses the focus layout (no site navigation) and shows only an
Exit link, today's progress, this visit's answers as dots and one question at a time, ending
in "Done for today" or "You're caught up" with a short session summary and a link back home.
The home takes `?subject=<id>` too: **subject tabs** (All subjects, then one per subject, shown
with two or more subjects) turn the whole home into that subject's view: today's plan, up next,
forecast, calibration and priorities from that subject only, with its colour on the page. Its
Start button opens a subject session. The study screen takes `?subject=<id>` for a **subject session**: only that subject's reviews
and fresh questions, inside the same daily minutes, with the subject's colour on the page
(see ALGORITHM.md 4.1a).


- **Today's plan:** a ring for minutes done against the goal, a greeting, questions left,
  reviews ready, and a streak of consecutive Examki days (from 2 days).
- **Study one subject** (two or more subjects): a card per subject with reviews ready and
  topics secure, linking to a subject session. When today's goal is met the card adds 10 minutes.
- **The question:** answer, open the official scheme, award marks. Reviews keep the unaided
  check. Fresh questions save to progress like any practice (with `origin: 'examki'`), and a
  missed one becomes a review through the existing capture trigger.
- **The result** tints the header green (full marks, or Good) or amber, with one short line on
  what happens next.
- **Why this question** appears with the result, not before, so the topic cannot cue the answer.
- **Up next** shows only the kind, subject and minutes of the next few items.
- **Done for today** when the goal is met, with "Do 10 more minutes".
- **Reviews due in the coming fortnight:** scheduled reviews by day. Exact only for the next
  due date of each card, since later dates depend on answers not yet given.
- **Calibration** after 10 reviews in 30 days: the pass rate against the target retention.
- **Your revision priorities** (rendered only when opened): the top ten points with status,
  mark share, loss rate, last practised and exam frequency.
- **Plan settings:** minutes a day and each subject's first exam date (saved in progress
  preferences as `preferences.examki`).

## Release

Any order is safe. Each piece works with the others old or new.

1. Merge to main. Cloudflare Workers Builds deploys the page. Without the migration, the page
   counts today's reviews from this browser only and orders the backlog by days overdue.
2. Apply `20261212140000_examki_planner_queue.sql`. It replaces only `account_queue()` (grants
   are kept) and adds an index. Rollback: re-run the original definition from
   `20261210230023_examki.sql`.
3. Redeploy the `examki-review` Edge Function so the scheduler change (days, not minutes)
   reaches the server. Until then, server due times may say minutes, but the page still rests
   a question for 16 hours.

Checks: `npm test`; the SQL tests against a disposable database
(`PGHOST=... node tools/flashcards/sql-tests.mjs supabase/tests/examki.sql supabase/tests/examki_planner.sql`).

## Limits and how to tune

- **Every constant in `MODEL` is a judgement call, not a fitted parameter.** None has been
  validated against exam results. The tests pin behaviour, not effectiveness.
- **Marks are self-awarded.** The plan is only as accurate as the marks it is given.
- **Thin banks repeat questions.** Points with few questions (common in GCSE Combined Science)
  run out of fresh questions and fall back to ones seen before.
- **Exam weight is historical frequency,** not a prediction.
- **To tune once there is data:** compare each point's predicted need with the pupil's next
  score there on an unseen question, and adjust `lossWeight`, the shrinkage strengths and the
  stability growth to reduce the error. The cleanest test of the whole planner is an A/B
  comparison of later scores on unseen questions against random practice.
