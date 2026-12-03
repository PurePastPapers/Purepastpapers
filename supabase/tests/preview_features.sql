-- Use a throwaway database and synthetic identities.
-- A is on the early-access list for "completion", B is not, C is on it but unconfirmed.
begin;
insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-0000000000a1', 'preview-a@example.invalid', now()),
  ('00000000-0000-4000-8000-0000000000b1', 'preview-b@example.invalid', now()),
  ('00000000-0000-4000-8000-0000000000c1', 'preview-c@example.invalid', null);

-- The same statement the docs give the administrator (by email, typed only in the SQL editor).
insert into ppp_preview_private.member (user_id, feature)
select id, 'completion' from auth.users
where lower(email) = 'preview-a@example.invalid' and email_confirmed_at is not null
on conflict do nothing;
insert into ppp_preview_private.member (user_id, feature)
values ('00000000-0000-4000-8000-0000000000c1', 'completion');

do $$ begin
  assert has_function_privilege('authenticated', 'public.preview_feature_enabled(text)', 'execute');
  assert not has_function_privilege('anon', 'public.preview_feature_enabled(text)', 'execute');
  assert not has_table_privilege('authenticated', 'ppp_preview_private.member', 'select');
  assert not has_table_privilege('authenticated', 'ppp_preview_private.member', 'insert');
  assert not has_table_privilege('anon', 'ppp_preview_private.member', 'select');
  assert not has_table_privilege('service_role', 'ppp_preview_private.member', 'select');
end $$;

-- Feature names are checked.
do $$ begin
  insert into ppp_preview_private.member (user_id, feature) values ('00000000-0000-4000-8000-0000000000b1', 'Bad Name!');
  raise exception 'Expected the feature name check to fail';
exception when check_violation then null;
end $$;

create function pg_temp.as_user(account text) returns text language sql as $$
  select set_config('request.jwt.claims', jsonb_build_object('sub', account, 'aud', 'authenticated')::text, true)
$$;

set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000a1');
do $$ begin
  assert public.preview_feature_enabled('completion');
  assert not public.preview_feature_enabled('something_else');
end $$;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000b1');
do $$ begin assert not public.preview_feature_enabled('completion'); end $$;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000c1');
do $$ begin assert not public.preview_feature_enabled('completion'); end $$;
-- Signed out: no claims, no access.
select set_config('request.jwt.claims', '', true);
do $$ begin assert not public.preview_feature_enabled('completion'); end $$;
reset role;

-- A banned account loses access; deleting an account removes its rows.
update auth.users set banned_until = now() + interval '1 day' where id = '00000000-0000-4000-8000-0000000000a1';
set local role authenticated;
select pg_temp.as_user('00000000-0000-4000-8000-0000000000a1');
do $$ begin assert not public.preview_feature_enabled('completion'); end $$;
reset role;
delete from auth.users where id = '00000000-0000-4000-8000-0000000000a1';
do $$ begin
  assert (select count(*) from ppp_preview_private.member where user_id = '00000000-0000-4000-8000-0000000000a1') = 0;
end $$;
rollback;
