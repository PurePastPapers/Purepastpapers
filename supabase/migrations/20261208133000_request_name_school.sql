-- Optional name and school (typed in) on the site feedback and exam board request forms.
-- Additive only: two new columns per table and a new six-argument version of each submit
-- function. The new arguments have no defaults, so calls from the old four/five-argument
-- forms still reach the old functions and new calls reach only the new ones.
-- The email alert trigger posts to_jsonb(new), so name and school reach the alert script
-- with no trigger change.

alter table public.site_feedback
  add column if not exists name text not null default '' check (char_length(name) <= 80),
  add column if not exists school text not null default '' check (char_length(school) <= 120);

alter table public.exam_board_waitlist
  add column if not exists name text not null default '' check (char_length(name) <= 80),
  add column if not exists school text not null default '' check (char_length(school) <= 120);

create or replace function public.submit_site_feedback(
  p_kind text,
  p_message text,
  p_email text,
  p_page text,
  p_name text,
  p_school text
)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_kind text := coalesce(nullif(btrim(p_kind), ''), 'other');
  v_message text := btrim(coalesce(p_message, ''));
  v_email text := lower(btrim(coalesce(p_email, '')));
begin
  if v_kind not in ('idea', 'broken', 'like', 'other') then
    v_kind := 'other';
  end if;
  if char_length(v_message) not between 1 and 2000 then
    raise exception 'Write your feedback first.' using errcode = '22023';
  end if;
  if v_email <> '' and (v_email !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' or char_length(v_email) > 254) then
    raise exception 'Enter a valid email address.' using errcode = '22023';
  end if;

  insert into public.site_feedback (kind, message, email, page, user_id, name, school)
  values (
    v_kind, v_message, v_email, left(btrim(coalesce(p_page, '')), 40), auth.uid(),
    left(btrim(coalesce(p_name, '')), 80),
    left(btrim(coalesce(p_school, '')), 120)
  );
  return true;
end;
$$;

revoke all on function public.submit_site_feedback(text, text, text, text, text, text) from public;
grant execute on function public.submit_site_feedback(text, text, text, text, text, text) to anon, authenticated;

create or replace function public.join_exam_board_waitlist(
  p_email text,
  p_board text,
  p_subject text,
  p_level text,
  p_source text,
  p_name text,
  p_school text
)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_email text := lower(btrim(coalesce(p_email, '')));
  v_board text := btrim(coalesce(p_board, ''));
  v_name text := left(btrim(coalesce(p_name, '')), 80);
  v_school text := left(btrim(coalesce(p_school, '')), 120);
begin
  if v_email !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' or char_length(v_email) > 254 then
    raise exception 'Enter a valid email address.' using errcode = '22023';
  end if;
  if char_length(v_board) not between 1 and 80 then
    raise exception 'Choose an exam board.' using errcode = '22023';
  end if;

  insert into public.exam_board_waitlist (email, board, subject, level, source, name, school)
  values (
    v_email,
    v_board,
    left(btrim(coalesce(p_subject, '')), 120),
    left(btrim(coalesce(p_level, '')), 20),
    left(btrim(coalesce(p_source, '')), 40),
    v_name,
    v_school
  )
  -- Asking again for the same board and subject fills in a name or school given this time.
  on conflict (email, board, subject) do update
    set name = case when excluded.name <> '' then excluded.name else public.exam_board_waitlist.name end,
        school = case when excluded.school <> '' then excluded.school else public.exam_board_waitlist.school end;
  return true;
end;
$$;

revoke all on function public.join_exam_board_waitlist(text, text, text, text, text, text, text) from public;
grant execute on function public.join_exam_board_waitlist(text, text, text, text, text, text, text) to anon, authenticated;
