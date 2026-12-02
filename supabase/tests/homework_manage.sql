-- Disposable database only. Synthetic identities; everything rolls back.
-- Managing homework after it is set: edit, delete, extensions, scheduling, late joiners.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('60000000-0000-4000-8000-000000000001','authenticated','authenticated','teacher@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000002','authenticated','authenticated','pupil-a@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000003','authenticated','authenticated','pupil-b@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000004','authenticated','authenticated','late@example.invalid','{}','{}',now(),now()),
 ('60000000-0000-4000-8000-000000000005','authenticated','authenticated','other-teacher@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('60000000-0000-4000-8000-000000000001'),('60000000-0000-4000-8000-000000000005');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000001','Year 12','DDDDDDDDDD');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000002'),
 ('61000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000003');
create function pg_temp.claim(p uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub',p::text,true) $$;
create function pg_temp.mine(p_title text) returns jsonb language sql as $$
 select x from jsonb_array_elements(public.student_list_homework()) x where x->>'title'=p_title $$;
set local role authenticated;

-- Teacher sets: one now (whole class), one scheduled, one personalised, one for a chosen pupil.
select pg_temp.claim('60000000-0000-4000-8000-000000000001');
do $$ declare snap jsonb := '{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3}]}]}'; cid uuid := '61000000-0000-4000-8000-000000000001'; h uuid; i jsonb; begin
 -- The appear date must come before the due date.
 begin perform public.teacher_create_homework_scheduled(cid,'Bad','test',now()+interval '1 day',snap,true,null,'self','each',null,null,now()+interval '2 days');
  raise exception 'appear after due accepted'; exception when invalid_parameter_value then null; end;
 h := public.teacher_create_homework_scheduled(cid,'Now','test',now()+interval '3 days',snap,true,null,'self','each');
 perform set_config('test.now',h::text,true);
 i := public.teacher_homework_manage_info(h,false);
 assert i->'visible_at'='null'::jsonb and (i->>'late_joiners')::boolean and jsonb_array_length(i->'recipients')=2;
 h := public.teacher_create_homework_scheduled(cid,'Later','test',now()+interval '9 days',snap,true,null,'self','each',null,null,now()+interval '5 days');
 perform set_config('test.later',h::text,true);
 assert public.teacher_homework_manage_info(h,false)->>'visible_at' is not null;
 h := public.teacher_create_homework_scheduled(cid,'Chosen','test',now()+interval '3 days',snap,false,array['60000000-0000-4000-8000-000000000002'::uuid],'self','each');
 perform set_config('test.chosen',h::text,true);
 assert not (public.teacher_homework_manage_info(h,false)->>'late_joiners')::boolean; -- follows "whole class" by default
 h := public.teacher_create_personalised_homework_scheduled(cid,'Mine','topic','s','["p"]',1,now()+interval '3 days',true,null,
   '[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','self','each');
 perform set_config('test.mine',h::text,true);
 -- Past homework does not go to late joiners.
 h := public.teacher_create_homework_scheduled(cid,'Old','test',now()+interval '1 hour',snap,true,null,'self','each');
 perform set_config('test.old',h::text,true);
end $$;
reset role;
update ppp_homework_private.homework set due_at=now()-interval '1 hour' where id=current_setting('test.old')::uuid;
set local role authenticated;

-- Another teacher cannot see or change any of it.
select pg_temp.claim('60000000-0000-4000-8000-000000000005');
do $$ declare h uuid := current_setting('test.now')::uuid; begin
 begin perform public.teacher_homework_manage_info(h,false); raise exception 'outsider read'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_extend_homework(h,false,array['60000000-0000-4000-8000-000000000002'::uuid],now()+interval '9 days'); raise exception 'outsider extend'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_update_homework(h,false,'X',null,now()+interval '9 days',null,true,true,null); raise exception 'outsider edit'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_delete_homework(h,false); raise exception 'outsider delete'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_homework_overview('61000000-0000-4000-8000-000000000001'); raise exception 'outsider overview'; exception when insufficient_privilege then null; end;
 -- Personalised ids do not work as fixed ids and the other way round.
 begin perform public.teacher_delete_homework(current_setting('test.mine')::uuid,false); raise exception 'wrong kind accepted'; exception when insufficient_privilege then null; end;
end $$;

-- Pupil A: sees homework set now, not the scheduled one, and cannot start it early.
select pg_temp.claim('60000000-0000-4000-8000-000000000002');
do $$ begin
 assert pg_temp.mine('Now') is not null and pg_temp.mine('Chosen') is not null;
 assert pg_temp.mine('Later') is null;
 begin perform public.student_start_homework(current_setting('test.later')::uuid); raise exception 'scheduled homework started early'; exception when insufficient_privilege then null; end;
 perform public.student_start_homework(current_setting('test.now')::uuid);
end $$;

-- Teacher extends one pupil, then the class; edits; can't hide started homework.
select pg_temp.claim('60000000-0000-4000-8000-000000000001');
do $$ declare h uuid := current_setting('test.now')::uuid; i jsonb; new_due timestamptz := date_trunc('minute',now()+interval '6 days'); begin
 begin perform public.teacher_extend_homework(h,false,array['60000000-0000-4000-8000-000000000003'::uuid],now()-interval '1 day'); raise exception 'past extension accepted'; exception when invalid_parameter_value then null; end;
 i := public.teacher_extend_homework(h,false,array['60000000-0000-4000-8000-000000000003'::uuid],new_due);
 assert (select count(*) from jsonb_array_elements(i->'recipients') r where r->>'due_at' is not null)=1;
 assert (select (x->>'extensions')::int from jsonb_array_elements(public.teacher_homework_overview('61000000-0000-4000-8000-000000000001')) x where x->>'homework_id'=h::text)=1;
 begin perform public.teacher_update_homework(h,false,'Now',null,now()+interval '3 days',now()+interval '1 day',true,true,null);
  raise exception 'started homework hidden again'; exception when invalid_parameter_value then null; end;
 i := public.teacher_update_homework(h,false,'  Renamed  ','Read p.4',now()+interval '4 days',null,true,true,null);
 assert i->>'title'='Renamed' and i->>'instructions'='Read p.4';
 -- Choosing only pupil B keeps pupil A, who has started.
 i := public.teacher_update_homework(h,false,'Renamed',null,now()+interval '4 days',null,false,false,array['60000000-0000-4000-8000-000000000003'::uuid]);
 assert jsonb_array_length(i->'recipients')=2;
 -- The scheduled one can be released now by clearing its appear date.
 i := public.teacher_update_homework(current_setting('test.later')::uuid,false,'Later',null,now()+interval '9 days',null,true,true,null);
 assert i->'visible_at'='null'::jsonb;
 -- Removing a pupil who has not started takes it away from them.
 i := public.teacher_update_homework(current_setting('test.chosen')::uuid,false,'Chosen',null,now()+interval '3 days',null,false,false,array['60000000-0000-4000-8000-000000000003'::uuid]);
 assert jsonb_array_length(i->'recipients')=1 and i->'recipients'->0->>'student_id'='60000000-0000-4000-8000-000000000003';
end $$;

-- Pupil B sees their own deadline, flagged as extended; pupil A sees the class one.
select pg_temp.claim('60000000-0000-4000-8000-000000000003');
do $$ begin
 assert (pg_temp.mine('Renamed')->>'extended')::boolean;
 assert (pg_temp.mine('Renamed')->>'due_at')::timestamptz > now()+interval '5 days';
 assert pg_temp.mine('Later') is not null; -- released
 assert pg_temp.mine('Chosen') is not null;
end $$;
select pg_temp.claim('60000000-0000-4000-8000-000000000002');
do $$ begin
 assert not (pg_temp.mine('Renamed')->>'extended')::boolean;
 assert pg_temp.mine('Chosen') is null;
end $$;

-- A pupil who joins later gets open whole-class homework, not past or chosen-pupil homework.
select pg_temp.claim('60000000-0000-4000-8000-000000000004');
do $$ begin
 perform public.teacher_join_class('DDDDDDDDDD');
 assert pg_temp.mine('Renamed') is null; -- set to chosen pupils above, so no late joiners
 assert pg_temp.mine('Later') is not null;
 assert pg_temp.mine('Old') is null and pg_temp.mine('Chosen') is null;
 assert exists(select 1 from jsonb_array_elements(public.student_list_personalised_homework()) x where x->>'title'='Mine');
end $$;

-- Deleting removes it and the pupil's work.
select pg_temp.claim('60000000-0000-4000-8000-000000000001');
do $$ begin
 perform public.teacher_delete_homework(current_setting('test.now')::uuid,false);
 perform public.teacher_delete_homework(current_setting('test.mine')::uuid,true);
 begin perform public.teacher_homework_manage_info(current_setting('test.now')::uuid,false); raise exception 'deleted homework readable'; exception when insufficient_privilege then null; end;
end $$;
select pg_temp.claim('60000000-0000-4000-8000-000000000002');
do $$ begin
 assert pg_temp.mine('Renamed') is null;
 begin perform public.student_start_homework(current_setting('test.now')::uuid); raise exception 'deleted homework started'; exception when insufficient_privilege then null; end;
end $$;
reset role;
do $$ begin
 assert not exists(select 1 from ppp_homework_private.recipient where homework_id=current_setting('test.now')::uuid);
end $$;
rollback;
