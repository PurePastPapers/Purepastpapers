-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Checks 20261217120000_examki_grades_dates_big_pass.sql: the four-level rating with the big-question
-- pass rule. A question worth 9 marks or more passes at 75%, a smaller one needs full marks, "that
-- felt easy" only counts with an unaided pass, and a caller that sends no p_easy keeps Good or Again.
begin;

insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000031', 'b-one@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000032', 'b-two@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000033', 'b-three@example.invalid', now());
insert into public.site_owners (user_id)
select id from auth.users where email like 'b-%@example.invalid';

create function pg_temp.examki_mark(question text, id text, marks integer, max integer)
returns jsonb language sql as $$
  select jsonb_build_object('question_id', question, 'attempt_id', id, 'subject_id', 'test-subject',
    'source_type', 'real_past_paper', 'marks_awarded', marks, 'max_marks', max, 'timestamp', now() - interval '2 days')
$$;

insert into public.user_progress (user_id, progress) values
  ('00000000-0000-4000-8000-000000000031', jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.examki_mark('essay20', 'a', 8, 20),
    pg_temp.examki_mark('essay9', 'b', 2, 9),
    pg_temp.examki_mark('small8', 'c', 2, 8),
    pg_temp.examki_mark('small4', 'd', 1, 4))));

select ppp_examki_private.activate(array[
  '00000000-0000-4000-8000-000000000031', '00000000-0000-4000-8000-000000000032',
  '00000000-0000-4000-8000-000000000033']::uuid[]);

set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000031';
  entry text;
  parts text[];
  got text;
begin
  -- question | marks | unaided | easy (t, f or n for no p_easy) | expected rating, or ERR for a refused review.
  foreach entry in array array[
    -- 20 marks: pass mark is 15
    'essay20|20|true|f|Good', 'essay20|15|true|f|Good', 'essay20|14|true|f|Hard', 'essay20|10|true|f|Hard',
    'essay20|9|true|f|Again', 'essay20|0|true|f|Again', 'essay20|15|false|f|Hard', 'essay20|20|false|f|Hard',
    'essay20|15|true|t|Easy', 'essay20|20|true|t|Easy', 'essay20|14|true|t|ERR', 'essay20|15|false|t|ERR',
    -- 9 marks: pass mark is 7
    'essay9|7|true|f|Good', 'essay9|6|true|f|Hard', 'essay9|5|true|f|Hard', 'essay9|4|true|f|Again', 'essay9|9|true|f|Good',
    -- under 9 marks: full marks only
    'small8|8|true|f|Good', 'small8|7|true|f|Hard', 'small8|4|true|f|Hard', 'small8|3|true|f|Again', 'small8|8|true|t|Easy', 'small8|7|true|t|ERR',
    'small4|4|true|f|Good', 'small4|3|true|f|Hard', 'small4|2|true|f|Hard', 'small4|1|true|f|Again', 'small4|4|false|f|Hard', 'small4|4|true|t|Easy',
    -- a caller with no p_easy keeps Good or Again
    'essay20|15|true|n|Good', 'essay20|14|true|n|Again', 'small4|4|true|n|Good', 'small4|3|true|n|Again'
  ] loop
    parts := string_to_array(entry, '|');
    begin
      got := public.examki_prepare_review(one, parts[1], gen_random_uuid(), 0, parts[2]::int, parts[3]::boolean,
        case parts[4] when 't' then true when 'f' then false else null end)->>'rating';
    exception when sqlstate 'PT400' then
      got := 'ERR';
    end;
    if got is distinct from parts[5] then
      raise exception 'Rating for % is % but should be %', entry, got, parts[5];
    end if;
  end loop;
end $$;

-- The exam dates and the exams field survived the four-level rewrite.
reset role;
do $$
begin
  if not exists (select 1 from pg_proc p join pg_namespace n on n.oid = p.pronamespace
    where n.nspname = 'ppp_examki_private' and p.proname = 'prepare_review' and p.pronargs = 7) then
    raise exception 'prepare_review should exist once, with the p_easy argument';
  end if;
  if (select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace
      where n.nspname in ('ppp_examki_private', 'public') and p.proname in ('prepare_review', 'commit_review', 'examki_prepare_review', 'examki_commit_review')) <> 4 then
    raise exception 'A stale copy of a review function is still there';
  end if;
end $$;
set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000031';
begin
  if (public.examki_prepare_review(one, 'small4', gen_random_uuid(), 0, 4, true, false)) ? 'exams' is false then
    raise exception 'prepare_review lost the exam dates';
  end if;
end $$;

rollback;
