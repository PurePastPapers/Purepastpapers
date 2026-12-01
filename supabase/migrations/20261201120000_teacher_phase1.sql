-- Phase 1: isolated teacher accounts and opt-in class sharing. No existing
-- progress policies or tables are changed. Staff are provisioned by an operator.
create schema ppp_teacher_private;
revoke all on schema ppp_teacher_private from public, anon, authenticated;

create table ppp_teacher_private.staff (
  user_id uuid primary key references auth.users(id) on delete cascade
);
create table ppp_teacher_private.classes (
  id uuid primary key default gen_random_uuid(),
  teacher_id uuid not null references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 100),
  join_code text not null unique check (join_code ~ '^[A-F0-9]{10}$'),
  ai_enabled boolean not null default false,
  created_at timestamptz not null default now()
);
create table ppp_teacher_private.members (
  class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
  student_id uuid not null references auth.users(id) on delete cascade,
  sharing boolean not null default false,
  joined_at timestamptz not null default now(),
  primary key (class_id, student_id)
);
create table ppp_teacher_private.groups (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 100),
  unique (id, class_id), unique (class_id, name)
);
create table ppp_teacher_private.group_members (
  group_id uuid not null,
  class_id uuid not null,
  student_id uuid not null,
  primary key (group_id, student_id),
  foreign key (group_id, class_id) references ppp_teacher_private.groups(id, class_id) on delete cascade,
  foreign key (class_id, student_id) references ppp_teacher_private.members(class_id, student_id) on delete cascade
);
alter table ppp_teacher_private.staff enable row level security;
alter table ppp_teacher_private.classes enable row level security;
alter table ppp_teacher_private.members enable row level security;
alter table ppp_teacher_private.groups enable row level security;
alter table ppp_teacher_private.group_members enable row level security;
revoke all on all tables in schema ppp_teacher_private from public, anon, authenticated;

-- Private helpers are not callable by browser roles. All authorization is
-- checked inside each public security-definer entry point.
create function ppp_teacher_private.is_teacher(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1 from ppp_teacher_private.classes c join ppp_teacher_private.staff s on s.user_id = c.teacher_id
    where c.id = p_class and c.teacher_id = auth.uid())
$$;
revoke all on function ppp_teacher_private.is_teacher(uuid) from public, anon, authenticated;

create function public.teacher_status() returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('is_teacher', auth.uid() is not null and exists
    (select 1 from ppp_teacher_private.staff where user_id = auth.uid()))
$$;
create function public.teacher_create_class(p_name text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype; code text; tries integer := 0;
begin
  if auth.uid() is null or not exists (select 1 from ppp_teacher_private.staff where user_id = auth.uid()) then
    raise sqlstate 'PT403' using message = 'Not available'; end if;
  p_name := btrim(p_name);
  if p_name is null or char_length(p_name) not between 1 and 100 then raise sqlstate 'PT400' using message = 'Invalid class name'; end if;
  loop
    code := upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 10));
    begin
      insert into ppp_teacher_private.classes(teacher_id,name,join_code) values (auth.uid(),p_name,code) returning * into c;
      exit;
    exception when unique_violation then
      tries := tries + 1; if tries >= 10 then raise; end if;
    end;
  end loop;
  return jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'ai_enabled',c.ai_enabled);
end $$;
create function public.teacher_classes() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'ai_enabled',c.ai_enabled) order by c.created_at,c.id),'[]'::jsonb)
 from ppp_teacher_private.classes c where ppp_teacher_private.is_teacher(c.id)
$$;
create function public.teacher_join_class(p_code text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
 if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
 select * into c from ppp_teacher_private.classes where join_code = upper(btrim(p_code));
 if not found or c.teacher_id = auth.uid() or not exists (select 1 from ppp_teacher_private.staff where user_id = c.teacher_id) then
   raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 insert into ppp_teacher_private.members(class_id,student_id) values(c.id,auth.uid()) on conflict do nothing;
 return jsonb_build_object('id',c.id,'name',c.name,'sharing', (select sharing from ppp_teacher_private.members where class_id=c.id and student_id=auth.uid()));
end $$;
create function public.teacher_my_classes() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(jsonb_build_object('id',c.id,'name',c.name,'sharing',m.sharing) order by c.created_at,c.id),'[]'::jsonb)
 from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id=m.class_id
 where m.student_id=auth.uid()
$$;
create function public.teacher_set_sharing(p_class_id uuid,p_enabled boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if p_enabled is null or auth.uid() is null then raise sqlstate 'PT400' using message = 'Invalid request'; end if;
 update ppp_teacher_private.members set sharing=p_enabled where class_id=p_class_id and student_id=auth.uid();
 if not found then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
end $$;
create function public.teacher_class(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare result jsonb;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 select jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'ai_enabled',c.ai_enabled,
 'members',coalesce((select jsonb_agg(jsonb_build_object('student_id',m.student_id,'sharing',m.sharing,
   'display_name',coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''),'Student')) order by m.joined_at,m.student_id)
   from ppp_teacher_private.members m join auth.users u on u.id=m.student_id where m.class_id=c.id),'[]'::jsonb),
 'groups',coalesce((select jsonb_agg(jsonb_build_object('id',g.id,'name',g.name,'student_ids',coalesce(
   (select jsonb_agg(gm.student_id order by gm.student_id) from ppp_teacher_private.group_members gm where gm.group_id=g.id),'[]'::jsonb)) order by g.name,g.id)
   from ppp_teacher_private.groups g where g.class_id=c.id),'[]'::jsonb)) into result
 from ppp_teacher_private.classes c where c.id=p_class_id;
 return result;
end $$;
create function public.teacher_remove_member(p_class_id uuid,p_student_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 delete from ppp_teacher_private.members where class_id=p_class_id and student_id=p_student_id;
end $$;
create function public.teacher_leave_class(p_class_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if auth.uid() is null then raise sqlstate 'PT403' using message='Not available'; end if;
 delete from ppp_teacher_private.members where class_id=p_class_id and student_id=auth.uid();
end $$;
create function public.teacher_create_group(p_class_id uuid,p_name text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare g ppp_teacher_private.groups%rowtype;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message='Class unavailable'; end if;
 p_name := btrim(p_name);
 if p_name is null or char_length(p_name) not between 1 and 100 then raise sqlstate 'PT400' using message='Invalid group name'; end if;
 insert into ppp_teacher_private.groups(class_id,name) values(p_class_id,p_name) returning * into g;
 return jsonb_build_object('id',g.id,'name',g.name,'student_ids','[]'::jsonb);
end $$;
create function public.teacher_set_group_member(p_group_id uuid,p_student_id uuid,p_enabled boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare cid uuid;
begin
 select class_id into cid from ppp_teacher_private.groups where id=p_group_id;
 if not coalesce(ppp_teacher_private.is_teacher(cid),false) then raise sqlstate 'PT404' using message='Group unavailable'; end if;
 if p_enabled is null or not exists(select 1 from ppp_teacher_private.members where class_id=cid and student_id=p_student_id) then
   raise sqlstate 'PT400' using message='Member unavailable'; end if;
 if p_enabled then insert into ppp_teacher_private.group_members(group_id,class_id,student_id) values(p_group_id,cid,p_student_id) on conflict do nothing;
 else delete from ppp_teacher_private.group_members where group_id=p_group_id and student_id=p_student_id; end if;
end $$;
create function public.teacher_delete_group(p_group_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare cid uuid;
begin
 select class_id into cid from ppp_teacher_private.groups where id=p_group_id;
 if not coalesce(ppp_teacher_private.is_teacher(cid),false) then raise sqlstate 'PT404' using message='Group unavailable'; end if;
 delete from ppp_teacher_private.groups where id=p_group_id;
end $$;
create function public.teacher_set_ai(p_class_id uuid,p_enabled boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message='Class unavailable'; end if;
 if p_enabled is null then raise sqlstate 'PT400' using message='Invalid request'; end if;
 update ppp_teacher_private.classes set ai_enabled=p_enabled where id=p_class_id;
end $$;
-- Aggregate counts only; never return answers, handwriting, raw snapshots or
-- unvalidated student-provided text. Revocation is checked on every call.
create function public.teacher_student_summary(p_class_id uuid,p_student_id uuid) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare doc jsonb; updated timestamptz; attempts bigint; saved bigint; papers bigint; reviews bigint;
  activity jsonb; last_practised timestamptz; recent bigint;
begin
 perform set_config('response.headers','[{"Cache-Control":"private, no-store"}]',true);
 if not ppp_teacher_private.is_teacher(p_class_id) or not exists
   (select 1 from ppp_teacher_private.members where class_id=p_class_id and student_id=p_student_id and sharing) then
   raise sqlstate 'PT404' using message='Summary unavailable'; end if;
 select progress,updated_at into doc,updated from public.user_progress where user_id=p_student_id;
 select count(*) into attempts from ppp_study_private.items(doc->'question_attempts');
 select count(*) into saved from ppp_study_private.items(doc->'saved_answers');
 select count(*) into papers from ppp_study_private.items(doc->'paper_attempts');
 select count(*) into reviews from public.flashcard_reviews where user_id=p_student_id;
 -- Subject IDs are allowlisted; no answer, question ID or arbitrary text is
 -- returned. Results are activity totals, not latest-per-question mastery.
 with entries as materialized (
   select entry, false as waiting from ppp_study_private.items(doc->'question_attempts') as x(entry)
   union all
   select entry, true from ppp_study_private.items(doc->'saved_answers') as x(entry)
 ), projected as materialized (
   select case when entry->>'subject_id' = any (array[
       'EDX_ALEVEL_MATH_9MA0','EDX_ALEVEL_FMATH_9FM0','EDX_ALEVEL_BIOL_9BN0','OCR_ALEVEL_CHEM_H432',
       'EDX_ALEVEL_PHYS_9PH0','OCR_ALEVEL_CS_H446','AQA_ALEVEL_GEOG_7037','EDX_ALEVEL_HIST_9HI0',
       'AQA_ALEVEL_POL_7152','EDX_ALEVEL_ENGLIT_9ET0','AQA_ALEVEL_PSYCH_7182','AQA_ALEVEL_SOC_7192',
       'EDUQAS_ALEVEL_FILM_A670QS','EDUQAS_ALEVEL_DRAMA_A690QS','AQA_ALEVEL_SPAN_7692','AQA_ALEVEL_ART_7202',
       'OCR_L3_BUS_CTEC','OCR_L3_IT_AAQ','OCR_L3_SPORT_CTEC','OCR_L3_APPSCI_AAQ',
       'EDX_GCSE_MATH_1MA1','EDX_GCSE_COMBSCI_1SC0','EDX_GCSE_BIOL_1BI0','EDX_GCSE_CHEM_1CH0',
       'EDX_GCSE_PHYS_1PH0','OCR_GCSE_CS_J277','AQA_GCSE_ENGLANG_8700','EDUQAS_GCSE_ENGLIT_C720QS',
       'AQA_GCSE_GEOG_8035','OCR_GCSE_HIST_J411','AQA_GCSE_RS_8062','EDX_GCSE_SPAN_1SP1',
       'EDX_GCSE_BUS_1BS0','AQA_GCSE_PSYCH_8182','EDUQAS_GCSE_DRAMA_C690QS','OCR_GCSE_PE_J587',
       'OCR_GCSE_SPORT_J829','OCR_GCSE_SPORT_J828','EDUQAS_GCSE_FOOD_C560P1','AQA_GCSE_ART_8201']) then entry->>'subject_id' end as subject_id,
     coalesce(ppp_study_private.study_time(entry->>'answered_at'),
       ppp_study_private.study_time(entry->>'timestamp'),
       ppp_study_private.study_time(entry->>'updated_at')) as activity_at,
     waiting, case when entry->>'marked_by' = 'ai-suggested' then 'AI-marked'
       when entry->>'marked_by' = 'self' or not (entry ? 'marked_by') then 'Self-marked' end as provenance,
     case when jsonb_typeof(entry->'marks_awarded')='number' then (entry->>'marks_awarded')::numeric end as awarded,
     case when jsonb_typeof(entry->'max_marks')='number' then (entry->>'max_marks')::numeric end as maximum
   from entries
 ), valid as materialized (
   select * from projected where activity_at <= statement_timestamp()
 ), grouped as (
   select subject_id, count(*) as activity_count, max(activity_at) as last_practised,
     count(*) filter (where activity_at >= statement_timestamp() - interval '7 days') as last_7_days
   from valid where subject_id is not null group by subject_id
 ), scores as (
   select subject_id, provenance, count(*) as scored_attempts,
     sum(awarded) as marks_awarded, sum(maximum) as max_marks, sum(maximum-awarded) as marks_lost
   from valid where subject_id is not null and not waiting and provenance is not null
     and maximum between 1 and 10000 and awarded between 0 and maximum
   group by subject_id,provenance
 )
 select (select max(activity_at) from valid),
   (select count(*) from valid where activity_at >= statement_timestamp() - interval '7 days'),
   coalesce((select jsonb_agg(jsonb_build_object('subject_id',g.subject_id,'activity_count',g.activity_count,
     'last_practised',g.last_practised,'last_7_days',g.last_7_days,
     'scores',coalesce((select jsonb_agg(jsonb_build_object('provenance',s.provenance,
       'scored_attempts',s.scored_attempts,'marks_awarded',s.marks_awarded,'max_marks',s.max_marks,'marks_lost',s.marks_lost)
       order by s.provenance) from scores s where s.subject_id=g.subject_id),'[]'::jsonb)) order by g.subject_id)
     from grouped g),'[]'::jsonb)
 into last_practised,recent,activity;
 return jsonb_build_object('progress_updated_at',updated,'question_attempts',attempts,'saved_answers',saved,
   'paper_attempts',papers,'flashcard_reviews',reviews,'last_practised',last_practised,
   'activity_last_7_days',recent,'subjects',activity);
end $$;

revoke all on function public.teacher_status(), public.teacher_create_class(text), public.teacher_classes(),
 public.teacher_join_class(text), public.teacher_my_classes(), public.teacher_set_sharing(uuid,boolean),
 public.teacher_class(uuid), public.teacher_remove_member(uuid,uuid), public.teacher_leave_class(uuid),
 public.teacher_create_group(uuid,text), public.teacher_set_group_member(uuid,uuid,boolean),
 public.teacher_delete_group(uuid), public.teacher_set_ai(uuid,boolean), public.teacher_student_summary(uuid,uuid)
 from public, anon, authenticated;
grant execute on function public.teacher_status(), public.teacher_create_class(text), public.teacher_classes(),
 public.teacher_join_class(text), public.teacher_my_classes(), public.teacher_set_sharing(uuid,boolean),
 public.teacher_class(uuid), public.teacher_remove_member(uuid,uuid), public.teacher_leave_class(uuid),
 public.teacher_create_group(uuid,text), public.teacher_set_group_member(uuid,uuid,boolean),
 public.teacher_delete_group(uuid), public.teacher_set_ai(uuid,boolean), public.teacher_student_summary(uuid,uuid)
 to authenticated;
