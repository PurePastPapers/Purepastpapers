-- Early access to features that are still being tried out, such as the "100%" page
-- (js/ui/views/complete.js). One row per account and feature. An administrator adds or
-- removes rows in the SQL editor; nobody edits the list from the browser. The browser can
-- only ask "is this feature switched on for me?", and only about the signed-in account.
-- Turning a feature on for everyone is a feature flag in js/config/phases.js, not this list.

create schema if not exists ppp_preview_private;
revoke all on schema ppp_preview_private from public, anon, authenticated;

create table ppp_preview_private.member (
  user_id uuid not null references auth.users (id) on delete cascade,
  feature text not null check (feature ~ '^[a-z][a-z0-9_]{1,39}$'),
  added_at timestamptz not null default now(),
  primary key (user_id, feature)
);
alter table ppp_preview_private.member enable row level security;
revoke all on table ppp_preview_private.member from public, anon, authenticated, service_role;

create function public.preview_feature_enabled(p_feature text)
returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1
    from ppp_preview_private.member m
    join auth.users u on u.id = m.user_id
    where m.user_id = auth.uid()
      and m.feature = p_feature
      and u.email_confirmed_at is not null
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
  )
$$;
revoke all on function public.preview_feature_enabled(text) from public, anon, authenticated;
grant execute on function public.preview_feature_enabled(text) to authenticated;
