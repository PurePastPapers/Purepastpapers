-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Checks 20261216120000_examki_big_question_pass.sql: a question worth 9 marks or more passes at 75%,
-- a smaller one still needs full marks, and the pupil must still attest the answer was unaided.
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
  rating text;
begin
  -- Each row: question, marks, unaided, the rating it must get.
  for rating in select unnest(array[
    'essay20|15|true|Good', 'essay20|14|true|Again', 'essay20|20|true|Good', 'essay20|15|false|Again', 'essay20|0|true|Again',
    'essay9|7|true|Good',   'essay9|6|true|Again',   'essay9|9|true|Good',
    'small8|8|true|Good',   'small8|7|true|Again',   'small8|6|true|Again',
    'small4|4|true|Good',   'small4|3|true|Again',   'small4|4|false|Again'
  ]) loop
    declare
      parts text[] := string_to_array(rating, '|');
      got text := public.examki_prepare_review(one, parts[1], gen_random_uuid(), 0, parts[2]::int, parts[3]::boolean)->>'rating';
    begin
      if got is distinct from parts[4] then
        raise exception 'Rating for % is % but should be %', rating, got, parts[4];
      end if;
    end;
  end loop;
end $$;

rollback;
