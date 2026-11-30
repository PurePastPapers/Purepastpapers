# PPP audit release record — 28 November 2026

Application merge: `274ac74f08934487d4c63843015f328d6bbd823b` (#98), from verified functional head `f90824d477078ffa115ca8b4325c0bcc0b1cd7a2`. The source baseline was `eabc9c82bed998f4490051d5ae603283a91ff4bf`. Source merges, production database changes and Cloudflare deployment confirmation are separate evidence.

## Issue-to-PR matrix

| Issue | PR | Exact source/merge SHA | State |
| --- | --- | --- | --- |
| Exposed staging tables and trigger-helper RPC grants | [#89](https://github.com/PurePastPapers/Purepastpapers/pull/89) | `3239996086b21594262cbb6c16d6a47f13f57fbe` | Merged; migration applied and independently verified in production |
| Test/data merge check | [#92](https://github.com/PurePastPapers/Purepastpapers/pull/92) | `1c9374873b5056dd30d5c03d3abb5e3901d006f5` | Merged and green; #98 adds mandatory browser execution; branch enforcement remains blocked |
| Guest navigation and branding | [#90](https://github.com/PurePastPapers/Purepastpapers/pull/90) | `dfcff14fadf63c1095cecf00dd7541b087bcd192` | Merged after CI; full guest return route integrated through #93 |
| Title prefixes and honest empty-bank states | [#91](https://github.com/PurePastPapers/Purepastpapers/pull/91) | `6f1452f76b7282911f8b2712cf0a14bdc33c0376` | Merged after CI; browser acceptance covers supported mode switching and direct empty-bank links |
| Further Maths official page and source-title metadata | [#96](https://github.com/PurePastPapers/Purepastpapers/pull/96) | `82df3e42ca52eac35395c7a4419540d75d8479e9` | Merged after independent field-level review and CI; identities and question links unchanged |
| Crawlable pages, sharing/install metadata, 404 handling | [#93](https://github.com/PurePastPapers/Purepastpapers/pull/93) | `7e6b27067447feb4809d6810fb6f0b0c1f4437c0` | Merged after fresh-main integration, regeneration checks and CI |
| Conflict-safe ordinary progress, self-hosted Auth SDK, import exclusions, browser flake | [#98](https://github.com/PurePastPapers/Purepastpapers/pull/98) | `274ac74f08934487d4c63843015f328d6bbd823b` | Merged after independent review and real Chromium CI; exact production deployment remains unverified |
| Raw-mark grade API and boundary validation | [#94](https://github.com/PurePastPapers/Purepastpapers/pull/94) | `a67fde5bc196c906559deecc9a1c3bcfd9efd1fe` | Held: validator/runtime must match boundary provenance to exact paper identity before attachment |
| Timing, partial results, reporting and student grade integration | [#97](https://github.com/PurePastPapers/Purepastpapers/pull/97) | `39903d38f2827aca934346bb832659318d1df076` | Held behind #94 and final integration review |
| Partial-paper metadata and validation | [#99](https://github.com/PurePastPapers/Purepastpapers/pull/99) | `be53804d57b338aa30930d902e6870b1dd5d2e32` | New draft: fresh-main review and browser checks pending; 19 choice-paper totals require source reconciliation |
| Content-coverage ledger | [#100](https://github.com/PurePastPapers/Purepastpapers/pull/100) | `bfb7b4e69df19bb590eb7469b1021c8c54250c2b` | New documentation/tool draft: fresh-main inventory review pending |
| Privacy, terms and receiving contact | [#95](https://github.com/PurePastPapers/Purepastpapers/pull/95) | `117d7604ba095d0787d6e9f669551ea03104589e` | Draft: verified operator/controller, receiving inbox and operational privacy facts are missing; do not publish placeholders |

Lane 1 kept the production schema writer and merge queue serial. Other old draft content PRs were not included automatically. Lane 1 did not force-push shared branches. A merged SHA does not by itself prove a Cloudflare deployment.

## Production security

Project `spjlnvjdstxdajcsljvq` is active and healthy. Reviewed owners, RLS, effective table/column grants, migrations, routine/view references, source callers and trigger dependencies without reading staging-table contents.

- Applied `lockdown_import_staging`, remote version `20261128191520`, from `supabase/migrations/20261128191434_lockdown_import_staging.sql`.
- `_ppp_pol_map`, `_ppp_pol_keyed` and `_ppp_pol_stage` have RLS enabled, no PUBLIC grant, and no effective anonymous/authenticated table or column access. Rows and server privileges remain intact. Independent column-grant checks found no bypass.
- Four internal trigger helpers deny browser EXECUTE; existing state creation and catalogue immutability still work. The fifth anonymously callable definer is the intentionally public `join_exam_board_waitlist` RPC, which remains available.
- The security advisor reports zero `rls_disabled_in_public` findings. RLS-without-policy information for the locked internal tables is expected; authenticated definer notices and the leaked-password setting are separate findings.
- `supabase/tests/security_lockdown.sql` passed in a rollback-only production transaction with synthetic identities: state creation, published catalogue immutability and cross-user progress isolation. A follow-up check confirmed zero fixture rows remained.
- Waitlist metadata independently confirms RLS and no anonymous/authenticated table or column SELECT privilege. This verifies access control, not the blocked guest submission/deduplication workflow.

See [the detailed security record](SECURITY-LOCKDOWN-2026-11-28.md).

## Verification

Final functional GitHub run [46184538995](https://github.com/PurePastPapers/Purepastpapers/actions/runs/46184538995), on head `f90824d477078ffa115ca8b4325c0bcc0b1cd7a2`:

| Check | Result |
| --- | --- |
| Handwriting browser tests in isolation | 6 passed, 0 failed |
| Real vendored SDK and two-browser sync in isolation | 1 passed, 0 failed |
| Full `npm test` with Chromium | 509 tests: 507 passed, 0 failed, 2 optional skips |
| `npm run validate` | 38 subjects, 1,562 paper records, 22,619 question records; 0 errors, 75 inherited coverage warnings |
| Focused sync/legacy/offline regressions | 28 passed, 0 failed |
| Fresh public-page/title/availability checks | 7 passed, 0 failed; regenerated output unchanged |
| Deployment dry-run | Wrangler 4.169.0 passed without uploading |

The two optional full-suite skips were the Python/Pillow/NumPy crop check and the opt-in PDF module-worker browser check. Browser launch failures in the original executor were environmental; mandatory browser execution was moved to the existing GitHub runner rather than treated as passing.

The browser fixture uses the real self-hosted SDK, isolated desktop/mobile contexts and intercepted synthetic Auth/REST responses. It verifies session restore after reload, stale independent marks, deliberate deletion, JSONB ordering and refresh on both clients while CDN and unmatched remote requests are blocked. It makes no production account, progress or email changes. The SDK test passed both alone and within the full suite.

Queue tests additionally cover initial insert collisions, stale CAS retries, failed-save replay, queued same-leaf edits, remote-adoption/deletion interleavings, unresolved conflicts surviving later unrelated saves, idempotent paper retries, immutable legacy identities, backup replacement and account switching. Independent review found no remaining silent-loss case in the final changes.

The reproduced intermittent browser failure was an ink fixture randomly choosing Chromium-restricted port 6665. Four browser fixtures now use an OS-reserved ephemeral port with explicit readiness detection; handwriting passes both in isolation and in the full suite. A second failure was an obsolete expectation that an unavailable bank had a Practice pill; its replacement checks the absent pill and the explicit subject route's notice and prefilled waitlist.

## Published inputs and current inventory

The final asset budget is 3,420 files / 1,432,754,437 bytes, including the SDK and distribution notices. Largest asset: `data/gcsegeog-assets/AQA_8035_2023_JUNE_01.json`, 10,400,789 bytes. The count explicitly excludes Wrangler-consumed `_headers`/`_redirects` metadata and build/environment inputs. Wrangler's dry-run filesystem read count is before ignore filtering and is not the published-asset count.

Import/review inputs stay in Git but are excluded from static hosting. `data/imports/maths/textbook-question-links.json` remains available because `data/subjects.json` still points textbook mode at it. The server-only `/supabase` exclusion is root-anchored, preserving `js/vendor/supabase`. Regression checks confirm those runtime resources and licence notices remain deployable.

Supabase JS 2.119.2 has no external imports. Its saved build lock pins transitive dependencies and esbuild; an independent rebuild produced the identical SHA-256 `f0032fdd21d775baf7f55b9bd76bb3cc12905188c4d594a413badaae94e86614`.

Inventory recomputed from the merged runtime:

| Metric | Count |
| --- | ---: |
| Subjects | 38 |
| Merged catalogue records, including hidden/superseded entries | 1,562 |
| All question records, including historical demo records | 22,619 |
| Runtime-visible paper entries | 1,020 |
| Papers with real scored units | 882 |
| Real scored units, including official samples | 22,372 |
| Official sample units within that total | 1,800 |
| Units passing resource eligibility before linked grouping | 22,359 |
| Banks with eligible practice entries | 25 |
| Written banks still without eligible practice entries | 11 |
| Art subjects with no written exam | 2 |
| Further Maths source/sample components / scored units | 152 / 2,763 |

The 13 excluded raw units require unavailable restricted material: eleven Biology 2025 Paper 3 Q8 article units and two OCR H032 June 2017 stimulus-dependent units. They remain identifiable in source data; the release does not make restricted resources available.

## Remaining work and limits

1. **Leaked-password protection:** the actual organisation plan is Free. [Supabase documents Pro or higher](https://supabase.com/docs/guides/auth/password-security) for this setting. No paid upgrade was attempted. Existing minimum-length/current-password checks are not equivalent to leaked-password detection.
2. **Required CI enforcement:** the main branch reports `protected: false`. The check is registered and green, but the GitHub connector has no protection update endpoint and browser settings require sign-in. Add `Tests and data validation` as required for main while retaining any repository/organisation protections. No setting change is claimed.
3. **Real guest waitlist test:** automatic approval review rejected the production submission because it creates a row and could trigger email without accepted authorization for that side effect. No controlled row was created, and no direct RPC/SQL workaround was attempted. Stored-field, deduplication and cleanup evidence remain pending approval. The www guest form was inspected; source code and read grants were checked separately.
4. **Exact Cloudflare production SHA:** Workers Builds is the configured main path, but its dashboard requires sign-in. Shell HTTP probes were denied by the environment, and no connector exposes this external Worker's deployment record. Read-only production rendering and successful PR previews do not prove the latest production version. Exact deployed SHA, scratch URL 404, real Workers header/404 behavior and post-deploy guest/signed-in flows remain unverified.
5. **Real Auth and hardware checks:** live signup/confirmation delivery, password recovery delivery, an approved Google test identity, real two-device Supabase refresh/resume and physical Apple Pencil behavior remain separate from intercepted fixtures and pointer tests. No marks or answers in an existing learner account were changed for QA.
6. **Ordinary offline progress:** failed writes remain in page memory for the next save. There is no durable ordinary-progress outbox after closing/reloading. Handwriting retains its separate owner-scoped IndexedDB outbox and revision/conflict protocol.
7. **Grade dependency:** #94 must reject mismatched series/component/qualification/tier/option provenance at validation and runtime, require complete source/grade-set evidence, and add negative fixtures. No raw-boundary overlay was included in that PR. Rebase and review #97 after that dependency is safe.
8. **Privacy/contact:** #95 needs verified operator/controller, receiving inbox and operational facts. Its placeholders and dependent report/contact actions must not be released as a working privacy/contact service.

Root CNAME and `.nojekyll` were unused by the configured Workers pipeline and excluded from its assets; #98 retires them. Historical Pages incident context remains in the repository. Do not revive Pages without separately configuring and verifying it.
