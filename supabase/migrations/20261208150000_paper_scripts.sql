-- Whole-paper scripts: a pupil who sat a past paper on paper attaches the whole script
-- (up to 40 pages) once, then says which questions are on each page. The script is one
-- paper_answers row with the key
--   script|<session id>|paper
-- and each page may carry "q": the question part ids written on it. Script pages are
-- removed by the pupil's browser 90 days after they were last changed (marks stay).

alter table public.paper_answers drop constraint paper_answers_key_shape;
alter table public.paper_answers drop constraint paper_answers_pages_shape;
alter table public.paper_answers add constraint paper_answers_key_shape
  check (answer_key ~ '^(practice|homework|script)\|[^|]{1,128}\|[^|]{1,200}$');
alter table public.paper_answers add constraint paper_answers_pages_shape check (
  jsonb_typeof(pages) = 'array' and jsonb_array_length(pages) >= 1
  and jsonb_array_length(pages) <= case when answer_key like 'script|%' then 40 else 6 end
);

-- More room per account now that a script can be 40 pages (scripts expire after 90 days).
create or replace function ppp_paper_private.can_upload()
returns boolean language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and (
    select count(*) from storage.objects o
    where o.bucket_id = 'paper-answers' and o.name like auth.uid()::text || '/%'
  ) < 700
$$;

create or replace function public.save_paper_answer(p_key text, p_pages jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v_uid uuid := auth.uid(); v_row public.paper_answers%rowtype; v_page jsonb; v_total int;
  v_script boolean := p_key like 'script|%';
  v_max int := case when p_key like 'script|%' then 40 else 6 end;
begin
  if v_uid is null then raise exception 'Authentication required' using errcode = '28000'; end if;
  if p_key is null or p_key !~ '^(practice|homework|script)\|[^|]{1,128}\|[^|]{1,200}$' then
    raise exception 'Invalid answer' using errcode = '22023';
  end if;
  if p_key like 'homework|%' and ppp_paper_private.homework_locked(v_uid, p_key) then
    raise exception 'This answer is locked' using errcode = '55000';
  end if;
  if p_pages is null or jsonb_typeof(p_pages) <> 'array' or jsonb_array_length(p_pages) > v_max then
    raise exception 'Up to % pages', v_max using errcode = '22023';
  end if;
  if jsonb_array_length(p_pages) = 0 then
    delete from public.paper_answers where user_id = v_uid and answer_key = p_key;
    return null;
  end if;
  for v_page in select value from jsonb_array_elements(p_pages) loop
    if jsonb_typeof(v_page) <> 'object'
      or exists (select 1 from jsonb_object_keys(v_page) k where k not in ('path', 'width', 'height', 'q'))
      or (v_page ? 'q' and not v_script)
      or (v_page ? 'q' and (
        jsonb_typeof(v_page->'q') <> 'array' or jsonb_array_length(v_page->'q') > 60
        or exists (select 1 from jsonb_array_elements(v_page->'q') e where jsonb_typeof(e) <> 'string' or length(e #>> '{}') not between 1 and 200)))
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
  if v_total + jsonb_array_length(p_pages) > 600 then
    raise exception 'Your account has reached its limit for paper answer pages. Remove some older ones first.' using errcode = '54000';
  end if;
  insert into public.paper_answers (user_id, answer_key, pages)
  values (v_uid, p_key, p_pages)
  on conflict (user_id, answer_key) do update
    set pages = excluded.pages, revision = public.paper_answers.revision + 1, updated_at = now()
  returning * into v_row;
  return jsonb_build_object('answer_key', v_row.answer_key, 'pages', v_row.pages, 'revision', v_row.revision, 'updated_at', v_row.updated_at);
end $$;

revoke all on function public.save_paper_answer(text, jsonb) from public, anon;
grant execute on function public.save_paper_answer(text, jsonb) to authenticated;
