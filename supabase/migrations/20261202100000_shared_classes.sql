-- Shared classes: more than one teacher can teach a class.
-- classes.teacher_id stays as the class OWNER (kept in step on hand-over). Every teacher in
-- class_teachers is equal for pupils, homework, marking and settings; only the owner removes
-- teachers, hands the class over or deletes it. Homework teacher_id now means "set by".

create table ppp_teacher_private.class_teachers (
  class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
  teacher_id uuid not null references auth.users(id) on delete cascade,
  role text not null default 'teacher' check (role in ('owner','teacher')),
  added_at timestamptz not null default now(),
  primary key (class_id, teacher_id)
);
create unique index class_teachers_one_owner on ppp_teacher_private.class_teachers(class_id) where role = 'owner';
create index class_teachers_by_teacher on ppp_teacher_private.class_teachers(teacher_id);

-- Invites are by email, so a teacher can be invited before (or without) us revealing whether the
-- email has a teacher account. They show up in the invited teacher's terminal.
create table ppp_teacher_private.class_teacher_invites (
  class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
  email text not null check (email = lower(btrim(email)) and char_length(email) between 3 and 320 and email like '%@%'),
  invited_by uuid references auth.users(id) on delete set null,
  invited_at timestamptz not null default now(),
  primary key (class_id, email)
);
create index class_teacher_invites_by_email on ppp_teacher_private.class_teacher_invites(email);
alter table ppp_teacher_private.class_teachers enable row level security;
alter table ppp_teacher_private.class_teacher_invites enable row level security;
revoke all on ppp_teacher_private.class_teachers, ppp_teacher_private.class_teacher_invites from public, anon, authenticated;

insert into ppp_teacher_private.class_teachers(class_id, teacher_id, role, added_at)
select id, teacher_id, 'owner', created_at from ppp_teacher_private.classes
on conflict do nothing;

-- Every new class gets its maker as owner, whichever RPC creates it.
create function ppp_teacher_private.add_class_owner() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into ppp_teacher_private.class_teachers(class_id, teacher_id, role) values (new.id, new.teacher_id, 'owner')
  on conflict (class_id, teacher_id) do update set role = 'owner';
  return new;
end $$;
revoke all on function ppp_teacher_private.add_class_owner() from public, anon, authenticated;
create trigger classes_add_owner after insert on ppp_teacher_private.classes
  for each row execute function ppp_teacher_private.add_class_owner();

-- Any teacher of the class (still on the staff list) may use the class.
create or replace function ppp_teacher_private.is_teacher(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1 from ppp_teacher_private.class_teachers t join ppp_teacher_private.staff s on s.user_id = t.teacher_id
    where t.class_id = p_class and t.teacher_id = auth.uid())
$$;
create function ppp_teacher_private.is_class_owner(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select ppp_teacher_private.is_teacher(p_class) and exists (
    select 1 from ppp_teacher_private.class_teachers where class_id = p_class and teacher_id = auth.uid() and role = 'owner')
$$;
create function ppp_teacher_private.teacher_name(p_user uuid) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''), nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''), 'Teacher')
  from auth.users u where u.id = p_user
$$;
revoke all on function ppp_teacher_private.is_class_owner(uuid), ppp_teacher_private.teacher_name(uuid) from public, anon, authenticated;

-- A teacher of the class cannot also join it as a pupil.
create or replace function public.teacher_join_class(p_code text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
 if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
 select * into c from ppp_teacher_private.classes where join_code = upper(btrim(p_code));
 if not found or exists (select 1 from ppp_teacher_private.class_teachers where class_id = c.id and teacher_id = auth.uid())
    or not exists (select 1 from ppp_teacher_private.staff where user_id = c.teacher_id) then
   raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 insert into ppp_teacher_private.members(class_id,student_id) values(c.id,auth.uid()) on conflict do nothing;
 return jsonb_build_object('id',c.id,'name',c.name,'sharing', (select sharing from ppp_teacher_private.members where class_id=c.id and student_id=auth.uid()));
end $$;

-- Who teaches each of my classes. Teachers get ids, emails, roles and pending invites;
-- pupils get teacher names only.
create function public.class_teachers() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(x.row order by x.class_id), '[]'::jsonb) from (
  select c.id as class_id, jsonb_build_object('class_id', c.id,
    'my_role', mine.role,
    'teachers', (select jsonb_agg(jsonb_build_object('teacher_id', t.teacher_id, 'display_name', ppp_teacher_private.teacher_name(t.teacher_id),
        'email', u.email, 'role', t.role, 'is_me', t.teacher_id = auth.uid()) order by t.role = 'owner' desc, t.added_at, t.teacher_id)
      from ppp_teacher_private.class_teachers t join auth.users u on u.id = t.teacher_id where t.class_id = c.id),
    'teacher_invites', coalesce((select jsonb_agg(jsonb_build_object('email', i.email, 'invited_at', i.invited_at) order by i.invited_at)
      from ppp_teacher_private.class_teacher_invites i where i.class_id = c.id), '[]'::jsonb)) as row
  from ppp_teacher_private.classes c
  join ppp_teacher_private.class_teachers mine on mine.class_id = c.id and mine.teacher_id = auth.uid()
  where ppp_teacher_private.is_teacher(c.id)
  union all
  select c.id, jsonb_build_object('class_id', c.id, 'my_role', 'pupil',
    'teachers', (select jsonb_agg(ppp_teacher_private.teacher_name(t.teacher_id) order by t.role = 'owner' desc, t.added_at, t.teacher_id)
      from ppp_teacher_private.class_teachers t where t.class_id = c.id))
  from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
  where m.student_id = auth.uid()
 ) x
$$;

create function public.teacher_add_teacher(p_class_id uuid, p_email text) returns void
language plpgsql security definer set search_path = '' as $$
declare e text := lower(btrim(p_email));
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if e is null or char_length(e) not between 3 and 320 or e not like '%_@_%' then raise sqlstate 'PT400' using message = 'Enter an email address'; end if;
 if exists (select 1 from ppp_teacher_private.class_teachers t join auth.users u on u.id = t.teacher_id where t.class_id = p_class_id and lower(u.email) = e) then
   raise sqlstate 'PT409' using message = 'They already teach this class'; end if;
 if (select count(*) from ppp_teacher_private.class_teacher_invites where class_id = p_class_id) >= 20 then
   raise sqlstate 'PT400' using message = 'Too many invites waiting. Cancel some first.'; end if;
 insert into ppp_teacher_private.class_teacher_invites(class_id, email, invited_by) values (p_class_id, e, auth.uid())
 on conflict (class_id, email) do update set invited_by = excluded.invited_by, invited_at = now();
end $$;

create function public.teacher_cancel_invite(p_class_id uuid, p_email text) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 delete from ppp_teacher_private.class_teacher_invites where class_id = p_class_id and email = lower(btrim(p_email));
end $$;

-- Invites waiting for me (staff only), matched on my account's email.
create function public.teacher_invites() returns jsonb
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
$$;

create function public.teacher_answer_invite(p_class_id uuid, p_accept boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare e text;
begin
 if p_accept is null or auth.uid() is null or not exists (select 1 from ppp_teacher_private.staff where user_id = auth.uid()) then
   raise sqlstate 'PT403' using message = 'Not available'; end if;
 select lower(email) into e from auth.users where id = auth.uid();
 delete from ppp_teacher_private.class_teacher_invites where class_id = p_class_id and email = e;
 if not found then raise sqlstate 'PT404' using message = 'Invite unavailable'; end if;
 if p_accept then
   -- A teacher stops being a pupil of a class they now teach.
   delete from ppp_teacher_private.members where class_id = p_class_id and student_id = auth.uid();
   insert into ppp_teacher_private.class_teachers(class_id, teacher_id, role) values (p_class_id, auth.uid(), 'teacher') on conflict do nothing;
 end if;
end $$;

create function public.teacher_remove_teacher(p_class_id uuid, p_teacher_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_class_owner(p_class_id) then raise sqlstate 'PT403' using message = 'Only the class owner can remove teachers'; end if;
 if p_teacher_id = auth.uid() then raise sqlstate 'PT400' using message = 'Hand the class to another teacher first'; end if;
 delete from ppp_teacher_private.class_teachers where class_id = p_class_id and teacher_id = p_teacher_id and role = 'teacher';
 if not found then raise sqlstate 'PT404' using message = 'Teacher not found'; end if;
end $$;

create function public.teacher_make_owner(p_class_id uuid, p_teacher_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_class_owner(p_class_id) then raise sqlstate 'PT403' using message = 'Only the class owner can hand the class over'; end if;
 if not exists (select 1 from ppp_teacher_private.class_teachers t join ppp_teacher_private.staff s on s.user_id = t.teacher_id
   where t.class_id = p_class_id and t.teacher_id = p_teacher_id and t.role = 'teacher') then
   raise sqlstate 'PT404' using message = 'Teacher not found'; end if;
 update ppp_teacher_private.class_teachers set role = 'teacher' where class_id = p_class_id and teacher_id = auth.uid();
 update ppp_teacher_private.class_teachers set role = 'owner' where class_id = p_class_id and teacher_id = p_teacher_id;
 update ppp_teacher_private.classes set teacher_id = p_teacher_id where id = p_class_id;
end $$;

create function public.teacher_stop_teaching(p_class_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if ppp_teacher_private.is_class_owner(p_class_id) then raise sqlstate 'PT400' using message = 'Hand the class to another teacher before leaving'; end if;
 delete from ppp_teacher_private.class_teachers where class_id = p_class_id and teacher_id = auth.uid();
end $$;

revoke all on function public.class_teachers(), public.teacher_add_teacher(uuid,text), public.teacher_cancel_invite(uuid,text),
  public.teacher_invites(), public.teacher_answer_invite(uuid,boolean), public.teacher_remove_teacher(uuid,uuid),
  public.teacher_make_owner(uuid,uuid), public.teacher_stop_teaching(uuid) from public, anon;
grant execute on function public.class_teachers(), public.teacher_add_teacher(uuid,text), public.teacher_cancel_invite(uuid,text),
  public.teacher_invites(), public.teacher_answer_invite(uuid,boolean), public.teacher_remove_teacher(uuid,uuid),
  public.teacher_make_owner(uuid,uuid), public.teacher_stop_teaching(uuid) to authenticated;

-- Personalised homework: every teacher of the class sees all of it, not just what they set.
-- These follow the homework rework (20261202090000_homework_rework.sql, PR #173) and only drop
-- its "set by me" filters and add set_by, so this migration must run after it.
create or replace function public.teacher_list_personalised_homework(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object('homework_id',h.id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at,
  'whole_class',h.whole_class,'marking',h.marking,'scheme_visibility',h.scheme_visibility,
  'set_by',case when h.teacher_id is distinct from auth.uid() then ppp_teacher_private.teacher_name(h.teacher_id) end) order by h.created_at desc)
  from ppp_homework_private.personalised h where h.class_id=p_class_id),'[]'::jsonb);
end $$;
create or replace function public.teacher_personalised_results(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare h ppp_homework_private.personalised%rowtype;
begin
 select * into h from ppp_homework_private.personalised where id=p_homework_id;
 if not found or not coalesce(ppp_teacher_private.is_teacher(h.class_id),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 return jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at,'recipients',coalesce((
 select jsonb_agg(jsonb_build_object('student_id',r.student_id,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null,
 'snapshot',case when r.submitted_at is not null then r.snapshot else null end,
 'answers',case when r.submitted_at is not null then coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark,'ai_mark',null,'needs_check',h.marking='ai')) from ppp_homework_private.personalised_answer a where a.homework_id=r.homework_id and a.student_id=r.student_id),'[]'::jsonb) else null end) order by r.student_id)
 from ppp_homework_private.personalised_recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=h.id),'[]'::jsonb),
 'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,'whole_class',h.whole_class);
end $$;

-- A second teacher deleting their account must not delete the homework they set or the marks
-- they gave: "set by" / "marked by" become blank instead.
alter table ppp_homework_private.homework alter column teacher_id drop not null;
alter table ppp_homework_private.personalised alter column teacher_id drop not null;
alter table ppp_homework_private.review alter column teacher_id drop not null;
alter table ppp_homework_private.personalised_review alter column teacher_id drop not null;
do $$
declare r record;
begin
  for r in select con.conname, rel.relname from pg_catalog.pg_constraint con
    join pg_catalog.pg_class rel on rel.oid = con.conrelid join pg_catalog.pg_namespace n on n.oid = rel.relnamespace
    join pg_catalog.pg_attribute a on a.attrelid = rel.oid and a.attnum = any(con.conkey)
    where n.nspname = 'ppp_homework_private' and rel.relname in ('homework','personalised','review','personalised_review')
      and con.contype = 'f' and a.attname = 'teacher_id'
  loop
    execute format('alter table ppp_homework_private.%I drop constraint %I', r.relname, r.conname);
    execute format('alter table ppp_homework_private.%I add constraint %I foreign key (teacher_id) references auth.users(id) on delete set null', r.relname, r.conname);
  end loop;
end $$;

-- If a class owner deletes their account, the longest-standing other teacher takes over instead
-- of the whole class being deleted.
create function ppp_teacher_private.hand_over_before_user_delete() returns trigger
language plpgsql security definer set search_path = '' as $$
declare r record; heir uuid;
begin
  for r in select class_id from ppp_teacher_private.class_teachers where teacher_id = old.id and role = 'owner' loop
    select teacher_id into heir from ppp_teacher_private.class_teachers
      where class_id = r.class_id and teacher_id <> old.id order by added_at, teacher_id limit 1;
    if heir is not null then
      update ppp_teacher_private.class_teachers set role = 'teacher' where class_id = r.class_id and teacher_id = old.id;
      update ppp_teacher_private.class_teachers set role = 'owner' where class_id = r.class_id and teacher_id = heir;
      update ppp_teacher_private.classes set teacher_id = heir where id = r.class_id;
    end if;
  end loop;
  return old;
end $$;
revoke all on function ppp_teacher_private.hand_over_before_user_delete() from public, anon, authenticated;
create trigger ppp_shared_class_hand_over before delete on auth.users
  for each row execute function ppp_teacher_private.hand_over_before_user_delete();
