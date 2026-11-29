-- Extra accounts for the private study summary, alongside the original single owner.
--
-- The original binding (ppp_study_private.owner_binding, one row) is not changed. This adds
-- a separate list, ppp_study_private.extra_owner, managed only by an administrator in the
-- SQL editor, and lets ppp_study_private.allowed() accept an account from either place
-- with exactly the same checks: confirmed, unbanned, a live session, and an email that
-- still matches the stored fingerprint. Every listed account still reads only its own
-- progress: the summary RPC runs as the caller, so the existing row-level security applies.
-- Accounts on neither list are refused as before.

create table ppp_study_private.extra_owner (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email_salt uuid not null,
  email_fingerprint bytea not null check (octet_length(email_fingerprint) = 32),
  added_at timestamptz not null default now()
);
alter table ppp_study_private.extra_owner enable row level security;
revoke all on ppp_study_private.extra_owner from public, anon, authenticated;

create or replace function ppp_study_private.allowed() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (
    select 1
    from (
      select user_id, email_salt, email_fingerprint from ppp_study_private.owner_binding
      union all
      select user_id, email_salt, email_fingerprint from ppp_study_private.extra_owner
    ) b
    join auth.users u on u.id = b.user_id
    join auth.sessions s on s.user_id = u.id
    where u.id = auth.uid()
      and s.id::text = auth.jwt()->>'session_id'
      and auth.jwt()->>'aud' = 'authenticated'
      and case when auth.jwt()->>'exp' ~ '^[0-9]{1,12}$'
        then (auth.jwt()->>'exp')::bigint > extract(epoch from statement_timestamp())
        else false end
      and (s.not_after is null or s.not_after > statement_timestamp())
      and u.email_confirmed_at is not null
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
      and b.email_fingerprint = sha256(convert_to(b.email_salt::text || ':' || lower(u.email), 'UTF8'))
  )
$$;
revoke all on function ppp_study_private.allowed() from public, anon, authenticated;
grant execute on function ppp_study_private.allowed() to authenticated;
