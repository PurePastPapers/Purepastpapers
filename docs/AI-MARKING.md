# A-level STEM AI marking beta

Students request a suggestion for one verified scored unit. Practice Individual questions, digital tests and paper sessions use the existing mark controls to save an accepted suggestion. Finishing a session, opening a scheme and revisiting an attempt do not score answers. A zero is a saved mark after acceptance. The existing self-mark provider stays in use.

## Verified evidence

The reviewed catalogue starts with seven parts. It includes one June 2025 part per qualification and one linked June 2018 Maths part. Exact IDs, rubric entries, source PDFs and crop hashes are in `supabase/functions/ai-marking/evidence.ts`. The tests verify the shipped crop bytes. Add further units only after checking the exact printed part, scheme and required context. The resolver leaves other units unavailable, including uncatalogued official samples and AS papers.

Typed answers use one call. Handwriting uses a bounded JPEG of the saved answer, followed by scoring after the student checks the transcription. The scoring call receives the image only if the rubric requires visual evidence. Both calls use `gpt-6-luna`. The functions keep API state off with `store: false`. OpenAI abuse-monitoring retention depends on the API project settings and must be confirmed separately.

## Release and controls

1. Run `npm test`, `npm run validate`, the Edge fixture tests and the rollback-only metering fixture. Verify source hashes and the confirmed Supabase project before deployment.
2. Apply `supabase/migrations/20261129190000_ai_marking_private_metering.sql` and deploy Supabase Edge Function `ai-marking` with JWT verification enabled. Its service-role-only RPCs recheck that the authenticated session is live and that the Auth email is confirmed and current.
3. Bind each verified developer individually in `ppp_ai_private.developer_binding` using their Auth user's ID and lowercased confirmed email from an admin-controlled lookup. Keep unresolved identities unbound. School access checks the exact `reachfree.co.uk` domain. Changing the email invalidates a developer binding until an operator verifies the new identity.
4. In the existing PPP Supabase project, open **Edge Functions → Secrets**. Set `PPP_AI_MARKING_OPENAI_API_KEY` to the existing authorized PPP OpenAI API project credential. Confirm the project's Luna access, billing credits and data retention settings before sending answers. Set `PPP_AI_MARKING_PRIVACY_URL` to the verified published PPP notice, using the `https://purepastpapers.com/privacy/` route.
5. Run `supabase/ops/ai_marking_retention_cron.sql` as the migration owner in the Supabase SQL Editor. Confirm the named cleanup job is active and has a successful execution before enabling pupil submissions. Verify the published privacy notice and pilot arrangements. Run `node tools/calibrate-ai-marking.mjs --live` with an authorized PPP project key supplied privately in the environment. It scores synthetic typed and diagram fixtures and prints per-case measurements. Use eligible and ineligible disposable accounts to verify authorization and one accepted mark across browsers. Record exact-mark agreement, incorrect awards, abstentions, usage and latency. Include one marked graph and one typed graph case that abstains for missing evidence.
6. After verification, set `PPP_AI_MARKING_ENABLED=true`. Requests are unavailable unless the switch, credential and privacy URL are all configured. Verify the Cloudflare Workers Builds production commit separately from the GitHub merge and check the capability, denial and self-marking flows on the deployed site.

The database allows five new provider reservations per user and 100 globally per UTC day. Identical authorized requests reuse an encrypted cache for 15 minutes. The scheduled job removes expired ciphertext every five minutes if no further requests arrive. Each retry consumes a reservation. An in-flight request is leased for 60 seconds and a failed request has a 60-second cooldown before a manual retry. The server logs no raw student input or model response. Database counters record attempted requests, token use, outcomes and elapsed milliseconds.

Set `PPP_AI_MARKING_ENABLED=false` in **Edge Functions → Secrets** to disable submissions. Normal marking and saved attempts remain available. Remove any separately enabled cleanup job only after checking that expired cache rows have been removed.

## Consented pilot cohort

The deployment can use the private database pilot switch when `PPP_AI_MARKING_ENABLED` is unset. The migration creates an empty tester list and leaves the switch off. Populate `ppp_ai_private.pilot_tester` with the approved tester's Auth user ID and exact normalized confirmed email. Existing school-domain and developer checks still apply. New accounts and changed email addresses require approval before they enter this cohort. Publish `/privacy/ai-marking/` and verify the named retention job before turning the database switch on. To pause the pilot, set `ppp_ai_private.pilot_control.enabled=false`. Setting `PPP_AI_MARKING_ENABLED=false` overrides the database switch.
