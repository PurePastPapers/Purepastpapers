-- Homework rework (approved by the founders on 2 December 2026).
-- * Groups are removed. Teachers set homework for the whole class or any ticked pupils.
-- * Each homework records how it is marked and when pupils may see the mark scheme.
-- * Optional instructions for pupils, a suggested time, and a "questions" kind for
--   question sets picked in the question bank.
-- Recipients are still pinned when homework is set. whole_class records the teacher's
-- choice so later features (for example pupils who join later) can use it.

-- 1. Groups --------------------------------------------------------------------
drop function if exists public.teacher_create_group(uuid,text);
drop function if exists public.teacher_set_group_member(uuid,uuid,boolean);
drop function if exists public.teacher_delete_group(uuid);
drop function if exists public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,text,uuid);

create or replace function public.teacher_class(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare result jsonb;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 select jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'ai_enabled',c.ai_enabled,
 'members',coalesce((select jsonb_agg(jsonb_build_object('student_id',m.student_id,'sharing',m.sharing,
   'display_name',coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''),'Student')) order by m.joined_at,m.student_id)
   from ppp_teacher_private.members m join auth.users u on u.id=m.student_id where m.class_id=c.id),'[]'::jsonb)) into result
 from ppp_teacher_private.classes c where c.id=p_class_id;
 return result;
end $$;

drop table if exists ppp_teacher_private.group_members;
drop table if exists ppp_teacher_private.groups;

-- 2. New homework settings -----------------------------------------------------
alter table ppp_homework_private.homework drop constraint if exists homework_kind_check;
alter table ppp_homework_private.homework add constraint homework_kind_check check (kind in ('paper','test','questions'));

alter table ppp_homework_private.homework
 add column whole_class boolean not null default true,
 add column marking text not null default 'self' check (marking in ('self','ai','teacher')),
 add column scheme_visibility text not null default 'each' check (scheme_visibility in ('each','after_submit','never')),
 add column instructions text check (instructions is null or char_length(instructions) <= 2000),
 add column suggested_minutes integer check (suggested_minutes is null or suggested_minutes between 1 and 600),
 add constraint homework_self_marking_needs_scheme check (marking <> 'self' or scheme_visibility <> 'never');

alter table ppp_homework_private.personalised
 add column whole_class boolean not null default true,
 add column marking text not null default 'self' check (marking in ('self','ai','teacher')),
 add column scheme_visibility text not null default 'each' check (scheme_visibility in ('each','after_submit','never')),
 add column instructions text check (instructions is null or char_length(instructions) <= 2000),
 add constraint personalised_self_marking_needs_scheme check (marking <> 'self' or scheme_visibility <> 'never');

-- Shared argument checks. AI marking may only be chosen when the class allows it.
create function ppp_homework_private.valid_settings(p_class_id uuid,p_marking text,p_scheme text,p_instructions text) returns boolean
language sql stable set search_path = pg_catalog as $$
 select p_marking in ('self','ai','teacher') and p_scheme in ('each','after_submit','never')
  and not (p_marking='self' and p_scheme='never')
  and (p_instructions is null or char_length(p_instructions) <= 2000)
  and (p_marking <> 'ai' or coalesce((select c.ai_enabled from ppp_teacher_private.classes c where c.id=p_class_id),false))
$$;
-- Whole class, or a non-empty list of current members of the class.
create function ppp_homework_private.valid_pupils(p_class_id uuid,p_whole_class boolean,p_students uuid[]) returns boolean
language sql stable set search_path = pg_catalog as $$
 select p_whole_class is not null and (p_whole_class or (p_students is not null and cardinality(p_students) between 1 and 1000
  and not exists(select 1 from unnest(p_students) x where x is null
   or not exists(select 1 from ppp_teacher_private.members m where m.class_id=p_class_id and m.student_id=x))))
$$;
revoke all on function ppp_homework_private.valid_settings(uuid,text,text,text), ppp_homework_private.valid_pupils(uuid,boolean,uuid[]) from public, anon, authenticated;

-- 3. Setting homework ----------------------------------------------------------
create function public.teacher_create_homework(p_class_id uuid,p_title text,p_kind text,p_due_at timestamptz,p_snapshot jsonb,
 p_whole_class boolean,p_students uuid[],p_marking text,p_scheme_visibility text,p_instructions text default null,p_suggested_minutes integer default null) returns uuid
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_id uuid; v_count integer; v_instructions text := nullif(btrim(p_instructions),'');
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 if p_title is null or length(trim(p_title)) not between 1 and 200 or p_kind is null or p_kind not in ('paper','test','questions')
 or p_due_at is null or not ppp_homework_private.valid_snapshot(p_snapshot)
 or (p_suggested_minutes is not null and p_suggested_minutes not between 1 and 600)
 or not ppp_homework_private.valid_pupils(p_class_id,p_whole_class,p_students)
 or not ppp_homework_private.valid_settings(p_class_id,p_marking,p_scheme_visibility,v_instructions)
 then raise exception 'Invalid homework' using errcode='22023'; end if;
 insert into ppp_homework_private.homework(class_id,teacher_id,title,kind,due_at,snapshot,whole_class,marking,scheme_visibility,instructions,suggested_minutes)
 values(p_class_id,auth.uid(),trim(p_title),p_kind,p_due_at,p_snapshot,p_whole_class,p_marking,p_scheme_visibility,v_instructions,p_suggested_minutes) returning id into v_id;
 insert into ppp_homework_private.recipient(homework_id,student_id,class_id)
 select v_id,m.student_id,m.class_id from ppp_teacher_private.members m
 where m.class_id=p_class_id and (p_whole_class or m.student_id = any(p_students));
 get diagnostics v_count = row_count;
 if v_count=0 then raise exception 'No eligible students' using errcode='22023'; end if;
 return v_id;
end $$;
revoke all on function public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,boolean,uuid[],text,text,text,integer) from public, anon;
grant execute on function public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,boolean,uuid[],text,text,text,integer) to authenticated;

drop function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,uuid[],jsonb);
create function public.teacher_create_personalised_homework(p_class_id uuid,p_title text,p_kind text,p_subject_id text,p_spec_points jsonb,p_count integer,p_due_at timestamptz,
 p_whole_class boolean,p_students uuid[],p_candidates jsonb,p_marking text,p_scheme_visibility text,p_instructions text default null) returns uuid
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare v_id uuid; v_count integer; v_instructions text := nullif(btrim(p_instructions),'');
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 if p_title is null or length(btrim(p_title)) not between 1 and 200 or p_kind not in ('topic','mistakes') or p_kind is null
  or p_subject_id is null or length(p_subject_id) not between 1 and 200 or p_count is null or p_count not between 1 and 30 or p_due_at is null
  or jsonb_typeof(p_spec_points) is distinct from 'array' or jsonb_array_length(p_spec_points) not between 1 and 200
  or exists(select 1 from jsonb_array_elements(p_spec_points) x where jsonb_typeof(x) <> 'string' or length(x #>> '{}') not between 1 and 200)
  or jsonb_typeof(p_candidates) is distinct from 'array' or jsonb_array_length(p_candidates)>3000 or octet_length(p_candidates::text)>15000000
  or exists(select 1 from jsonb_array_elements(p_candidates) candidate where not ppp_homework_private.valid_snapshot(candidate) or candidate->>'subjectId' is distinct from p_subject_id or jsonb_array_length(candidate->'groups') <> 1)
  or not ppp_homework_private.valid_pupils(p_class_id,p_whole_class,p_students)
  or not ppp_homework_private.valid_settings(p_class_id,p_marking,p_scheme_visibility,v_instructions)
 then raise exception 'Invalid homework' using errcode='22023'; end if;
 insert into ppp_homework_private.personalised(class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at,whole_class,marking,scheme_visibility,instructions)
 values(p_class_id,auth.uid(),btrim(p_title),p_kind,p_subject_id,p_spec_points,p_candidates,p_count,p_due_at,p_whole_class,p_marking,p_scheme_visibility,v_instructions) returning id into v_id;
 insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id)
 select v_id,m.student_id,p_class_id from ppp_teacher_private.members m where m.class_id=p_class_id and (p_whole_class or m.student_id = any(p_students));
 get diagnostics v_count = row_count;
 if v_count=0 then raise exception 'No eligible students' using errcode='22023'; end if;
 return v_id;
end $$;
revoke all on function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,boolean,uuid[],jsonb,text,text,text) from public, anon;
grant execute on function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,boolean,uuid[],jsonb,text,text,text) to authenticated;

-- 4. Lists include the new settings ------------------------------------------
create or replace function public.teacher_list_homework(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return (select coalesce(jsonb_agg(jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,'due_at',h.due_at,'created_at',h.created_at,
  'subject_id',h.snapshot->>'subjectId','whole_class',h.whole_class,'marking',h.marking,'scheme_visibility',h.scheme_visibility) order by h.created_at desc),'[]'::jsonb)
  from ppp_homework_private.homework h where h.class_id=p_class_id);
end $$;

create or replace function public.teacher_list_personalised_homework(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object('homework_id',h.id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at,
  'whole_class',h.whole_class,'marking',h.marking,'scheme_visibility',h.scheme_visibility) order by h.created_at desc)
  from ppp_homework_private.personalised h where h.class_id=p_class_id and h.teacher_id=auth.uid()),'[]'::jsonb);
end $$;

create or replace function public.student_list_homework() returns jsonb
language sql security definer set search_path = pg_catalog, ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id', h.id, 'class_id', h.class_id,
   'class_name',(select c.name from ppp_teacher_private.classes c where c.id=h.class_id),
   'title',h.title,'kind',h.kind,'due_at',h.due_at,'subject_id',h.snapshot->>'subjectId',
   'question_count',(select count(*) from ppp_homework_private.parts(h.snapshot)),'total_marks',h.snapshot->'totalMarks',
   'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,'suggested_minutes',h.suggested_minutes,
   'started_at',r.started_at,'submitted_at',r.submitted_at,
   'answered',(select count(*) from ppp_homework_private.answer a where a.homework_id=h.id and a.student_id=r.student_id),
   'reviewed',(select count(*) from ppp_homework_private.review v where v.homework_id=h.id and v.student_id=r.student_id)) order by h.due_at), '[]'::jsonb)
 from ppp_homework_private.recipient r join ppp_homework_private.homework h on h.id=r.homework_id
 where r.student_id=auth.uid() and exists (select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id)
$$;

create or replace function public.student_list_personalised_homework() returns jsonb
language sql security definer set search_path=pg_catalog,ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id',h.id,'class_id',h.class_id,
 'class_name',(select c.name from ppp_teacher_private.classes c where c.id=h.class_id),'title',h.title,'kind',h.kind,
 'subject_id',h.subject_id,'spec_points',h.spec_points,'question_count',h.question_count,'due_at',h.due_at,
 'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,
 'pinned_at',r.pinned_at,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null,
 'answered',(select count(*) from ppp_homework_private.personalised_answer a where a.homework_id=h.id and a.student_id=r.student_id),
 'reviewed',(select count(*) from ppp_homework_private.personalised_review v where v.homework_id=h.id and v.student_id=r.student_id)) order by h.due_at),'[]'::jsonb)
 from ppp_homework_private.personalised_recipient r join ppp_homework_private.personalised h on h.id=r.homework_id where r.student_id=auth.uid() and exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=r.student_id)
$$;

-- 5. Handing in --------------------------------------------------------------
-- Self-marked homework needs a mark for every part, as before. Teacher- and
-- AI-marked homework is handed in without pupil marks; every part still needs a
-- saved answer, and marks arrive through the teacher review.
create or replace function public.student_submit_homework(p_homework_id uuid,p_marks jsonb) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_r ppp_homework_private.recipient%rowtype; v_h ppp_homework_private.homework%rowtype; v_p jsonb; v_mark jsonb; v_out jsonb;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select * into v_r from ppp_homework_private.recipient where homework_id=p_homework_id and student_id=auth.uid() and exists
 (select 1 from ppp_homework_private.homework h join ppp_teacher_private.members m on m.class_id=h.class_id where h.id=p_homework_id and m.student_id=auth.uid()) for update;
 if not found or v_r.started_at is null then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select * into v_h from ppp_homework_private.homework where id=p_homework_id;
 if v_r.submitted_at is null then
  if v_h.marking='self' then
   if jsonb_typeof(p_marks) is distinct from 'object' then raise exception 'Invalid marks' using errcode='22023'; end if;
   for v_p in select * from ppp_homework_private.parts(v_h.snapshot) loop
    v_mark := p_marks->(v_p->>'id');
    if jsonb_typeof(v_mark) is distinct from 'number' or v_mark::text !~ '^[0-9]{1,3}$'
    or (v_mark::text)::integer > (v_p->>'maxMarks')::integer then raise exception 'Invalid or missing mark' using errcode='22023'; end if;
    update ppp_homework_private.answer set mark=(v_mark::text)::integer
     where homework_id=p_homework_id and student_id=auth.uid() and question_id=v_p->>'id';
    if not found then raise exception 'Open each mark scheme before submitting' using errcode='22023'; end if;
   end loop;
   if (select count(*) from jsonb_object_keys(p_marks)) <> (select count(*) from ppp_homework_private.parts(v_h.snapshot))
   then raise exception 'Unexpected mark' using errcode='22023'; end if;
  else
   if exists(select 1 from ppp_homework_private.parts(v_h.snapshot) p where not exists(select 1 from ppp_homework_private.answer a
     where a.homework_id=p_homework_id and a.student_id=auth.uid() and a.question_id=p->>'id'))
   then raise exception 'Save an answer to every question before handing in' using errcode='22023'; end if;
  end if;
  update ppp_homework_private.recipient set submitted_at=clock_timestamp() where homework_id=p_homework_id and student_id=auth.uid() returning * into v_r;
 end if;
 select jsonb_build_object('submitted_at',v_r.submitted_at,'answers',coalesce(jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark)), '[]'::jsonb))
 into v_out from ppp_homework_private.answer a where a.homework_id=p_homework_id and a.student_id=auth.uid();
 return v_out;
end $$;

create or replace function public.student_submit_personalised_homework(p_homework_id uuid,p_marks jsonb) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare r ppp_homework_private.personalised_recipient%rowtype; v_marking text; p jsonb; m jsonb;
begin
 select * into r from ppp_homework_private.personalised_recipient where homework_id=p_homework_id and student_id=auth.uid() for update;
 if not found or r.started_at is null or not exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=auth.uid()) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select h.marking into v_marking from ppp_homework_private.personalised h where h.id=p_homework_id;
 if r.submitted_at is null then
  if v_marking='self' then
   if jsonb_typeof(p_marks) is distinct from 'object' then raise exception 'Invalid marks' using errcode='22023'; end if;
   for p in select * from ppp_homework_private.parts(r.snapshot) loop
    m := p_marks->(p->>'id');
    if jsonb_typeof(m) is distinct from 'number' or m::text !~ '^[0-9]{1,3}$' or (m::text)::integer > (p->>'maxMarks')::integer then raise exception 'Invalid or missing mark' using errcode='22023'; end if;
    update ppp_homework_private.personalised_answer set mark=(m::text)::integer where homework_id=p_homework_id and student_id=auth.uid() and question_id=p->>'id';
    if not found then raise exception 'Open each mark scheme before submitting' using errcode='22023'; end if;
   end loop;
   if (select count(*) from jsonb_object_keys(p_marks)) <> (select count(*) from ppp_homework_private.parts(r.snapshot)) then raise exception 'Unexpected mark' using errcode='22023'; end if;
  else
   if exists(select 1 from ppp_homework_private.parts(r.snapshot) x where not exists(select 1 from ppp_homework_private.personalised_answer a
     where a.homework_id=p_homework_id and a.student_id=auth.uid() and a.question_id=x->>'id'))
   then raise exception 'Save an answer to every question before handing in' using errcode='22023'; end if;
  end if;
  update ppp_homework_private.personalised_recipient set submitted_at=clock_timestamp() where homework_id=p_homework_id and student_id=auth.uid() returning * into r;
 end if;
 return jsonb_build_object('submitted_at',r.submitted_at,'answers',coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark)) from ppp_homework_private.personalised_answer a where a.homework_id=p_homework_id and a.student_id=auth.uid()),'[]'::jsonb));
end $$;

-- 6. Results carry the marking method -----------------------------------------
-- An answer with no mark yet (teacher or AI marked, not reviewed) has a null mark
-- and null lost marks. ai_mark is reserved for AI suggestions and is null until an
-- AI provider is connected to homework.
create or replace function public.teacher_homework_results(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_h ppp_homework_private.homework%rowtype; v_rows jsonb; v_source text;
begin
 select * into v_h from ppp_homework_private.homework where id=p_homework_id;
 if not found or not coalesce(ppp_teacher_private.is_teacher(v_h.class_id),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 v_source := case v_h.marking when 'self' then 'self_marked' when 'ai' then 'ai_pending' else 'teacher_pending' end;
 select coalesce(jsonb_agg(jsonb_build_object('student_id',r.student_id,'started_at',r.started_at,'submitted_at',r.submitted_at,
 'status',case when r.submitted_at is not null then 'submitted' when r.started_at is not null then 'started' else 'not_started' end,
 'elapsed_seconds',case when r.submitted_at is not null then extract(epoch from (r.submitted_at-r.started_at))::bigint else null end,
 'marks_source',case when r.submitted_at is not null then v_source else null end,
 'answers',case when r.submitted_at is not null then coalesce((select jsonb_agg(jsonb_build_object(
 'question_id',p->>'id','mark',a.mark,'max_marks',(p->>'maxMarks')::integer,
 'lost_marks',(p->>'maxMarks')::integer-a.mark,'topics',coalesce(p->'topics','[]'::jsonb),
 'spec_points',coalesce(p->'specPoints','[]'::jsonb),'source',v_source,'ai_mark',null,'needs_check',v_h.marking='ai'))
 from ppp_homework_private.parts(v_h.snapshot) p join ppp_homework_private.answer a
 on a.homework_id=r.homework_id and a.student_id=r.student_id and a.question_id=p->>'id'), '[]'::jsonb) else '[]'::jsonb end)
 order by r.student_id),'[]'::jsonb) into v_rows
 from ppp_homework_private.recipient r join ppp_teacher_private.members m on m.class_id=v_h.class_id and m.student_id=r.student_id
 where r.homework_id=p_homework_id;
 return jsonb_build_object('homework_id',v_h.id,'class_id',v_h.class_id,'title',v_h.title,'kind',v_h.kind,'due_at',v_h.due_at,'snapshot',v_h.snapshot,
  'marking',v_h.marking,'scheme_visibility',v_h.scheme_visibility,'instructions',v_h.instructions,'whole_class',v_h.whole_class,'students',v_rows);
end $$;

create or replace function public.teacher_personalised_results(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare h ppp_homework_private.personalised%rowtype;
begin
 select * into h from ppp_homework_private.personalised where id=p_homework_id;
 if not found or not coalesce(ppp_teacher_private.is_teacher(h.class_id),false) or h.teacher_id is distinct from auth.uid() then raise exception 'Homework unavailable' using errcode='42501'; end if;
 return jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at,'recipients',coalesce((
 select jsonb_agg(jsonb_build_object('student_id',r.student_id,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null,
 'snapshot',case when r.submitted_at is not null then r.snapshot else null end,
 'answers',case when r.submitted_at is not null then coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark,'ai_mark',null,'needs_check',h.marking='ai')) from ppp_homework_private.personalised_answer a where a.homework_id=r.homework_id and a.student_id=r.student_id),'[]'::jsonb) else null end) order by r.student_id)
 from ppp_homework_private.personalised_recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=h.id),'[]'::jsonb),
 'marking',h.marking,'scheme_visibility',h.scheme_visibility,'instructions',h.instructions,'whole_class',h.whole_class);
end $$;
