-- Administrator accounts (William, 2 Dec): every site owner (public.site_owners) is an
-- administrator. An administrator has every teacher feature and every pupil feature, and
-- can join their own class as a pupil to try it out.

-- Owners are always staff: existing owners now, and any owner added later.
insert into ppp_teacher_private.staff(user_id)
  select user_id from public.site_owners on conflict do nothing;

create function ppp_teacher_private.owner_is_staff() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into ppp_teacher_private.staff(user_id) values (new.user_id) on conflict do nothing;
  return new;
end $$;
revoke all on function ppp_teacher_private.owner_is_staff() from public, anon, authenticated;
create trigger site_owner_is_staff after insert on public.site_owners
  for each row execute function ppp_teacher_private.owner_is_staff();

create function ppp_teacher_private.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (select 1 from public.site_owners where user_id = auth.uid())
$$;
revoke all on function ppp_teacher_private.is_admin() from public, anon, authenticated;

-- A teacher of the class still cannot join it as a pupil, unless they are an administrator.
create or replace function public.teacher_join_class(p_code text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
 if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
 -- class_for_code (class-join migration) checks the code format, a staff owner and archiving.
 c := ppp_teacher_private.class_for_code(p_code);
 if c.id is null or (not ppp_teacher_private.is_admin() and exists
     (select 1 from ppp_teacher_private.class_teachers where class_id = c.id and teacher_id = auth.uid())) then
   raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if not c.joining_open and not exists (select 1 from ppp_teacher_private.members where class_id = c.id and student_id = auth.uid()) then
   raise sqlstate 'PT409' using message = 'This class isn’t taking new pupils'; end if;
 insert into ppp_teacher_private.members(class_id,student_id) values(c.id,auth.uid()) on conflict do nothing;
 return jsonb_build_object('id',c.id,'name',c.name,'sharing', (select sharing from ppp_teacher_private.members where class_id=c.id and student_id=auth.uid()));
end $$;
