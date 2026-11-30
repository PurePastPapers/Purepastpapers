-- Record of each account agreeing to a version of the privacy policy (/privacy/).
-- The site asks for agreement at sign-up, before "Continue with Google", and again at sign-in
-- whenever the account has not agreed to the current version (js/config/privacy.config.js).
-- Rows are append-only from the browser: a student can read and add their own, never change
-- or remove them. Deleting the account removes its rows.
create table public.privacy_acceptances (
  user_id uuid not null references auth.users (id) on delete cascade,
  policy_version text not null check (length(policy_version) between 1 and 40),
  -- The student confirmed they are 13 or over, or that a parent or carer agreed with them.
  age_confirmed boolean not null default false,
  -- Where the agreement was given: the sign-up form, the Google button, or the sign-in prompt.
  method text not null check (method in ('signup', 'google', 'prompt')),
  accepted_at timestamptz not null default now(),
  primary key (user_id, policy_version)
);

alter table public.privacy_acceptances enable row level security;

revoke all on table public.privacy_acceptances from public, anon, authenticated;
grant select, insert on table public.privacy_acceptances to authenticated;

create policy "Users can read their own privacy agreements"
  on public.privacy_acceptances
  for select
  to authenticated
  using ((select auth.uid()) = user_id);

create policy "Users can record their own privacy agreement"
  on public.privacy_acceptances
  for insert
  to authenticated
  with check ((select auth.uid()) = user_id and age_confirmed and accepted_at > now() - interval '5 minutes');
