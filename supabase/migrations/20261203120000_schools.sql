-- Schools, step 1 (founders approved 2026-12-03): one record per school, and every
-- teacher, class and class pupil belongs to one. Staff get a role: 'teacher' or 'slt'
-- (senior leadership, one level above teachers). Only site owners make someone SLT.
--
-- This step adds structure only. No existing check changes, so nothing a teacher or pupil
-- sees changes. Later steps add same-school checks and SLT exam-board choices.
-- Everything already in the database belongs to Reach Free School, the only school so far.
-- Rollback: docs/schools-step1-rollback.md.

-- 1. partner_schools becomes the schools table. The applications foreign key follows the rename.
alter table ppp_teacher_private.partner_schools rename to schools;

-- 2. Staff belong to a school and have a role. A site owner may have no school.
alter table ppp_teacher_private.staff
  add column school_id text references ppp_teacher_private.schools(id),
  add column role text not null default 'teacher' check (role in ('teacher', 'slt')),
  add constraint staff_slt_has_school check (role <> 'slt' or school_id is not null);
create index staff_by_school on ppp_teacher_private.staff(school_id);

update ppp_teacher_private.staff s set school_id = coalesce(
  (select a.school_id from ppp_teacher_private.applications a
    where a.user_id = s.user_id and a.status = 'approved' order by a.decided_at desc nulls last limit 1),
  'reach');

-- A new teacher's school comes from their approved request. Owners and hand-added staff
-- without one stay school-less until an operator sets it.
create function ppp_teacher_private.staff_school_from_request() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if new.school_id is null then
    select a.school_id into new.school_id from ppp_teacher_private.applications a
      where a.user_id = new.user_id and a.status = 'approved' order by a.decided_at desc nulls last limit 1;
  end if;
  return new;
end $$;
revoke all on function ppp_teacher_private.staff_school_from_request() from public, anon, authenticated;
create trigger staff_school_from_request before insert on ppp_teacher_private.staff
  for each row execute function ppp_teacher_private.staff_school_from_request();

-- 3. Classes belong to their creator's school.
alter table ppp_teacher_private.classes add column school_id text references ppp_teacher_private.schools(id);
create index classes_by_school on ppp_teacher_private.classes(school_id);
update ppp_teacher_private.classes set school_id = 'reach';

create function ppp_teacher_private.class_school_from_teacher() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if new.school_id is null then
    select s.school_id into new.school_id from ppp_teacher_private.staff s where s.user_id = new.teacher_id;
  end if;
  return new;
end $$;
revoke all on function ppp_teacher_private.class_school_from_teacher() from public, anon, authenticated;
create trigger class_school_from_teacher before insert on ppp_teacher_private.classes
  for each row execute function ppp_teacher_private.class_school_from_teacher();

-- 4. Pupils belong to at most one school (primary key on user_id). Joining a school's class
-- links them. In this step a pupil already linked elsewhere is left as they are; the
-- same-school step will refuse the join instead.
create table ppp_teacher_private.school_pupils (
  user_id uuid primary key references auth.users(id) on delete cascade,
  school_id text not null references ppp_teacher_private.schools(id),
  joined_via text not null check (joined_via in ('class', 'email', 'admin')),
  joined_at timestamptz not null default now()
);
create index school_pupils_by_school on ppp_teacher_private.school_pupils(school_id);
alter table ppp_teacher_private.school_pupils enable row level security;
revoke all on ppp_teacher_private.school_pupils from public, anon, authenticated;

insert into ppp_teacher_private.school_pupils(user_id, school_id, joined_via, joined_at)
  select distinct on (m.student_id) m.student_id, c.school_id, 'class', m.joined_at
  from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
  where c.school_id is not null
    and not exists (select 1 from ppp_teacher_private.staff s where s.user_id = m.student_id)
  order by m.student_id, m.joined_at
on conflict do nothing;

create function ppp_teacher_private.member_school() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from ppp_teacher_private.staff s where s.user_id = new.student_id) then
    insert into ppp_teacher_private.school_pupils(user_id, school_id, joined_via)
      select new.student_id, c.school_id, 'class' from ppp_teacher_private.classes c
      where c.id = new.class_id and c.school_id is not null
    on conflict do nothing;
  end if;
  return new;
end $$;
revoke all on function ppp_teacher_private.member_school() from public, anon, authenticated;
create trigger member_school after insert on ppp_teacher_private.members
  for each row execute function ppp_teacher_private.member_school();

-- 5. Private helpers for later steps. Not callable from the browser.
create function ppp_teacher_private.my_school() returns text
language sql stable security definer set search_path = '' as $$
  select s.school_id from ppp_teacher_private.staff s where s.user_id = auth.uid()
$$;
create function ppp_teacher_private.is_slt() returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists
    (select 1 from ppp_teacher_private.staff s where s.user_id = auth.uid() and s.role = 'slt')
$$;
revoke all on function ppp_teacher_private.my_school(), ppp_teacher_private.is_slt() from public, anon, authenticated;

-- 6. Functions that named partner_schools, now reading schools. Bodies are otherwise unchanged,
-- except that owner_teachers (site owners only) also reports each teacher's role and school.
create or replace function ppp_teacher_private.application_json(a ppp_teacher_private.applications) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', a.id, 'status', a.status, 'full_name', a.full_name, 'school_id', a.school_id,
    'school', (select name from ppp_teacher_private.schools where id = a.school_id),
    'school_email', a.school_email, 'teaching', a.teaching, 'email_checked', a.email_checked,
    'decline_reason', a.decline_reason, 'decided_at', a.decided_at,
    'decided_by_name', case when a.decided_by is null then null else ppp_teacher_private.account_name(a.decided_by) end,
    'created_at', a.created_at)
$$;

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
  perform ppp_teacher_private.notify(o.user_id, 'teacher_request',
      jsonb_build_object('applicant_id', v_user, 'applicant_name', v_name, 'school', v_school.name), 'treq:' || v_row.id)
    from public.site_owners o;
  return ppp_teacher_private.application_json(v_row);
end $$;


create or replace function public.owner_teachers() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not ppp_teacher_private.is_admin() then raise sqlstate 'PT403' using message = 'Not available'; end if;
  return jsonb_build_object(
    'teachers', coalesce((select jsonb_agg(t order by (t->>'is_admin')::boolean desc, t->>'name') from (
      select jsonb_build_object('user_id', s.user_id,
        'name', coalesce(a.full_name, ppp_teacher_private.account_name(s.user_id)),
        'email', u.email,
        'school_id', s.school_id,
        'school', (select name from ppp_teacher_private.schools where id = s.school_id),
        'role', s.role,
        'approved_at', a.decided_at,
        'classes', (select count(*) from ppp_teacher_private.class_teachers ct where ct.teacher_id = s.user_id),
        'is_admin', exists (select 1 from public.site_owners o where o.user_id = s.user_id),
        'is_me', s.user_id = auth.uid()) as t
      from ppp_teacher_private.staff s join auth.users u on u.id = s.user_id
      left join lateral (select * from ppp_teacher_private.applications x where x.user_id = s.user_id and x.status = 'approved'
        order by x.decided_at desc limit 1) a on true) q), '[]'::jsonb),
    'removed', coalesce((select jsonb_agg(jsonb_build_object('user_id', r.user_id,
        'name', ppp_teacher_private.account_name(r.user_id), 'note', r.note, 'removed_at', r.removed_at,
        'removed_by_name', case when r.removed_by is null then null else ppp_teacher_private.account_name(r.removed_by) end)
        order by r.removed_at desc)
      from ppp_teacher_private.removals r where r.removed_at > now() - interval '30 days'), '[]'::jsonb));
end $$;

-- 7. Site owners make a teacher SLT, or back to teacher. Only staff with a school can be SLT.
create function public.owner_set_staff_role(p_user uuid, p_role text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_school text;
begin
  if not ppp_teacher_private.is_admin() then raise sqlstate 'PT403' using message = 'Not available'; end if;
  if p_role is null or p_role not in ('teacher', 'slt') then raise sqlstate 'PT400' using message = 'Invalid role'; end if;
  select school_id into v_school from ppp_teacher_private.staff where user_id = p_user;
  if not found then raise sqlstate 'PT404' using message = 'That account is not a teacher'; end if;
  if p_role = 'slt' and v_school is null then raise sqlstate 'PT409' using message = 'Give this teacher a school first'; end if;
  update ppp_teacher_private.staff set role = p_role where user_id = p_user;
  return public.owner_teachers();
end $$;
revoke all on function public.owner_set_staff_role(uuid, text) from public, anon;
grant execute on function public.owner_set_staff_role(uuid, text) to authenticated;
