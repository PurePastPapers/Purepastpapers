-- Joining a class: preview, joining switched off, My classes details, class-link sign-up limits.
-- Rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('10000000-0000-4000-8000-000000000001','teacher1@example.invalid','{"display_name":"Mr Patel"}'),
 ('10000000-0000-4000-8000-000000000003','student1@example.invalid','{"display_name":"Student 1"}'),
 ('10000000-0000-4000-8000-000000000004','student2@example.invalid','{"display_name":"Student 2"}'),
 ('10000000-0000-4000-8000-000000000006','former@example.invalid','{}');
insert into ppp_teacher_private.staff(user_id) values ('10000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code,subject_id) values
 ('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','13B Psychology','ABCDEF0123','AQA_ALEVEL_PSYCH_7182'),
 ('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000006','Old class','ABCDEF0124',null);
insert into ppp_teacher_private.members(class_id,student_id,sharing) values
 ('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000004',true);
create function pg_temp.claim(id text) returns text language sql as $$
 select set_config('request.jwt.claim.sub',id,true)
$$;

-- Signed out: the preview works, but reveals nothing about pupils; sign-up helpers are closed.
set local role anon;
select pg_temp.claim('');
do $$ declare p jsonb; begin
 p := public.class_join_preview('abcdef0123');
 assert p->>'name' = '13B Psychology' and p->>'teacher_name' = 'Mr Patel' and p->>'subject_id' = 'AQA_ALEVEL_PSYCH_7182', p::text;
 assert (p->>'joining_open')::boolean and p->'member_sharing' = 'null'::jsonb, p::text;
 assert (select count(*) from jsonb_object_keys(p)) = 5, p::text;
 assert public.class_join_preview('ABCDEF0124') is null; -- teacher no longer staff
 assert public.class_join_preview('FFFFFFFFFF') is null;
 assert public.class_join_preview('not a code') is null;
 assert not has_function_privilege(current_user,'public.class_signup_check(text,text)','execute');
 assert not has_function_privilege(current_user,'public.class_signup_complete(uuid,uuid,text,boolean,text)','execute');
 assert not has_function_privilege(current_user,'public.teacher_join_class(text)','execute');
end $$;
reset role;

-- A member sees their sharing choice in the preview, and My classes names teacher and subject.
set local role authenticated;
select pg_temp.claim('10000000-0000-4000-8000-000000000004');
do $$ declare mine jsonb; begin
 assert (public.class_join_preview('ABCDEF0123')->>'member_sharing')::boolean;
 mine := public.teacher_my_classes();
 assert mine->0->>'teacher_name' = 'Mr Patel' and mine->0->>'subject_id' = 'AQA_ALEVEL_PSYCH_7182', mine::text;
 assert not has_function_privilege(current_user,'public.class_signup_complete(uuid,uuid,text,boolean,text)','execute');
end $$;
reset role;

-- Joining switched off: new pupils are refused, existing members are not.
update ppp_teacher_private.classes set joining_open = false where id = '20000000-0000-4000-8000-000000000001';
set local role authenticated;
select pg_temp.claim('10000000-0000-4000-8000-000000000003');
do $$ begin
 assert not (public.class_join_preview('ABCDEF0123')->>'joining_open')::boolean;
 begin
  perform public.teacher_join_class('ABCDEF0123');
  assert false, 'joined a closed class';
 exception when sqlstate 'PT409' then null; end;
 assert public.teacher_my_classes() = '[]';
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000004');
do $$ begin
 assert (public.teacher_join_class('ABCDEF0123')->>'sharing')::boolean; -- already a member: fine, keeps sharing
end $$;
reset role;

-- Class-link sign-up (service role only).
set local role service_role;
do $$ declare chk jsonb; done jsonb; ip text := repeat('a', 64); begin
 assert public.class_signup_check('ABCDEF0123', ip)->>'code' = 'joining_closed';
end $$;
reset role;
update ppp_teacher_private.classes set joining_open = true where id = '20000000-0000-4000-8000-000000000001';
set local role service_role;
do $$ declare chk jsonb; done jsonb; ip text := repeat('a', 64); begin
 assert public.class_signup_check('FFFFFFFFFF', ip)->>'code' = 'no_class';
 assert public.class_signup_check('ABCDEF0124', ip)->>'code' = 'no_class';
 chk := public.class_signup_check('abcdef0123', ip);
 assert (chk->>'ok')::boolean and chk->>'class_id' = '20000000-0000-4000-8000-000000000001', chk::text;
 done := public.class_signup_complete('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003', ip, false, '2026-11-30');
 assert done->>'name' = '13B Psychology' and not (done->>'sharing')::boolean;
end $$;
reset role;
do $$ begin
 assert exists (select 1 from ppp_teacher_private.members where student_id = '10000000-0000-4000-8000-000000000003' and not sharing);
 assert exists (select 1 from ppp_teacher_private.class_signups where user_id = '10000000-0000-4000-8000-000000000003');
 assert exists (select 1 from public.privacy_acceptances where user_id = '10000000-0000-4000-8000-000000000003' and policy_version = '2026-11-30' and method = 'signup' and age_confirmed);
end $$;

-- Limits: 60 a day per class, 150 an hour per network.
insert into auth.users(id,email) select ('30000000-0000-4000-8000-' || lpad(n::text,12,'0'))::uuid, 'p'||n||'@example.invalid' from generate_series(1,160) n;
insert into ppp_teacher_private.class_signups(user_id,class_id,ip_hash)
 select ('30000000-0000-4000-8000-' || lpad(n::text,12,'0'))::uuid, '20000000-0000-4000-8000-000000000001', repeat('b',64) from generate_series(1,58) n; -- plus the sign-up above = 59
set local role service_role;
do $$ begin
 assert (public.class_signup_check('ABCDEF0123', repeat('c',64))->>'ok')::boolean; -- 59 so far today: one more allowed
end $$;
reset role;
insert into ppp_teacher_private.class_signups(user_id,class_id,ip_hash) values ('30000000-0000-4000-8000-000000000160','20000000-0000-4000-8000-000000000001',repeat('c',64));
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('20000000-0000-4000-8000-000000000003','10000000-0000-4000-8000-000000000001','Another class','ABCDEF0125');
set local role service_role;
do $$ begin
 assert public.class_signup_check('ABCDEF0123', repeat('c',64))->>'code' = 'too_many';
 assert (public.class_signup_check('ABCDEF0125', repeat('b',64))->>'ok')::boolean; -- 58 from that network so far
end $$;
reset role;
update ppp_teacher_private.class_signups set created_at = now() - interval '2 days';
delete from ppp_teacher_private.class_signups where user_id::text like '30000000%';
insert into ppp_teacher_private.class_signups(user_id,class_id,ip_hash)
 select ('30000000-0000-4000-8000-' || lpad(n::text,12,'0'))::uuid, '20000000-0000-4000-8000-000000000003', repeat('d',64) from generate_series(1,150) n;
set local role service_role;
do $$ begin
 assert public.class_signup_check('ABCDEF0123', repeat('d',64))->>'code' = 'too_many'; -- 150 this hour from one network
 assert (public.class_signup_check('ABCDEF0123', repeat('e',64))->>'ok')::boolean;
end $$;
reset role;
-- Sign-up rows are private.
set local role authenticated;
select pg_temp.claim('10000000-0000-4000-8000-000000000001');
do $$ begin
 begin perform 1 from ppp_teacher_private.class_signups; assert false; exception when insufficient_privilege then null; end;
end $$;
reset role;
rollback;
