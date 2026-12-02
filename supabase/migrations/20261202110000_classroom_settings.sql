-- Classroom subject, settings and overview (teacher terminal, approved 2026-12-01).
-- Each class is for exactly one subject. Settings are class-wide; the homework form
-- reads default_marking / default_scheme_visibility as its starting choices.
-- Written to work whether or not the class-join (subject_id, joining_open) and
-- shared-classes (class_teachers) migrations have run first.

alter table ppp_teacher_private.classes add column if not exists subject_id text;
alter table ppp_teacher_private.classes add column if not exists joining_open boolean not null default true;
alter table ppp_teacher_private.classes
  add column if not exists accept_late boolean not null default true,
  add column if not exists show_class_average boolean not null default false,
  add column if not exists mark_by_question boolean not null default false,
  add column if not exists archived boolean not null default false,
  add column if not exists default_marking text not null default 'self',
  add column if not exists default_scheme_visibility text not null default 'each';
alter table ppp_teacher_private.classes
  drop constraint if exists classes_subject_id_check,
  add constraint classes_subject_id_check check (subject_id is null or subject_id ~ '^[A-Z0-9_]{3,60}$'),
  drop constraint if exists classes_default_marking_check,
  add constraint classes_default_marking_check check (default_marking in ('self','ai','teacher')),
  drop constraint if exists classes_default_scheme_visibility_check,
  add constraint classes_default_scheme_visibility_check check (default_scheme_visibility in ('each','after_submit','never')),
  -- Self-marking needs the mark scheme, as on homework itself.
  drop constraint if exists classes_self_marking_needs_scheme,
  add constraint classes_self_marking_needs_scheme check (default_marking <> 'self' or default_scheme_visibility <> 'never');

-- 1. Creating a class now takes its subject ------------------------------------
drop function if exists public.teacher_create_class(text);
create function public.teacher_create_class(p_name text, p_subject_id text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype; code text; tries integer := 0;
begin
  if auth.uid() is null or not exists (select 1 from ppp_teacher_private.staff where user_id = auth.uid()) then
    raise sqlstate 'PT403' using message = 'Not available'; end if;
  p_name := btrim(p_name);
  if p_name is null or char_length(p_name) not between 1 and 100 then raise sqlstate 'PT400' using message = 'Invalid class name'; end if;
  if p_subject_id is null or p_subject_id !~ '^[A-Z0-9_]{3,60}$' then raise sqlstate 'PT400' using message = 'Choose a subject'; end if;
  loop
    code := upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 10));
    begin
      insert into ppp_teacher_private.classes(teacher_id,name,join_code,subject_id) values (auth.uid(),p_name,code,p_subject_id) returning * into c;
      exit;
    exception when unique_violation then
      tries := tries + 1; if tries >= 10 then raise; end if;
    end;
  end loop;
  return jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'ai_enabled',c.ai_enabled,'subject_id',c.subject_id);
end $$;

-- 2. Class lists and the class record carry the settings ------------------------
create or replace function ppp_teacher_private.class_json(c ppp_teacher_private.classes) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id',c.id,'name',c.name,'join_code',c.join_code,'subject_id',c.subject_id,
    'ai_enabled',c.ai_enabled,'joining_open',c.joining_open,'accept_late',c.accept_late,
    'show_class_average',c.show_class_average,'mark_by_question',c.mark_by_question,'archived',c.archived,
    'default_marking',c.default_marking,'default_scheme_visibility',c.default_scheme_visibility,
    'is_owner',c.teacher_id = auth.uid())
$$;
revoke all on function ppp_teacher_private.class_json(ppp_teacher_private.classes) from public, anon, authenticated;

create or replace function public.teacher_classes() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(ppp_teacher_private.class_json(c) order by c.archived, c.created_at, c.id),'[]'::jsonb)
 from ppp_teacher_private.classes c where ppp_teacher_private.is_teacher(c.id)
$$;

-- Same as the homework rework's version (no groups), plus the settings.
create or replace function public.teacher_class(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare result jsonb;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 select ppp_teacher_private.class_json(c) || jsonb_build_object(
 'members',coalesce((select jsonb_agg(jsonb_build_object('student_id',m.student_id,'sharing',m.sharing,
   'display_name',coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''),'Student')) order by m.joined_at,m.student_id)
   from ppp_teacher_private.members m join auth.users u on u.id=m.student_id where m.class_id=c.id),'[]'::jsonb)) into result
 from ppp_teacher_private.classes c where c.id=p_class_id;
 return result;
end $$;

-- 3. Settings -----------------------------------------------------------------
-- Any teacher of the class can change settings. Null leaves a setting as it is.
-- The subject can change only while the class has no homework.
create function public.teacher_update_class(p_class_id uuid, p_name text default null, p_subject_id text default null,
  p_joining_open boolean default null, p_accept_late boolean default null, p_show_class_average boolean default null,
  p_mark_by_question boolean default null, p_default_marking text default null, p_default_scheme_visibility text default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 select * into c from ppp_teacher_private.classes where id = p_class_id for update;
 if p_name is not null then
   p_name := btrim(p_name);
   if char_length(p_name) not between 1 and 100 then raise sqlstate 'PT400' using message = 'Invalid class name'; end if;
 end if;
 if p_subject_id is not null and p_subject_id is distinct from c.subject_id then
   if p_subject_id !~ '^[A-Z0-9_]{3,60}$' then raise sqlstate 'PT400' using message = 'Invalid subject'; end if;
   if exists (select 1 from ppp_homework_private.homework h where h.class_id = p_class_id)
     or exists (select 1 from ppp_homework_private.personalised h where h.class_id = p_class_id) then
     raise sqlstate 'PT409' using message = 'The subject cannot change once homework has been set. Make a new class for another subject.'; end if;
 end if;
 if p_default_marking = 'ai' and not c.ai_enabled then
   raise sqlstate 'PT400' using message = 'Switch on Allow AI marking first'; end if;
 if coalesce(p_default_marking, c.default_marking) = 'self' and coalesce(p_default_scheme_visibility, c.default_scheme_visibility) = 'never' then
   raise sqlstate 'PT400' using message = 'Self-marked homework needs pupils to see the mark scheme'; end if;
 update ppp_teacher_private.classes set
   name = coalesce(p_name, name), subject_id = coalesce(p_subject_id, subject_id),
   joining_open = coalesce(p_joining_open, joining_open), accept_late = coalesce(p_accept_late, accept_late),
   show_class_average = coalesce(p_show_class_average, show_class_average), mark_by_question = coalesce(p_mark_by_question, mark_by_question),
   default_marking = coalesce(p_default_marking, default_marking), default_scheme_visibility = coalesce(p_default_scheme_visibility, default_scheme_visibility)
 where id = p_class_id returning * into c;
 return ppp_teacher_private.class_json(c);
end $$;

-- Switching AI off also moves an "AI marked" default back to self-marking.
create or replace function public.teacher_set_ai(p_class_id uuid, p_enabled boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message='Class unavailable'; end if;
 if p_enabled is null then raise sqlstate 'PT400' using message='Invalid request'; end if;
 update ppp_teacher_private.classes set ai_enabled = p_enabled,
   default_marking = case when not p_enabled and default_marking = 'ai' then 'self' else default_marking end,
   default_scheme_visibility = case when not p_enabled and default_marking = 'ai' and default_scheme_visibility = 'never' then 'after_submit' else default_scheme_visibility end
 where id = p_class_id;
end $$;

create function public.teacher_new_join_code(p_class_id uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare code text; tries integer := 0;
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 loop
   code := upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 10));
   begin
     update ppp_teacher_private.classes set join_code = code where id = p_class_id;
     exit;
   exception when unique_violation then
     tries := tries + 1; if tries >= 10 then raise; end if;
   end;
 end loop;
 return jsonb_build_object('join_code', code);
end $$;

-- Archived classes leave the class list's main section, refuse new homework and new
-- pupils, and keep everything else. Any teacher of the class can archive or restore.
create function public.teacher_archive_class(p_class_id uuid, p_archived boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if p_archived is null then raise sqlstate 'PT400' using message = 'Invalid request'; end if;
 update ppp_teacher_private.classes set archived = p_archived where id = p_class_id;
end $$;

-- Only the class owner (classes.teacher_id; a hand-over updates it) can delete.
-- Homework, answers, marks and memberships go with it through on delete cascade.
create function public.teacher_delete_class(p_class_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not ppp_teacher_private.is_teacher(p_class_id)
   or not exists (select 1 from ppp_teacher_private.classes where id = p_class_id and teacher_id = auth.uid()) then
   raise sqlstate 'PT404' using message = 'Only the class owner can delete this class'; end if;
 delete from ppp_teacher_private.classes where id = p_class_id;
end $$;

-- 4. Rules the settings switch on, as triggers so the homework RPCs stay unchanged --
create or replace function ppp_teacher_private.refuse_archived_homework() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
 if exists (select 1 from ppp_teacher_private.classes where id = new.class_id and archived) then
   raise sqlstate 'PT409' using message = 'This class is archived. Restore it in Classroom settings to set homework.'; end if;
 return new;
end $$;
revoke all on function ppp_teacher_private.refuse_archived_homework() from public, anon, authenticated;
drop trigger if exists homework_refuse_archived on ppp_homework_private.homework;
create trigger homework_refuse_archived before insert on ppp_homework_private.homework
  for each row execute function ppp_teacher_private.refuse_archived_homework();
drop trigger if exists personalised_refuse_archived on ppp_homework_private.personalised;
create trigger personalised_refuse_archived before insert on ppp_homework_private.personalised
  for each row execute function ppp_teacher_private.refuse_archived_homework();

-- "Accept late hand-ins" off: a pupil cannot hand in after their due time. A pupil's
-- own extended due date (recipient.due_at, from the manage-homework migration) counts.
create or replace function ppp_teacher_private.refuse_late_hand_in() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_due timestamptz;
begin
 if old.submitted_at is not null or new.submitted_at is null then return new; end if;
 if tg_table_name = 'recipient' then select h.due_at into v_due from ppp_homework_private.homework h where h.id = new.homework_id;
 else select h.due_at into v_due from ppp_homework_private.personalised h where h.id = new.homework_id; end if;
 v_due := coalesce((to_jsonb(new)->>'due_at')::timestamptz, v_due);
 if new.submitted_at > v_due and exists (select 1 from ppp_teacher_private.classes c where c.id = new.class_id and not c.accept_late) then
   raise sqlstate 'PT409' using message = 'This homework closed at its due time, so it can no longer be handed in.'; end if;
 return new;
end $$;
revoke all on function ppp_teacher_private.refuse_late_hand_in() from public, anon, authenticated;
drop trigger if exists recipient_refuse_late on ppp_homework_private.recipient;
create trigger recipient_refuse_late before update of submitted_at on ppp_homework_private.recipient
  for each row execute function ppp_teacher_private.refuse_late_hand_in();
drop trigger if exists personalised_recipient_refuse_late on ppp_homework_private.personalised_recipient;
create trigger personalised_recipient_refuse_late before update of submitted_at on ppp_homework_private.personalised_recipient
  for each row execute function ppp_teacher_private.refuse_late_hand_in();

-- 5. Class overview -------------------------------------------------------------
-- Every homework (both kinds) with hand-in counts, answers still waiting for a
-- teacher's mark (teacher- or AI-marked homework only), the class average once it
-- is due, and who set it when that was another teacher.
create function public.teacher_class_overview(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
 perform set_config('response.headers','[{"Cache-Control":"private, no-store"}]',true);
 if not ppp_teacher_private.is_teacher(p_class_id) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 return jsonb_build_object('homework', coalesce((select jsonb_agg(x order by x->>'due_at') from (
  select jsonb_build_object('homework_id',h.id,'personalised',false,'title',h.title,'kind',h.kind,'due_at',h.due_at,
    'marking',to_jsonb(h)->>'marking',
    'set_by',case when h.teacher_id is distinct from auth.uid() then (select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''),'Another teacher') from auth.users u where u.id = h.teacher_id) end,
    'recipients',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id),
    'submitted',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id and r.submitted_at is not null),
    'started',(select count(*) from ppp_homework_private.recipient r where r.homework_id=h.id and r.submitted_at is null and r.started_at is not null),
    'to_review',case when coalesce(to_jsonb(h)->>'marking','self') = 'self' then 0 else (select count(*) from ppp_homework_private.answer a
       join ppp_homework_private.recipient r on r.homework_id=a.homework_id and r.student_id=a.student_id and r.submitted_at is not null
       where a.homework_id=h.id and not exists (select 1 from ppp_homework_private.review v where v.homework_id=a.homework_id and v.student_id=a.student_id and v.question_id=a.question_id)) end,
    'average_pct',case when h.due_at < statement_timestamp() then (select round(100.0 * sum(coalesce(v.mark,a.mark)) / nullif(sum((p->>'maxMarks')::numeric),0))
       from ppp_homework_private.answer a
       join ppp_homework_private.recipient r on r.homework_id=a.homework_id and r.student_id=a.student_id and r.submitted_at is not null
       join lateral (select g from jsonb_array_elements(h.snapshot->'groups') g) gg on true
       join lateral jsonb_array_elements(gg.g->'parts') p on p->>'id' = a.question_id
       left join ppp_homework_private.review v on v.homework_id=a.homework_id and v.student_id=a.student_id and v.question_id=a.question_id
       where a.homework_id=h.id and coalesce(v.mark,a.mark) is not null and jsonb_typeof(p->'maxMarks')='number') end) x
  from ppp_homework_private.homework h where h.class_id=p_class_id
  union all
  select jsonb_build_object('homework_id',h.id,'personalised',true,'title',h.title,'kind',h.kind,'due_at',h.due_at,
    'marking',to_jsonb(h)->>'marking',
    'set_by',case when h.teacher_id is distinct from auth.uid() then (select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''),'Another teacher') from auth.users u where u.id = h.teacher_id) end,
    'recipients',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id),
    'submitted',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id and r.submitted_at is not null),
    'started',(select count(*) from ppp_homework_private.personalised_recipient r where r.homework_id=h.id and r.submitted_at is null and r.started_at is not null),
    'to_review',case when coalesce(to_jsonb(h)->>'marking','self') = 'self' then 0 else (select count(*) from ppp_homework_private.personalised_answer a
       join ppp_homework_private.personalised_recipient r on r.homework_id=a.homework_id and r.student_id=a.student_id and r.submitted_at is not null
       where a.homework_id=h.id and not exists (select 1 from ppp_homework_private.personalised_review v where v.homework_id=a.homework_id and v.student_id=a.student_id and v.question_id=a.question_id)) end,
    'average_pct',null)
  from ppp_homework_private.personalised h where h.class_id=p_class_id) s(x)), '[]'::jsonb));
end $$;

-- 6. Pupils: the class average after the due date, when the teacher allows it -------
create function public.student_class_average(p_homework_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare h ppp_homework_private.homework%rowtype; v numeric; n bigint;
begin
 select * into h from ppp_homework_private.homework where id = p_homework_id;
 if not found or not exists (select 1 from ppp_homework_private.recipient r where r.homework_id = h.id and r.student_id = auth.uid())
   or not exists (select 1 from ppp_teacher_private.classes c where c.id = h.class_id and c.show_class_average)
   or h.due_at > statement_timestamp() then return null; end if;
 select round(100.0 * sum(coalesce(rv.mark,a.mark)) / nullif(sum((p->>'maxMarks')::numeric),0)), count(distinct a.student_id) into v, n
   from ppp_homework_private.answer a
   join ppp_homework_private.recipient r on r.homework_id=a.homework_id and r.student_id=a.student_id and r.submitted_at is not null
   join lateral (select g from jsonb_array_elements(h.snapshot->'groups') g) gg on true
   join lateral jsonb_array_elements(gg.g->'parts') p on p->>'id' = a.question_id
   left join ppp_homework_private.review rv on rv.homework_id=a.homework_id and rv.student_id=a.student_id and rv.question_id=a.question_id
   where a.homework_id=h.id and coalesce(rv.mark,a.mark) is not null and jsonb_typeof(p->'maxMarks')='number';
 -- Too few pupils would let a pupil work out a classmate's score.
 if n < 3 then return null; end if;
 return jsonb_build_object('average_pct', v, 'pupils', n);
end $$;

revoke all on function public.teacher_create_class(text,text), public.teacher_update_class(uuid,text,text,boolean,boolean,boolean,boolean,text,text),
 public.teacher_new_join_code(uuid), public.teacher_archive_class(uuid,boolean), public.teacher_delete_class(uuid),
 public.teacher_class_overview(uuid), public.student_class_average(uuid) from public, anon;
grant execute on function public.teacher_create_class(text,text), public.teacher_update_class(uuid,text,text,boolean,boolean,boolean,boolean,text,text),
 public.teacher_new_join_code(uuid), public.teacher_archive_class(uuid,boolean), public.teacher_delete_class(uuid),
 public.teacher_class_overview(uuid), public.student_class_average(uuid) to authenticated;
