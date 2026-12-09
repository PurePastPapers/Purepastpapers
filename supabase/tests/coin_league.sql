-- Use a throwaway database and synthetic identities.
-- A and B are invited to one league, C to another, D to none.
begin;
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values
  ('00000000-0000-4000-8000-0000000000a2', 'league-a@example.invalid', now(), '{"display_name":"Alex Smith"}'),
  ('00000000-0000-4000-8000-0000000000b2', 'league-b@example.invalid', now(), '{"name":"Bo"}'),
  ('00000000-0000-4000-8000-0000000000c2', 'league-c@example.invalid', now(), '{}'),
  ('00000000-0000-4000-8000-0000000000d2', 'league-d@example.invalid', now(), '{}'),
  ('00000000-0000-4000-8000-0000000000e2', 'league-e@example.invalid', now(), '{}'),
  ('00000000-0000-4000-8000-0000000000f2', 'league-f@example.invalid', now(), '{}');

-- Today and yesterday in London, as ISO timestamps at midday UTC.
create temp table t as select ((now() at time zone 'Europe/London')::date) as today;
grant select on t to authenticated;
insert into public.user_progress (user_id, progress) select '00000000-0000-4000-8000-0000000000a2', jsonb_build_object('question_attempts', jsonb_build_array(
  jsonb_build_object('question_id', 'Q1', 'marks_awarded', 20, 'max_marks', 20, 'timestamp', to_char(today, 'YYYY-MM-DD') || 'T12:00:00Z'),
  jsonb_build_object('question_id', 'Q2', 'marks_awarded', 1, 'max_marks', 1, 'timestamp', to_char(today, 'YYYY-MM-DD') || 'T12:05:00Z'),
  jsonb_build_object('question_id', 'Q3', 'marks_awarded', 3, 'max_marks', 6, 'timestamp', to_char(today - 1, 'YYYY-MM-DD') || 'T12:00:00Z'),
  jsonb_build_object('question_id', 'Q4', 'marks_awarded', 9, 'max_marks', 6, 'timestamp', to_char(today, 'YYYY-MM-DD') || 'T12:00:00Z'),
  jsonb_build_object('question_id', 'Q5', 'marks_awarded', '5', 'max_marks', 6, 'timestamp', to_char(today, 'YYYY-MM-DD') || 'T12:00:00Z'),
  jsonb_build_object('question_id', 'Q6', 'marks_awarded', 2, 'max_marks', 2, 'timestamp', 'not a date')
)) from t;
insert into public.user_progress (user_id, progress) select '00000000-0000-4000-8000-0000000000b2', jsonb_build_object('question_attempts', jsonb_build_array(
  jsonb_build_object('question_id', 'Q1', 'marks_awarded', 4, 'max_marks', 4, 'timestamp', to_char(today, 'YYYY-MM-DD') || 'T09:00:00Z')
)) from t;

insert into ppp_league_private.league (id, name) values ('friends', 'The coin league'), ('other', 'Other league');
-- The statement the docs give the administrator (emails typed only in the SQL editor).
insert into ppp_league_private.member (user_id, league_id)
select id, 'friends' from auth.users where lower(email) in ('league-a@example.invalid', 'league-b@example.invalid') and email_confirmed_at is not null
on conflict do nothing;
insert into ppp_league_private.member (user_id, league_id) values ('00000000-0000-4000-8000-0000000000c2', 'other');

do $$ begin
  assert has_function_privilege('authenticated', 'public.coin_league()', 'execute');
  assert has_function_privilege('authenticated', 'public.coin_league_join(text, text)', 'execute');
  assert has_function_privilege('authenticated', 'public.coin_league_leave()', 'execute');
  assert not has_function_privilege('anon', 'public.coin_league()', 'execute');
  assert not has_function_privilege('authenticated', 'ppp_league_private.daily_marks(uuid, date)', 'execute');
  assert not has_table_privilege('authenticated', 'ppp_league_private.member', 'select');
  assert not has_table_privilege('authenticated', 'ppp_league_private.member', 'update');
  assert not has_table_privilege('service_role', 'ppp_league_private.member', 'select');
end $$;

-- At most four members.
insert into ppp_league_private.member (user_id, league_id) values
  ('00000000-0000-4000-8000-0000000000d2', 'friends'), ('00000000-0000-4000-8000-0000000000e2', 'friends');
do $$ begin
  insert into ppp_league_private.member (user_id, league_id) values ('00000000-0000-4000-8000-0000000000f2', 'friends');
  raise exception 'Expected the four-member limit';
exception when check_violation then null;
end $$;
delete from ppp_league_private.member where user_id in ('00000000-0000-4000-8000-0000000000d2', '00000000-0000-4000-8000-0000000000e2');

create function pg_temp.as_user(account text) returns text language sql as $$
  select set_config('request.jwt.claims', jsonb_build_object('sub', account, 'aud', 'authenticated')::text, true)
$$;

set local role authenticated;

-- Not in any league: nothing.
select pg_temp.as_user('00000000-0000-4000-8000-0000000000d2');
do $$ begin assert public.coin_league() is null; end $$;
do $$ begin
  perform public.coin_league_join('DDD', 'bolt');
  raise exception 'Expected no invitation';
exception when sqlstate 'PT404' then null;
end $$;

-- Invited but not joined: only your own coin, and nobody else's marks.
select pg_temp.as_user('00000000-0000-4000-8000-0000000000a2');
do $$ declare r jsonb := public.coin_league(); begin
  assert r->>'joined' = 'false';
  assert jsonb_array_length(r->'members') = 1;
  assert r->'members'->0->>'me' = 'true';
  assert r->'members'->0->>'name' = 'Alex', 'first name only';
  -- 20 + 1 today (the over-max 9 and the string '5' are ignored); 3 yesterday; bad date ignored.
  assert (select (d->>'marks')::int from jsonb_array_elements(r->'members'->0->'days') d where d->>'day' = (select today::text from t)) = 21;
  assert (select (d->>'answers')::int from jsonb_array_elements(r->'members'->0->'days') d where d->>'day' = (select today::text from t)) = 2;
  assert (select (d->>'marks')::int from jsonb_array_elements(r->'members'->0->'days') d where d->>'day' = (select (today - 1)::text from t)) = 3;
  assert r::text not like '%example.invalid%', 'no emails';
  assert r::text not like '%00000000-0000-4000%', 'no account ids';
end $$;

-- Bad tickers and icons are refused.
do $$ begin perform public.coin_league_join('a1', 'bolt'); raise exception 'Expected a ticker error'; exception when sqlstate 'PT400' then null; end $$;
do $$ begin perform public.coin_league_join('ALEX', 'skull'); raise exception 'Expected an icon error'; exception when sqlstate 'PT400' then null; end $$;

-- A joins. B has not, so A still sees only A.
do $$ declare r jsonb := public.coin_league_join('alex', 'rocket'); begin
  assert r->>'joined' = 'true';
  assert r->'members'->0->>'ticker' = 'ALEX';
  assert jsonb_array_length(r->'members') = 1;
end $$;

-- B, invited but not joined, sees B and the name of A, but not A's marks.
select pg_temp.as_user('00000000-0000-4000-8000-0000000000b2');
do $$ declare r jsonb := public.coin_league(); a jsonb; begin
  assert jsonb_array_length(r->'members') = 2;
  select m into a from jsonb_array_elements(r->'members') m where m->>'me' = 'false';
  assert a->>'name' = 'Alex' and a->>'ticker' = 'ALEX';
  assert a->'days' = 'null'::jsonb, 'no marks before joining';
end $$;
-- The same ticker is taken.
do $$ begin perform public.coin_league_join('ALEX', 'flame'); raise exception 'Expected a clash'; exception when sqlstate 'PT409' then null; end $$;
do $$ declare r jsonb := public.coin_league_join('BO', 'flame'); a jsonb; begin
  select m into a from jsonb_array_elements(r->'members') m where m->>'me' = 'false';
  assert jsonb_array_length(a->'days') = 2, 'both joined: marks are shared';
end $$;

-- C is in another league and sees neither.
select pg_temp.as_user('00000000-0000-4000-8000-0000000000c2');
do $$ declare r jsonb := public.coin_league(); begin
  assert jsonb_array_length(r->'members') = 1 and r->'members'->0->>'me' = 'true';
  assert r->'members'->0->>'name' = 'Player';
end $$;

-- A leaves: B stops seeing A at once.
select pg_temp.as_user('00000000-0000-4000-8000-0000000000a2');
do $$ begin perform public.coin_league_leave(); end $$;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000b2');
do $$ declare r jsonb := public.coin_league(); begin
  assert jsonb_array_length(r->'members') = 1;
end $$;

-- Signed out: nothing.
select set_config('request.jwt.claims', '', true);
do $$ begin assert public.coin_league() is null; end $$;
reset role;

-- An unconfirmed or banned account gets nothing; deleting an account removes its membership.
update auth.users set banned_until = now() + interval '1 day' where id = '00000000-0000-4000-8000-0000000000b2';
set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000b2');
do $$ begin assert public.coin_league() is null; end $$;
reset role;
delete from auth.users where id = '00000000-0000-4000-8000-0000000000a2';
do $$ begin assert (select count(*) from ppp_league_private.member where user_id = '00000000-0000-4000-8000-0000000000a2') = 0; end $$;
rollback;
