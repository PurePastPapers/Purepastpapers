# Mistake log

A student who scores under 75% of a question's marks (0/1, 1/2, 2/3, 2/4; not 3/4) is asked
"What went wrong?" in a box they cannot close. The note is kept in their progress and shown
the next time they try that question, until they tick "I fixed this". The Data Hub has a
Mistakes tab with Open and Fixed lists and how many are fixed.

| Part | File |
| --- | --- |
| Rules (threshold, capture, matching, counts) | `js/engine/mistakes.js`, `tests/mistakes.test.mjs` |
| Box, panel on a question, capture after saves | `js/ui/mistakes.js`, `tests/mistakes-browser.test.mjs` |
| Storage (`progress.mistakes`, merged per `mistake_id`) | `js/data/api.js` (`updateMistakes`, `saved` event), `js/data/progress-merge.js` |
| Data Hub tab | `js/ui/views/hub.js` (`mistakesTab`) |

## Where marks come from

- **Practice, tests, full papers, exported (PDF) tests:** any saved question attempt. The log
  checks after every committed save (`api.events` `saved`). In a timed test the attempts are
  written when the student presses Finish, so the box appears then, not mid-test.
- **Examki:** each saved review is also kept as a question attempt (`origin: 'examki'`), so it is
  picked up like any other save and labelled Examki.
- **Homework:** the pupil's marked homework (`student_homework_records`), checked at start-up,
  after handing in, and when Homework or the Data Hub is opened (a teacher may mark later).

Only marks saved after the log was switched on count (`preferences.mistakesSince`, set the first
time the account loads with the feature on). A mistake not yet written whose mark is later
raised to 75% or more is dropped. A written one is kept.

## Similar questions

When writing a mistake the student can tick "This could happen on other questions with the
same spec point". Only those show on other questions, matched on any shared primary or
crossover spec point, labelled "From a similar question". "Not relevant here" hides one for
that question for good. There is no AI check: spec points are coarse, so the tick and the
dismiss button are what keep the noise down.

## Who sees it

Accounts on the early-access list with feature `mistakes`. Everyone else sees nothing and no
mistakes are captured. Add an account in the Supabase SQL editor (type the email only there,
never in the repo):

```sql
insert into ppp_preview_private.member (user_id, feature)
select id, 'mistakes' from auth.users
where lower(email) = lower('<their email>') and email_confirmed_at is not null
on conflict do nothing
returning user_id;
```

Remove one:

```sql
delete from ppp_preview_private.member
where feature = 'mistakes' and user_id = (select id from auth.users where lower(email) = lower('<their email>'));
```

## Privacy

Notes are the student's own writing, stored with their progress like typed answers: synced,
included in the data download and deleted with the account. Nothing is sent to an AI service.
Teachers cannot see them: the pupil progress and class functions copy only named attempt fields.
