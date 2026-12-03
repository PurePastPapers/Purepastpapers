-- Schools step 2 (founders approved 2026-12-03): keep schools apart.
--
-- A teacher only works with classes at their own school. Site owners work across schools.
-- Almost every teacher function (classes, pupils, groups, homework, review, Data Hub,
-- pupil progress) already asks ppp_teacher_private.is_teacher(class), so the school rule
-- goes there once. The places that do not use it are covered separately:
--   * joining a class (every route adds a members row, so a trigger on members checks it),
--   * co-teacher invites (sent, listed and accepted),
--   * class creation (the class already takes its creator's school, from step 1).
-- A pupil belongs to one school. Joining a class at another school is refused with a
-- message the join page shows. Moving a pupil between schools is an operator task
-- (docs/teacher-phase1-admin.md). Rollback: docs/schools-step2-rollback.md.

-- True for a site owner, or when the class is at the caller's school. Two school-less
-- records (a hand-added teacher and the classes they made) also match each other.
create function ppp_teacher_private.same_school(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and (
    exists (select 1 from public.site_owners o where o.user_id = auth.uid())
    or exists (select 1 from ppp_teacher_private.classes c join ppp_teacher_private.staff s on s.user_id = auth.uid()
               where c.id = p_class and c.school_id is not distinct from s.school_id))
$$;
revoke all on function ppp_teacher_private.same_school(uuid) from public, anon, authenticated;

-- The shared gate: a current teacher of this class, at the class's school.
create or replace function ppp_teacher_private.is_teacher(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1 from ppp_teacher_private.class_teachers t join ppp_teacher_private.staff s on s.user_id = t.teacher_id
    where t.class_id = p_class and t.teacher_id = auth.uid())
  and ppp_teacher_private.same_school(p_class)
$$;

-- Joining a class: every route (join code, sign-up with a code, operator inserts) adds a
-- members row. Pupils are linked to the class's school on their first join and refused at
-- any other school. Staff may only join their own school's classes. Site owners may join any.
create or replace function ppp_teacher_private.member_school() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_school text; v_staff_school text; v_is_staff boolean; v_pupil_school text;
begin
  if exists (select 1 from public.site_owners o where o.user_id = new.student_id) then return new; end if;
  select c.school_id into v_school from ppp_teacher_private.classes c where c.id = new.class_id;
  select true, s.school_id into v_is_staff, v_staff_school from ppp_teacher_private.staff s where s.user_id = new.student_id;
  if coalesce(v_is_staff, false) then
    if v_staff_school is distinct from v_school then
      raise sqlstate 'PT409' using message = 'This class is at a different school from yours'; end if;
    return new;
  end if;
  if v_school is null then return new; end if;
  insert into ppp_teacher_private.school_pupils(user_id, school_id, joined_via)
    values (new.student_id, v_school, 'class') on conflict do nothing;
  select p.school_id into v_pupil_school from ppp_teacher_private.school_pupils p where p.user_id = new.student_id;
  if v_pupil_school is distinct from v_school then
    raise sqlstate 'PT409' using message = 'This class is at a different school from yours'; end if;
  return new;
end $$;

-- Co-teachers. Refuse an invite to someone who already teaches at another school; for
-- someone not yet a teacher, the check happens when they accept.
create or replace function public.teacher_add_teacher(p_class_id uuid, p_email text) returns void
language plpgsql security definer set search_path = '' as $$
declare e text := lower(btrim(p_email));
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if e is null or char_length(e) not between 3 and 320 or e not like '%_@_%' then raise sqlstate 'PT400' using message = 'Enter an email address'; end if;
 if exists (select 1 from ppp_teacher_private.class_teachers t join auth.users u on u.id = t.teacher_id where t.class_id = p_class_id and lower(u.email) = e) then
   raise sqlstate 'PT409' using message = 'They already teach this class'; end if;
 if exists (select 1 from auth.users u join ppp_teacher_private.staff s on s.user_id = u.id
            where lower(u.email) = e
              and s.school_id is distinct from (select c.school_id from ppp_teacher_private.classes c where c.id = p_class_id)
              and not exists (select 1 from public.site_owners o where o.user_id = u.id)) then
   raise sqlstate 'PT409' using message = 'They teach at a different school'; end if;
 if (select count(*) from ppp_teacher_private.class_teacher_invites where class_id = p_class_id) >= 20 then
   raise sqlstate 'PT400' using message = 'Too many invites waiting. Cancel some first.'; end if;
 insert into ppp_teacher_private.class_teacher_invites(class_id, email, invited_by) values (p_class_id, e, auth.uid())
 on conflict (class_id, email) do update set invited_by = excluded.invited_by, invited_at = now();
end $$;

create or replace function public.teacher_answer_invite(p_class_id uuid, p_accept boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare e text;
begin
 if p_accept is null or auth.uid() is null or not exists (select 1 from ppp_teacher_private.staff where user_id = auth.uid()) then
   raise sqlstate 'PT403' using message = 'Not available'; end if;
 select lower(email) into e from auth.users where id = auth.uid();
 delete from ppp_teacher_private.class_teacher_invites where class_id = p_class_id and email = e;
 if not found then raise sqlstate 'PT404' using message = 'Invite unavailable'; end if;
 if p_accept then
   if not ppp_teacher_private.same_school(p_class_id) then
     raise sqlstate 'PT409' using message = 'This class is at a different school from yours'; end if;
   -- A teacher stops being a pupil of a class they now teach.
   delete from ppp_teacher_private.members where class_id = p_class_id and student_id = auth.uid();
   insert into ppp_teacher_private.class_teachers(class_id, teacher_id, role) values (p_class_id, auth.uid(), 'teacher') on conflict do nothing;
 end if;
end $$;

-- A teacher only sees invites to their own school's classes.
create or replace function public.teacher_invites() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(jsonb_build_object('class_id', c.id, 'class_name', c.name, 'subject_id', to_jsonb(c)->>'subject_id',
   'invited_by', ppp_teacher_private.teacher_name(c.teacher_id), 'invited_at', i.invited_at,
   'pupils', (select count(*) from ppp_teacher_private.members m where m.class_id = c.id),
   'homework', (select count(*) from ppp_homework_private.homework h where h.class_id = c.id)
             + (select count(*) from ppp_homework_private.personalised h where h.class_id = c.id)) order by i.invited_at), '[]'::jsonb)
 from ppp_teacher_private.class_teacher_invites i
 join ppp_teacher_private.classes c on c.id = i.class_id
 join auth.users me on me.id = auth.uid() and lower(me.email) = i.email
 where exists (select 1 from ppp_teacher_private.staff where user_id = auth.uid())
   and not exists (select 1 from ppp_teacher_private.class_teachers t where t.class_id = c.id and t.teacher_id = auth.uid())
   and ppp_teacher_private.same_school(c.id)
$$;
