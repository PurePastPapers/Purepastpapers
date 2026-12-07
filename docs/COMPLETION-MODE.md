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
