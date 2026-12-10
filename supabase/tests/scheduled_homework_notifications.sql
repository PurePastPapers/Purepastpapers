-- Disposable database only. Synthetic identities; everything rolls back.
-- Scheduled homework sends no notification, badge count or reminder until it appears.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('62000000-0000-4000-8000-000000000001','authenticated','authenticated','teacher@example.invalid','{}','{}',now(),now()),
 ('62000000-0000-4000-8000-000000000002','authenticated','authenticated','pupil@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('62000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('63000000-0000-4000-8000-000000000001','62000000-0000-4000-8000-000000000001','Year 12','EEEEEEEEEE');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('63000000-0000-4000-8000-000000000001','62000000-0000-4000-8000-000000000002');
create function pg_temp.claim(p uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub',p::text,true) $$;
create function pg_temp.notes(k text) returns integer language sql as $$
 select count(*)::integer from jsonb_array_elements(public.notifications_list()) x where x->>'kind'=k $$;
set local role authenticated;

select pg_temp.claim('62000000-0000-4000-8000-000000000001');
do $$ declare snap jsonb := '{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3}]}]}'; cid uuid := '63000000-0000-4000-8000-000000000001'; h uuid; begin
 h := public.teacher_create_homework_scheduled(cid,'Now','test',now()+interval '3 days',snap,true,null,'self','each');
 h := public.teacher_create_homework_scheduled(cid,'Later','test',now()+interval '9 days',snap,true,null,'self','each',null,null,now()+interval '5 days');
 perform set_config('test.later',h::text,true);
 h := public.teacher_create_personalised_homework_scheduled(cid,'Mine later','topic','s','["p"]',1,now()+interval '9 days',true,null,
   '[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','self','each',null,now()+interval '5 days');
 perform set_config('test.plater',h::text,true);
end $$;
set constraints all immediate; -- fire the end-of-transaction notification triggers now

-- Teacher cannot remind about homework that has not appeared.
do $$ begin
 perform public.teacher_remind_homework(current_setting('test.later')::uuid,false,null);
 raise exception 'reminder for scheduled homework accepted';
exception when invalid_parameter_value then null; end $$;

select pg_temp.claim('62000000-0000-4000-8000-000000000002');
do $$ declare s jsonb := public.notifications_summary(); begin
 assert pg_temp.notes('homework_set') = 1, 'only the visible homework is announced';
 assert (s->>'homework_todo')::int = 1, 'badge counts only visible homework: ' || s;
end $$;

-- The homework appears: the next visit announces it and counts it.
reset role;
update ppp_homework_private.homework set visible_at = now() - interval '1 minute' where id = current_setting('test.later')::uuid;
update ppp_homework_private.personalised set visible_at = now() - interval '1 minute' where id = current_setting('test.plater')::uuid;
set local role authenticated;
do $$ declare s jsonb := public.notifications_summary(); begin
 assert pg_temp.notes('homework_set') = 3, 'appeared homework announced once each';
 assert (s->>'homework_todo')::int = 3;
 perform public.notifications_summary();
 assert pg_temp.notes('homework_set') = 3, 'no duplicates';
end $$;

-- Pushed back to later again: the notification goes away.
reset role;
update ppp_homework_private.homework set visible_at = now() + interval '2 days' where id = current_setting('test.later')::uuid;
set local role authenticated;
do $$ declare s jsonb := public.notifications_summary(); begin
 assert pg_temp.notes('homework_set') = 2;
 assert (s->>'homework_todo')::int = 2;
end $$;
rollback;
