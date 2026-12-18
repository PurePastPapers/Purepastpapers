# Examki: guide for agents

Read this before changing anything under `js/examki/`, `js/ui/views/examki.js`,
`js/ui/examki-memory.js`, `css/examki.css`, `supabase/functions/examki-review/` or the Examki
migrations. It is short on purpose; the detail lives in two documents:

- [docs/EXAMKI.md](../../docs/EXAMKI.md): what Examki is, file map, release steps, limits.
- [docs/ALGORITHM.md](../../docs/ALGORITHM.md): every input, rule and constant, and the test that
  pins each one. If it disagrees with the code, the code wins: fix the doc in the same PR.

## What Examki is (one paragraph)

A mistakes-only review queue for an allowlisted pilot. A missed official past-paper question
becomes one FSRS card (ts-fsrs 5.2.3, FSRS-6 default weights, fuzz off). A pass without help (full
marks, or 75% on a question worth 9 marks or more) is Good (Easy with the optional tick); half the
marks or more, or a pass with help, is Hard; less is Again. There are no minute steps: an Again or Hard is always due
within a day (`MISS_RETRY_DAYS`); the longest interval is 180 days (`MAX_INTERVAL_DAYS`). A subject's topic test, mock and exam dates
(`js/examki/exam.js`) pull due times in so reviews land before the next one. A daily goal counts questions (5 to 10,
default 5). The memory charts on Home are feedback only: nothing schedules from them.

## Rules the owner has set

- **No minutes or hours in the UI.** Goals are question counts; charts work in whole days.
- **Plain English for pupils.** Avoid "FSRS", "stability", "retention" in visible text where a
  plainer phrase works.
- **No em dashes** in docs, UI copy or PR text.
- **Ask the owner before any SQL or migration**, and never run SQL against a hosted project. SQL
  tests run only against a disposable local PostgreSQL.
- **Never merge** without the owner's explicit go.
- **Keep docs/ALGORITHM.md and docs/EXAMKI.md current** in the same PR as the code.
- **Run the full suite before a PR:** `npm test` (and `npm run validate` for data changes).

## Traps

- **Cache keys.** Imports carry `?v=` keys. When a file changes, bump the key of every import of
  it, up the chain to `js/main.js` (the `/complete/examki` routes) and the `main.js?v=` key in
  `index.html`. Otherwise browsers can keep the old module.
- **The server runs `scheduler.js`.** `supabase/functions/examki-review/index.ts` imports it.
  Any change to scheduling only takes effect after the `examki-review` Edge Function is
  redeployed, which is a production step for the owner.
- **Stability does not depend on retention or the interval cap**, only due dates do.
  `memory.js` replays review history through ts-fsrs and trusts it only if it ends exactly at
  the stored stability. Keep the replay's step settings in line with `scheduler.js`.
- **A miss is 0% on the charts.** FSRS says R = 1 straight after any review; the charts override
  that for Again so a miss never looks like it helped. Keep it that way.
- **Count first tries, not retries.** The daily goal and the weekly pass count use each
  question's first review per local day. Old cards may still have a minute-long retry from before
  the next-day change; those come right after the pupil read the mark scheme.
- **Three eras of steps.** None (before PR 517), `1m`/`5m`, then none again. `memory.js` replays
  all three; do not change `LEARNING_STEPS` or `RELEARNING_STEPS` again without adding an era.
- **The pass rule lives twice.** `passesMarks` in `js/examki/pass.js` (which the Edge Function
  runs through `scheduler.js`) and `prepare_review` in `20261217120000_examki_grades_dates_big_pass.sql` (the one definition that
  has the four levels, the exam dates and this rule).
  They must agree or the Edge Function refuses the review. `memory.js` replays the rating the
  server recorded, never one recomputed from marks, because the rating rule has changed since the
  first reviews (Good or Again, then four levels, then 75% on big questions).
- **Exam shaping lives twice.** `examTarget` and `shapeDueForExam` in `js/examki/exam.js` and
  `exam_target` and `exam_shaped_due` in `20261214120000_examki_exam_dates.sql` must stay the same
  arithmetic, including the lead windows (14 and 42 days); `supabase/tests/examki_exam_dates.sql`
  and `tests/examki-exam.test.mjs` pin the same cases. A date only shortens a due time. The
  browser never sends a date to the Edge Function.
- **Local midnight** is the day boundary everywhere (`quota.js`, `memory.js`).

## Checks

```bash
node --test tests/examki-*.test.mjs          # Examki only (browser tests need Playwright)
npm test                                     # everything, before any PR
```
