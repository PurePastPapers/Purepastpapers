-- Rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('10000000-0000-4000-8000-000000000001','teacher1@example.invalid','{"display_name":"Teacher 1"}'),
 ('10000000-0000-4000-8000-000000000002','teacher2@example.invalid','{"display_name":"Teacher 2"}'),
 ('10000000-0000-4000-8000-000000000003','student1@example.invalid','{"display_name":"Student 1"}'),
 ('10000000-0000-4000-8000-000000000004','student2@example.invalid','{"display_name":"Student 2"}'),
 ('10000000-0000-4000-8000-000000000005','outsider@example.invalid','{}');
insert into ppp_teacher_private.staff(user_id) values
 ('10000000-0000-4000-8000-000000000001'),('10000000-0000-4000-8000-000000000002');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','Class 1','ABCDEF0123'),
 ('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000002','Class 2','ABCDEF0124');
insert into public.user_progress(user_id,progress) values
 ('10000000-0000-4000-8000-000000000003',jsonb_build_object('question_attempts',jsonb_build_array(jsonb_build_object('answer','SECRET_ANSWER','subject_id','EDX_ALEVEL_BIOL_9BN0','timestamp',now(),'marks_awarded',2,'max_marks',5,'marked_by','self')),'saved_answers',jsonb_build_array(jsonb_build_object('ink','SECRET_INK','subject_id','EDX_ALEVEL_BIOL_9BN0','timestamp',now())),'paper_attempts',jsonb_build_array(jsonb_build_object('marks_awarded',2)))),
 ('10000000-0000-4000-8000-000000000004','{"question_attempts":[{},{}],"private":"OTHER_PRIVATE"}');
create function pg_temp.claim(id text) returns text language sql as $$
 select set_config('request.jwt.claim.sub',id,true)
$$;
set local role anon;
do $$ begin
 assert not has_function_privilege(current_user,'public.teacher_join_class(text)','execute');
 assert not has_function_privilege(current_user,'public.teacher_student_summary(uuid,uuid)','execute');
end $$;
reset role;
set local role authenticated;
select pg_temp.claim('10000000-0000-4000-8000-000000000005');
do $$ begin
 assert public.teacher_status() = '{"is_teacher":false}';
 assert public.teacher_classes()='[]';
 assert public.teacher_my_classes()='[]';
 assert not has_schema_privilege(current_user,'ppp_teacher_private','usage');
 assert not has_table_privilege(current_user,(select c.oid from pg_catalog.pg_class c join pg_catalog.pg_namespace n on n.oid=c.relnamespace where n.nspname='ppp_teacher_private' and c.relname='members'),'select');
 begin perform public.teacher_create_class('No'); raise exception 'nonstaff created class'; exception when sqlstate 'PT403' then null; end;
 begin perform public.teacher_join_class('INVALID'); raise exception 'invalid code accepted'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_class('20000000-0000-4000-8000-000000000001'); raise exception 'outsider read class'; exception when sqlstate 'PT404' then null; end;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000003');
do $$ begin
 assert (public.teacher_join_class('abcdef0123')->>'sharing')::boolean = false;
 assert (public.teacher_join_class('ABCDEF0123')->>'sharing')::boolean = false;
 assert jsonb_array_length(public.teacher_my_classes()) = 1;
 begin perform public.teacher_set_sharing('20000000-0000-4000-8000-000000000002',true); raise exception 'changed another membership'; exception when sqlstate 'PT404' then null; end;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000004');
select public.teacher_join_class('ABCDEF0124');
select public.teacher_set_sharing('20000000-0000-4000-8000-000000000002',true);
select pg_temp.claim('10000000-0000-4000-8000-000000000002');
do $$ begin
 assert (public.teacher_student_summary('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000004')->>'question_attempts')::int=2;
 begin perform public.teacher_student_summary('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000003'); raise exception 'nonmember summary'; exception when sqlstate 'PT404' then null; end;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000001');
do $$ declare g uuid; s jsonb; begin
 assert public.teacher_status() = '{"is_teacher":true}';
 assert jsonb_array_length(public.teacher_classes()) = 1;
 assert (public.teacher_class('20000000-0000-4000-8000-000000000001')->>'ai_enabled')::boolean = false;
 assert jsonb_array_length(public.teacher_class('20000000-0000-4000-8000-000000000001')->'members') = 1;
 begin perform public.teacher_class('20000000-0000-4000-8000-000000000002'); raise exception 'other class read'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_student_summary('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003'); raise exception 'unshared read'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_student_summary('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000004'); raise exception 'other class summary read'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_remove_member('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000004'); raise exception 'other class changed'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_set_ai('20000000-0000-4000-8000-000000000002',true); raise exception 'other class changed'; exception when sqlstate 'PT404' then null; end;
 g := (public.teacher_create_group('20000000-0000-4000-8000-000000000001','Group A')->>'id')::uuid;
 perform public.teacher_set_group_member(g,'10000000-0000-4000-8000-000000000003',true);
 begin perform public.teacher_set_group_member(g,'10000000-0000-4000-8000-000000000004',true); raise exception 'cross-class member added'; exception when sqlstate 'PT400' then null; end;
 assert jsonb_array_length(public.teacher_class('20000000-0000-4000-8000-000000000001')->'groups'->0->'student_ids')=1;
 perform public.teacher_set_group_member(g,'10000000-0000-4000-8000-000000000003',false);
 assert jsonb_array_length(public.teacher_class('20000000-0000-4000-8000-000000000001')->'groups'->0->'student_ids')=0;
 perform public.teacher_delete_group(g);
 perform public.teacher_set_ai('20000000-0000-4000-8000-000000000001',true);
 assert (public.teacher_class('20000000-0000-4000-8000-000000000001')->>'ai_enabled')::boolean;
 s := public.teacher_create_class('Created');
 assert s->>'join_code' ~ '^[A-F0-9]{10}$' and not (s->>'ai_enabled')::boolean;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000003');
select public.teacher_set_sharing('20000000-0000-4000-8000-000000000001',true);
select pg_temp.claim('10000000-0000-4000-8000-000000000001');
do $$ declare s jsonb; begin
 s := public.teacher_student_summary('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003');
 assert (s->>'question_attempts')::int=1 and (s->>'saved_answers')::int=1 and (s->>'paper_attempts')::int=1;
 assert s::text not like '%SECRET_%' and s::text not like '%OTHER_PRIVATE%';
 assert (s->>'activity_last_7_days')::int=2;
 assert s->'subjects'->0->>'subject_id'='EDX_ALEVEL_BIOL_9BN0';
 assert s->'subjects'->0->'scores'->0->>'provenance'='Self-marked';
 assert (s->'subjects'->0->'scores'->0->>'marks_lost')::int=3;
 assert (select count(*) from public.user_progress)=0;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.teacher_student_summary('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003'); raise exception 'shared with wrong teacher'; exception when sqlstate 'PT404' then null; end;
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000003');
select public.teacher_set_sharing('20000000-0000-4000-8000-000000000001',false);
select pg_temp.claim('10000000-0000-4000-8000-000000000001');
do $$ begin
 begin perform public.teacher_student_summary('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003'); raise exception 'revoked sharing read'; exception when sqlstate 'PT404' then null; end;
 perform public.teacher_remove_member('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000003');
end $$;
select pg_temp.claim('10000000-0000-4000-8000-000000000003');
do $$ begin
 assert public.teacher_my_classes()='[]';
 assert not (public.teacher_join_class('ABCDEF0123')->>'sharing')::boolean;
 perform public.teacher_set_sharing('20000000-0000-4000-8000-000000000001',true);
 perform public.teacher_leave_class('20000000-0000-4000-8000-000000000001');
 assert public.teacher_my_classes()='[]';
 assert not (public.teacher_join_class('ABCDEF0123')->>'sharing')::boolean;
end $$;
reset role;
delete from ppp_teacher_private.staff where user_id='10000000-0000-4000-8000-000000000001';
set local role authenticated;
select pg_temp.claim('10000000-0000-4000-8000-000000000001');
do $$ begin
 assert public.teacher_status() = '{"is_teacher":false}';
 assert public.teacher_classes()='[]';
 begin perform public.teacher_class('20000000-0000-4000-8000-000000000001'); raise exception 'revoked teacher access'; exception when sqlstate 'PT404' then null; end;
end $$;
rollback;
