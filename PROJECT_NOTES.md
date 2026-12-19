# PROJECT_NOTES.md: handover for developers and AI coding tools

Written 11 December 2026 from the project's working notes, the repo and a read-only look at
the live Supabase project. It covers what the code can't tell you. It holds no secret
values; where a secret exists, only its name and where it lives are given.

Read this together with `README.md` (run, test, project map), `docs/AGENT_HANDOFF.md`
(accounts and sync history), `docs/supabase-setup.md`, `docs/AI-MARKING.md`,
`docs/SITE-SIZE.md`, `docs/PART-DISPLAY.md`, `docs/QUESTION-BANK-PITFALLS.md` and the
per-subject `docs/*-HANDOVER.md` files.

---

## 1. What the site does and who uses it

**PurePastPapers** (purepastpapers.com) is a free revision site for GCSE, A-level, Level 3
vocational (BTEC/Cambridge Technical/WJEC) and some International GCSE students in the UK.
Some code still uses the old working title "OnSpec" (e.g. localStorage keys `onspec:*`).

- **Past papers:** catalogue of official papers per board/spec, linking to the boards'
  own PDFs. Papers can be sat on-site (timed, scrolling list, handwriting or typed answers,
  extra time for access arrangements) and exported to PDF.
- **Practice:** official past-paper questions split into individual questions and parts
  (cropped images plus a part-only mark scheme), filtered by spec point, paper, difficulty,
  "only topics I've covered". "Build a test" makes a timed test from them.
- **Self-marking** (one button per mark up to 6, slider for 7+) and **AI marking** for
  eligible accounts (see section 2.3).
- **Data Hub:** progress by subject/topic/paper, judged against each student's **target
  grade** (bands include "Exceeding target"). Users can build their own presets.
- **Flashcards:** FSRS spaced repetition, published catalogue decks per subject, own decks,
  Anki/CSV import, cram mode, focus mode.
- **Teacher terminal:** classes, homework (fixed or personalised, scheduled, extensions,
  marking choice), mark book, class Data Hub, notifications bell, SLT "Your school" pages.
  Teachers are approved by site owners; only partner schools can apply.
- **Content Studio** (`#/studio`): site owners only.

**Users:** students (main audience; the baseline curriculum is **The Reach Free School**,
the first partner school, staff and pupil emails end `@reachfree.co.uk`), teachers and SLT
at partner schools, and three **site owners/administrators**: William (product owner),
Aaron and Mimanshak. Administrators get every teacher and pupil feature.

**Product source of truth:** "GCSE & A-Level Exam Platform – PRD v2.1", a Google Doc in
William's Drive (not in the repo). Phases: 1 official papers + practice + accounts + Data Hub
(built); 2 pre-generated AI questions/papers; 3 AI predicted papers; 4 AI marking (pilot
live). Later phases are behind `FEATURES` in `js/config/phases.js`. Corrections to the PRD
that William confirmed: GCSE sciences are **Pearson Edexcel** (1BI0/1CH0/1PH0/1SC0), not
AQA; five difficulty levels (Easy, Medium, Hard, Extra hard, Mixed).

---

## 2. Everything that lives outside the code

### 2.1 Hosting: Cloudflare Workers (static assets). NOT Vercel, no longer GitHub Pages

- **Vercel is not used.** Nothing in the repo or the notes points to it.
- The site moved from **GitHub Pages** (Nov) to **Cloudflare Workers static assets**
  (by 8 Dec). Config: `wrangler.jsonc` (worker name `purepastpapers`, assets directory = repo
  root, `not_found_handling: 404-page`, empty `previews` block that `wrangler preview` needs).
- **Deploys:** Cloudflare **Workers Builds** is connected to the GitHub repo. Every push to
  `main` builds and publishes; PR branches get preview builds. It shows on each commit as
  the check run **"Workers Builds: purepastpapers"**. The build log is only in the Cloudflare
  dashboard (Workers → purepastpapers → Builds). Publishing can take 25-45 minutes to show.
- **Build step:** `node tools/perf/build-data-cache.mjs` writes git-ignored
  `data/cache/<hash>.json` (one packs file per subject plus hashed copies) and
  `data/cache-manifest.json`. The client falls back to the per-paper files if the cache is
  missing. `_headers` marks `/data/cache/*` immutable.
- **`.assetsignore`** keeps tools, tests, docs, supabase, designs, `*.md`, `*.py`, and most
  of `data/imports/` out of the published site. Add new non-runtime folders to it.
- **GitHub Actions** (`.github/workflows/verify.yml`) only runs tests: Playwright browser
  regressions, `npm test`, `npm run validate`, `node tools/ai-marking-catalogue.mjs`. It does
  not deploy anything.
- **Build-minutes quota:** the Cloudflare free plan has a monthly Workers Builds minutes
  quota. When it runs out, every merge stops deploying (the "Workers Builds" check fails)
  even though GitHub's own checks still pass, and the live site falls behind `main`. This
  happened on 11 Dec 2026 (failures from ~02:03 UTC). Check that check run, not just the
  GitHub tests, after merging.
- **Plan change (decided 11 Dec 2026):** William is buying the **$5/month Cloudflare
  Workers Paid plan** to get past the free build-minutes quota. Paid plans also raise the
  per-version file cap from 20,000 to 100,000. Until it is active, merges may not deploy.
- **Domain:** `purepastpapers.com` (also `www.`). The Cloudflare account, the domain and DNS
  are managed by William; ask him for access. The GitHub org is **PurePastPapers**
  (repo `PurePastPapers/Purepastpapers`, public, default branch `main`).

### 2.2 Supabase

- **Project:** "PurePastPapers's Project", ref `spjlnvjdstxdajcsljvq`, URL
  `https://spjlnvjdstxdajcsljvq.supabase.co`. **Free plan, Nano compute.** It is slow:
  roughly 3x slower CPU, and the first call on a fresh connection costs 1-3 s.
- Browser config: `js/config/supabase.config.js` (public URL and **publishable** key only;
  a secret/service key must never go in the repo).
- **Extensions:** pg_cron, pg_net, pg_stat_statements, pgcrypto, supabase_vault, uuid-ossp.
- **Storage:** one private bucket, `paper-answers` (PDFs/photos attached to paper and
  homework answers).

**Auth settings (dashboard only):**
- Site URL `https://purepastpapers.com`; redirect URLs: `https://purepastpapers.com/auth-callback.html`,
  `https://www.purepastpapers.com/auth-callback.html`, `http://localhost:5173/auth-callback.html`,
  `http://127.0.0.1:5173/auth-callback.html`.
- Email confirmation on. **Email OTP length is 8**; it must equal `SIGNUP_CODE_LENGTH` in
  `js/config/supabase.config.js`. The "Confirm signup" template uses `{{ .Token }}` (source
  copy in `supabase/templates/confirm-signup.html`; the live one is edited in the dashboard).
- Custom SMTP: **Resend** (`smtp.resend.com`, sender `no-reply@purepastpapers.com`); the
  domain-restricted Resend key is entered only in Supabase.
- Google sign-in: OAuth client in Google Cloud Console; client ID/secret only in Supabase
  (Authentication → Providers → Google). See `docs/supabase-setup.md`.

**Schemas and tables.** Pattern: `public` tables use RLS with owner-only policies; private
data lives in `ppp_*_private` schemas whose tables have **RLS on and no policies**, so they
are reachable only through `security definer` RPCs. Do not add direct table access; add or
change an RPC.

| Schema | What it holds |
|---|---|
| `public` | `user_progress` (one JSON document per user, owner RLS, merged with compare-and-swap), `answer_drafts`, `ink_responses` (+`_conflicts`), `paper_answers`, `privacy_acceptances`, `site_owners`, `site_feedback`, `exam_board_waitlist`, all `flashcard_*` tables (catalogue, versions, items, material, media, decks, notes, cards, states, reviews, imports, entitlements, settings) |
| `ppp_teacher_private` | schools, staff, applications, classes, class_teachers (+invites), members, removals, class_signups, course_subjects (which subject ids a course/class may use), school_courses, school_pupils, class_ai_summary |
| `ppp_homework_private` | homework, recipient, answer, review, personalised (+recipient/answer/review) |
| `ppp_notify_private` | notification, pref, reminder; `push(user, kind, data, dedupe_key)` is the hook other features call |
| `ppp_ai_private` | AI marking metering, cache, pilot_control, pilot_tester, account_feature_grant, daily usage |
| `ppp_examki_private`, `ppp_league_private`, `ppp_preview_private`, `ppp_study_private` | Allowlisted pilots: Examki review, the coin league on the "100%" page, per-account preview features, the private study summary |

- `public.is_site_owner()` gates owner-only RPCs and Studio. Add/remove owners as rows in
  `site_owners` (a trigger requires the owner to also be staff).
- Leftover staging tables `public._ppp_pol_stage`, `_ppp_pol_map`, `_ppp_pol_keyed`
  (Politics flashcard loads) are locked down and harmless. The weekly Politics run still
  uses `_ppp_pol_stage`, so do not drop it without checking.

**Triggers that matter:**
- `site_feedback_email_alert` and `exam_board_waitlist_email_alert` →
  `public.notify_feedback_alert()` → **pg_net POST** to the URL in Vault secret
  `feedback_alert_url` (the Apps Script below). Debug with
  `select * from net._http_response order by created desc`.
- Homework: refuse archived/late hand-ins, scheduled-start guards, `notify_set` (a
  **deferred** constraint trigger; tests inside a transaction need
  `set constraints all immediate`), `notify_submit`, `notify_marked`.
- Teacher: class owner/school/board triggers, late joiners get existing homework, SLT
  notified of teacher requests.
- Flashcards: published catalogue items/material/versions are **immutable** (updates raise
  "identities immutable"); catalogue decks/notes/cards are protected from user edits.
- `user_progress.examki_capture_progress` feeds the Examki pilot.

**Cron:** one job, `ppp-ai-marking-retention`, every 5 minutes,
`select ppp_ai_private.cleanup_expired();` (set up by `supabase/ops/ai_marking_retention_cron.sql`).

**Vault secrets (names only):** `feedback_alert_url` (Apps Script web-app URL with its
`?token=`).

**Edge Functions** (deployed separately, see section 6):

| Function | JWT check | Notes |
|---|---|---|
| `ai-marking` | on | Marks typed/handwritten answers with OpenAI. Fetches the per-paper packs from the live site |
| `ppp-ai-marking-calibration` | on | Deployed in Supabase but **not in this repo** |
| `flashcard-review` | on | |
| `delete-account` | on | |
| `class-signup` | **off** (signed-out class invites; join code checked inside) | |
| `class-mistakes` | on | |
| `examki-review` | on | |

**Edge Function secret names** (values are set in Supabase → Edge Functions → Secrets):
`PPP_AI_MARKING_OPENAI_API_KEY`, `PPP_AI_MARKING_ENABLED` (set `false` to pause AI marking;
unset = the DB pilot switch decides), `PPP_AI_MARKING_PRIVACY_URL`, `CLASS_SIGNUP_SALT`.
Supabase injects `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_PUBLISHABLE_KEYS`,
`SUPABASE_SERVICE_ROLE_KEY`.

**Migrations:** `supabase/migrations/` (92 files on 11 Dec). The live database records 81
versions, and many have **different timestamps** from the file names because they were
applied through the Supabase MCP or pasted into the SQL editor. At least one live migration
(`scoped_account_feature_grants`, 10 Dec) has no file in the repo. Compare by name, not by
version number. pgTAP-style checks are in `supabase/tests/*.sql`.

### 2.3 AI marking

- OpenAI, one request per eligible unit, `store: false`. Eligible accounts: confirmed exact
  `@reachfree.co.uk` email, site owners, or active teacher staff. Answers and model output
  are encrypted in `ppp_ai_private`; diagnose with the logged reason codes
  (`ai-marking abstained: <reason> (<questionId>)` in Edge Function logs). Usage:
  `ppp_ai_private.daily_global_usage`.
- Routing table: `node tools/ai-marking-catalogue.mjs --write` after changing packs.
- AI marking of **homework** is not wired yet: `AI_HOMEWORK_MARKING=false` in
  `js/ui/homework-setup.js` shows it as "Coming soon".

### 2.4 Google Apps Script email alerts

- Source copy: project files `feedback-alerts/gmail-alert-script.gs` (not in the repo).
  Deployed as a web app (Execute as: Me, access: Anyone) on the **PurePastPapers Gmail
  account**; it emails that account for each new `site_feedback` or `exam_board_waitlist` row.
- It checks a shared `token` query parameter. The token is in the script and in the Vault
  URL; never copy it into the repo.
- To change the script: Deploy → Manage deployments → edit → **New version** (keeps the
  URL). A new deployment changes the URL, so the Vault secret must then be updated with
  `vault.update_secret(<id>, '<new url>?token=<token>')`.
- The payload is `to_jsonb(new)` of the row, so new columns arrive without a trigger change,
  but the script needs a line to show them.

### 2.5 Other accounts and services

| Service | Used for | Who holds it |
|---|---|---|
| GitHub org PurePastPapers | Code, Actions tests. Committers: PurePastPapers, PPPisLaw, Claude; a second contributor works on `jimmy/*` branches (question-bank audits) | William. The WilliamBurd account is **not** a repo collaborator, so assigning him to PRs fails |
| Cloudflare | Workers hosting, builds, domain | William |
| Supabase | DB, Auth, Edge Functions, Vault, Storage | William (free org) |
| Resend | Auth email SMTP | William |
| Google Cloud | OAuth client for Google sign-in | William |
| OpenAI | AI marking API project | William |
| Google (PPP Gmail) | Apps Script alerts | William |
| Google Drive | PRD, school prospectus (course options) | William |

### 2.6 Environment variable names used by local tools

Site and tests need none. Tools/tests read: `PORT`, `PGHOST`, `PGDATABASE`,
`PPP_SKIP_BROWSER`, `PPP_CHROME_MODULE`, `PPP_CHROME_PATH`, `PPP_CHROMIUM_EXECUTABLE`,
`PPP_FLASHCARD_QA_*`, `PPP_FLASHCARD_UI_QA_*`, `PPP_TEACHER_PHASE`, `PPP_CHEM_PILOT`.
Never commit `.env*` or `.dev.vars*` (already in `.assetsignore`).

---

## 3. Key decisions and why (including what didn't work)

**Architecture**
- Plain HTML/CSS/vanilla ES modules, **no bundler, no runtime deps** (Playwright is dev-only).
  The Supabase JS bundle is vendored in `js/vendor/supabase/`.
- Content is static JSON in `data/` (specs, papers, per-paper packs, catalogues, images).
  User data is in Supabase. Accounts moved from localStorage to Supabase in Nov; guest
  progress is carried over on email sign-up (not on Google sign-in).
- Private data sits behind `security definer` RPCs in `ppp_*_private` schemas, not table
  policies. This followed a security lockdown on 28 Nov (`docs/SECURITY-LOCKDOWN-2026-11-28.md`).

**Content**
- **Official, public sources only.** Never secure/teacher-only areas, third-party copies or
  harvested API keys (Pearson's Algolia key was refused; `tools/physics/discover.py`
  HEAD-probes predictable Pearson file names instead). Publication rights are confirmed
  **per board and sometimes per subject** (Pearson, AQA, Eduqas/WJEC, OCR). Ask before a
  new board.
- Never label demo or AI content as official. Demo content (`is_sample`) is removed once
  real content exists.
- Multi-part questions: each part shows its own crop, minimal context and a part-only mark
  scheme. Parts that build on an earlier part are held back until that part is learnt
  (`tools/parts/refine.py`, `js/engine/linked-parts.js`).
- When the spec changed after papers were sat (e.g. AQA Psychology 2027, Eduqas anthology
  2027), the removed-content questions are left out and listed in `coverage.json`.
- **Didn't work:** serving everything from GitHub Pages. At ~1.4 GB the deploy silently
  dropped images, so questions were blank. Fixed by `tools/assets/compact.py` (8/16 grey
  levels for black-and-white crops), then by moving to Cloudflare.
- **Didn't work:** one fetch per paper. `getPacks()` fetching thousands of files made
  pages take 3-70 s. Fixed with the build-time data cache (PR #338). Per-paper packs must
  stay published because the AI marking Edge Function fetches them. Do not strip
  `provenance`: test snapshot fingerprints hash it.

**Flashcards**
- FSRS scheduling. Catalogue decks are **versioned and immutable**: publish a new version
  row, insert only new items, copy material, then `flashcard_publish_catalogue`. Stable card
  keys keep student progress when unchanged.
- Cheap loading that worked: commit build JSON to a branch, fetch it inside Postgres with
  `net.http_get` (raw.githubusercontent.com), check count/md5, then CTE inserts.
- Slow flashcards were fixed by `flashcard_my_catalogue_content` (8 Dec). The remaining
  slowness is the Nano compute size.

**Sign-up**
- 8-digit code instead of only a link, because school link scanners consume one-time links
  and students retried and got "link expired". Friendly error mapping; used links go to
  `#/login?linkused=1`.

**Teachers**
- Teacher access needs a confirmed log-in email on a partner-school domain plus **owner
  approval** (pupils share the domain, so approval is the real check). No email codes.
  Notifications are on-site only (bell), no email.
- Two or more teachers can share a class; only the owner removes teachers or deletes it.

**UI**
- Design is "index cards": tilted cards, ruled lines, plain masking tape, Young Serif
  headings, neutral page colour, user-picked muted subject colours, warm-brown dark mode.
  William dislikes neon accents, flat/plain designs, emojis on "Coming later" items and
  "do this next" nudges.
- Past paper screen: one scrolling list, question fitted to screen, subject-tint
  background, Abandon always visible. (A minimal grey version was rejected.)
- AI feedback: a normal box with "Good:" / "Next time:" in green and yellow, a "Use 12/20"
  button rather than a slider, and it never starts automatically at the end of a test.

---

## 4. Known bugs and quirks

- **Merges not reaching the live site:** most likely the Cloudflare free-plan build minutes
  have run out (happened 11 Dec 2026). GitHub checks stay green; the "Workers Builds:
  purepastpapers" check fails. Wait for the quota to reset, upgrade, or ask William.
- **Stale tabs after a deploy:** "does not provide an export named …" or "Failed to fetch
  dynamically imported module" means an open tab holds old modules. `js/main.js`
  (`isStaleCodeError`/`reloadForNewCode`) reloads once a minute at most. Check a fresh load
  before hunting a bug. Similarly `api.js` loads once per tab, so lazy views must guard new
  API functions (`typeof api.fn === 'function'`).
- **purepastpapers.com was unreachable from some cloud sandboxes** at times; check the
  Workers build instead.
- Unclosed `@media` blocks in `css/pages.css` have twice silently disabled every later rule.
  Check brace balance after CSS edits.
- Flashcard "due" counts rising minutes after study is normal FSRS learning steps.
- Mock RPC shapes in screenshot scripts must copy the real ones. `teacher_classes()`
  returns **no members** (use `teacher_class()` per class), which once crashed the shelf.
- `tests/ink-history-scheme.test.mjs` has been flaky in CI.
- AQA published some mark schemes without the question paper (June 2025 Politics P1, AS
  Psychology P2); those papers are missing on purpose.
- **Some older docs are out of date; this file and the code win.** `README.md` still says
  38 subjects (there are 236 in `data/subjects.json`), calls the teacher terminal "planned"
  and AI marking a placeholder; `docs/SITE-SIZE.md` predates Cloudflare; older sections of
  `docs/AGENT_HANDOFF.md` mention GitHub Pages; `docs/POLITICS-HANDOVER.md` ends at "awaiting
  rights", but AQA Politics 7152 is **live**.
- Several open QA leftovers per subject (shared schemes, lead-in gaps, paper-level-only
  tags) are in the subject handovers in `docs/`.

---

## 5. Planned features and next steps

Recently shipped (on `main`; listed because older notes say otherwise):
- Marked teacher-set homework counted in the pupil Data Hub: PR #416 (merged 11 Dec) with
  migration `20261211120000_student_homework_records.sql` (applied).
- Teacher "Progress" page per pupil (`js/ui/views/teacher-pupil.js`,
  `#/teacher/class/:classId/pupil/:studentId`): live since PR #177 (2 Dec).
- Flashcard deck build & deep audit (12 Dec 2026, PR #480 merged + live Supabase):
  published brand-new `AQA_GCSE_BUS_8132_CONTENT` (185 cards, `2026-12-12`), automated
  structural audit (`2026-12-12-audit`), deep card-by-card fixes Batches 1–3
  (`2026-12-12-deep-audit-b1`/`b2`/`b3`, 372 card patches across 15 Reach Free subjects),
  and 185 depth-expansion cards across 10 catalogues (`2026-12-12-depth-exp`). Batch 4
  deep audit (5 more Reach Free subjects, 2,126 cards; 204 patches in
  `supabase/ops/deep_audit_fixes_batch4_2026_12_12.sql`) is validated and ready to publish.
- AI specification questions for **AQA A-level Sociology (7192)** (90 questions, 30/30 Reach
  Free leaves, `data/packs/sociology-ai/AQA_7192_AI_SPEC.json`, builder
  `tools/sociology/build_ai_questions.mjs`) and **AQA A-level Psychology (7182, Version 1.4 /
  June 2027)** (112 questions, 84/84 Reach Free leaves,
  `data/packs/psychology-ai/AQA_7182_AI_SPEC.json`, builder
  `tools/psychology/build_ai_questions.mjs`, maths verifier
  `tools/psychology/ai/verify_math.mjs`): built on branch `agy/ai-questions-psych-soc`
  (19 Dec 2026), independently swept batch-by-batch to 0 MUST FIX, and wired into Practice >
  AI questions (`data/packs/index.json`, `js/config/phases.js`, `js/ui/views/practice.js`).

Built but **waiting for William's approval** (mockups exist; do not ship without his OK):
- AI feedback saved with attempts + teacher-side AI suggestions on homework: branch
  `claude/project-thread-15k3i9`, migration `20261204210000_homework_ai_feedback.sql`
  **not applied**.

Planned / wanted:
- Wire AI marking into homework (flag `AI_HOMEWORK_MARKING`).
- PRD phases 2-3 (pre-generated AI questions and papers, predicted papers), every item
  tagged real vs AI in the UI. "Extra hard" questions arrive only with phase 2.
- June 2026 papers once boards publish them; textbook-based organisation for Physics and
  others when William supplies contents pages.
- "Exam arguments" flashcard sets (done for History and Politics) for other essay subjects.
- Paid Supabase compute for flashcard speed; separate image hosting if the file cap is
  approached.
- Weekly Politics "Exam examples" refresh runs Sundays 23:00 London (published without
  approval; runbook in William's project files).

---

## 6. Things a new developer could easily break

1. **Edge Functions do not deploy on merge.** After changing `supabase/functions/*`, deploy
   by hand (`npx supabase functions deploy <name> --project-ref spjlnvjdstxdajcsljvq`) and
   keep the JWT setting from `supabase/config.toml`. Migrations are also applied by hand:
   **apply the migration first, then merge** the frontend that calls it.
2. **Hidden approval prompts on Supabase writes (for AI agents using the Supabase MCP).**
   `DO $$` blocks, temp tables, `DELETE`/`TRUNCATE` and migrations containing `DROP`
   trigger an approval prompt William cannot see, so the call hangs. Use plain
   `insert … select` / CTE statements in small steps. For migrations with drops, give
   William one `.sql` file wrapped in `begin; … commit;` to paste into the SQL editor.
3. **File and size limits.** Cloudflare's free plan allows **20,000 files per version**
   (15,972 published as of 12 Dec 2026: 15,282 tracked + 690 build-time `data/cache` files;
   `tests/site-size.test.mjs` continues enforcing the 20,000-file cap) and 25 MiB per file
   (largest file `9.92 MiB`). Each new subject adds hundreds of files. Keep non-runtime files
   and staged subjects in `.assetsignore`, run `python3 tools/assets/compact.py` after imports
   or crop rebuilds, and keep `tests/site-size.test.mjs` passing.
4. **After any pack rebuild**, re-run `tools/parts/refine.py`,
   `tools/parts/trim-booklet-pages.py` (Pearson maths/science) and `compact.py`, then look
   at real crops (last questions, first parts).
5. **Published flashcard catalogues are immutable.** Don't `update` items; publish a new
   version. Editing a card front changes its key and resets student progress on that card.
6. **OTP length:** Supabase Email OTP Length (8) and `SIGNUP_CODE_LENGTH` must match.
7. **RLS model:** never add direct grants on `ppp_*_private` tables; never put a service
   key in browser code.
8. **New subjects:** run `node tools/seed/build.mjs`, add the `data/subjects.json` entry,
   add a `course_subjects` migration (or teachers can't pick it), rebuild public pages with
   `node tools/public/build.mjs`, and give it a `grade_scheme` (target grades are required
   on every subject).

### William's standing rules (follow these without being asked)

- **UI changes: mockups first.** Show screenshots (before/after) and get William's approval
  before any UI change goes live. Keep the existing design language.
- **New subjects: always split into Practice questions, never catalogue-only.** Every
  added subject's papers go into Practice as individual questions and parts (part crops and
  part mark schemes), even when saving effort. Never add whole-PDF, catalogue-only papers.
- **Flashcards:** SuperMemo minimum-information format, **one fact per card**; no "give
  three…" prompts; context goes on the front. **Every card must carry a
  `PPP::Spec::<site spec id>` tag that maps to exactly one real point in
  `data/specs/<subject>.json`**, checked with a tag checker (mapped = total, bad = 0) before
  publishing. Keep exam-evidence and background sets fully separate; name Acts in full.
- Confirm board, spec code, route, options, tiers and AS papers with William before an
  import. Never assume "all options". Check the latest subject scope with him.
- William does not do GCSE PE. GCSE History is OCR J411, GCSE Spanish is Edexcel, A-level
  Drama is Eduqas, GCSE sciences are Edexcel.
- When something needs William's input, skip it, carry on, and list it for him.
