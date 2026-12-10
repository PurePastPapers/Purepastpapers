-- Paper answers: a pupil who answers on paper attaches a PDF or photos. The browser turns
-- them into JPEG pages (about 250 KB each) and uploads them to the private
-- `paper-answers` bucket under <user id>/<random>.jpg. public.paper_answers lists which
-- pages belong to which answer:
--   practice|<attempt id>|<question part id>
--   homework|<homework id>|<question id>     (set and personalised homework)
-- Pupils read and change only their own pages. A teacher can read the pages of a
-- homework answer from a pupil in a class they teach. Homework pages are fixed once
-- that answer is locked (saved, mark scheme opened or handed in).

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('paper-answers', 'paper-answers', false, 1048576, array['image/jpeg'])
on conflict (id) do update
  set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

create table public.paper_answers (
  user_id uuid not null references auth.users (id) on delete cascade,
  answer_key text not null,
  pages jsonb not null,
  revision bigint not null default 1 check (revision > 0),
  updated_at timestamptz not null default now(),
  primary key (user_id, answer_key),
  constraint paper_answers_key_shape check (answer_key ~ '^(practice|homework)\|[^|]{1,128}\|[^|]{1,200}$'),
  constraint paper_answers_pages_shape check (
    jsonb_typeof(pages) = 'array' and jsonb_array_length(pages) between 1 and 6
  )
);

alter table public.paper_answers enable row level security;
revoke all on table public.paper_answers from anon, authenticated;
grant select on table public.paper_answers to authenticated;
create policy "Pupils read their own paper answers"
  on public.paper_answers for select to authenticated
  using ((select auth.uid()) = user_id);

create schema if not exists ppp_paper_private;
revoke all on schema ppp_paper_private from public, anon;
grant usage on schema ppp_paper_private to authenticated;

-- Homework id and question for a homework key, or null.
create or replace function ppp_paper_private.homework_of(p_key text)
returns uuid language sql immutable set search_path = '' as $$
  select case when p_key ~ '^homework\|[0-9a-fA-F-]{36}\|' then split_part(p_key, '|', 2)::uuid end
$$;

-- True when the pupil's homework answer is locked (or the homework handed in / not theirs).
create or replace function ppp_paper_private.homework_locked(p_student uuid, p_key text)
returns boolean language plpgsql stable security definer set search_path = '' as $$
declare v_hw uuid := ppp_paper_private.homework_of(p_key); v_q text := split_part(p_key, '|', 3);
begin
  if v_hw is null then return true; end if;
  if exists (select 1 from ppp_homework_private.recipient r where r.homework_id = v_hw and r.student_id = p_student) then
    return exists (select 1 from ppp_homework_private.recipient r where r.homework_id = v_hw and r.student_id = p_student and (r.submitted_at is not null or r.started_at is null))
      or exists (select 1 from ppp_homework_private.answer a where a.homework_id = v_hw and a.student_id = p_student and a.question_id = v_q);
  end if;
  if exists (select 1 from ppp_homework_private.personalised_recipient r where r.homework_id = v_hw and r.student_id = p_student) then
    return exists (select 1 from ppp_homework_private.personalised_recipient r where r.homework_id = v_hw and r.student_id = p_student and (r.submitted_at is not null or r.started_at is null))
      or exists (select 1 from ppp_homework_private.personalised_answer a where a.homework_id = v_hw and a.student_id = p_student and a.question_id = v_q);
  end if;
  return true;
end $$;

-- True when the signed-in teacher teaches the class this pupil's homework was set to.
create or replace function ppp_paper_private.teacher_sees(p_student uuid, p_key text)
returns boolean language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1 from (
      select h.class_id from ppp_homework_private.homework h where h.id = ppp_paper_private.homework_of(p_key)
      union all
      select h.class_id from ppp_homework_private.personalised h where h.id = ppp_paper_private.homework_of(p_key)
    ) c
    where ppp_teacher_private.is_teacher(c.class_id)
      and exists (select 1 from ppp_teacher_private.members m where m.class_id = c.class_id and m.student_id = p_student)
  )
$$;

-- Storage checks. Object names are <owner id>/<random>.jpg.
create or replace function ppp_paper_private.can_upload()
returns boolean language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and (
    select count(*) from storage.objects o
    where o.bucket_id = 'paper-answers' and o.name like auth.uid()::text || '/%'
  ) < 400
$$;

create or replace function ppp_paper_private.can_read(p_name text)
returns boolean language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and (
    split_part(p_name, '/', 1) = auth.uid()::text
    or exists (
      select 1 from public.paper_answers pa
      where pa.user_id::text = split_part(p_name, '/', 1)
        and pa.answer_key like 'homework|%'
        and pa.pages @> jsonb_build_array(jsonb_build_object('path', p_name))
        and ppp_paper_private.teacher_sees(pa.user_id, pa.answer_key)
    )
  )
$$;

-- A pupil may delete their own pages unless they belong to a locked homework answer.
create or replace function ppp_paper_private.can_delete(p_name text)
returns boolean language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and split_part(p_name, '/', 1) = auth.uid()::text and not exists (
    select 1 from public.paper_answers pa
    where pa.user_id = auth.uid() and pa.answer_key like 'homework|%'
      and pa.pages @> jsonb_build_array(jsonb_build_object('path', p_name))
      and ppp_paper_private.homework_locked(pa.user_id, pa.answer_key)
  )
$$;

revoke all on all functions in schema ppp_paper_private from public, anon;
grant execute on all functions in schema ppp_paper_private to authenticated;

create policy "Pupils upload paper answer pages"
  on storage.objects for insert to authenticated
  with check (
    bucket_id = 'paper-answers'
    and name ~ '^[0-9a-f-]{36}/[A-Za-z0-9_-]{8,64}\.jpg$'
    and split_part(name, '/', 1) = (select auth.uid())::text
    and ppp_paper_private.can_upload()
  );
create policy "Pupils and their teachers read paper answer pages"
  on storage.objects for select to authenticated
  using (bucket_id = 'paper-answers' and ppp_paper_private.can_read(name));
create policy "Pupils delete their own paper answer pages"
  on storage.objects for delete to authenticated
  using (bucket_id = 'paper-answers' and ppp_paper_private.can_delete(name));

-- Save (or with no pages, remove) the page list of one answer. Returns the saved row.
create or replace function public.save_paper_answer(p_key text, p_pages jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_uid uuid := auth.uid(); v_row public.paper_answers%rowtype; v_page jsonb; v_total int;
begin
  if v_uid is null then raise exception 'Authentication required' using errcode = '28000'; end if;
  if p_key is null or p_key !~ '^(practice|homework)\|[^|]{1,128}\|[^|]{1,200}$' then
    raise exception 'Invalid answer' using errcode = '22023';
  end if;
  if p_key like 'homework|%' and ppp_paper_private.homework_locked(v_uid, p_key) then
    raise exception 'This answer is locked' using errcode = '55000';
  end if;
  if p_pages is null or jsonb_typeof(p_pages) <> 'array' or jsonb_array_length(p_pages) > 6 then
    raise exception 'Up to 6 pages' using errcode = '22023';
  end if;
  if jsonb_array_length(p_pages) = 0 then
    delete from public.paper_answers where user_id = v_uid and answer_key = p_key;
    return null;
  end if;
  for v_page in select value from jsonb_array_elements(p_pages) loop
    if jsonb_typeof(v_page) <> 'object'
      or (select count(*) from jsonb_object_keys(v_page)) <> 3
      or v_page->>'path' !~ ('^' || v_uid::text || '/[A-Za-z0-9_-]{8,64}\.jpg$')
      or jsonb_typeof(v_page->'width') <> 'number' or jsonb_typeof(v_page->'height') <> 'number'
      or (v_page->>'width')::numeric not between 1 and 4096 or (v_page->>'height')::numeric not between 1 and 4096
      or not exists (select 1 from storage.objects o where o.bucket_id = 'paper-answers' and o.name = v_page->>'path')
    then raise exception 'Invalid page' using errcode = '22023'; end if;
  end loop;
  if (select count(distinct value->>'path') from jsonb_array_elements(p_pages)) <> jsonb_array_length(p_pages) then
    raise exception 'Invalid page' using errcode = '22023';
  end if;
  select coalesce(sum(jsonb_array_length(pages)), 0) into v_total
    from public.paper_answers where user_id = v_uid and answer_key <> p_key;
  if v_total + jsonb_array_length(p_pages) > 300 then
    raise exception 'Your account has reached its limit for paper answer pages. Remove some older ones first.' using errcode = '54000';
  end if;
  insert into public.paper_answers (user_id, answer_key, pages)
  values (v_uid, p_key, p_pages)
  on conflict (user_id, answer_key) do update
    set pages = excluded.pages, revision = public.paper_answers.revision + 1, updated_at = now()
  returning * into v_row;
  return jsonb_build_object('answer_key', v_row.answer_key, 'pages', v_row.pages, 'revision', v_row.revision, 'updated_at', v_row.updated_at);
end $$;

-- Teacher view: paper pages of a homework, for one pupil or the whole class.
create or replace function public.teacher_paper_answers(p_homework_id uuid, p_student_id uuid default null)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object(
    'student_id', pa.user_id, 'question_id', split_part(pa.answer_key, '|', 3),
    'pages', pa.pages, 'revision', pa.revision)), '[]'::jsonb)
  from public.paper_answers pa
  where pa.answer_key like 'homework|' || p_homework_id::text || '|%'
    and (p_student_id is null or pa.user_id = p_student_id)
    and ppp_paper_private.teacher_sees(pa.user_id, pa.answer_key)
$$;

revoke all on function public.save_paper_answer(text, jsonb) from public, anon;
revoke all on function public.teacher_paper_answers(uuid, uuid) from public, anon;
grant execute on function public.save_paper_answer(text, jsonb) to authenticated;
grant execute on function public.teacher_paper_answers(uuid, uuid) to authenticated;
