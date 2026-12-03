# AI marking for practice

Eligible accounts can request a suggested mark for a typed answer or preview and send a handwriting JPEG. The browser uses the same question and attempt IDs when the user accepts a suggested mark. Test review submits eligible parts in order and shows the marks covered by its suggestions. A deliberate zero is saved as a mark. PDF-only sessions use a self-entered total.

The Edge Function validates the current Auth user and session before returning the catalogue, checking capability, or scoring. A confirmed exact `@reachfree.co.uk` email, a current site-owner role, or active Teacher Terminal staff membership qualifies. Teacher access is established by the current server-side staff roster. Homework keeps its own authorization.

## Catalogue and evidence

Run `node tools/ai-marking-catalogue.mjs` from the repository root to print the coverage matrix. Run it with `--write` after enabling or changing packs, then commit the generated routing table. The matrix uses enabled catalogue entries and the same pack evidence checks as the server. Counts are per question or part record and include Individual Questions, the question picker, Build a Test and paper review where the course offers them. The counts describe catalogue eligibility. Verify the published asset bundles and scoring before treating a route as reviewed.

The Edge Function uses the selected official question and scheme, its printed maximum and any available paper context. Linked prerequisite question images are included in printed order. The existing hand-reviewed entries in `evidence.ts` use pinned rubric entries and crop hashes. The six known defective PR #158 units are held in `js/data/ai-marking-evidence.js`. Units with a whole-question scheme for a selected part, missing crops, external resources the marker cannot include, or non-written evidence use self-marking where available. AQA Chemistry currently requires an external data sheet and has no eligible rows under this rule. See the matrix for other qualification gaps.

Typed answers and handwriting each use one configured GPT-6 Luna request per eligible unit. The request includes the official evidence and uses `store: false`. For handwriting the model reads the JPEG directly. Source code answers are assessed as text.

## Release and rollback

1. Run `npm test`, `npm run validate`, the catalogue check, and `supabase/tests/ai_marking_private.sql` in a disposable Supabase database. Verify the expected prior teacher and marking migrations on the intended project.
2. Validate the migration and Edge bundle in staging before promoting them. Apply `20261203150000_ai_marking_roles.sql` before deploying `ai-marking`. Keep JWT verification enabled. Deploy the Cloudflare frontend from the reviewed commit and verify the deployed commit, catalogue and asset URLs.
3. Use the existing approved OpenAI project credential, model configuration, privacy URL and retention job. With synthetic accounts, verify catalogue and score access for a school user, site owner and active staff member, including denial after staff removal. Use at most a small authorized synthetic live sample to verify a typed score, a handwriting preview and a saved result. Record model results separately from mocked tests.
4. To pause grading, set `PPP_AI_MARKING_ENABLED=false` in the Edge Function secrets. When the variable is unset the database pilot switch controls availability. Leave saved marks and the retention job in place. Keep the restricted role migration during a frontend rollback, and leave grading paused if the previous Edge bundle could serve held evidence.

The database meters requests and reuse of encrypted cached results. Identical authorized requests reuse the encrypted cache for 15 minutes. The cleanup job prunes expired encrypted payloads. Telemetry records outcomes, usage and latency.
