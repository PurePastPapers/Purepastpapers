# PPP — PurePastPapers.com

Phase 1 of the four-phase PRD (v2.1): official past papers, topic and crossover filtering,
difficulty selection, customisable practice, user accounts and the Data Hub. Phases 2–4 are
wired in behind feature flags and show as "Coming soon".

Plain HTML5, CSS3 and vanilla JavaScript modules. No build step or installed site dependencies.
PPP stands for PurePastPapers.com. Shared branding lives in `js/config/app.config.js`.

**Maths release:** [60-source A-level and AS bank, coverage and handover](docs/MATHS-HANDOVER.md).
**Biology A release:** [52-source 9BN0/8BN0 bank, coverage and handover](docs/BIOLOGY-HANDOVER.md).

**Reuse this workflow for another subject:** [Subject question-bank agent prompt](docs/prompts/SUBJECT-QUESTION-BANK-AGENT.md).

**Teacher terminal (planned, not built):** [plan and owner decisions](docs/TEACHER-TERMINAL-PLAN.md). Read before any teacher, class or homework work.

**AI practice questions (any subject):** [lessons learnt and agent brief](docs/AI-QUESTIONS-LESSONS.md). Add your subject's lessons when you finish.

**Examki daily planner (pilot):** [how it decides what to revise](docs/EXAMKI.md).

**Start here for future agents:** [Curriculum and question tagging](docs/curriculum-and-question-tagging.md), with links to the Phase 1 and import plans.

See the [latest browser audit](docs/browser-audit-2026-11-14.md) for verified behavior, regression commands and remaining gaps.

## Run it

ES modules do not load from `file://`, so serve the folder:

```bash
npm start
```

Then open http://localhost:5173. Production uses Cloudflare Workers Builds from
`main`, configured in `wrangler.jsonc`; `.assetsignore` controls the published files.
GitHub Pages is historical and is not the release path.

Browse real questions without an account. Demo questions are hidden; official sample assessments remain clearly labelled. Create a free account to sync progress across devices.

| Command | What it does |
| --- | --- |
| `npm start` | Local static server (`tools/serve.mjs`) |
| `npm test` | Engine tests: learned-topics gate, crossover, test builder, analytics, shipped data |
| `npm run validate` | Checks everything in `/data` against the schemas (exit code 1 on errors) |
| `npm run seed` | Rebuilds `/data` from `tools/seed` (keeps files you have edited by hand; `-- --force` overwrites) |

## What Phase 1 includes

| PRD | Feature | Where |
| --- | --- | --- |
| 2 | 38 subjects mapped to board and specification, with spec trees (1,113 spec points) | `data/subjects.json`, `data/specs/` |
| 3 | Four UI sections kept apart, one shared question pool with `source_type` tags | `js/config/phases.js`, `js/data/content-repository.js` |
| 4.1 | Topic and crossover filtering: a question is offered only if every primary and crossover spec point is learned | `js/engine/filter-engine.js` |
| 4.2 | Difficulty: Easy, Medium, Hard, Extra hard, Mixed | `js/config/app.config.js`, `js/engine/test-builder.js` |
| 4.3 | Timed tests and individual questions (STEM); untimed question picker with set texts, marks and optional stopwatch (humanities) | `js/ui/views/practice.js`, `js/ui/views/session.js` |
| 4.4 | Accounts and the Data Hub: question tracking, RAG topic mastery, paper and test history with grade trends | `js/data/api.js`, `js/ui/views/hub.js` |
| 8 | Question, paper and user_progress schemas | `js/data/schema.js`, `js/data/api.js` |

Marking in Phase 1 is self-marking against the mark scheme. Typed answers are stored with
each session, ready for AI marking in Phase 4.

## Content: what ships, and what you need to add

- **Catalogue and source banks (recomputed 28 November 2026).** Validation merges
  1,562 paper records and 22,619 question records across 38 subjects. Runtime discovery
  shows 1,020 paper entries after hiding demos and superseded placeholders; 882 papers
  contain 22,372 real scored units. Of those units, 1,800 are official samples.
  Twenty-five banks have eligible practice entries, eleven written banks are pending,
  and two Art subjects have no written exam. A catalogue record is not evidence of an
  available question bank. Source images, hosted PDFs and official links depend on the
  recorded source and resource restrictions; copyright remains with the boards.
- **Demo records (247 question records).** Hidden from question and paper discovery.
  Their IDs remain available so historical sessions resolve. `CONTENT.showSampleContent`
  is false; official sample assessments remain separately labelled.
- **Edexcel Maths source bank:** 32 A-level and 23 AS public exam booklets (2018–2025), plus five official samples: 602 original source questions / 1,110 scored units. Source images, schemes, reviewed tags and year scope are active. Recent restricted 2026 sources are excluded. See [coverage and limitations](docs/MATHS-HANDOVER.md).
- **Edexcel Biology A (Salters-Nuffield) source bank:** 27 A-level and 20 AS public exam booklets (2016–2025), plus five official samples: 458 original source questions / 1,951 model-reviewed scored units on the official Issue 4 specification, with Paper 3 article context. Restricted 2026 sources are excluded. See [coverage and limitations](docs/BIOLOGY-HANDOVER.md).
- **Edexcel Further Mathematics (9FM0 A-Level, 8FM0 AS):** 152 imported source/sample
  components, 974 original questions and 2,763 scored units, with route-aware Core Pure
  and option modules. This includes 133 released exam components and 19 unique sample
  components. The June 2019 AS Core Pure examiner report is missing; restricted 2026
  materials remain excluded. See [source coverage and routes](docs/FURTHER-MATHS-HANDOVER.md).
- **AS / A-Level labels:** subjects holding both qualifications label every paper card and paper/session header from the paper's own level and code (`js/engine/paper-identity.js`, audited by `tests/paper-labels.test.mjs`).

### Adding real papers and questions

A content pack is a JSON file using the PRD schemas:

```json
{
  "pack_id": "9ph0-2024",
  "papers": [{ "paper_id": "EDX_9PH0_2024_JUNE_P1", "subject_id": "EDX_ALEVEL_PHYS_9PH0", "full_paper_pdf_url": "assets/pdfs/9PH0_2024_P1.pdf" }],
  "questions": [{ "question_id": "EDX_9PH0_2024_JUNE_P1_Q07", "subject_id": "EDX_ALEVEL_PHYS_9PH0", "paper_id": "EDX_9PH0_2024_JUNE_P1", "source_type": "real_past_paper", "...": "..." }]
}
```

1. Save it in `data/packs/` and list it in `data/packs/index.json`: `{ "packs": [{ "file": "9ph0-2024.json" }] }`.
2. Records merge by id. A paper entry with an existing `paper_id` only needs the fields it
   changes (for example the PDF paths), and a question that names a `paper_id` is added
   to that paper automatically.
3. Run `npm run validate`.

**Content Studio** (Account → Open the Content Studio) has a form for adding questions, a
database check, and import/export of a pack kept in the browser for trying things out.

Spec point ids follow the PRD: `EDX_PHYS_M2_2.2` (point), `EDX_MATH_PURE_TRIG` (topic).
A topic id used as a tag means "the whole topic": it is satisfied only when every spec
point in that topic is learned.

## Specification filters and question parts

Practice supports exact specification points and inclusive ranges (for example 2.1–2.5),
any/every point matching, primary/crossover scope, exam year, series, tier, paper,
difficulty, marks, attempt status, text/spec-code search, demo visibility and sorting.
Results are paginated in groups of 30. Topic selection and learned-topic filtering are
separate; timed tests still respect the learned-topic gate.

Specification codes are strings, not decimal numbers. Ranges and specification sorting
use stored tree order, or an optional `point_order` containing every leaf ID exactly once.
Use `point_order` for a verified syllabus sequence when the display tree is grouped by
paper. Existing trees are provisional until checked against their official specification.

An imported part can have its own `question_id`, `parent_question_id`, `part_label`,
marks and spec tags. Optional `context.shared_stem_html` supplies required information;
`context.full_question_html` / `full_question_image_url` provide collapsed context.
Only the selected part is assessed. Dependency references are validated, and a dependent
part must include its required earlier information in the visible shared stem.
Existing combined demo questions remain unchanged; they have not been automatically split.

See [Question imports and specification filtering](docs/question-import-and-filtering-plan.md)
for the bulk-import proposal, model, evidence limits and rollout acceptance checks.

## Preparing for later phases

Everything is gated by `FEATURES` in `js/config/phases.js`. To switch a phase on, add its
content as a pack and set `enabled: true`.

| Phase | Flag | What already exists | What is left to do |
| --- | --- | --- | --- |
| 2: AI questions and AI past papers | `aiPastPapers`, `aiQuestionPool` | `/ai-papers` route and list view, source selector (Official / AI / Both), pool merging, Data Hub filters | Generate and review the content (`source_type`: `ai_past_paper`, `ai_spec_question`) |
| 3: AI predicted papers | `predictedPapers` | `/predicted` route and list view, paper detail, history type | Build the predicted papers (`paper_type`: `predicted_paper`) |
| 4: AI marking | `aiMarking` | Marking provider interface, stored typed answers, placeholder provider | Implement `aiMarkProvider.mark()` in `js/engine/marking.js` |

Enabling Phase 2 with a test pack was checked during the build: the section appears in the
navigation, stays separate from official papers, and its questions join the practice pool.

## Accounts and storage

`js/data/api.js` is the only module the UI uses for user data. It selects an adapter:

- `js/data/adapters/supabase-adapter.js` uses Supabase Auth and syncs one progress document per user through `public.user_progress`. Row-level security limits each account to its own progress.
- `js/data/adapters/local-adapter.js` remains for the disposable demo account. The separate login for older browser-only accounts was removed because no one had one; progress can still be exported and imported from Account.
- Signup uses email confirmation, with password reset and account deletion supported. Account deletion runs through a Supabase Edge Function; the server secret is never sent to the browser.
- The Supabase project URL and publishable key are in `js/config/supabase.config.js`. These are public values; do not add a secret key to the site.
- Setup instructions, SQL migration, redirect URLs, and function deployment are in [docs/supabase-setup.md](docs/supabase-setup.md).

The browser lazily loads the pinned, self-hosted Supabase JS 2.119.2 bundle under
`js/vendor/supabase/`; it has no secondary CDN imports. No npm install is needed for
the static site. Source, licence and build details accompany the bundle.

Ordinary progress saves merge local changes against their loaded baseline and the
latest account document inside the existing compare-and-swap retry loop. Independent
attempts and preferences survive stale writes; competing edits to one attempt report
a conflict. Failed writes keep local changes available for retry while the page stays
open. Backup import/reset explicitly replace the document and share the write queue.
There is no durable offline outbox for ordinary progress after closing the page.
Handwriting keeps its separate revision/conflict protocol.

`Verify / Tests and data validation` installs pinned Playwright 1.62.1 and Chromium,
then runs handwriting and real-SDK browser checks in isolation, `npm test`, and
`npm run validate` on every PR and main push using Node 24. Contributor tests use
`npm ci` and `npx playwright install --with-deps chromium`; serving the website
still needs no installed dependencies. Browser tests are optional only where
Playwright is absent locally. Physical iPad and real Auth delivery remain separate.
See [the release record](docs/AUDIT-RELEASE-2026-11-28.md) and
[production database verification](docs/SECURITY-LOCKDOWN-2026-11-28.md).

Content is read through `js/data/content-repository.js`, the equivalent seam for moving the question database server-side.

## Project map

```
index.html
css/        base.css (tokens, light/dark) · paper.css (index-card frame and parts) · pages.css (page layouts) · components.css · views.css
fonts/      Young Serif, Nunito, Caveat (SIL Open Font Licence 1.1)
designs/    to-be-used/: approved designs with AI features, not built yet (see its README)
js/
  main.js   router and start-up
  config/   app.config.js (names, difficulty, RAG, grade bands) · phases.js (roadmap, flags, nav)
  core/     dom.js (templating, sanitiser) · utils.js · bus.js · sha256.js
  data/     api.js · content-repository.js · sessions.js · schema.js · demo.js · adapters/
  engine/   spec-index.js · filter-engine.js · test-builder.js · analytics.js · marking.js   (pure, tested)
  ui/       shell.js · ui.js · spec-tree.js · question-view.js · charts.js · student.js · views/
data/       subjects.json · specs/ · papers/ · questions/ · packs/
tools/      serve.mjs · validate-data.mjs · seed/ (sources for /data)
tests/      engine.test.mjs
assets/     pdfs/ · papers/ · ms/   (your files)
```

## Design

The look follows the designs the owner approved in November 2026: tilted, ruled index cards
held on with plain masking tape, on a squared-paper background. Headings are Young Serif,
body text Nunito and the handwritten notes Caveat (all three self-hosted in `fonts/`).

- **Light or dark mode** is set in Account and in the menu. Dark mode uses warm browns with
  cream text and mutes the subject colours; there is no neon.
- **Subject colours** come from a fixed set of swatches (`js/ui/subject-colours.js`), saved
  in the student's preferences. Pages about one subject tint the background with its colour.
- **Target grades.** Each subject can have a target grade. Papers are rated against it:
  above target is *Exceeding target*, at target *Secure*, one grade below *Developing* and
  two or more below *Needs work* (`targetBand` in `js/engine/analytics.js`).
- **Designs with AI features** are in `designs/to-be-used/`. They are not final: if the owner
  or someone working with them asks for something different, follow that instead.

## Decisions

Reviewed by the project owner in November 2026.

- **Grades are indicative for now.** `GRADE_SCHEMES` in `app.config.js` uses fixed percentage
  bands. A paper record can carry real boundaries in `grade_boundaries`. Whenever past papers
  are sourced (by an AI agent or by hand), also find that paper's official grade boundaries
  and add them to `grade_boundaries`.
- **Catalogue details come from each specification's paper structure** (marks, durations,
  series). Keep this approach, and check durations and marks against the board as each real
  paper is added. The catalogue runs to June 2025 (and November 2024); raise `LAST_SUMMER` /
  `LAST_NOVEMBER` in `tools/seed/subjects.mjs` as papers are released.
- **Level 3 subjects** have no generated catalogue yet, and the two new OCR Advanced Nationals
  (IT, Applied Science) have placeholder topic trees and no questions. Add their real papers,
  topic trees and questions at the same time as the real GCSE papers.
- **Demo content is temporary.** Remove the demo papers and questions (`"is_sample": true`)
  when real papers and questions are added.
- **Real and AI content are tagged.** From Phase 2 onwards every question and paper must
  carry a tag showing whether it is real or AI-written (`source_type` / `paper_type`:
  `real_past_paper` vs `ai_past_paper`, `ai_spec_question`, `predicted_paper`), and the UI
  should show that tag.
- **Extra hard questions arrive with the AI questions in Phase 2.** They are AI-written stretch
  questions in the MadAsMaths style, tagged `"difficulty": "extra_hard"`.

## Notes for AI agents working on this repo

- The PRD is the source of truth for scope. Build one phase at a time; a later phase starts
  only when the previous one is running.
- Keep engine modules pure (no DOM, no storage) and covered by `npm test`.
- UI code reads data only through `js/data/api.js` and `js/data/content-repository.js`.
- Views build markup with the `html` tagged template in `core/dom.js`, which escapes every
  interpolated value. Question and mark-scheme HTML always goes through `sanitizeHtml`.
- Never label demo or AI content as an official past paper.
