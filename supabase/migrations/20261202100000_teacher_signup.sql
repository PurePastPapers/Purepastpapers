-- Teacher sign-up: a signed-in account asks to become a teacher at a partner school, and a
-- site owner (public.site_owners) approves or declines. Approval adds the account to
-- ppp_teacher_private.staff. Only partner schools can ask; everyone else gets the preview.
-- The school email counts as checked when it is the account's own confirmed log-in email.

create table ppp_teacher_private.partner_schools (
  id text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
  name text not null check (char_length(name) between 1 and 120),
  domain text not null unique check (domain ~ '^[a-z0-9.-]+\.[a-z]{2,}$')
);
insert into ppp_teacher_private.partner_schools(id, name, domain) values ('reach', 'Reach Free School', 'reachfree.co.uk');

create table ppp_teacher_private.applications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  full_name text not null check (char_length(full_name) between 1 and 80),
  school_id text not null references ppp_teacher_private.partner_schools(id),
  school_email text not null check (char_length(school_email) between 3 and 254),
  teaching jsonb not null check (jsonb_typeof(teaching) = 'array' and jsonb_array_length(teaching) between 1 and 3),
  email_checked boolean not null default false,
  status text not null default 'pending' check (status in ('pending', 'approved', 'declined', 'withdrawn')),
  decline_reason text check (char_length(decline_reason) <= 300),
  decided_by uuid references auth.users(id) on delete set null,
  decided_at timestamptz,
  created_at timestamptz not null default now()
);
create unique index applications_one_pending on ppp_teacher_private.applications (user_id) where status = 'pending';
create index applications_status on ppp_teacher_private.applications (status, created_at desc);
alter table ppp_teacher_private.partner_schools enable row level security;
alter table ppp_teacher_private.applications enable row level security;
revoke all on ppp_teacher_private.partner_schools, ppp_teacher_private.applications from public, anon, authenticated;

create function ppp_teacher_private.account_name(p_user uuid) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce((select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'), 100), ''),
    nullif(left(btrim(u.raw_user_meta_data->>'name'), 100), '')) from auth.users u where u.id = p_user), 'Someone')
$$;

-- Sends a bell notification when the notifications feature is installed; otherwise does nothing.
create function ppp_teacher_private.notify(p_user uuid, p_kind text, p_data jsonb, p_dedupe text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if to_regprocedure('ppp_notify_private.push(uuid,text,jsonb,text,boolean)') is not null then
    execute 'select ppp_notify_private.push($1, $2, $3, $4, false)' using p_user, p_kind, p_data, p_dedupe;
  end if;
end $$;

create function ppp_teacher_private.application_json(a ppp_teacher_private.applications) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', a.id, 'status', a.status, 'full_name', a.full_name, 'school_id', a.school_id,
    'school', (select name from ppp_teacher_private.partner_schools where id = a.school_id),
    'school_email', a.school_email, 'teaching', a.teaching, 'email_checked', a.email_checked,
    'decline_reason', a.decline_reason, 'decided_at', a.decided_at,
    'decided_by_name', case when a.decided_by is null then null else ppp_teacher_private.account_name(a.decided_by) end,
    'created_at', a.created_at)
$$;
revoke all on function ppp_teacher_private.account_name(uuid), ppp_teacher_private.notify(uuid, text, jsonb, text),
  ppp_teacher_private.application_json(ppp_teacher_private.applications) from public, anon, authenticated;

-- The caller's latest request (not withdrawn), or null.
create function public.teacher_application_status() returns jsonb
language sql stable security definer set search_path = '' as $$
  select ppp_teacher_private.application_json(a) from ppp_teacher_private.applications a
  where a.user_id = auth.uid() and a.status <> 'withdrawn' order by a.created_at desc limit 1
$$;

create function public.teacher_apply(p_details jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
  v_school ppp_teacher_private.partner_schools%rowtype;
  v_name text := btrim(p_details->>'full_name');
  v_email text := lower(btrim(p_details->>'school_email'));
  v_teaching jsonb := '[]'::jsonb;
  v_item jsonb;
  v_checked boolean;
  v_row ppp_teacher_private.applications%rowtype;
begin
  if v_user is null then raise sqlstate 'PT401' using message = 'Sign in first'; end if;
  if exists (select 1 from ppp_teacher_private.staff where user_id = v_user) then raise sqlstate 'PT409' using message = 'You are already a teacher'; end if;
  if exists (select 1 from ppp_teacher_private.applications where user_id = v_user and status = 'pending') then
    raise sqlstate 'PT409' using message = 'You already have a request waiting'; end if;
  select * into v_school from ppp_teacher_private.partner_schools where id = p_details->>'school_id';
  if not found then raise sqlstate 'PT400' using message = 'That school is not a partner school'; end if;
  if v_name is null or char_length(v_name) not between 1 and 80 then raise sqlstate 'PT400' using message = 'Add your name'; end if;
  if v_email is null or v_email !~ ('^[^@[:space:]]+@' || replace(v_school.domain, '.', '[.]') || '$') then
    raise sqlstate 'PT400' using message = 'Use your school email address'; end if;
  if jsonb_typeof(p_details->'teaching') <> 'array' then raise sqlstate 'PT400' using message = 'Tick a level you teach'; end if;
  for v_item in select value from jsonb_array_elements(p_details->'teaching') loop
    if v_item->>'level' not in ('GCSE', 'A-level', 'Level 3 vocational') or v_teaching @> jsonb_build_array(jsonb_build_object('level', v_item->>'level')) then
      raise sqlstate 'PT400' using message = 'Invalid level'; end if;
    v_teaching := v_teaching || jsonb_build_array(jsonb_build_object('level', v_item->>'level', 'subjects', left(coalesce(btrim(v_item->>'subjects'), ''), 200)));
  end loop;
  if jsonb_array_length(v_teaching) = 0 then raise sqlstate 'PT400' using message = 'Tick a level you teach'; end if;
  select lower(u.email) = v_email and u.email_confirmed_at is not null into v_checked from auth.users u where u.id = v_user;
  if not coalesce(v_checked, false) then raise sqlstate 'PT403' using message = 'Log in with your school email account to ask'; end if;
  insert into ppp_teacher_private.applications(user_id, full_name, school_id, school_email, teaching, email_checked)
    values (v_user, v_name, v_school.id, v_email, v_teaching, true) returning * into v_row;
  perform ppp_teacher_private.notify(o.user_id, 'teacher_request',
      jsonb_build_object('applicant_id', v_user, 'applicant_name', v_name, 'school', v_school.name), 'treq:' || v_row.id)
    from public.site_owners o;
  return ppp_teacher_private.application_json(v_row);
end $$;

create function public.teacher_withdraw_application() returns void
language sql security definer set search_path = '' as $$
  update ppp_teacher_private.applications set status = 'withdrawn' where user_id = auth.uid() and status = 'pending'
$$;

-- Site owners only: waiting requests plus the last 30 days of decisions.
create function public.owner_teacher_requests() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if auth.uid() is null or not exists (select 1 from public.site_owners where user_id = auth.uid()) then
    raise sqlstate 'PT403' using message = 'Not available'; end if;
  return coalesce((select jsonb_agg(ppp_teacher_private.application_json(a) || jsonb_build_object(
      'account_name', ppp_teacher_private.account_name(a.user_id),
      'account_created_at', (select created_at from auth.users where id = a.user_id),
      'same_school', nullif((select count(*) from ppp_teacher_private.applications b join ppp_teacher_private.staff s on s.user_id = b.user_id
        where b.school_id = a.school_id and b.status = 'approved' and b.user_id <> a.user_id), 0))
    order by a.status <> 'pending', coalesce(a.decided_at, a.created_at) desc)
    from ppp_teacher_private.applications a
    where a.status = 'pending' or (a.status in ('approved', 'declined') and a.decided_at > now() - interval '30 days')), '[]'::jsonb);
end $$;

create function public.owner_decide_teacher_request(p_id uuid, p_decision text, p_reason text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_row ppp_teacher_private.applications%rowtype; v_reason text := nullif(left(btrim(coalesce(p_reason, '')), 300), '');
begin
  if auth.uid() is null or not exists (select 1 from public.site_owners where user_id = auth.uid()) then
    raise sqlstate 'PT403' using message = 'Not available'; end if;
  if p_decision not in ('approved', 'declined') then raise sqlstate 'PT400' using message = 'Invalid decision'; end if;
  update ppp_teacher_private.applications set status = p_decision, decided_by = auth.uid(), decided_at = now(),
      decline_reason = case when p_decision = 'declined' then v_reason end
    where id = p_id and status = 'pending' returning * into v_row;
  if not found then raise sqlstate 'PT409' using message = 'That request has already been answered'; end if;
  if p_decision = 'approved' then
    insert into ppp_teacher_private.staff(user_id) values (v_row.user_id) on conflict do nothing;
  end if;
  perform ppp_teacher_private.notify(v_row.user_id, 'teacher_' || p_decision,
    case when v_reason is null or p_decision = 'approved' then '{}'::jsonb else jsonb_build_object('note', v_reason) end, 'tdec:' || v_row.id);
  return public.owner_teacher_requests();
end $$;

revoke all on function public.teacher_application_status(), public.teacher_apply(jsonb), public.teacher_withdraw_application(),
  public.owner_teacher_requests(), public.owner_decide_teacher_request(uuid, text, text) from public, anon;
grant execute on function public.teacher_application_status(), public.teacher_apply(jsonb), public.teacher_withdraw_application(),
  public.owner_teacher_requests(), public.owner_decide_teacher_request(uuid, text, text) to authenticated;
