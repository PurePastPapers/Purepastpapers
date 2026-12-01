# AI marking pilot

Students request a suggestion for one verified scored unit. Practice Individual questions, digital tests and paper sessions use the existing mark controls to save an accepted suggestion. Finishing a session, opening a scheme and revisiting an attempt do not score answers. A zero is a saved mark after acceptance. The existing self-mark provider stays in use.

## Verified evidence

The seven hand-reviewed parts in `supabase/functions/ai-marking/evidence.ts` have pinned rubric entries and crop hashes. Other supported AS, A-level and Level 3 units use the official question, context and mark scheme resolved on the server by `official.ts`. PDF-only attempts with a single self-entered total have no digital answers to submit.

Typed answers and saved handwriting each use one GPT-6 Luna scoring request per question. Handwriting is sent as a JPEG after the pupil previews it. The request includes the relevant official marking evidence and uses `store: false`.

## Release and controls

1. Run `npm test`, `npm run validate`, the Edge fixture tests and the rollback-only metering fixture. Verify source hashes and the confirmed Supabase project before deployment.
2. Apply the versioned AI marking migrations in order and deploy Supabase Edge Function `ai-marking` with JWT verification enabled. Its service-role-only RPCs recheck that the authenticated session is live and that the Auth email is confirmed and current.
3. Bind each verified developer individually in `ppp_ai_private.developer_binding` using their Auth user's ID and lowercased confirmed email from an admin-controlled lookup. Keep unresolved identities unbound. School access checks the exact `reachfree.co.uk` domain. Changing the email invalidates a developer binding until an operator verifies the new identity.
4. In the existing PPP Supabase project, open **Edge Functions → Secrets**. Set `PPP_AI_MARKING_OPENAI_API_KEY` to the existing authorized PPP OpenAI API project credential. Confirm the project's Luna access, billing credits and data retention settings before sending answers. Set `PPP_AI_MARKING_PRIVACY_URL` to the verified published PPP notice, using the `https://purepastpapers.com/privacy/` route.
5. Run `supabase/ops/ai_marking_retention_cron.sql` as the migration owner in the Supabase SQL Editor. Confirm the named cleanup job is active and has a successful execution before enabling pupil submissions. Verify the published privacy notice and pilot arrangements. Run `node tools/calibrate-ai-marking.mjs --live` with an authorized PPP project key supplied privately in the environment. It scores synthetic typed and diagram fixtures and prints per-case measurements. Use eligible and ineligible disposable accounts to verify authorization and one accepted mark across browsers. Record exact-mark agreement, incorrect awards, abstentions, usage and latency. Include one marked graph and one typed graph case that abstains for missing evidence.
6. After verification, set `PPP_AI_MARKING_ENABLED=true`. Requests are unavailable unless the switch, credential and privacy URL are all configured. Verify the Cloudflare Workers Builds production commit separately from the GitHub merge and check the capability, denial and self-marking flows on the deployed site.

The database meters usage without a daily per-user or site-wide quota. Identical authorized requests reuse an encrypted cache for 15 minutes. The scheduled job removes expired ciphertext every five minutes if no further requests arrive. Each retry consumes a reservation. An in-flight request is leased for 60 seconds and a failed request has a 60-second cooldown before a manual retry. The server logs no raw student input or model response. Database counters record attempted requests, token use, outcomes and elapsed milliseconds.

Set `PPP_AI_MARKING_ENABLED=false` in **Edge Functions → Secrets** to disable submissions. Normal marking and saved attempts remain available. Remove any separately enabled cleanup job only after checking that expired cache rows have been removed.

## School and developer pilot access

When `PPP_AI_MARKING_ENABLED` is unset, the database pilot switch controls availability. While enabled, students can use AI marking with a confirmed `@reachfree.co.uk` account after the usual session and identity checks. Verified developers require an explicit binding of their current confirmed email and Auth user ID. The original `ppp_ai_private.pilot_tester` table records the launch cohort and is no longer used to evaluate eligibility.

To pause the pilot, set `ppp_ai_private.pilot_control.enabled=false`. Setting `PPP_AI_MARKING_ENABLED=false` overrides the database switch. Keep the live pilot notice and retention job in place.
