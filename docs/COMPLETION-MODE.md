# 100% mode (the `/complete` page)

Owner request, 3 December 2026. A top-level **100%** tab that shows, for every official past
paper question a student can practise, how many they have answered and how many are at full
marks, by subject, topic and spec point, with the daily pace needed to finish by their dates.
The goal it supports: answer every past paper question, then get every one to full marks.

## Where it lives

| Part | File |
| --- | --- |
| Counting rules (pure, tested) | `js/engine/completion.js`, `tests/completion.test.mjs` |
| Page | `js/ui/views/complete.js`, `css/complete.css` |
| Route | `/complete` in `js/main.js` |
| Tab | `completionTab` in `js/ui/shell.js` (after Data Hub) |
| Early-access check | `api.previewFeature()` in `js/data/api.js`, migration `supabase/migrations/20261203200000_preview_features.sql`, test `supabase/tests/preview_features.sql` |
| Practice links | `?status=unmarked` or `?status=lost` on `#/practice` ticks that progress filter (`js/ui/views/practice.js`) |

## Counting rules

- The pool is what Practice offers the student: `questionAvailability(bundle, tier).entries`
  from `js/ui/student.js`, so tiers, Further Maths routes and set texts already apply. Each
  separately marked part counts once, like the Data Hub.
- **Answered**: the question has a valid mark (self, AI or teacher). **Full**: its latest mark is
  full marks. **Waiting**: an answer is saved but not marked; it is not answered until marked.
- Each question counts towards every spec point, topic and section of its primary spec points.
- **Not in my course**: a student can exclude topics they don't take (for example AQA
  Geography options they didn't choose, or OCR CS's "AS only" topic). Any question with a
  primary spec point in an excluded topic is left out, even if it is also tagged with a topic
  they do take (AQA Geography skills questions are often tagged with an option topic too).
- Papers logged with only an overall score have no per-question marks, so they don't count.
- Settings are saved in the progress document under `preferences.completion`:
  `{ answeredBy, fullBy, excluded: { [subjectId]: [topicId, ...] } }`. Without saved dates the
  page suggests the next 1 September (answer everything) and the 1 May after it (full marks).
- Pace uses the last 28 days, or the days since the first answer if that is shorter.

## Road to 100%

The card at the top of the page (built from the owner's mock, 3 December 2026) shows the
"answer every question" goal for all subjects or one subject (`roadPlan` in
`js/engine/completion.js`):

- **Today's target** is what was left at the start of today divided by the days left, today
  included. It stays fixed through the day; questions answered today count towards it, and
  missing a day raises the next day's target. The goal cards use the same rule.
- **Stock market view** (December 2026, `marketView` in `js/engine/completion.js`, drawn by
  `js/ui/views/complete-market.js`). The card reads like a share price:
  - **Price** is questions done, with today's change (+N, and the % growth of the total).
  - **Candles:** one per day, from that day's target to what was answered. Green beat the
    target, red missed it, a hollow blue candle is today while it is still open. The dashed
    step line is each day's target and the gold line the 7-day average. The lower panel is
    the total against the dashed plan line.
  - **Badges:** a bull run (green days in a row; today counts once it is beaten), a new
    all-time high (best day in the last week) and the 7-day trend against the week before
    (shown once there are 8 days of history, ±5% counts as flat).
  - **Ranges and zoom:** 1W, 1M, 3M and ALL (default 1M). A range stays greyed out until there
    is more history than it covers (with 6 days, only ALL works). The range you pick is kept when
    you switch subject or mode. The mouse wheel zooms around the pointer between 7 days and the
    whole road, and dragging pans when zoomed in.
  - **Ticker:** ACTIVE is days in a row with any question answered; GREEN RUN is days in a row
    that beat the day's target (the bull run). "best day ever!" only marks a day that was green.
  - **Mini goals** (reset every Monday): grow 20% on the 4-week weekly average (or the plan's
    weekly need before a full week exists), the next streak level (3, 7, 14, 30, 60, 100,
    200, 365 days), beat last week, and reach the next 4% level. A hit goal turns gold.
  - **The big goal in 4% levels:** percent complete over time, gold dots where each level
    was crossed, and the next three levels with the date the last 7 days' pace reaches them.
  - "View the last 14 days as a table" lists each day's answers, target and total.

## Year 12 content (mocks)

The **Count** switch at the top of the page picks **Everything (A-level)** or **Year 12 content
(mocks)** (remembered in the browser, `ppp:complete-mode`). In the Year 12 view the whole page
(the Road card, the totals, the goal cards, subjects, topics and Copy for Claude) counts only
Year 12 questions, towards the student's mock date (`preferences.completion.year12By`, set in
the Road card; until it is saved the page uses the next 1 June and says so).

- Year 12 means AS content: `yearTwelveUnits` in `js/engine/completion.js` keeps questions with
  `introduced_year` 12 (the reviewed AS mapping, e.g. AQA Geography and OCR Computer Science).
- Edexcel A-level History has no year tags; its AS (8HI0) is Papers 1 and 2, so questions from
  papers whose code starts with 1 or 2 count as Year 12.
- Subjects with neither are left out of the Year 12 view, with a note naming them.
- Practice links carry `?year=12`, which picks Practice's "Year 12 / AS content" view for
  subjects that have one. History has no such filter, so its subject-level buttons are
  replaced by a note pointing to the topic buttons (only Year 12 topics are listed).

## Coin league (December 2026)

A second tab on the page, "Coin league", where up to four friends race each other as coins.
It only appears for accounts an administrator has invited.

- **Price** = every mark you have ever earned (every marked answer counts, so a 20-mark answer
  is worth twenty 1-mark answers, and redoing a question counts again). It only goes up, and
  only when you earn marks. (The first version used marks in the last 7 days, which made the
  price fall on days off as old days expired; that was too confusing and was replaced.)
- **Candles** (one per London day): from the total before the day to the total after it, so
  the height is that day's marks, labelled +N above when there is room. A day with no marks is
  a flat grey dash. Nothing is ever red.
- **Head to head:** every coin's total on one chart with its icon. **This week's race:** marks
  since Monday, reset every Monday so a newer coin can still win a week. **Markets:** total,
  today, this week, last 7 days, days won in the last 7 (most marks that day, ties win for
  nobody) and streak (days in a row with marks).
- **Code:** `js/engine/coin-league.js` (tests in `tests/coin-league.test.mjs`),
  `js/ui/views/complete-league.js`, and the database in
  `supabase/migrations/20261209180000_coin_league.sql` (tests in `supabase/tests/coin_league.sql`).

**Privacy.** An invitation shares nothing. Each person presses "Join the league" themselves,
choosing a 2 to 5 letter ticker and an icon. Only joined members of the same league see each
other, and only: first name, ticker, icon, and total marks (and number of answers) per day.
No questions, answers, subjects, emails or account ids leave the database. "Leave the
league" hides the coin from everyone at once; the invitation stays so they can rejoin.

**Adding people** (SQL editor only; never put emails in the repository):

```sql
insert into ppp_league_private.league (id, name) values ('friends', 'The coin league')
on conflict do nothing;
insert into ppp_league_private.member (user_id, league_id)
select id, 'friends' from auth.users
where lower(email) in ('first@example.com', 'second@example.com') and email_confirmed_at is not null
on conflict do nothing;
```

They also need the 100% page itself (`ppp_preview_private.member`, feature `completion`).
To remove someone: `delete from ppp_league_private.member where user_id = (select id from auth.users where lower(email) = '...');`

## Who sees it

While `FEATURES.completion.enabled` is `false` in `js/config/phases.js`, only accounts on the
early-access list see the tab and the page. Everyone else gets "100% mode isn't open yet".
Browser-only and demo accounts are never on the list.

Add an account in the Supabase SQL editor (type the email only there, never in the repo):

```sql
insert into ppp_preview_private.member (user_id, feature)
select id, 'completion' from auth.users
where lower(email) = lower('<their email>') and email_confirmed_at is not null
on conflict do nothing
returning user_id;
```

Remove one:

```sql
delete from ppp_preview_private.member
where feature = 'completion' and user_id = (select id from auth.users where lower(email) = lower('<their email>'));
```

The tab appears after the next page load (the shell remembers the last answer per account).
To ship to every student, set `completion: { phase: 1, enabled: true }` and bump the `?v=` on
`js/config/phases.js` imports.

## Pairing with the revision planner

**Copy for Claude** on the page copies the goal dates, pace, and every subject, topic and spec
point with its counts as plain text, for a planning chat to use alongside the study summary.
