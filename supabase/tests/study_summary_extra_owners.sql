-- Use a throwaway database and synthetic identities.
-- Owner A uses the original binding, owner B the extra list, C is an ordinary student.
begin;
insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-00000000000a', 'owner-a@example.invalid', now()),
  ('00000000-0000-4000-8000-00000000000b', 'owner-b@example.invalid', now()),
  ('00000000-0000-4000-8000-00000000000c', 'student-c@example.invalid', now());
insert into auth.sessions (id,user_id) values
  ('00000000-0000-4000-8000-0000000000aa', '00000000-0000-4000-8000-00000000000a'),
  ('00000000-0000-4000-8000-0000000000bb', '00000000-0000-4000-8000-00000000000b'),
  ('00000000-0000-4000-8000-0000000000cc', '00000000-0000-4000-8000-00000000000c');
insert into public.user_progress (user_id, progress) values
  ('00000000-0000-4000-8000-00000000000a', '{"enrolled_subjects":["A_ONLY"]}'),
  ('00000000-0000-4000-8000-00000000000b', '{"enrolled_subjects":["B_ONLY"]}'),
  ('00000000-0000-4000-8000-00000000000c', '{"enrolled_subjects":["C_ONLY"]}');

insert into ppp_study_private.owner_binding (user_id,email_salt,email_fingerprint)
select id, id, sha256(convert_to(id::text || ':' || email,'UTF8')) from auth.users where email = 'owner-a@example.invalid';
-- The same statement the runbook gives the administrator.
with s as (select gen_random_uuid() as salt)
insert into ppp_study_private.extra_owner (user_id, email_salt, email_fingerprint)
select u.id, s.salt, sha256(convert_to(s.salt::text || ':' || lower(u.email), 'UTF8'))
from auth.users u, s where u.id = '00000000-0000-4000-8000-00000000000b' and u.email_confirmed_at is not null;

do $$ begin
  assert not has_table_privilege('authenticated', 'ppp_study_private.extra_owner', 'select');
  assert not has_table_privilege('anon', 'ppp_study_private.extra_owner', 'select');
  assert not has_function_privilege('anon', 'ppp_study_private.allowed()', 'execute');
end $$;

create function pg_temp.as_user(account text, session_id text) returns text language sql as $$
  select set_config('request.jwt.claims', jsonb_build_object('sub',account,'session_id',session_id,'aud','authenticated','exp',9999999999)::text,true)
$$;
create function pg_temp.denied() returns void language plpgsql as $$
begin
  perform public.private_study_summary();
  raise exception 'Expected access denial';
exception when sqlstate 'PT404' then null;
end
$$;

set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-0000000000aa');
do $$ begin assert public.private_study_summary()->'enrolled' = '["A_ONLY"]'; end $$;
select pg_temp.as_user('00000000-0000-4000-8000-00000000000b','00000000-0000-4000-8000-0000000000bb');
do $$ begin assert public.private_study_summary()->'enrolled' = '["B_ONLY"]'; end $$;
-- B cannot use A's session, and C is on neither list.
select pg_temp.as_user('00000000-0000-4000-8000-00000000000b','00000000-0000-4000-8000-0000000000aa');
select pg_temp.denied();
select pg_temp.as_user('00000000-0000-4000-8000-00000000000c','00000000-0000-4000-8000-0000000000cc');
select pg_temp.denied();
reset role;

-- An email change on an extra account switches it off without affecting the original owner.
update auth.users set email = 'changed@example.invalid' where id = '00000000-0000-4000-8000-00000000000b';
set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-00000000000b','00000000-0000-4000-8000-0000000000bb');
select pg_temp.denied();
select pg_temp.as_user('00000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-0000000000aa');
do $$ begin assert public.private_study_summary(p_access_only => true) = 'true'; end $$;
reset role;
update auth.users set email = 'owner-b@example.invalid' where id = '00000000-0000-4000-8000-00000000000b';

-- Removing the extra account leaves the original owner working, and vice versa.
delete from ppp_study_private.extra_owner;
set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-00000000000b','00000000-0000-4000-8000-0000000000bb');
select pg_temp.denied();
select pg_temp.as_user('00000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-0000000000aa');
do $$ begin assert public.private_study_summary(p_access_only => true) = 'true'; end $$;
reset role;
-- Deleting the account removes its extra row.
insert into ppp_study_private.extra_owner (user_id, email_salt, email_fingerprint)
select id, id, sha256(convert_to(id::text || ':' || email,'UTF8')) from auth.users where id = '00000000-0000-4000-8000-00000000000b';
delete from auth.users where id = '00000000-0000-4000-8000-00000000000b';
do $$ begin assert (select count(*) from ppp_study_private.extra_owner) = 0; end $$;
rollback;
