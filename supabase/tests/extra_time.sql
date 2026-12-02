-- Disposable database only. Synthetic identities; everything rolls back.
-- Extra time per pupil and homework time limits.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('60000000-0000-4000-8000-000000000001','authenticated','authenticated','teacher@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000002','authenticated','authenticated','pupil-a@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000003','authenticated','authenticated','pupil-b@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000004','authenticated','authenticated','other-teacher@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('60000000-0000-4000-8000-000000000001'),('60000000-0000-4000-8000-000000000004');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000001','Year 13','DDDDDDDDDD');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000002'),
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000003');
create function pg_temp.claim(p uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub',p::text,true) $$;
set local role authenticated;
select pg_temp.claim('60000000-0000-4000-8000-000000000001');
do $$ declare cid uuid := '61000000-0000-4000-8000-000000000001'; a uuid := '60000000-0000-4000-8000-000000000002'; h uuid;
 snap jsonb := '{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3}]}]}'; begin
 perform public.teacher_set_extra_time(cid,a,25);
 assert (public.teacher_class_extra_time(cid)->>a::text)::int = 25;
 begin perform public.teacher_set_extra_time(cid,a,101); raise exception 'over 100 accepted'; exception when invalid_parameter_value then null; end;
 begin perform public.teacher_set_extra_time(cid,'60000000-0000-4000-8000-000000000004',10); raise exception 'non-member accepted'; exception when insufficient_privilege then null; end;
 h := public.teacher_create_homework(cid,'Timed','test',now()+interval '1 day',snap,true,null,'self','each');
 begin perform public.teacher_set_homework_time_limit(h,0); raise exception 'zero minutes accepted'; exception when invalid_parameter_value then null; end;
 perform public.teacher_set_homework_time_limit(h,15);
 assert (public.homework_timing(h)->>'time_limit_minutes')::int = 15;
 assert (public.homework_timing(h)->'extra'->>a::text)::int = 25;
 perform set_config('test.hw',h::text,true);
end $$;
-- A pupil sees only their own extra time.
select pg_temp.claim('60000000-0000-4000-8000-000000000002');
do $$ declare t jsonb := public.homework_timing(current_setting('test.hw')::uuid); begin
 assert (t->>'extra_time_pct')::int = 25 and (t->>'time_limit_minutes')::int = 15 and not t ? 'extra';
 begin perform public.teacher_class_extra_time('61000000-0000-4000-8000-000000000001'); raise exception 'pupil read class extra time'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_set_extra_time('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000002',50); raise exception 'pupil set own extra time'; exception when insufficient_privilege then null; end;
end $$;
-- Another teacher cannot read or change it.
select pg_temp.claim('60000000-0000-4000-8000-000000000004');
do $$ begin
 begin perform public.homework_timing(current_setting('test.hw')::uuid); raise exception 'other teacher read timing'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_set_homework_time_limit(current_setting('test.hw')::uuid,30); raise exception 'other teacher set limit'; exception when insufficient_privilege then null; end;
end $$;
rollback;
