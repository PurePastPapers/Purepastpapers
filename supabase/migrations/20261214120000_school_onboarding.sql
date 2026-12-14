-- New schools out of the box, and a school-run teacher pipeline (14 Dec 2026).
--
-- Two pipelines, kept apart:
--  * PurePastPapers (site owners) add a school and approve its FIRST senior leader. Site owners
--    are only notified about requests from schools that have no senior leader yet. They can
--    still see and answer any request, as an override.
--  * Each school's senior leaders (SLT) then run their own school: they approve or decline
--    teacher requests (slt_decide_teacher_request, 20261208180000), make teachers SLT or back,
--    and take teacher access away. Only for staff at their own school, never themselves, never
--    a site owner.
--
-- 1. partner_schools: the schools a teacher can ask to join (name and staff email domain), for
--    the sign-up form. Replaces the list that was hard-coded in js/ui/views/teacher-apply.js.
-- 2. owner_add_school: site owners add a school by name and staff email domain.
-- 3. teacher_apply: unchanged, except site owners only get the bell when the school has no SLT.
-- 4. owner_teacher_requests: each request says whether the school's SLT handle it, and the
--    applicant's account id so a school's first senior leader can be approved in one step.
-- 5. slt_set_staff_role and slt_remove_teacher for senior leaders.
-- Rollback: docs/school-onboarding-rollback.md.

-- 1. The school list for the sign-up form. Names and staff email domains only.
create function public.partner_schools() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', s.id, 'name', s.name, 'domain', s.domain)
    order by lower(s.name)), '[]'::jsonb)
  from ppp_teacher_private.schools s
$$;
revoke all on function public.partner_schools() from public;
grant execute on function public.partner_schools() to anon, authenticated;

-- 2. Site owners add a school. The id is made from the name. Personal email providers are
-- refused: anyone can make an address there, so it would prove nothing about working at a school.
create function public.owner_add_school(p_name text, p_domain text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_name text := btrim(coalesce(p_name, ''));
  v_domain text := regexp_replace(regexp_replace(lower(btrim(coalesce(p_domain, ''))), '^.*@', ''), '^www[.]', '');
  v_base text; v_id text; v_n integer := 1;
begin
  if not ppp_teacher_private.is_admin() then raise sqlstate 'PT403' using message = 'Not available'; end if;
  if char_length(v_name) not between 2 and 120 then raise sqlstate 'PT400' using message = 'Add the school’s name'; end if;
  if v_domain !~ '^[a-z0-9.-]+[.][a-z]{2,}$' or char_length(v_domain) > 120 then
    raise sqlstate 'PT400' using message = 'Add the staff email domain, e.g. school.org.uk'; end if;
  if v_domain ~ '^(gmail[.]com|googlemail[.]com|outlook[.](com|co[.]uk)|hotmail[.](com|co[.]uk)|live[.](com|co[.]uk)|msn[.]com|yahoo[.](com|co[.]uk)|ymail[.]com|icloud[.]com|me[.]com|mac[.]com|aol[.](com|co[.]uk)|proton[.]me|protonmail[.]com|gmx[.](com|co[.]uk)|mail[.]com|btinternet[.]com|sky[.]com|virginmedia[.]com|talktalk[.]net)$' then
    raise sqlstate 'PT400' using message = 'Use the school’s own email domain, not a personal email provider'; end if;
  if exists (select 1 from ppp_teacher_private.schools where domain = v_domain) then
    raise sqlstate 'PT409' using message = 'A school already uses that email domain'; end if;
  v_base := left(btrim(regexp_replace(lower(v_name), '[^a-z0-9]+', '-', 'g'), '-'), 34);
  if char_length(v_base) < 2 then v_base := 'school'; end if;
  v_id := v_base;
  while exists (select 1 from ppp_teacher_private.schools where id = v_id) loop
    v_n := v_n + 1; v_id := v_base || '-' || v_n;
  end loop;
  insert into ppp_teacher_private.schools(id, name, domain) values (v_id, v_name, v_domain);
  return public.partner_schools();
end $$;
revoke all on function public.owner_add_school(text, text) from public, anon;
grant execute on function public.owner_add_school(text, text) to authenticated;

-- Whether a school has a senior leader, not counting one account (the applicant).
create function ppp_teacher_private.school_has_slt(p_school text, p_except uuid default null) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from ppp_teacher_private.staff s
    where s.school_id = p_school and s.role = 'slt' and s.user_id is distinct from p_except)
$$;
revoke all on function ppp_teacher_private.school_has_slt(text, uuid) from public, anon, authenticated;

-- 3. teacher_apply, as in 20261203120000_schools.sql, except for who gets the bell.
create or replace function public.teacher_apply(p_details jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
  v_school ppp_teacher_private.schools%rowtype;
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
  select * into v_school from ppp_teacher_private.schools where id = p_details->>'school_id';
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
  -- Site owners approve a school's first senior leader. Once the school has one, its SLT get
  -- the bell instead (trigger applications_notify_slt).
  if not ppp_teacher_private.school_has_slt(v_school.id, v_user) then
    perform ppp_teacher_private.notify(o.user_id, 'teacher_request',
        jsonb_build_object('applicant_id', v_user, 'applicant_name', v_name, 'school', v_school.name), 'treq:' || v_row.id)
      from public.site_owners o;
  end if;
  return ppp_teacher_private.application_json(v_row);
end $$;

-- 4. Site owners' list: as before, plus whether the school's SLT handle the request.
create or replace function public.owner_teacher_requests() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if auth.uid() is null or not exists (select 1 from public.site_owners where user_id = auth.uid()) then
    raise sqlstate 'PT403' using message = 'Not available'; end if;
  return coalesce((select jsonb_agg(ppp_teacher_private.application_json(a) || jsonb_build_object(
      'user_id', a.user_id,
      'account_name', ppp_teacher_private.account_name(a.user_id),
      'account_created_at', (select created_at from auth.users where id = a.user_id),
      'school_has_slt', ppp_teacher_private.school_has_slt(a.school_id, a.user_id),
      'same_school', nullif((select count(*) from ppp_teacher_private.applications b join ppp_teacher_private.staff s on s.user_id = b.user_id
        where b.school_id = a.school_id and b.status = 'approved' and b.user_id <> a.user_id), 0))
    order by a.status <> 'pending', coalesce(a.decided_at, a.created_at) desc)
    from ppp_teacher_private.applications a
    where a.status = 'pending' or (a.status in ('approved', 'declined') and a.decided_at > now() - interval '30 days')), '[]'::jsonb);
end $$;

-- 5. Senior leaders manage staff at their own school. The target's school decides whose SLT may
-- act (slt_school_for_call refuses SLT of any other school; site owners may act anywhere).
create function ppp_teacher_private.slt_staff_target(p_user uuid) returns text
language plpgsql stable security definer set search_path = '' as $$
declare v_school text;
begin
  if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
  select s.school_id into v_school from ppp_teacher_private.staff s where s.user_id = p_user;
  if v_school is null then raise sqlstate 'PT404' using message = 'That account is not a teacher at your school'; end if;
  perform ppp_teacher_private.slt_school_for_call(v_school);
  if p_user = auth.uid() then raise sqlstate 'PT403' using message = 'You can’t change your own access'; end if;
  if exists (select 1 from public.site_owners where user_id = p_user) then
    raise sqlstate 'PT403' using message = 'PurePastPapers administrators can’t be changed here'; end if;
  return v_school;
end $$;
revoke all on function ppp_teacher_private.slt_staff_target(uuid) from public, anon, authenticated;

create function public.slt_set_staff_role(p_user uuid, p_role text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_staff_target(p_user);
begin
  if p_role is null or p_role not in ('teacher', 'slt') then raise sqlstate 'PT400' using message = 'Invalid role'; end if;
  update ppp_teacher_private.staff set role = p_role where user_id = p_user;
  return public.slt_school_staff(v_school);
end $$;

create function public.slt_remove_teacher(p_user uuid, p_note text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_staff_target(p_user);
  v_note text := nullif(left(btrim(coalesce(p_note, '')), 300), ''); v_id uuid;
begin
  -- Same as owner_remove_teacher (20261202190000): classes and homework are kept but closed.
  delete from ppp_teacher_private.staff where user_id = p_user;
  update ppp_teacher_private.applications set status = 'withdrawn' where user_id = p_user and status in ('approved', 'pending');
  insert into ppp_teacher_private.removals(user_id, removed_by, note) values (p_user, auth.uid(), v_note) returning id into v_id;
  perform ppp_teacher_private.notify(p_user, 'teacher_removed',
    case when v_note is null then '{}'::jsonb else jsonb_build_object('note', v_note) end, 'trem:' || v_id);
  return public.slt_school_staff(v_school);
end $$;

revoke all on function public.slt_set_staff_role(uuid, text), public.slt_remove_teacher(uuid, text) from public, anon;
grant execute on function public.slt_set_staff_role(uuid, text), public.slt_remove_teacher(uuid, text) to authenticated;
