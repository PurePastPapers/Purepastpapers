-- Keep the operator kill switch. Eligibility is checked against the live Supabase
-- session by ai_marking_can_access before the Edge Function reaches this RPC.
create or replace function public.ai_marking_tester_enabled(p_user_id uuid, p_email text)
returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(auth.role() = 'service_role', false)
    and exists (select 1 from ppp_ai_private.pilot_control c where c.singleton and c.enabled)
    and exists (
      select 1
      from auth.users u
      where u.id = p_user_id and u.email_confirmed_at is not null
        and lower(btrim(u.email)) = p_email
        and (
          p_email ~ '^[^@[:space:]]+@reachfree[.]co[.]uk$'
          or exists (
            select 1 from ppp_ai_private.developer_binding b
            where b.user_id = u.id and b.email = p_email
          )
        )
    );
$$;
revoke all on function public.ai_marking_tester_enabled(uuid, text) from public, anon, authenticated;
grant execute on function public.ai_marking_tester_enabled(uuid, text) to service_role;
