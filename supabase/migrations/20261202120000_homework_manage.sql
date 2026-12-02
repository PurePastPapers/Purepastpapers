-- Managing homework after it is set (approved by William on 1 December 2026).
-- * Teachers can edit (title, instructions, due date, who gets it) and delete homework.
-- * Deadlines can be extended for one pupil up to the whole class (recipient.due_at).
-- * Homework can be scheduled to appear on a later date (visible_at). Pupils cannot
--   see or start it before then.
-- * Pupils who join a class later get its open homework when late_joiners is on.
-- Builds on 20261202090000_homework_rework.sql. Applies to fixed and personalised homework.

-- 1. Columns ------------------------------------------------------------------
alter table ppp_homework_private.homework
 add column visible_at timestamptz,
 add column late_joiners boolean not null default true;
alter table ppp_homework_private.personalised
 add column visible_at timestamptz,
 add column late_joiners boolean not null default true;
update ppp_homework_private.homework set late_joiners = whole_class;
update ppp_homework_private.personalised set late_joiners = whole_class;
-- A pupil's own deadline. Null means the class deadline.
alter table ppp_homework_private.recipient add column due_at timestamptz;
alter table ppp_homework_private.personalised_recipient add column due_at timestamptz;

-- 2. Scheduled homework cannot be started early --------------------------------
-- Every pupil path to answers goes through student_start_homework (sets started_at)
-- or student_pin_personalised_homework (sets pinned_at), so guarding those updates
-- covers reveal and submit too.
create function ppp_homework_private.guard_fixed_start() returns trigger
language plpgsql set search_path = pg_catalog as $$
begin
 if old.started_at is null and new.started_at is not null and exists(select 1 from ppp_homework_private.homework h
   where h.id=new.homework_id and h.visible_at > clock_timestamp()) then
  raise exception 'Homework unavailable' using errcode='42501';
 end if;
 return new;
end $$;
create function ppp_homework_private.guard_personalised_start() returns trigger
language plpgsql set search_path = pg_catalog as $$
begin
 if old.pinned_at is null and new.pinned_at is not null and exists(select 1 from ppp_homework_private.personalised h
   where h.id=new.homework_id and h.visible_at > clock_timestamp()) then
  raise exception 'Homework unavailable' using errcode='42501';
 end if;
 return new;
end $$;
create trigger guard_scheduled_start before update on ppp_homework_private.recipient
 for each row execute function ppp_homework_private.guard_fixed_start();
create trigger guard_scheduled_start before update on ppp_homework_private.personalised_recipient
 for each row execute function ppp_homework_private.guard_personalised_start();

-- 3. Pupils who join later -----------------------------------------------------
-- Only homework whose class deadline has not passed. A pupil who leaves and rejoins
-- keeps their existing recipient row and work.
create function ppp_homework_private.give_late_joiner_homework() returns trigger
language plpgsql security definer set search_path = pg_catalog as $$
begin
 insert into ppp_homework_private.recipient(homework_id,student_id,class_id)
 select h.id,new.student_id,new.class_id from ppp_homework_private.homework h
 where h.class_id=new.class_id and h.late_joiners and h.due_at > clock_timestamp()
 on conflict do nothing;
 insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id)
 select h.id,new.student_id,new.class_id from ppp_homework_private.personalised h
 where h.class_id=new.class_id and h.late_joiners and h.due_at > clock_timestamp()
 on conflict do nothing;
 return new;
end $$;
create trigger give_late_joiner_homework after insert on ppp_teacher_private.members
 for each row execute function ppp_homework_private.give_late_joiner_homework();
revoke all on function ppp_homework_private.guard_fixed_start(), ppp_homework_private.guard_personalised_start(),
 ppp_homework_private.give_late_joiner_homework() from public, anon, authenticated;

-- 4. Setting homework with a schedule -------------------------------------------
-- Wrappers keep the rework's create functions as they are and apply the schedule in
-- the same transaction, so scheduled homework is never visible early.
create function public.teacher_create_homework_scheduled(p_class_id uuid,p_title text,p_kind text,p_due_at timestamptz,p_snapshot jsonb,
 p_whole_class boolean,p_students uuid[],p_marking text,p_scheme_visibility text,p_instructions text default null,p_suggested_minutes integer default null,
 p_visible_at timestamptz default null,p_late_joiners boolean default null) returns uuid
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_id uuid;
begin
 if p_visible_at is not null and p_due_at is not null and p_visible_at >= p_due_at then
  raise exception 'The homework must appear before it is due' using errcode='22023'; end if;
 v_id := public.teacher_create_homework(p_class_id,p_title,p_kind,p_due_at,p_snapshot,p_whole_class,p_students,p_marking,p_scheme_visibility,p_instructions,p_suggested_minutes);
 update ppp_homework_private.homework set visible_at=case when p_visible_at > clock_timestamp() then p_visible_at end,
  late_joiners=coalesce(p_late_joiners,p_whole_class) where id=v_id;
 return v_id;
end $$;
create function public.teacher_create_personalised_homework_scheduled(p_class_id uuid,p_title text,p_kind text,p_subject_id text,p_spec_points jsonb,p_count integer,p_due_at timestamptz,
 p_whole_class boolean,p_students uuid[],p_candidates jsonb,p_marking text,p_scheme_visibility text,p_instructions text default null,
 p_visible_at timestamptz default null,p_late_joiners boolean default null) returns uuid
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_id uuid;
begin
 if p_visible_at is not null and p_due_at is not null and p_visible_at >= p_due_at then
  raise exception 'The homework must appear before it is due' using errcode='22023'; end if;
 v_id := public.teacher_create_personalised_homework(p_class_id,p_title,p_kind,p_subject_id,p_spec_points,p_count,p_due_at,p_whole_class,p_students,p_candidates,p_marking,p_scheme_visibility,p_instructions);
 update ppp_homework_private.personalised set visible_at=case when p_visible_at > clock_timestamp() then p_visible_at end,
  late_joiners=coalesce(p_late_joiners,p_whole_class) where id=v_id;
 return v_id;
end $$;
revoke all on function public.teacher_create_homework_scheduled(uuid,text,text,timestamptz,jsonb,boolean,uuid[],text,text,text,integer,timestamptz,boolean),
 public.teacher_create_personalised_homework_scheduled(uuid,text,text,text,jsonb,integer,timestamptz,boolean,uuid[],jsonb,text,text,text,timestamptz,boolean) from public, anon;
grant execute on function public.teacher_create_homework_scheduled(uuid,text,text,timestamptz,jsonb,boolean,uuid[],text,text,text,integer,timestamptz,boolean),
 public.teacher_create_personalised_homework_scheduled(uuid,text,text,text,jsonb,integer,timestamptz,boolean,uuid[],jsonb,text,text,text,timestamptz,boolean) to authenticated;

-- 5. Teacher view of the settings this file adds ---------------------------------
-- Kept separate from the results functions so other features can change those freely.
create function ppp_homework_private.manage_info(p_homework_id uuid,p_personalised boolean) returns jsonb
language plpgsql stable security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v jsonb;
begin
 if p_personalised then
  select jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'personalised',true,'title',h.title,'instructions',h.instructions,
   'due_at',h.due_at,'visible_at',h.visible_at,'created_at',h.created_at,'whole_class',h.whole_class,'late_joiners',h.late_joiners,
   'recipients',coalesce((select jsonb_agg(jsonb_build_object('student_id',r.student_id,'due_at',r.due_at,
     'started',r.pinned_at is not null or r.started_at is not null,'submitted_at',r.submitted_at) order by r.student_id)
    from ppp_homework_private.personalised_recipient r where r.homework_id=h.id),'[]'::jsonb))
  into v from ppp_homework_private.personalised h where h.id=p_homework_id;
 else
  select jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'personalised',false,'title',h.title,'instructions',h.instructions,
   'due_at',h.due_at,'visible_at',h.visible_at,'created_at',h.created_at,'whole_class',h.whole_class,'late_joiners',h.late_joiners,
   'recipients',coalesce((select jsonb_agg(jsonb_build_object('student_id',r.student_id,'due_at',r.due_at,
     'started',r.started_at is not null,'submitted_at',r.submitted_at) order by r.student_id)
    from ppp_homework_private.recipient r where r.homework_id=h.id),'[]'::jsonb))
  into v from ppp_homework_private.homework h where h.id=p_homework_id;
 end if;
 return v;
end $$;
-- The class of a homework, or null when it does not exist.
create function ppp_homework_private.class_of(p_homework_id uuid,p_personalised boolean) returns uuid
language sql stable security definer set search_path = pg_catalog as $$
 select case when p_personalised then (select class_id from ppp_homework_private.personalised where id=p_homework_id)
  else (select class_id from ppp_homework_private.homework where id=p_homework_id) end
$$;
revoke all on function ppp_homework_private.manage_info(uuid,boolean), ppp_homework_private.class_of(uuid,boolean) from public, anon, authenticated;

create function public.teacher_homework_manage_info(p_homework_id uuid,p_personalised boolean default false) returns jsonb
language plpgsql stable security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_class uuid := ppp_homework_private.class_of(p_homework_id,coalesce(p_personalised,false));
begin
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 return ppp_homework_private.manage_info(p_homework_id,coalesce(p_personalised,false));
end $$;

-- Per-class summary for the class page: schedule, handed-in counts and extensions.
create function public.teacher_homework_overview(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return coalesce((select jsonb_agg(x) from (
  select jsonb_build_object('homework_id',h.id,'personalised',false,'visible_at',h.visible_at,'late_joiners',h.late_joiners,
   'recipients',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id),
   'submitted',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id and r.submitted_at is not null),
   'extensions',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id and r.due_at is not null)) x
  from ppp_homework_private.homework h where h.class_id=p_class_id
  union all
  select jsonb_build_object('homework_id',h.id,'personalised',true,'visible_at',h.visible_at,'late_joiners',h.late_joiners,
   'recipients',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id),
   'submitted',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id and r.submitted_at is not null),
   'extensions',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id and r.due_at is not null))
  from ppp_homework_private.personalised h where h.class_id=p_class_id) s),'[]'::jsonb);
end $$;

-- 6. Edit ---------------------------------------------------------------------
-- Questions never change. Pupils who have started cannot be removed. Homework that
-- pupils have started cannot be hidden again by moving its appear date forward.
create function public.teacher_update_homework(p_homework_id uuid,p_personalised boolean,p_title text,p_instructions text,p_due_at timestamptz,
 p_visible_at timestamptz,p_late_joiners boolean,p_whole_class boolean,p_students uuid[]) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_class uuid := ppp_homework_private.class_of(p_homework_id,coalesce(p_personalised,false));
 v_instructions text := nullif(btrim(p_instructions),''); v_visible timestamptz; v_started boolean; v_count integer;
begin
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if p_title is null or length(btrim(p_title)) not between 1 and 200 or p_due_at is null or p_late_joiners is null
  or (v_instructions is not null and char_length(v_instructions) > 2000)
  or not ppp_homework_private.valid_pupils(v_class,p_whole_class,p_students)
 then raise exception 'Invalid homework' using errcode='22023'; end if;
 v_visible := case when p_visible_at > clock_timestamp() then p_visible_at end;
 if v_visible is not null and v_visible >= p_due_at then raise exception 'The homework must appear before it is due' using errcode='22023'; end if;
 if p_personalised then
  v_started := exists(select 1 from ppp_homework_private.personalised_recipient r where r.homework_id=p_homework_id and (r.pinned_at is not null or r.started_at is not null));
  if v_visible is not null and v_started then raise exception 'Pupils have already started this homework, so it cannot be hidden again' using errcode='22023'; end if;
  update ppp_homework_private.personalised set title=btrim(p_title),instructions=v_instructions,due_at=p_due_at,visible_at=v_visible,
   late_joiners=p_late_joiners,whole_class=p_whole_class where id=p_homework_id;
  insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id)
  select p_homework_id,m.student_id,v_class from ppp_teacher_private.members m
  where m.class_id=v_class and (p_whole_class or m.student_id = any(p_students)) on conflict do nothing;
  delete from ppp_homework_private.personalised_recipient r where r.homework_id=p_homework_id and r.pinned_at is null and r.started_at is null
   and not p_whole_class and not (r.student_id = any(p_students));
  select count(*) into v_count from ppp_homework_private.personalised_recipient where homework_id=p_homework_id;
 else
  v_started := exists(select 1 from ppp_homework_private.recipient r where r.homework_id=p_homework_id and r.started_at is not null);
  if v_visible is not null and v_started then raise exception 'Pupils have already started this homework, so it cannot be hidden again' using errcode='22023'; end if;
  update ppp_homework_private.homework set title=btrim(p_title),instructions=v_instructions,due_at=p_due_at,visible_at=v_visible,
   late_joiners=p_late_joiners,whole_class=p_whole_class where id=p_homework_id;
  insert into ppp_homework_private.recipient(homework_id,student_id,class_id)
  select p_homework_id,m.student_id,v_class from ppp_teacher_private.members m
  where m.class_id=v_class and (p_whole_class or m.student_id = any(p_students)) on conflict do nothing;
  delete from ppp_homework_private.recipient r where r.homework_id=p_homework_id and r.started_at is null
   and not p_whole_class and not (r.student_id = any(p_students));
  select count(*) into v_count from ppp_homework_private.recipient where homework_id=p_homework_id;
 end if;
 if v_count=0 then raise exception 'No eligible students' using errcode='22023'; end if;
 return ppp_homework_private.manage_info(p_homework_id,coalesce(p_personalised,false));
end $$;

-- 7. Extend -------------------------------------------------------------------
-- Sets a pupil's own deadline. Null, or the class deadline, removes the extension.
-- Pupils who have handed in are left alone.
create function public.teacher_extend_homework(p_homework_id uuid,p_personalised boolean,p_students uuid[],p_due_at timestamptz) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_class uuid := ppp_homework_private.class_of(p_homework_id,coalesce(p_personalised,false)); v_class_due timestamptz; v_due timestamptz; v_count integer;
begin
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if p_students is null or cardinality(p_students) not between 1 and 1000 or (p_due_at is not null and p_due_at <= clock_timestamp())
 then raise exception 'Choose pupils and a new deadline in the future' using errcode='22023'; end if;
 if p_personalised then
  select due_at into v_class_due from ppp_homework_private.personalised where id=p_homework_id;
  v_due := case when p_due_at = v_class_due then null else p_due_at end;
  update ppp_homework_private.personalised_recipient set due_at=v_due where homework_id=p_homework_id and student_id = any(p_students) and submitted_at is null;
 else
  select due_at into v_class_due from ppp_homework_private.homework where id=p_homework_id;
  v_due := case when p_due_at = v_class_due then null else p_due_at end;
  update ppp_homework_private.recipient set due_at=v_due where homework_id=p_homework_id and student_id = any(p_students) and submitted_at is null;
 end if;
 get diagnostics v_count = row_count;
 if v_count=0 then raise exception 'None of those pupils still has this homework to do' using errcode='22023'; end if;
 return ppp_homework_private.manage_info(p_homework_id,coalesce(p_personalised,false));
end $$;

-- 8. Delete -------------------------------------------------------------------
-- Answers, marks and teacher feedback go with it (foreign keys cascade).
create function public.teacher_delete_homework(p_homework_id uuid,p_personalised boolean) returns void
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_class uuid := ppp_homework_private.class_of(p_homework_id,coalesce(p_personalised,false));
begin
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if p_personalised then delete from ppp_homework_private.personalised where id=p_homework_id;
 else delete from ppp_homework_private.homework where id=p_homework_id; end if;
end $$;

revoke all on function public.teacher_homework_manage_info(uuid,boolean), public.teacher_homework_overview(uuid),
 public.teacher_update_homework(uuid,boolean,text,text,timestamptz,timestamptz,boolean,boolean,uuid[]),
 public.teacher_extend_homework(uuid,boolean,uuid[],timestamptz), public.teacher_delete_homework(uuid,boolean) from public, anon;
grant execute on function public.teacher_homework_manage_info(uuid,boolean), public.teacher_homework_overview(uuid),
 public.teacher_update_homework(uuid,boolean,text,text,timestamptz,timestamptz,boolean,boolean,uuid[]),
 public.teacher_extend_homework(uuid,boolean,uuid[],timestamptz), public.teacher_delete_homework(uuid,boolean) to authenticated;

-- 9. Pupil lists: hide scheduled homework and show each pupil's own deadline ------
-- Same as the rework's versions, plus the visible_at filter, the pupil's due date
-- and an "extended" flag.
create or replace function public.student_list_homework() returns jsonb
language sql security definer set search_path = pg_catalog, ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id', h.id, 'class_id', h.class_id,
   'class_name',(select c.name from ppp_teacher_private.classes c where c.id=h.class_id),
   'title',h.title,'kind',h.kind,'due_at',coalesce(r.due_at,h.due_at),'extended',r.due_at is not null,'subject_id',h.snapshot->>'subjectId',
   'question_count',(select count(*) from ppp_homework_private.parts(h.snapshot)),'total_marks',h.snapshot->'totalMarks',
   'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,'suggested_minutes',h.suggested_minutes,
   'started_at',r.started_at,'submitted_at',r.submitted_at,
   'answered',(select count(*) from ppp_homework_private.answer a where a.homework_id=h.id and a.student_id=r.student_id),
   'reviewed',(select count(*) from ppp_homework_private.review v where v.homework_id=h.id and v.student_id=r.student_id)) order by coalesce(r.due_at,h.due_at)), '[]'::jsonb)
 from ppp_homework_private.recipient r join ppp_homework_private.homework h on h.id=r.homework_id
 where r.student_id=auth.uid() and (h.visible_at is null or h.visible_at <= clock_timestamp())
  and exists (select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id)
$$;

create or replace function public.student_list_personalised_homework() returns jsonb
language sql security definer set search_path=pg_catalog,ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id',h.id,'class_id',h.class_id,
 'class_name',(select c.name from ppp_teacher_private.classes c where c.id=h.class_id),'title',h.title,'kind',h.kind,
 'subject_id',h.subject_id,'spec_points',h.spec_points,'question_count',h.question_count,'due_at',coalesce(r.due_at,h.due_at),'extended',r.due_at is not null,
 'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,
 'pinned_at',r.pinned_at,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null,
 'answered',(select count(*) from ppp_homework_private.personalised_answer a where a.homework_id=h.id and a.student_id=r.student_id),
 'reviewed',(select count(*) from ppp_homework_private.personalised_review v where v.homework_id=h.id and v.student_id=r.student_id)) order by coalesce(r.due_at,h.due_at)),'[]'::jsonb)
 from ppp_homework_private.personalised_recipient r join ppp_homework_private.personalised h on h.id=r.homework_id
 where r.student_id=auth.uid() and (h.visible_at is null or h.visible_at <= clock_timestamp())
  and exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=r.student_id)
$$;
