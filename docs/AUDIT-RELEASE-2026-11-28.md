# PPP audit release record — 28 November 2026

Lane 1 owns production database mutations and the serial merge queue. The source
baseline was `eabc9c82bed998f4490051d5ae603283a91ff4bf`. Database evidence and web
deployment evidence are separate: a merged commit does not prove a deployed version.

## Issue-to-PR matrix

| Issue | Owner / PR | Verified state |
| --- | --- | --- |
| Exposed import staging tables; trigger-helper RPC grants | Lane 1, #89 | Merged `3239996086b21594262cbb6c16d6a47f13f57fbe`; applied and independently verified in production |
| Missing test/data merge gate | Lane 1, #92 | Merged `1c9374873b5056dd30d5c03d3abb5e3901d006f5`; initial PR workflow green; required-check setting blocked on settings access |
| Auth CDN dependency, ordinary progress overwrites, import asset exposure | Lane 1 follow-up | Candidate has focused regressions, pinned SDK and preserved Maths runtime mapping; see verification limits below |
| Guest navigation / branding | Lane 2, #90 | Independent source review passed; lane 2 reports guest navigation and auth-return browser checks; refresh CI before merge |
| Title prefixes / honest empty banks | Lane 3, #91 | Source review raised individual/picker pool acceptance case; owner response and fresh CI pending |
| Public crawlable pages / metadata / install branding | Lane 2, #93 | Separate review and CI pending |
| Exact raw-mark grade API / boundary validator | Lane 4, #94 | Dependency for the student grade integration; separate review and CI pending |
| Privacy, terms and receiving contact | Lane 2, #95 (draft) | Operator identity and verified receiving inbox are missing; do not publish draft placeholders |
| Further Maths official page / source titles | Lane 4, #96 | Separate review and CI pending |

These are the observed PRs at this checkpoint; later lane feature PRs must be
recorded with exact head/base SHAs and tested after integration. Unrelated old
draft content PRs are not automatically approved for this release queue.

## Production security verification

- Supabase project `spjlnvjdstxdajcsljvq`, PostgreSQL 17, active and healthy.
- Reviewed owners, RLS, table/column grants, views, routine source references,
  trigger dependencies, migrations and checked-in source. No callers require browser
  access to the three `_ppp_pol_*` tables. Rows were retained.
- Applied `lockdown_import_staging`, remote version `20261128191520`, from the
  checked-in migration `20261128191434_lockdown_import_staging.sql`.
- All three tables deny anonymous/authenticated table and column access, have RLS
  enabled, and retain server privileges. The security advisor has zero
  `rls_disabled_in_public` findings. RLS-without-policy information for these private
  staging tables is expected.
- Four trigger helpers deny browser EXECUTE. The fifth anonymously callable definer
  is the intentionally public waitlist RPC, with its existing bounded fields and
  schema-qualified insert. It does not expose waitlist rows.
- The rollback-only fixture `supabase/tests/security_lockdown.sql` passed under
  synthetic identities: state creation still fires, all three catalogue immutability
  triggers reject published changes, and cross-user progress writes are denied.
  A subsequent check confirmed zero fixture rows remained.

## Candidate verification

- Ordinary marks, saved answers, session history, paper attempts and preferences
  merge against a loaded baseline inside the existing CAS loop. Independent edits
  survive; competing changes to the same attempt report a conflict. Legacy identities
  are stable, and conflicting duplicate identities are rejected rather than lost.
- Adapter tests execute the actual CAS implementation with two independent queues:
  duplicate initial inserts and stale updates retry safely; changing accounts during
  a read prevents a write. API tests cover stale deletions, failed-save retry, queued
  edits, exported-test and ink-answer paths, backup replacement and account switching.
- Focused regression run: 24 passed, zero failures. Full local engine/data run with
  optional runtime Playwright absent: 501 tests, 468 passed, 33 skipped, zero failures.
  The regular environment exposes Playwright without its Chromium binary and fails
  browser startup; those failures establish no application assertion result.
- Initial GitHub gate on #92: 490 tests, 456 passed, 34 skipped, zero failures;
  `npm run validate`: 38 subjects, 1,562 paper records, 22,619 question records,
  zero errors, 75 inherited coverage warnings. Run ID `46180606847`.
- Local Supabase JS 2.119.2 imports successfully and exports `createClient`; the
  browser bundle has no external imports. Source/licence/build details accompany it.
- Published-asset check: 3,396 files, largest 10,400,789 bytes. Prior ignore rules
  would publish 4,569 files. Required Maths textbook mapping remains deployable;
  review inputs such as `/data/imports/maths/coverage.json` are excluded. These are
  checkout measurements; live URL behavior still needs deployment verification.

## Evidence-backed blockers and limits

1. Leaked-password protection is disabled on the actual Free plan. Supabase makes
   this setting available on Pro and above; no plan upgrade was attempted. Existing
   client minimum-length validation and current-password verification remain, but
   they do not establish leaked-password detection. Reference:
   <https://supabase.com/docs/guides/auth/password-security>.
2. The GitHub connector supports source, PR and workflow operations, but no branch
   protection update. The browser settings page requires sign-in. The working stable
   check to require on main is `Tests and data validation`; existing protections
   must be retained when adding it.
3. Automatic approval review rejected the real guest waitlist submission as a
   production side effect with a test identity. No controlled row was created.
   Guest form rendering was inspected at the www production origin; stored fields,
   deduplication and cleanup remain pending an accepted authorization. Do not bypass
   that decision with a direct RPC or SQL submission.
4. A usable browser binary is unavailable in the executor, official Chromium
   downloads returned 403, and the remote browser could not connect to the local
   preview. Desktop/narrow-mobile candidate flows, real two-client refresh/resume,
   email delivery/recovery, approved Google test flow and physical iPad behavior
   therefore remain unverified. Production read-only rendering was inspected without
   modifying the existing signed-in account.
5. Failed ordinary progress writes are retained in page memory and retried by a
   later save. There is no durable ordinary-progress outbox after closing/reloading.
   Handwriting continues to use its separate owner-scoped revision/conflict protocol.
6. Cloudflare Workers Builds is the configured main deployment path. Exact deployed
   SHA/status and fresh live asset/flow checks must be captured after each merge;
   no automatic equivalence between main and production is assumed here.
7. Privacy/contact facts are being collected by lane 2. Missing facts block only
   publication of that slice and dependent receiving-form integration.

The root CNAME and `.nojekyll` were unused by the current Workers configuration,
its PR preview path and the active verification workflow, and were excluded from
Workers assets. The candidate retires them; historical Pages incident documentation
is retained. Do not revive Pages without separately configuring and verifying it.
