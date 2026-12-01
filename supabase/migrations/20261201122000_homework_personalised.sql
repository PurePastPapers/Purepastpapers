-- Personalised homework has its own recipient snapshot; the fixed-test APIs and
-- owner-only progress policies are untouched. Selection runs against the pupil's private history on the server.
create table ppp_homework_private.personalised (
 id uuid primary key default gen_random_uuid(), class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
 teacher_id uuid not null references auth.users(id) on delete cascade,
 title text not null check(length(btrim(title)) between 1 and 200),
 kind text not null check(kind in ('topic','mistakes')),
 subject_id text not null check(length(subject_id) between 1 and 200),
 spec_points jsonb not null, candidates jsonb not null default '[]'::jsonb, question_count integer not null check(question_count between 1 and 30),
 due_at timestamptz not null, created_at timestamptz not null default now()
);
create table ppp_homework_private.personalised_recipient (
 homework_id uuid not null references ppp_homework_private.personalised(id) on delete cascade,
 student_id uuid not null references auth.users(id) on delete cascade,
 class_id uuid not null,
 snapshot jsonb, pinned_at timestamptz, started_at timestamptz, submitted_at timestamptz,
 primary key(homework_id,student_id)
);
create table ppp_homework_private.personalised_answer (
 homework_id uuid not null, student_id uuid not null, question_id text not null,
 typed_answer text not null, ink jsonb, opened_at timestamptz not null default clock_timestamp(), mark integer,
 primary key(homework_id,student_id,question_id),
 foreign key(homework_id,student_id) references ppp_homework_private.personalised_recipient(homework_id,student_id) on delete cascade
);
alter table ppp_homework_private.personalised enable row level security;
alter table ppp_homework_private.personalised_recipient enable row level security;
alter table ppp_homework_private.personalised_answer enable row level security;
revoke all on ppp_homework_private.personalised, ppp_homework_private.personalised_recipient, ppp_homework_private.personalised_answer from public, anon, authenticated;

create function public.teacher_create_personalised_homework(p_class_id uuid,p_title text,p_kind text,p_subject_id text,p_spec_points jsonb,p_count integer,p_due_at timestamptz,p_students uuid[],p_candidates jsonb) returns uuid
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare v_id uuid;
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 if p_title is null or length(btrim(p_title)) not between 1 and 200 or p_kind not in ('topic','mistakes') or p_kind is null
  or p_subject_id is null or length(p_subject_id) not between 1 and 200 or p_count is null or p_count not between 1 and 30 or p_due_at is null
  or jsonb_typeof(p_spec_points) is distinct from 'array' or jsonb_array_length(p_spec_points) not between 1 and 200
  or exists(select 1 from jsonb_array_elements(p_spec_points) x where jsonb_typeof(x) <> 'string' or length(x #>> '{}') not between 1 and 200)
  or jsonb_typeof(p_candidates) is distinct from 'array' or jsonb_array_length(p_candidates)>3000 or octet_length(p_candidates::text)>15000000
  or exists(select 1 from jsonb_array_elements(p_candidates) candidate where not ppp_homework_private.valid_snapshot(candidate) or candidate->>'subjectId' is distinct from p_subject_id or jsonb_array_length(candidate->'groups') <> 1)
  or p_students is null or cardinality(p_students)=0 or cardinality(p_students)>1000
  or exists(select 1 from unnest(p_students) x where x is null or not exists(select 1 from ppp_teacher_private.members m where m.class_id=p_class_id and m.student_id=x))
 then raise exception 'Invalid homework' using errcode='22023'; end if;
 insert into ppp_homework_private.personalised(class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at)
 values(p_class_id,auth.uid(),btrim(p_title),p_kind,p_subject_id,p_spec_points,p_candidates,p_count,p_due_at) returning id into v_id;
 insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id) select v_id,x,p_class_id from (select distinct unnest(p_students) x) s;
 return v_id;
end $$;

create function public.teacher_list_personalised_homework(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object('homework_id',h.id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at) order by h.created_at desc) from ppp_homework_private.personalised h where h.class_id=p_class_id and h.teacher_id=auth.uid()),'[]'::jsonb);
end $$;

create function public.student_list_personalised_homework() returns jsonb
language sql security definer set search_path=pg_catalog,ppp_homework_private as $$
 select coalesce(jsonb_agg(jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,
 'subject_id',h.subject_id,'spec_points',h.spec_points,'question_count',h.question_count,'due_at',h.due_at,
 'pinned_at',r.pinned_at,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null) order by h.due_at),'[]'::jsonb)
 from ppp_homework_private.personalised_recipient r join ppp_homework_private.personalised h on h.id=r.homework_id where r.student_id=auth.uid() and exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=r.student_id)
$$;

-- A malformed legacy timestamp must never prevent a pupil opening homework.
create function ppp_homework_private.progress_timestamp(p_value text) returns timestamptz
language plpgsql stable set search_path=pg_catalog as $$
begin
 return coalesce(p_value::timestamptz, '-infinity'::timestamptz);
exception when others then return '-infinity'::timestamptz;
end $$;

-- Phase 4 is optional. When it exists, each teacher mark is a new score at the
-- review time; otherwise the submission's self mark and date are used.
create function ppp_homework_private.pupil_homework_scores(p_student uuid,p_subject text)
returns table(question_id text, score_at timestamptz, awarded numeric, maximum numeric)
language plpgsql stable set search_path=pg_catalog,ppp_homework_private as $$
declare fixed_review text := ''; personal_review text := ''; fixed_score text := 'a.mark'; personal_score text := 'a.mark'; fixed_at text := 'r.submitted_at'; personal_at text := 'r.submitted_at';
begin
 if to_regclass('ppp_homework_private.review') is not null and to_regclass('ppp_homework_private.personalised_review') is not null then
  fixed_review := ' left join ppp_homework_private.review v using(homework_id,student_id,question_id) ';
  personal_review := ' left join ppp_homework_private.personalised_review v using(homework_id,student_id,question_id) ';
  fixed_score := 'coalesce(v.mark,a.mark)'; personal_score := 'coalesce(v.mark,a.mark)';
  fixed_at := 'coalesce(v.updated_at,r.submitted_at)'; personal_at := 'coalesce(v.updated_at,r.submitted_at)';
 end if;
 return query execute format($query$
  select a.question_id, %s, %s::numeric, (p->>'maxMarks')::numeric
  from ppp_homework_private.answer a
  join ppp_homework_private.recipient r using(homework_id,student_id)
  join ppp_homework_private.homework h on h.id=r.homework_id
  cross join lateral ppp_homework_private.parts(h.snapshot) p
  %s
  where a.student_id=$1 and h.snapshot->>'subjectId'=$2 and r.submitted_at is not null and a.mark is not null and p->>'id'=a.question_id
  union all
  select a.question_id, %s, %s::numeric, (p->>'maxMarks')::numeric
  from ppp_homework_private.personalised_answer a
  join ppp_homework_private.personalised_recipient r using(homework_id,student_id)
  join ppp_homework_private.personalised h on h.id=r.homework_id
  cross join lateral ppp_homework_private.parts(r.snapshot) p
  %s
  where a.student_id=$1 and h.subject_id=$2 and r.submitted_at is not null and a.mark is not null and p->>'id'=a.question_id
 $query$, fixed_at,fixed_score,fixed_review,personal_at,personal_score,personal_review) using p_student,p_subject;
end $$;
revoke all on function ppp_homework_private.progress_timestamp(text), ppp_homework_private.pupil_homework_scores(uuid,text) from public,anon,authenticated;

-- First pin wins under a recipient row lock, including an explicit empty result.
-- Never return a different pupil's snapshot, and never overwrite a first pin.
create function public.student_pin_personalised_homework(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare r ppp_homework_private.personalised_recipient%rowtype; h ppp_homework_private.personalised%rowtype;
 progress jsonb; attempts jsonb; saved jsonb; candidate jsonb; part jsonb; completed_ids jsonb; losses jsonb;
 ranked jsonb := '[]'::jsonb; groups jsonb := '[]'::jsonb; used text[] := '{}'; ids text[];
 completed boolean; loss numeric; total integer := 0; selected integer := 0;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select * into r from ppp_homework_private.personalised_recipient where homework_id=p_homework_id and student_id=auth.uid() for update;
 if not found or not exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=auth.uid()) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select * into h from ppp_homework_private.personalised where id=p_homework_id;
 if r.pinned_at is null then
  select p.progress into progress from public.user_progress p where p.user_id=auth.uid();
  attempts:=case when jsonb_typeof(progress->'question_attempts')='array' then progress->'question_attempts' else '[]'::jsonb end;
  saved:=case when jsonb_typeof(progress->'saved_answers')='array' then progress->'saved_answers' else '[]'::jsonb end;
  -- Parse and aggregate each source once. No candidate loops over the full history.
  with marked as (
   select a->>'question_id' id, ppp_homework_private.progress_timestamp(a->>'timestamp') at,
    case when jsonb_typeof(a->'marks_awarded')='number' then (a->>'marks_awarded')::numeric end awarded,
    case when jsonb_typeof(a->'max_marks')='number' then (a->>'max_marks')::numeric end maximum
   from jsonb_array_elements(attempts) a
   where a->>'question_id' is not null and (a->>'subject_id' is null or a->>'subject_id'=h.subject_id)
  ), homework as (
   select question_id id,score_at at,awarded,maximum from ppp_homework_private.pupil_homework_scores(auth.uid(),h.subject_id)
  ), scores as (
   select * from marked where maximum>0 and awarded between 0 and maximum
   union all select * from homework where maximum>0 and awarded between 0 and maximum
  ), latest as (
   select distinct on (id) id, maximum-awarded score_loss from scores order by id,at desc
  ), completed as (
   select id from marked union select id from homework union
   select a->>'question_id' from jsonb_array_elements(saved) a
   where a->>'question_id' is not null and (a->>'subject_id' is null or a->>'subject_id'=h.subject_id)
  )
  select coalesce((select jsonb_object_agg(id,true) from completed),'{}'::jsonb),
   coalesce((select jsonb_object_agg(id,score_loss) from latest),'{}'::jsonb)
   into completed_ids,losses;
  for candidate in select value from jsonb_array_elements(h.candidates) loop
   ids:='{}'; completed:=false; loss:=0;
   for part in select * from ppp_homework_private.parts(candidate) loop
    ids:=array_append(ids,part->>'id');
    completed:=completed or completed_ids ? (part->>'id');
    loss:=loss+coalesce((losses->>(part->>'id'))::numeric,0);
   end loop;
   if (h.kind='topic' and not completed) or (h.kind='mistakes' and loss>0) then
    ranked:=ranked||jsonb_build_array(jsonb_build_object('snapshot',candidate,'ids',to_jsonb(ids),'loss',loss));
   end if;
  end loop;
  for candidate in select value from jsonb_array_elements(ranked) order by case when h.kind='mistakes' then (value->>'loss')::numeric else 0 end desc loop
   select array_agg(value) into ids from jsonb_array_elements_text(candidate->'ids');
   if ids && used then continue; end if;
   used:=used||ids; selected:=selected+1;
   for part in select value from jsonb_array_elements(candidate->'snapshot'->'groups') loop
    groups:=groups||jsonb_build_array(jsonb_set(part,'{number}',to_jsonb(selected)));
   end loop;
   for part in select * from ppp_homework_private.parts(candidate->'snapshot') loop total:=total+(part->>'maxMarks')::integer; end loop;
   exit when selected>=h.question_count;
  end loop;
  if selected>0 then
   r.snapshot:=jsonb_build_object('version',1,'id','personalised_'||h.id::text,'subjectId',h.subject_id,'title',h.title,'groups',groups,'choices','[]'::jsonb,'totalMarks',total);
  else r.snapshot:=null; end if;
  update ppp_homework_private.personalised_recipient set snapshot=r.snapshot,pinned_at=clock_timestamp(),started_at=case when r.snapshot is null then null else clock_timestamp() end
  where homework_id=p_homework_id and student_id=auth.uid() returning * into r;
 end if;
 return jsonb_build_object('homework_id',h.id,'title',h.title,'due_at',h.due_at,'snapshot',r.snapshot,'pinned_at',r.pinned_at,'started_at',r.started_at,'submitted_at',r.submitted_at,
  'answers',coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'typed_answer',a.typed_answer,'ink',a.ink,'opened_at',a.opened_at,'mark',a.mark)) from ppp_homework_private.personalised_answer a where a.homework_id=h.id and a.student_id=auth.uid()),'[]'::jsonb));
end $$;

create function public.student_reveal_personalised_answer(p_homework_id uuid,p_question_id text,p_typed_answer text,p_ink jsonb) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare r ppp_homework_private.personalised_recipient%rowtype; a ppp_homework_private.personalised_answer%rowtype;
begin
 select * into r from ppp_homework_private.personalised_recipient where homework_id=p_homework_id and student_id=auth.uid() for update;
 if not found or r.started_at is null or not exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=auth.uid()) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 select * into a from ppp_homework_private.personalised_answer where homework_id=p_homework_id and student_id=auth.uid() and question_id=p_question_id;
 if found then return to_jsonb(a)-'student_id'-'homework_id'; end if;
 if r.submitted_at is not null then raise exception 'Homework already submitted' using errcode='55000'; end if;
 if p_typed_answer is null or octet_length(p_typed_answer)>100000 or not ppp_homework_private.valid_ink(p_ink)
  or octet_length(p_typed_answer)+coalesce(octet_length(p_ink::text),0)+coalesce((select sum(octet_length(prior.typed_answer)+coalesce(octet_length(prior.ink::text),0)) from ppp_homework_private.personalised_answer prior where prior.homework_id=p_homework_id and prior.student_id=auth.uid()),0)>10000000
  or not exists(select 1 from ppp_homework_private.parts(r.snapshot) p where p->>'id'=p_question_id) then raise exception 'Invalid answer' using errcode='22023'; end if;
 insert into ppp_homework_private.personalised_answer(homework_id,student_id,question_id,typed_answer,ink) values(p_homework_id,auth.uid(),p_question_id,p_typed_answer,p_ink) returning * into a;
 return to_jsonb(a)-'student_id'-'homework_id';
end $$;

create function public.student_submit_personalised_homework(p_homework_id uuid,p_marks jsonb) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare r ppp_homework_private.personalised_recipient%rowtype; p jsonb; m jsonb;
begin
 select * into r from ppp_homework_private.personalised_recipient where homework_id=p_homework_id and student_id=auth.uid() for update;
 if not found or r.started_at is null or not exists(select 1 from ppp_teacher_private.members m where m.class_id=r.class_id and m.student_id=auth.uid()) then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if r.submitted_at is null then
  if jsonb_typeof(p_marks) is distinct from 'object' then raise exception 'Invalid marks' using errcode='22023'; end if;
  for p in select * from ppp_homework_private.parts(r.snapshot) loop
   m := p_marks->(p->>'id');
   if jsonb_typeof(m) is distinct from 'number' or m::text !~ '^[0-9]{1,3}$' or (m::text)::integer > (p->>'maxMarks')::integer then raise exception 'Invalid or missing mark' using errcode='22023'; end if;
   update ppp_homework_private.personalised_answer set mark=(m::text)::integer where homework_id=p_homework_id and student_id=auth.uid() and question_id=p->>'id';
   if not found then raise exception 'Open each mark scheme before submitting' using errcode='22023'; end if;
  end loop;
  if (select count(*) from jsonb_object_keys(p_marks)) <> (select count(*) from ppp_homework_private.parts(r.snapshot)) then raise exception 'Unexpected mark' using errcode='22023'; end if;
  update ppp_homework_private.personalised_recipient set submitted_at=clock_timestamp() where homework_id=p_homework_id and student_id=auth.uid() returning * into r;
 end if;
 return jsonb_build_object('submitted_at',r.submitted_at,'answers',coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark)) from ppp_homework_private.personalised_answer a where a.homework_id=p_homework_id and a.student_id=auth.uid()),'[]'::jsonb));
end $$;

create function public.teacher_personalised_results(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path=pg_catalog,ppp_homework_private,ppp_teacher_private as $$
declare h ppp_homework_private.personalised%rowtype;
begin
 select * into h from ppp_homework_private.personalised where id=p_homework_id;
 if not found or not coalesce(ppp_teacher_private.is_teacher(h.class_id),false) or h.teacher_id is distinct from auth.uid() then raise exception 'Homework unavailable' using errcode='42501'; end if;
 return jsonb_build_object('homework_id',h.id,'class_id',h.class_id,'title',h.title,'kind',h.kind,'subject_id',h.subject_id,'due_at',h.due_at,'recipients',coalesce((
 select jsonb_agg(jsonb_build_object('student_id',r.student_id,'started_at',r.started_at,'submitted_at',r.submitted_at,'empty',r.pinned_at is not null and r.snapshot is null,
 'snapshot',case when r.submitted_at is not null then r.snapshot else null end,
 'answers',case when r.submitted_at is not null then coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'mark',a.mark)) from ppp_homework_private.personalised_answer a where a.homework_id=r.homework_id and a.student_id=r.student_id),'[]'::jsonb) else null end) order by r.student_id)
 from ppp_homework_private.personalised_recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=h.id),'[]'::jsonb),'marking','self-marked');
end $$;
revoke all on function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,uuid[],jsonb),public.teacher_list_personalised_homework(uuid),public.student_list_personalised_homework(),public.student_pin_personalised_homework(uuid),public.student_reveal_personalised_answer(uuid,text,text,jsonb),public.student_submit_personalised_homework(uuid,jsonb),public.teacher_personalised_results(uuid) from public,anon;
grant execute on function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,uuid[],jsonb),public.teacher_list_personalised_homework(uuid),public.student_list_personalised_homework(),public.student_pin_personalised_homework(uuid),public.student_reveal_personalised_answer(uuid,text,text,jsonb),public.student_submit_personalised_homework(uuid,jsonb),public.teacher_personalised_results(uuid) to authenticated;
