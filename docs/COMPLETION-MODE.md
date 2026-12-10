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
- **Tiles:** questions done, ahead or behind the plan line (compared with the end of
  yesterday, so a morning never reads as behind), the day streak and this week's average.
- **Chart:** the dashed plan line runs straight from the first day of work to the goal date,
  the blue line is what has been done, the red line is today, and the dotted line carries the
  last seven days' pace a week forward. "View as table" lists the last 14 days.
- **Zoom:** scrolling the mouse wheel (or trackpad) over the chart zooms in around the pointer,
  and the + and − buttons zoom on today. The closest zoom is 7 days, the widest the whole road;
  at either limit the wheel scrolls the page as normal. Zoomed in, the y axis fits the days on
  show (in questions), each day gets a dot with "+N" done that day (hover for the details),
  and dragging sideways moves along the road. "Show all" goes back to the whole road.
- **Last three days:** each day's answers against that day's target.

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
It only appears for accounts an administrator has invited. It uses the site's paper card
(same border, shadow and fonts as the Road to 100% card) with a trading feel: ticker tape,
price, green candles, a time range switch and a markets table.

The price is total marks and never drops. The stock figures that can go red are the
competitive ones: 24h % and 7d % (how much the total grew), momentum (this week's 7d %
minus the week before's, in percentage points; blank when the week before started at zero)
and market share (each coin's slice of all league marks, with its change in points over
7 days; changes across coins add up to zero).
The head to head chart plots market share day by day (shares add up to 100% every day), with a
dashed line at an even split, so a coin's line falls on days the others out-earn it.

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
