create function ppp_ai_private.marking_identity(p_user uuid, verified_email text)
returns boolean language sql stable security definer set search_path = '' as $$
  select verified_email ~ '^[^@[:space:]]+@reachfree[.]co[.]uk$'
      or exists (select 1 from public.site_owners where user_id = p_user)
      or exists (select 1 from ppp_teacher_private.staff where user_id = p_user)
$$;
revoke all on function ppp_ai_private.marking_identity(uuid,text) from public, anon, authenticated, service_role;

create or replace function public.ai_marking_can_access(
  p_user_id uuid, p_email text, p_session_id uuid
) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.role() is not distinct from 'service_role' and exists (
    select 1
    from auth.users u
    join auth.sessions s on s.user_id = u.id and s.id = p_session_id
    where u.id = p_user_id
      and lower(btrim(u.email)) = lower(btrim(p_email))
      and u.email_confirmed_at is not null
      and coalesce((to_jsonb(u)->>'is_anonymous')::boolean, false) = false
      and nullif(to_jsonb(u)->>'deleted_at', '') is null
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
      and (s.not_after is null or s.not_after > statement_timestamp())
      and coalesce(to_jsonb(u)->>'email_change', '') = ''
      and ppp_ai_private.marking_identity(u.id, lower(btrim(u.email)))
  )
$$;
revoke all on function public.ai_marking_can_access(uuid,text,uuid) from public, anon, authenticated;
grant execute on function public.ai_marking_can_access(uuid,text,uuid) to service_role;

create or replace function public.ai_marking_tester_enabled(p_user_id uuid, p_email text)
returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(auth.role() = 'service_role', false)
    and exists (select 1 from ppp_ai_private.pilot_control c where c.singleton and c.enabled)
    and exists (
      select 1
      from auth.users u
      where u.id = p_user_id and u.email_confirmed_at is not null
        and lower(btrim(u.email)) = lower(btrim(p_email))
        and ppp_ai_private.marking_identity(u.id, lower(btrim(u.email)))
    );
$$;
revoke all on function public.ai_marking_tester_enabled(uuid, text) from public, anon, authenticated;
grant execute on function public.ai_marking_tester_enabled(uuid, text) to service_role;
