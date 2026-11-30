create table ppp_ai_private.pilot_control (
  singleton boolean primary key default true check (singleton),
  enabled boolean not null default false
);
create table ppp_ai_private.pilot_tester (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text not null check (email = lower(btrim(email)))
);
insert into ppp_ai_private.pilot_control (enabled) values (false);
alter table ppp_ai_private.pilot_control enable row level security;
alter table ppp_ai_private.pilot_tester enable row level security;
revoke all on ppp_ai_private.pilot_control, ppp_ai_private.pilot_tester from public, anon, authenticated, service_role;

create function public.ai_marking_tester_enabled(p_user_id uuid, p_email text)
returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(auth.role() = 'service_role', false) and exists (
    select 1
    from ppp_ai_private.pilot_control c
    cross join ppp_ai_private.pilot_tester t
    where c.singleton and c.enabled and t.user_id = p_user_id and t.email = p_email
  );
$$;
revoke all on function public.ai_marking_tester_enabled(uuid, text) from public, anon, authenticated;
grant execute on function public.ai_marking_tester_enabled(uuid, text) to service_role;
