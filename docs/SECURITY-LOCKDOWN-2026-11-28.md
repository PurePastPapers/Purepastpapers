# Security lockdown verification (2026-11-28)

The production lockdown migration applied successfully. The repository migration file is `supabase/migrations/20261128191434_lockdown_import_staging.sql`; Supabase records it remotely as version `20261128191520` with name `lockdown_import_staging`.

## Metadata recheck

- `_ppp_pol_map`, `_ppp_pol_keyed`, and `_ppp_pol_stage` all have RLS enabled.
- Anonymous and authenticated roles have no table or column privileges on those tables. Their ACLs contain only `postgres` and `service_role`; `service_role` retains SELECT, INSERT, UPDATE, and DELETE.
- The four trigger helpers (`flashcard_create_state`, `flashcard_catalogue_immutable_item`, `flashcard_catalogue_immutable_material`, and `flashcard_catalogue_immutable_version`) are not executable by anon or authenticated. `service_role` retains EXECUTE.
- `join_exam_board_waitlist` remains callable by anon and authenticated, as intended.
- The security advisor reports no remaining `rls_disabled_in_public` finding. It reports an informational `rls_enabled_no_policy` for the three locked tables because they are inaccessible to API roles. The remaining anonymous SECURITY DEFINER warning is the waitlist RPC.

## Rollback-only smoke test

`supabase/tests/security_lockdown.sql` was executed successfully with synthetic `.invalid` accounts and rows inside a transaction that ended in `ROLLBACK`. It verified that the card state trigger still fires after EXECUTE revocation, published catalogue material/version/item updates remain blocked, and `user_progress` remains owner-isolated. A follow-up query confirmed zero fixture users, progress rows, cards, or catalogue rows remained.

No real user row contents were queried during the review. The smoke test is not a substitute for the full application test suite.
