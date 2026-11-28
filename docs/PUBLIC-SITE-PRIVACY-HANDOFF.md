# Public site privacy and contact release gate (28 November 2026)

Lane 2. This branch is deliberately draft. Do not merge/publish the privacy/terms/contact pages until their visible review blockers have been replaced with verified facts. Public navigation and crawler work are separate PRs #90 and #93 and can ship independently.

## Missing operational facts

- Legal operator/data controller identity and business contact details. Owner question is pending; no inferred personal identity should be substituted.
- Approved domain inbox, domain inbound routing, controlled incoming message receipt and disposable question-report round trip. No account/config tool currently supplies domain inbound routing. Resend sender verification alone is insufficient.
- Purpose-specific lawful bases, optional notification consent/withdrawal, deletion route for anonymous board waitlist. Do not invent a retention period.
- Actual hosting analytics/security logs, email delivery provider, processor terms, storage regions/transfers, backups/log retention, account and inactivity retention, support handling.
- School pilot controller/processor responsibilities and what teachers actually receive; source eligibility rules do not prove sharing.

## Verified source evidence

- `js/ui/views/auth.js`: name/email/password and optional Google OAuth. `docs/supabase-setup.md`: provider configuration, not verified receiving support inbox.
- `js/data/adapters/supabase-adapter.js` and `supabase/migrations/20261116180000_user_progress.sql`: own-user account progress JSON.
- `supabase/migrations/20261122120000_ink_responses.sql`: handwriting records and conflicts; browser owner-scoped IndexedDB and guest device-only behavior in `docs/AGENT_HANDOFF.md`.
- `supabase/migrations/20261122180000_flashcards.sql`: user-owned content/review records.
- `supabase/migrations/20261127170000_exam_board_waitlist.sql`: unauthenticated email/board/optional subject/level/source/time; account deletion does not establish removal from this separate list.
- `js/ui/views/account.js`: study backup export/import and deletion. `supabase/functions/delete-account/index.ts`: authenticated auth-user deletion, cascading relations. Do not describe the study export as a complete provider-wide subject access response.
- No app advertising or third-party web-analytics SDK found. This does not prove Cloudflare's analytics/log settings.

## Lane 3 integration contract

Do not edit the waitlist/student views from this branch. After contact verification, `js/config/public-contact.js` will expose `reportContactHref({subjectId,paperId,questionId})`, returning a user-initiated `mailto:` href or null when no verified inbox is configured. Only identifier strings matching the narrow allowlist enter the email. Extra properties such as email, user ID, answers, notes, name, marks and arbitrary URLs are ignored. Do not silently fall back to a guessed recipient. Set `SUPPORT_EMAIL` only once receipt is documented.

Add below the waitlist email/submit fields: “We store your email and board choice to tell you when that board is added. Read [Your privacy](/privacy/) for details and how to ask for removal.” The removal route must be verified first. Student question-report controls should use the helper only when it returns a real href, and should explain that the student's email app opens; it does not automatically send a report.

## Final release steps

1. Fill and verify the facts above, remove all “Release blocker” and “Review draft” copy and agree the actual terms. Recheck against the current deployed behavior.
2. Add the same footer links in `tools/public/build.mjs`'s shared static footer, regenerate with `node tools/public/build.mjs`, and add the final notices to sitemap if indexable. Do not hand-edit generated browse pages.
3. Integrate the agreed waitlist notice in lane 3. Auth and password reset notices are already placed in this draft.
4. Verify direct public pages/footers from landing, papers, subjects, Practice and auth without login; keyboard/phone behavior; noindex removed only from final public notices; controlled inbox receipt and a question report containing no private study data.
5. Lane 1 serial merge, Workers success and exact production SHA; verify pages/headers/links at that SHA. No claims of production or legal completion until observed.

Reference read: ICO child-directed privacy guidance, https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/children-and-the-uk-gdpr-old/how-does-the-right-to-be-informed-apply-to-children/ . The draft uses a short summary and expandable details, and preserves the open operational questions.
