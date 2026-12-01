-- Homework is separate from personal progress. Browser roles have no direct table access.
create schema if not exists ppp_homework_private;
revoke all on schema ppp_homework_private from public, anon, authenticated;

create table ppp_homework_private.homework (
 id uuid primary key default gen_random_uuid(),
 class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
 teacher_id uuid not null references auth.users(id) on delete cascade,
 title text not null check (length(trim(title)) between 1 and 200),
 kind text not null check (kind in ('paper','test')),
 due_at timestamptz not null,
 snapshot jsonb not null,
 created_at timestamptz not null default now(),
 unique (id,class_id)
);
create table ppp_homework_private.recipient (
 homework_id uuid not null references ppp_homework_private.homework(id) on delete cascade,
 student_id uuid not null references auth.users(id) on delete cascade,
 class_id uuid not null,
 started_at timestamptz,
 submitted_at timestamptz,
 primary key (homework_id,student_id),
 foreign key (homework_id,class_id) references ppp_homework_private.homework(id,class_id) on delete cascade
);
create table ppp_homework_private.answer (
 homework_id uuid not null,
 student_id uuid not null,
 question_id text not null,
 typed_answer text not null,
 ink jsonb,
 opened_at timestamptz not null default clock_timestamp(),
 mark integer,
 primary key (homework_id,student_id,question_id),
 foreign key (homework_id,student_id) references ppp_homework_private.recipient(homework_id,student_id) on delete cascade
);
alter table ppp_homework_private.homework enable row level security;
alter table ppp_homework_private.recipient enable row level security;
alter table ppp_homework_private.answer enable row level security;
revoke all on all tables in schema ppp_homework_private from public, anon, authenticated;

-- These helpers deliberately take a pinned snapshot rather than querying mutable content.
create function ppp_homework_private.parts(p_snapshot jsonb) returns setof jsonb
language sql immutable set search_path = pg_catalog as $$
 select part from jsonb_array_elements(p_snapshot->'groups') g,
 lateral jsonb_array_elements(g->'parts') part
$$;
create function ppp_homework_private.valid_snapshot(p_snapshot jsonb) returns boolean
language plpgsql immutable set search_path = pg_catalog, ppp_homework_private as $$
declare v_part jsonb; v_count integer := 0; v_ids text[] := '{}';
begin
 if jsonb_typeof(p_snapshot) is distinct from 'object'
    or jsonb_typeof(p_snapshot->'subjectId') is distinct from 'string'
    or length(p_snapshot->>'subjectId') not between 1 and 200
    or jsonb_typeof(p_snapshot->'groups') is distinct from 'array'
    or jsonb_array_length(p_snapshot->'groups') not between 1 and 200
    or jsonb_typeof(coalesce(p_snapshot->'choices','[]'::jsonb)) is distinct from 'array'
    or jsonb_array_length(coalesce(p_snapshot->'choices','[]'::jsonb)) <> 0
    or octet_length(p_snapshot::text) > 1000000 then return false; end if;
 if exists (select 1 from jsonb_array_elements(p_snapshot->'groups') g
   where jsonb_typeof(g->'parts') is distinct from 'array' or jsonb_array_length(g->'parts') = 0) then return false; end if;
 for v_part in select * from ppp_homework_private.parts(p_snapshot) loop
  v_count := v_count+1;
  if jsonb_typeof(v_part->'id') is distinct from 'string' or length(v_part->>'id') not between 1 and 256
    or (v_part->>'id') = any(v_ids)
    or jsonb_typeof(v_part->'maxMarks') is distinct from 'number'
    or (v_part->>'maxMarks') !~ '^[0-9]{1,3}$'
    or (v_part->>'maxMarks')::integer not between 1 and 500 then return false; end if;
  v_ids := array_append(v_ids,v_part->>'id');
 end loop;
 return v_count between 1 and 500;
exception when others then return false;
end $$;
-- Validate the exact handwriting editor format and bound processing/storage per part.
create function ppp_homework_private.valid_ink(p_ink jsonb) returns boolean
language plpgsql immutable set search_path = pg_catalog as $$
declare s jsonb; stroke jsonb; pt jsonb; w numeric; h numeric; n integer := 0;
begin
 if p_ink is null then return true; end if;
 if jsonb_typeof(p_ink) is distinct from 'object' or p_ink->>'schemaVersion' is distinct from '1'
 or jsonb_typeof(p_ink->'sections') is distinct from 'array' or jsonb_array_length(p_ink->'sections') not between 1 and 24
 or octet_length(p_ink::text)>1000000 then return false; end if;
 for s in select value from jsonb_array_elements(p_ink->'sections') loop
  if jsonb_typeof(s->'width') is distinct from 'number' or jsonb_typeof(s->'height') is distinct from 'number'
  or jsonb_typeof(s->'strokes') is distinct from 'array' or jsonb_array_length(s->'strokes')>5000 then return false; end if;
  w := (s->>'width')::numeric; h := (s->>'height')::numeric;
  if w<=0 or w>100000 or h<=0 or h>100000 then return false; end if;
  for stroke in select value from jsonb_array_elements(s->'strokes') loop
   if jsonb_typeof(stroke->'width') is distinct from 'number' or (stroke->>'width')::numeric<=0 or (stroke->>'width')::numeric>256
   or jsonb_typeof(stroke->'color') is distinct from 'string' or length(stroke->>'color')>64
   or coalesce(stroke->>'tool','') not in ('pen','eraser') or jsonb_typeof(stroke->'points') is distinct from 'array'
   or jsonb_array_length(stroke->'points') not between 1 and 20000 then return false; end if;
   for pt in select value from jsonb_array_elements(stroke->'points') loop
    if jsonb_typeof(pt->'x') is distinct from 'number' or jsonb_typeof(pt->'y') is distinct from 'number' or jsonb_typeof(pt->'pressure') is distinct from 'number'
    or (pt->>'x')::numeric<0 or (pt->>'x')::numeric>w or (pt->>'y')::numeric<0 or (pt->>'y')::numeric>h
    or (pt->>'pressure')::numeric<0 or (pt->>'pressure')::numeric>1 then return false; end if;
    n:=n+1; if n>100000 then return false; end if;
   end loop;
  end loop;
 end loop;
 return true;
exception when others then return false;
end $$;
revoke all on all functions in schema ppp_homework_private from public, anon, authenticated;

create function public.student_list_homework() returns jsonb
language sql security definer set search_path = pg_catalog, ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id', h.id, 'class_id', h.class_id,
   'title',h.title,'kind',h.kind,'due_at',h.due_at,'subject_id',h.snapshot->>'subjectId',
   'started_at',r.started_at,'submitted_at',r.submitted_at) order by h.due_at), '[]'::jsonb)
 from ppp_homework_private.recipient r join ppp_homework_private.homework h on h.id=r.homework_id
 where r.student_id=auth.uid() and exists (select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id)
$$;
create function public.student_start_homework(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_result jsonb;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 update ppp_homework_private.recipient set started_at=coalesce(started_at,clock_timestamp())
 where homework_id=p_homework_id and student_id=auth.uid() and exists
 (select 1 from ppp_homework_private.homework h join ppp_teacher_private.members m on m.class_id=h.class_id where h.id=p_homework_id and m.student_id=auth.uid());
 if not found then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select jsonb_build_object('homework_id',h.id,'title',h.title,'due_at',h.due_at,'snapshot',h.snapshot,
 'started_at',r.started_at,'submitted_at',r.submitted_at,'answers',coalesce((select jsonb_agg(jsonb_build_object(
 'question_id',a.question_id,'typed_answer',a.typed_answer,'ink',a.ink,'opened_at',a.opened_at,'mark',a.mark))
 from ppp_homework_private.answer a where a.homework_id=h.id and a.student_id=r.student_id),'[]'::jsonb))
 into v_result from ppp_homework_private.homework h join ppp_homework_private.recipient r on r.homework_id=h.id
 where h.id=p_homework_id and r.student_id=auth.uid();
 return v_result;
end $$;
create function public.student_reveal_homework_answer(p_homework_id uuid,p_question_id text,p_typed_answer text,p_ink jsonb) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_r ppp_homework_private.recipient%rowtype; v_a ppp_homework_private.answer%rowtype;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select * into v_r from ppp_homework_private.recipient where homework_id=p_homework_id and student_id=auth.uid() and exists
 (select 1 from ppp_homework_private.homework h join ppp_teacher_private.members m on m.class_id=h.class_id where h.id=p_homework_id and m.student_id=auth.uid()) for update;
 if not found or v_r.started_at is null then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select * into v_a from ppp_homework_private.answer where homework_id=p_homework_id and student_id=auth.uid() and question_id=p_question_id;
 if found then return jsonb_build_object('question_id',v_a.question_id,'typed_answer',v_a.typed_answer,'ink',v_a.ink,'opened_at',v_a.opened_at,'mark',v_a.mark); end if;
 if v_r.submitted_at is not null then raise exception 'Homework already submitted' using errcode='55000'; end if;
 if p_typed_answer is null or octet_length(p_typed_answer)>100000 or not ppp_homework_private.valid_ink(p_ink)
 or octet_length(p_typed_answer)+coalesce(octet_length(p_ink::text),0)+coalesce((select sum(octet_length(a.typed_answer)+coalesce(octet_length(a.ink::text),0)) from ppp_homework_private.answer a where a.homework_id=p_homework_id and a.student_id=auth.uid()),0)>10000000
 or not exists (select 1 from ppp_homework_private.homework h, lateral ppp_homework_private.parts(h.snapshot) p where h.id=p_homework_id and p->>'id'=p_question_id)
 then raise exception 'Invalid answer' using errcode='22023'; end if;
 insert into ppp_homework_private.answer(homework_id,student_id,question_id,typed_answer,ink)
 values(p_homework_id,auth.uid(),p_question_id,p_typed_answer,p_ink) returning * into v_a;
 return jsonb_build_object('question_id',v_a.question_id,'typed_answer',v_a.typed_answer,'ink',v_a.ink,'opened_at',v_a.opened_at,'mark',v_a.mark);
end $$;
create function public.student_submit_homework(p_homework_id uuid,p_marks jsonb) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare v_r ppp_homework_private.recipient%rowtype; v_p jsonb; v_mark jsonb; v_out jsonb;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select * into v_r from ppp_homework_private.recipient where homework_id=p_homework_id and student_id=auth.uid() and exists
 (select 1 from ppp_homework_private.homework h join ppp_teacher_private.members m on m.class_id=h.class_id where h.id=p_homework_id and m.student_id=auth.uid()) for update;
 if not found or v_r.started_at is null then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if v_r.submitted_at is null then
  if jsonb_typeof(p_marks) is distinct from 'object' then raise exception 'Invalid marks' using errcode='22023'; end if;
  for v_p in select p from ppp_homework_private.homework h, lateral ppp_homework_private.parts(h.snapshot) p where h.id=p_homework_id loop
   v_mark := p_marks->(v_p->>'id');
   if jsonb_typeof(v_mark) is distinct from 'number' or v_mark::text !~ '^[0-9]{1,3}$'
   or (v_mark::text)::integer > (v_p->>'maxMarks')::integer then raise exception 'Invalid or missing mark' using errcode='22023'; end if;
   update ppp_homework_private.answer set mark=(v_mark::text)::integer
    where homework_id=p_homework_id and student_id=auth.uid() and question_id=v_p->>'id';
   if not found then raise exception 'Open each mark scheme before submitting' using errcode='22023'; end if;
  end loop;
  if (select count(*) from jsonb_object_keys(p_marks)) <> (select count(*) from ppp_homework_private.homework h, lateral ppp_homework_private.parts(h.snapshot) p where h.id=p_homework_id)
  then raise exception 'Unexpected mark' using errcode='22023'; end if;
  update ppp_homework_private.recipient set submitted_at=clock_timestamp() where homework_id=p_homework_id and student_id=auth.uid() returning * into v_r;
 end if;
 select jsonb_build_object('submitted_at',v_r.submitted_at,'answers',coalesce(jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark)), '[]'::jsonb))
 into v_out from ppp_homework_private.answer a where a.homework_id=p_homework_id and a.student_id=auth.uid();
 return v_out;
end $$;
revoke all on function public.student_list_homework(), public.student_start_homework(uuid), public.student_reveal_homework_answer(uuid,text,text,jsonb), public.student_submit_homework(uuid,jsonb) from public, anon;
grant execute on function public.student_list_homework(), public.student_start_homework(uuid), public.student_reveal_homework_answer(uuid,text,text,jsonb), public.student_submit_homework(uuid,jsonb) to authenticated;

-- Assignment recipients are pinned at creation; only current class members can access them.
create function public.teacher_create_homework(p_class_id uuid,p_title text,p_kind text,p_due_at timestamptz,p_snapshot jsonb,p_target_kind text,p_target_id uuid default null) returns uuid
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_id uuid; v_count integer;
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 if p_title is null or length(trim(p_title)) not between 1 and 200 or p_kind not in ('paper','test') or p_kind is null
 or p_due_at is null or not ppp_homework_private.valid_snapshot(p_snapshot)
 or p_target_kind not in ('class','group','student') or p_target_kind is null
 or (p_target_kind='class' and p_target_id is not null)
 or (p_target_kind<>'class' and p_target_id is null) then raise exception 'Invalid homework' using errcode='22023'; end if;
 if p_target_kind='group' and not exists(select 1 from ppp_teacher_private.groups where id=p_target_id and class_id=p_class_id)
 then raise exception 'Group unavailable' using errcode='42501'; end if;
 insert into ppp_homework_private.homework(class_id,teacher_id,title,kind,due_at,snapshot)
 values(p_class_id,auth.uid(),trim(p_title),p_kind,p_due_at,p_snapshot) returning id into v_id;
 insert into ppp_homework_private.recipient(homework_id,student_id,class_id)
 select v_id,m.student_id,m.class_id from ppp_teacher_private.members m
 where m.class_id=p_class_id and (p_target_kind='class' or (p_target_kind='student' and m.student_id=p_target_id)
 or (p_target_kind='group' and exists (select 1 from ppp_teacher_private.group_members gm where gm.class_id=m.class_id and gm.student_id=m.student_id and gm.group_id=p_target_id)));
 get diagnostics v_count = row_count;
 if v_count=0 then raise exception 'No eligible students' using errcode='22023'; end if;
 return v_id;
end $$;
create function public.teacher_homework_results(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
declare v_h ppp_homework_private.homework%rowtype; v_rows jsonb;
begin
 select * into v_h from ppp_homework_private.homework where id=p_homework_id;
 if not found or not coalesce(ppp_teacher_private.is_teacher(v_h.class_id),false) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select coalesce(jsonb_agg(jsonb_build_object('student_id',r.student_id,'started_at',r.started_at,'submitted_at',r.submitted_at,
 'status',case when r.submitted_at is not null then 'submitted' when r.started_at is not null then 'started' else 'not_started' end,
 'elapsed_seconds',case when r.submitted_at is not null then extract(epoch from (r.submitted_at-r.started_at))::bigint else null end,
 'marks_source',case when r.submitted_at is not null then 'self_marked' else null end,
 'answers',case when r.submitted_at is not null then coalesce((select jsonb_agg(jsonb_build_object(
 'question_id',p->>'id','mark',a.mark,'max_marks',(p->>'maxMarks')::integer,
 'lost_marks',(p->>'maxMarks')::integer-a.mark,'topics',coalesce(p->'topics','[]'::jsonb),
 'spec_points',coalesce(p->'specPoints','[]'::jsonb),'source','self_marked'))
 from ppp_homework_private.parts(v_h.snapshot) p join ppp_homework_private.answer a
 on a.homework_id=r.homework_id and a.student_id=r.student_id and a.question_id=p->>'id'), '[]'::jsonb) else '[]'::jsonb end)
 order by r.student_id),'[]'::jsonb) into v_rows
 from ppp_homework_private.recipient r join ppp_teacher_private.members m on m.class_id=v_h.class_id and m.student_id=r.student_id
 where r.homework_id=p_homework_id;
 return jsonb_build_object('homework_id',v_h.id,'class_id',v_h.class_id,'title',v_h.title,'kind',v_h.kind,'due_at',v_h.due_at,'snapshot',v_h.snapshot,'students',v_rows);
end $$;
revoke all on function public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,text,uuid),public.teacher_homework_results(uuid) from public, anon;
grant execute on function public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,text,uuid),public.teacher_homework_results(uuid) to authenticated;
create function public.teacher_list_homework(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private, ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return (select coalesce(jsonb_agg(jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,'due_at',h.due_at,'created_at',h.created_at,'subject_id',h.snapshot->>'subjectId') order by h.created_at desc),'[]'::jsonb) from ppp_homework_private.homework h where h.class_id=p_class_id);
end $$;
revoke all on function public.teacher_list_homework(uuid) from public, anon;
grant execute on function public.teacher_list_homework(uuid) to authenticated;
