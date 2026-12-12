# Agent handoff: Supabase accounts and progress sync

Last updated: 2026-12-01 (Europe/London)

## App startup (12 December 2026)

The root HTML shows a small loading screen until the app shell is ready, including on direct hash routes. The public HTML catalogue remains available with JavaScript disabled, when the entry module fails, or if startup takes more than 12 seconds. Check both `index.html` and `js/main.js` when changing this handoff, and give the entry script a new version query when it changes. The public pages generator still owns the fallback markup and the canonical metadata. Run `node --test tests/app-startup-browser.test.mjs tests/public-pages.test.mjs` to check startup and the public pages.

## Question banks and scored parts (1 December 2026)

[PR #155](https://github.com/PurePastPapers/Purepastpapers/pull/155) covers the Question Picker, Build a Test and full-paper runner. The reference cases are Edexcel 9MA0/01 October 2020 Q11(a) and Q11(b), which have separate examiner commentary, and 9FM0/02 June 2023 Q7(b), whose two-mark tariff agrees with the question paper. OCR GCSE PE uses 290 printed parts in place of 101 grouped entries across 18 papers. Existing saved tests can still resolve both published shapes of the 101 original records.

The integrated catalogue has 40 subjects, 52 qualification/board rows and 1,659 paper records. Local Chromium scoring and saved-review checks covered all 50 populated rows and all 48 rows offering full sittings. OCR Applied Science H051/H151 has partial specimen practice. The two Art and Design rows have no written exam. The PR links the code and CI. The separate audit evidence records verification against the production domain.

[PR #162](https://github.com/PurePastPapers/Purepastpapers/pull/162) restores the six archived OCR PE reports for June 2018, June 2019 and Autumn 2020. The June sources provide targets for 121 scored units and verified omissions for eleven. The Autumn reports provide paper-wide feedback for 72 units. Rebuild with `tools/reports/ocr_pe_archives.py` using its checksum-pinned PDFs. The source panel identifies archived hosting and shows the appropriate general or question scope.

The [release check](https://github.com/PurePastPapers/Purepastpapers/actions/runs/46757301679) passed 823 of 825 tests with two optional skips and zero failures. Validation returned zero errors and 83 partial-extraction warnings. Updated qualification coverage, source limitations and production evidence are recorded in [the audit delivery](audits/2026-12-01/README.md).

## Teacher terminal pilot

The teacher terminal is on a founder-review branch. The launch switch is
`FEATURES.teacherTerminal.enabled` in `js/config/phases.js`. Staff still need a
database grant. Class membership and voluntary Data Hub sharing are separate.
See [the implementation plan](TEACHER-TERMINAL-PLAN.md) and
[the private staff provisioning procedure](teacher-phase1-admin.md).
Use synthetic accounts for testing until the founders clear real pupil use.

## Current release state (28 November 2026)

This section supersedes historical implementation/deployment claims below. Production
is Cloudflare Workers Builds from main (`wrangler.jsonc`), not GitHub Pages. The Pages
history remains useful for incident context only.

- Security hotfix PR #89 merged as `3239996086b21594262cbb6c16d6a47f13f57fbe`.
  Production migration `lockdown_import_staging` is recorded remotely as
  `20261128191520`; checked-in source is `20261128191434_lockdown_import_staging.sql`.
  All three `_ppp_pol_*` staging tables have RLS and no PUBLIC/anon/authenticated
  grants. Four internal trigger helpers have no browser EXECUTE grants. Rows and
  service-role access remain intact; the waitlist RPC stays intentionally public.
  See `docs/SECURITY-LOCKDOWN-2026-11-28.md` and its rollback-only SQL fixture.
- CI PR #92 merged as `1c9374873b5056dd30d5c03d3abb5e3901d006f5`. The
  `Tests and data validation` job runs exact npm test/validate commands on Node 24.
  Initial registered run: 456 passed, 34 skipped, zero failures; validator: zero
  errors, 75 inherited coverage warnings. Required-check enforcement is unverified:
  the connector cannot change branch protection, and browser settings need sign-in.
- Lane 1 PR #98 merged as `274ac74f08934487d4c63843015f328d6bbd823b` from
  functional head `f90824d477078ffa115ca8b4325c0bcc0b1cd7a2`. It self-hosts
  Supabase JS 2.119.2 and merges ordinary
  progress changes inside the existing CAS loop. It preserves independent attempts,
  preferences and deliberate deletions, rejects competing edits, serializes restore
  with normal saves, and guards queued writes against account switching. Failed
  ordinary writes remain in memory for the next save; no durable offline outbox is
  claimed. Physical-device/auth-delivery checks remain separate from fixture tests.
- Final functional CI run `46184538995` passed isolated handwriting (6 tests), the
  real vendored-SDK two-browser fixture (1 test), and the full suite (509 tests:
  507 passed, 2 optional skips, 0 failed). The SDK test also passed within that
  full suite. Validator: 0 errors, 75 inherited coverage warnings. The two skips
  are the Python/Pillow/NumPy crop check and the opt-in PDF module-worker browser
  check. Queue regression coverage includes adoption/deletion interleavings,
  persistent conflict rejection, same-object paper retries and stable legacy IDs.
- Priority/public merges: #90 `dfcff14fadf63c1095cecf00dd7541b087bcd192`,
  #91 `6f1452f76b7282911f8b2712cf0a14bdc33c0376`, #96
  `82df3e42ca52eac35395c7a4419540d75d8479e9`, and #93
  `7e6b27067447feb4809d6810fb6f0b0c1f4437c0`. Grade API #94 and dependent
  student feature #97 remain held; privacy/contact #95 is a blocked draft.
- Import/review inputs are excluded from Cloudflare assets except the required
  `data/imports/maths/textbook-question-links.json` mapping. Do not remove it without
  moving the registry and runtime target together.
- Recomputed baseline: 38 subjects; 1,562 merged catalogue records and 22,619 total
  question records; runtime exposes 1,020 papers, including 882 question-bearing
  papers and 22,372 real scored units (1,800 official sample units). Further Maths
  has 152 source/sample components and 2,763 scored units. Two Art subjects have no
  written exam; eleven written banks have no eligible practice entries.
- `docs/AUDIT-RELEASE-2026-11-28.md` tracks the serial queue, evidence and blockers.
  A merge SHA alone must never be reported as a verified Cloudflare deployment.

## Privacy policy agreement (30 November 2026)

- Public policy at `/privacy/` (version and contact in `js/config/privacy.config.js`; contact is temporarily william@burdis.org). Agreements live in `public.privacy_acceptances` (migration `20261130101425_privacy_acceptances.sql`, applied to production): own-row select/insert only, cascades on account deletion.
- Sign-up (email and Google) needs the agreement tick first; the login page needs it only for Google. Email sign-ups carry `privacy_version` in user metadata; the callback records `google`/`signup` agreements before guest work is copied in.
- `api.init()` and `api.signIn()` hold any cloud account without an agreement to the current version in guest mode (nothing loaded or saved) and the app shows a blocking popup (`js/ui/privacy-gate.js`). Declining signs out and keeps accounts made before `PRIVACY_REQUIRED_FROM` or that agreed to an earlier version; a newer account that never agreed is deleted.
- To publish a new policy: edit `privacy/index.html`, then bump `PRIVACY_POLICY_VERSION`; everyone is asked again. Test fakes must answer `privacy_acceptances` (see `tests/privacy-consent.test.mjs`). Draft PR #95 is superseded for the privacy page.

## Start here

At the beginning of every agent session, read this file and `docs/supabase-setup.md` before changing code or Supabase settings. Update and commit this handoff after each significant milestone and before context or usage limits.

Never put passwords, SMTP credentials, Supabase secret keys, access tokens, or other secrets in this document, GitHub, logs, or chat.

## A-level STEM AI marking beta

- See `docs/AI-MARKING.md` for the Luna-only Edge Function, seven verified question parts, school and developer access, private cache and activation checks. Keep the normal self-mark provider active. Only an explicit request in a marking control can produce a suggestion, and only an explicit acceptance can save it.
- The initial evidence catalogue covers a verified June 2025 question in each of 9MA0, 9FM0, 9BN0, 9PH0, H432 and H446, plus a linked 9MA0 June 2018 part. Unsupported parts abstain or use ordinary self-marking. An existing authorized PPP API project credential, verified privacy notice, cache cleanup and synthetic live calibration are prerequisites for enabling submissions.

## Private study summary

- The browser-only study summary at `/study-summary/` reads projected progress from
  the new `private_study_summary` RPC through the existing signed-in Supabase session.
  It renders independently of the usual progress and handwriting sync. The Data Hub
  reveals its link only after the authenticated RPC confirms access.
- The migration installs an empty owner binding. The operator runbook in
  `docs/private-study-summary.md` describes activation, revocation and verification.
  No custom ChatGPT app or new student role is part of this release.

## Printable practice tests and handwritten answers

- Practice exports keep a versioned reference-only snapshot in the student's custom tests. Paper attempts use stable IDs and a frozen selection, with completion and score saved separately. Account progress writes use a compare-and-swap on `user_progress.updated_at` to preserve offline test commits from another device.
- New question-paper exports pin checksums for the prompt, context and scheme crops. Reopening a test preserves its numbers and marks if a crop is revised at the same URL. Missing or restricted required materials block a question-paper export and list the affected references. Scheme-only export can still use verified extracts or official source links.
- Keep the PDF module version query in sync when changing PDF imports or exports. A Practice tab can hold an older module in memory while fetching the exporter for the first time.
- Retakes open a distinct attempt in Exported tests. Overall-only results omit per-question analytics for that attempt, and revisiting detailed marking restores previously entered part marks.
- Guest exported tests and paper results are retained in the current browser tab. Practice handwriting is stored in owner-scoped IndexedDB. A signed-in account syncs each bounded answer separately through the handwriting RPCs. Conflicting edits remain available until the student chooses a version.
- Migration `20261122120000_ink_responses.sql` was applied to the production Supabase project. The rollback-only test in `supabase/tests/ink_responses_isolation.sql` passed in local PostgreSQL with synthetic auth identities. Production metadata confirms RLS and an owner read policy on each handwriting table.
- User deletion cascades handwriting records in Supabase. The Account backup includes handwriting, and deleting an individual attempt removes its associated handwriting. Verification on physical Apple Pencil hardware remains separate from browser pointer tests.

## Learner subject cards (12 December 2026)

Home and My Subjects cards and the subject editor preview omit the segmented topic-score strip. Learned counts, average scores, grades, card actions and Data Hub topic analytics keep using their existing data.

## Handwriting in papers and tests; PDF layout (2026-11-27)

- The session runner (past papers, built tests, question sets) has a "Write with Pencil" switch on each answer box (`js/ui/session-ink.js`). A Pencil touching a typed box switches it to writing and keeps the stroke. Ink is stored with the Practice handwriting repository under the attempt id the result is logged with (`session.attempt_ids[id]` or `${session_id}:${question_id}`), so marking, results and the Data Hub show it.
- Test-builder PDFs (`js/engine/test-pdf-render.js`) have a branded cover (logo, title, name/date/score boxes, instructions), numbered question headers with source tags, ruled answer lines scaled by marks (`answerLineCount`), and the PPP logo in every page footer. Crops have the original booklet border bars removed and long blank working space shortened. PDF module version: `20261127-pdf3`.

## 1. Project overview

PurePastPapers is a static vanilla-JavaScript exam-paper and practice-question site published through GitHub Pages at https://purepastpapers.com. PR #6 adds Supabase email/password accounts and cross-device progress snapshots stored as one JSON row per user in an RLS-protected table.

- GitHub: `PurePastPapers/Purepastpapers`
- Supabase project: `spjlnvjdstxdajcsljvq`; URL: `https://spjlnvjdstxdajcsljvq.supabase.co`
- Resend verified domain: `purepastpapers.com`
- Production site: https://purepastpapers.com
- Browser code uses only the public publishable key in `js/config/supabase.config.js`. No secret key belongs in the site.

## 2. Current implementation status

Implemented and merged:
- PR #6 adds Supabase email/password registration/login, confirmation callback, recovery, profile/password updates, cloud progress, guest-progress recovery, legacy browser login, JSON backup import/export, and account deletion.
- PR #13 clarifies signup sync messaging for configured cloud accounts, legacy accounts, and local-only mode.

Verified:
- PR #6 merged as `2840caa82752a4fc1d6e499455a3073b2f8e4f93`; PR #13 merged as `18ceb5e3c6b6f99433a892ae523ccbd460bc1b27`.
- GitHub Pages deployments succeeded for PR #6 (run 81, `44199928570`) and PR #13 (run 82, `44201030653`).
- Supabase project is ACTIVE_HEALTHY; the user_progress migration/table/RLS and delete-account function remain deployed and verified below.
- Public Supabase Auth settings endpoint returned HTTP 200 on 2026-11-17: email provider enabled (`external.email=true`), new signups allowed (`disable_signup=false`), email confirmation required (`mailer_autoconfirm=false`). Google and Apple are disabled; they are optional and not needed for email/password accounts.
- Resend reports `purepastpapers.com` verified with sending enabled, click tracking off.
- Production pages were refreshed in Chromium on 2026-11-17: signup shows that progress syncs after confirmation; login and password reset forms render. No signup or reset form was submitted.
- Production exam-paper browse still works: A-Level Edexcel Mathematics lists 60 papers; June 2025 AS Pure Mathematics 01 opened with 22 questions and 100 marks.

User-reported, not independently inspectable through connected settings tools:
- Site URL is `https://purepastpapers.com` and the four redirect URLs in section 3 were saved.
- Supabase custom SMTP was saved with sender `no-reply@purepastpapers.com`; previous SMTP key was replaced by a domain-restricted key.

Still unverified end-to-end:
- SMTP delivery from Supabase Auth, signup/confirmation/login, password reset, guest-progress restoration, sync on another device, backup import/export, two-user SELECT/UPDATE isolation, account deletion, and paper-score persistence.
- `auth.users` count and `user_progress` row count were both zero at the last read-only check. A user-controlled inbox and disposable accounts are needed for end-to-end testing.

## 3. Supabase setup

Project ref: `spjlnvjdstxdajcsljvq`, status ACTIVE_HEALTHY.

Migration:
- Checked-in file: `supabase/migrations/20261116180000_user_progress.sql`.
- Applied using the authenticated Supabase connector with migration name `20261116180000_user_progress`; result was success.
- Supabase migration history records version `20261117230836`.
- `public.user_progress` exists with columns `user_id uuid` (primary key and cascading FK to `auth.users.id`), `progress jsonb` (default `{}`), and `updated_at timestamptz` (default `now()`). It currently has zero rows.
- RLS is enabled. Three policies scope SELECT, INSERT, and UPDATE to `auth.uid() = user_id`; UPDATE uses both `USING` and `WITH CHECK`. Authenticated has SELECT/INSERT/UPDATE grants; anon has no grants and there is no client DELETE policy.
- A rollback-only authenticated-role test confirmed cross-user INSERT is rejected. No row was written.
- A follow-up attempt to seed two synthetic UUID rows for SELECT/UPDATE testing stopped at the FK to `auth.users` because those fake users do not exist; no database changes were made. Real two-account SELECT/UPDATE isolation still requires registered test accounts.
- A read-only SQL recheck on 2026-11-17 confirmed RLS enabled (not forced), three authenticated-only policies scoped to `auth.uid() = user_id` for SELECT/INSERT/UPDATE, no anon SELECT/INSERT grant, authenticated SELECT/INSERT/UPDATE grants, no authenticated DELETE grant, and zero progress rows.
- `auth.users` count was 0 at the last check.
- Security advisor returned no lints after migration.

Edge Function:
- Source: `supabase/functions/delete-account/index.ts`; config: `supabase/config.toml` sets `verify_jwt = true`.
- Deployed from the reviewed repository source with JWT verification on.
- Supabase reports ACTIVE, version 1, `verify_jwt=true`; deployment id `3cb83be2-1727-4636-8f99-83995987fc65`.
- Source blob SHA: `617372bd82a24e2a7af805ab5e23f0b36a81a53f`; artifact SHA: `545cd89ecf90a71147afc6c40bcc4667e35db7764a3ce7ec47ccf058cba91932`.
- Function uses `withSupabase({ auth: 'user' })` and deletes the identity from the authenticated user's claims. It accepts only POST/OPTIONS and validates origins. Do not disable JWT verification.

Auth URLs/settings:
- Desired Site URL: `https://purepastpapers.com`.
- Required redirect allow-list:
  - `https://purepastpapers.com/auth-callback.html`
  - `https://www.purepastpapers.com/auth-callback.html`
  - `http://localhost:5173/auth-callback.html`
  - `http://127.0.0.1:5173/auth-callback.html`
- The Supabase connector does not expose dashboard Site URL, redirect allow-list, or SMTP settings. Public `GET /auth/v1/settings` verified email provider enabled, signups allowed, and confirmation required; the endpoint does not return Site URL or redirect allow-list. Those values remain user-reported until live auth flows pass.
- Google/Apple OAuth are not part of PR #6 and are not configured by this change.

Operations performed:
- Read-only discovery: `list_projects`, `get_project`, `list_tables`, `list_migrations`, `list_edge_functions`.
- Applied only the checked-in migration after verifying the table/migration did not exist.
- Verified schema, policies, grants, migration history, function deployment metadata, and security advisor.
- No CLI commands were run.

## 4. Resend integration

Verified via the connected Resend tool on 2026-11-17:
- `purepastpapers.com` is verified, sending enabled, region `eu-west-1`.

User-reported:
- Supabase custom SMTP is saved with sender `no-reply@purepastpapers.com`.
- The old SMTP key was replaced by a fresh domain-restricted sending key and entered directly in Supabase.
- Do not request or record the key.
- Delivery from Supabase Auth is untested. To prove it, complete production signup and password recovery using an inbox the user controls.

## 5. GitHub status

- Repository: `PurePastPapers/Purepastpapers`.
- PR #6: https://github.com/PurePastPapers/Purepastpapers/pull/6; merged squash commit `2840caa82752a4fc1d6e499455a3073b2f8e4f93`.
- PR #13: https://github.com/PurePastPapers/Purepastpapers/pull/13; merged squash commit `18ceb5e3c6b6f99433a892ae523ccbd460bc1b27`.
- Latest application/deployment SHA (PR #13 merge): `18ceb5e3c6b6f99433a892ae523ccbd460bc1b27`. The predecessor handoff was refreshed in docs-only commit `4d98be9d4956a4692320d17bc73d28e91766c27`; this session adds a documentation-only update.
- PR #6 feature branch: `codex/supabase-account-sync-2026-11-16`; final branch head before squash was `c95378aef9736401b85ff2a32226f7a9e87ba8a6`. It contained the main sync commit `e1fb3c83bf29c039c833be846cf60d4afa004ed1`.
- PR #13 branch: `codex/account-sync-copy-2026-11-17`; head `400b557cecb5bf3a2dbedc049c0cfca356e73bad).
- PR #6 code review found no blocking issue. PR #13 review found no blocking issue; the changed auth view passed Node syntax validation.
- No application CI/test workflow or PR status checks were reported. GitHub Pages deployment did run for both main commits and succeeded. Main has no required status checks configured (branch API response).
- PR #6 earlier reviews fixed issues in `a587fd5ccd46aedefb0815fda59a6cb4377cb46a` and `fb9ce73f65bec771b3770a857bb444b825d3249d`.

## 6. Files and architecture

- `js/config/supabase.config.js` — public project URL and publishable key.
- `js/data/adapters/supabase-adapter.js` — lazy Supabase JS import, Auth, cloud progress, guest snapshot recovery and deletion invocation.
- `js/data/api.js` — app-facing auth and progress API.
- `js/main.js` — app routing and account/auth lifecycle integration.
- `js/core/links.js` — login, signup, callback and recovery URLs.
- `js/ui/views/auth.js` — signup and login forms.
- `js/ui/views/recovery.js` — password-reset completion.
- `js/ui/views/account.js` — profile, password, backup import/export and deletion controls.
- `auth-callback.html`, `js/auth-callback.js` — auth callback page.
- `supabase/migrations/20261116180000_user_progress.sql` — progress schema, grants and RLS.
- `supabase/functions/delete-account/index.ts` — authenticated account deletion.
- `supabase/config.toml` — project ref and function JWT config.
- `docs/supabase-setup.md` — setup guide.
- `docs/AGENT_HANDOFF.md` — this continuity record.

The app has no bundler. Supabase JS is loaded from esm.sh on first cloud-account use. Local development uses `npm start` at `http://localhost:5173`; no npm install is needed for the site.

## 7. Testing

Completed on latest main application commit `18ceb5e3c6b6f99433a892ae523ccbd460bc1b27` (checkout head before this handoff refresh was `4d98be9d4956a4692320d17bc73d28e91766c27`):
- Focused regression command:
  ```sh
  node --test tests/guest-access.test.mjs tests/inline-marking.test.mjs tests/content-years.test.mjs tests/curriculum-map.test.mjs tests/spec-filtering.test.mjs tests/target-grades.test.mjs tests/question-parts.test.mjs tests/progress-failure-check.test.mjs tests/recovery-session-check.test.mjs tests/recovery-callback-check.test.mjs
  ```
  Result: 44 passed, 0 failed.
- Node v24.22.1 syntax checks passed:
  ```sh
  node --check js/data/adapters/supabase-adapter.js && node --check js/data/api.js && node --check js/ui/views/auth.js && node --check js/auth-callback.js && node --check js/ui/views/recovery.js && node --check js/ui/views/account.js
  ```
- Supabase schema/RLS/grants/migration/function/security checks and production page/paper checks passed as recorded in sections 2 and 3.
- Independent reviews of PR #6 and PR #13 found no blocking defects.

Attempted but incomplete because the local checkout was intentionally sparse:
- `npm test` exited 1 because sparse checkout omitted required `data/packs/index.json`, `data/imports/...`, and `data/specs/...`; Playwright layout tests also lacked the Playwright-managed Chromium executable. This is not a full-suite result or a confirmed application failure.
- `npm run validate` exited 1 because `data/subjects.json` was omitted.
- Temporary checkout commands:
  ```sh
  git clone --filter=blob:none --no-checkout --depth 1 --sparse https://github.com/PurePastPapers/Purepastpapers.git /tmp/ppp-final-check
  git sparse-checkout set --no-cone '/package.json' '/tests/' '/tools/' '/js/' '/supabase/'
  git checkout -f main
  ```
- GitHub reported no status checks for the application commit; the Pages deployment for PR #13 succeeded.

## 8. Known problems and risks

- The Supabase connector cannot read dashboard Site URL, redirect allow-list or SMTP fields. Email provider, signup and confirmation flags were verified using the public Auth settings endpoint; Site URL and the redirect list remain user-reported until a confirmation callback succeeds.
- Supabase Auth confirmation/reset delivery is untested because no inbox was submitted. Production UI rendering and public Auth settings do not prove delivery.
- Do not ask the user for mailbox passwords, account passwords, SMTP credentials, confirmation tokens or Supabase keys. The user must control the inbox and click the confirmation link.
- The rollback-only SELECT/UPDATE probe with synthetic UUIDs stopped at the `auth.users` foreign key; no changes were made. Real two-user isolation needs disposable accounts.
- Account deletion has not been exercised with a real signed-in disposable account.
- The old browser tab initially showed cached pre-deployment copy; after reload, the latest signup copy appeared. If a student's tab shows old wording, refresh it.
- Progress snapshots are last-save-wins if the same account is edited simultaneously on two devices.

## 9. Exact next steps

1. The user opens `https://purepastpapers.com/#/signup` on the iPad and creates one account with an inbox they control. They enter the password only on the site and share no credentials or email address in chat.
2. Check inbox/spam and click the confirmation link in the same browser/device used to stage any guest progress. Report only whether the email arrived and the callback succeeded. If not, capture the non-sensitive error text.
3. After confirmation, test login and password reset from the live site. The user enters any password only into the site.
4. Sign into the same account on a second device/browser, make one progress change on each device in turn, and confirm sync; verify JSON export/import and guest-progress restoration.
5. Create a second disposable account for real two-user RLS tests. Verify it cannot read/update the first user's progress. Test account deletion only with a disposable signed-in account.
6. Check a saved paper score with the test account, record pass/fail outcomes and cleanup status here, and never record email addresses, passwords, tokens or keys.

## 10. Completion criteria

Do not mark the integration complete until all are true:
- The public Auth settings endpoint shows email enabled, signups allowed and confirmation required; the Site URL and exact redirect allow-list are confirmed in Supabase dashboard or by successful production callback tests.
- Supabase Auth confirmation and password-reset emails reach the user through the configured Resend SMTP.
- The migration is recorded; table, grants and owner-scoped RLS are verified; cross-user reads/writes are denied using real accounts.
- `delete-account` is ACTIVE with JWT verification and deletion succeeds for a disposable signed-in account.
- PR #6 and PR #13 are merged; the corresponding GitHub Pages deployments succeeded.
- Production signup, confirmation, login, reset, guest-progress preservation, cross-device sync, backup import/export and paper-score persistence pass.
- Existing exam-paper browsing remains available.
- This handoff records the exact deployment/test SHAs and distinguishes verified facts from user reports.
