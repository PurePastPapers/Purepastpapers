-- Shared classes: rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('11000000-0000-4000-8000-000000000001','hart@example.invalid','{"display_name":"Ms Hart"}'),
 ('11000000-0000-4000-8000-000000000002','Patel@Example.invalid','{"display_name":"Mr Patel"}'),
 ('11000000-0000-4000-8000-000000000003','pupil@example.invalid','{"display_name":"Pupil One"}'),
 ('11000000-0000-4000-8000-000000000004','outsider@example.invalid','{"display_name":"Other Teacher"}'),
 ('11000000-0000-4000-8000-000000000005','lee@example.invalid','{"display_name":"Ms Lee"}');
insert into ppp_teacher_private.staff(user_id) values
 ('11000000-0000-4000-8000-000000000001'),('11000000-0000-4000-8000-000000000002'),('11000000-0000-4000-8000-000000000004'),('11000000-0000-4000-8000-000000000005');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000001','13B Psychology','ABCDEF1111');
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at) values
 ('31000000-0000-4000-8000-000000000001','21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000001','Set by Hart','mistakes','S','[]','[]',3,now()+interval '2 days');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;

set local role anon;
do $$ begin
 assert not has_function_privilege(current_user,'public.class_teachers()','execute');
 assert not has_function_privilege(current_user,'public.teacher_add_teacher(uuid,text)','execute');
end $$;
reset role;
set local role authenticated;

-- The maker is the owner automatically.
select pg_temp.claim('11000000-0000-4000-8000-000000000001');
do $$ declare t jsonb; begin
 t := public.class_teachers();
 assert jsonb_array_length(t) = 1 and t->0->>'my_role' = 'owner';
 assert t->0->'teachers'->0->>'display_name' = 'Ms Hart';
 assert (public.teacher_create_class('Second', 'GCSE_MATHS')->>'id') is not null;
 assert jsonb_array_length(public.class_teachers()) = 2;
end $$;

-- A pupil joins; an outsider teacher cannot see the class.
select pg_temp.claim('11000000-0000-4000-8000-000000000003');
select public.teacher_join_class('ABCDEF1111');
select pg_temp.claim('11000000-0000-4000-8000-000000000004');
do $$ begin
 begin perform public.teacher_class('21000000-0000-4000-8000-000000000001'); raise exception 'outsider read'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_add_teacher('21000000-0000-4000-8000-000000000001','x@example.invalid'); raise exception 'outsider invited'; exception when sqlstate 'PT404' then null; end;
 assert public.teacher_invites() = '[]';
end $$;

-- Owner invites Mr Patel (email matched case-insensitively) and Ms Lee.
select pg_temp.claim('11000000-0000-4000-8000-000000000001');
select public.teacher_add_teacher('21000000-0000-4000-8000-000000000001',' patel@EXAMPLE.invalid ');
select public.teacher_add_teacher('21000000-0000-4000-8000-000000000001','lee@example.invalid');
do $$ begin
 assert jsonb_array_length((select x from jsonb_array_elements(public.class_teachers()) x where x->>'class_id'='21000000-0000-4000-8000-000000000001')->'teacher_invites') = 2;
 begin perform public.teacher_add_teacher('21000000-0000-4000-8000-000000000001','hart@example.invalid'); raise exception 'self re-invited'; exception when sqlstate 'PT409' then null; end;
end $$;

-- Ms Lee declines; Mr Patel accepts and becomes a full teacher.
select pg_temp.claim('11000000-0000-4000-8000-000000000005');
select public.teacher_answer_invite('21000000-0000-4000-8000-000000000001', false);
do $$ begin
 begin perform public.teacher_class('21000000-0000-4000-8000-000000000001'); raise exception 'decliner read'; exception when sqlstate 'PT404' then null; end;
end $$;
select pg_temp.claim('11000000-0000-4000-8000-000000000002');
do $$ declare i jsonb; t jsonb; begin
 i := public.teacher_invites();
 assert jsonb_array_length(i) = 1 and i->0->>'invited_by' = 'Ms Hart' and (i->0->>'pupils')::int = 1 and (i->0->>'homework')::int = 1;
 perform public.teacher_answer_invite('21000000-0000-4000-8000-000000000001', true);
 assert public.teacher_invites() = '[]';
 assert jsonb_array_length(public.teacher_class('21000000-0000-4000-8000-000000000001')->'members') = 1;
 t := public.class_teachers()->0;
 assert t->>'my_role' = 'teacher' and jsonb_array_length(t->'teachers') = 2 and jsonb_array_length(t->'teacher_invites') = 0;
 -- Sees homework the owner set, labelled with who set it, and its results.
 assert public.teacher_list_personalised_homework('21000000-0000-4000-8000-000000000001')->0->>'set_by' = 'Ms Hart';
 assert public.teacher_personalised_results('31000000-0000-4000-8000-000000000001')->>'title' = 'Set by Hart';
 -- Cannot join as a pupil, remove the owner, or hand the class over.
 begin perform public.teacher_join_class('ABCDEF1111'); raise exception 'teacher joined as pupil'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_remove_teacher('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000001'); raise exception 'non-owner removed'; exception when sqlstate 'PT403' then null; end;
 begin perform public.teacher_make_owner('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000002'); raise exception 'non-owner promoted'; exception when sqlstate 'PT403' then null; end;
end $$;

-- The pupil sees both teacher names and nothing else about them.
select pg_temp.claim('11000000-0000-4000-8000-000000000003');
do $$ declare t jsonb; begin
 t := public.class_teachers()->0;
 assert t->>'my_role' = 'pupil' and t->'teachers' = '["Ms Hart","Mr Patel"]'::jsonb;
 assert t::text not like '%example.invalid%' and t::text not like '%11000000%';
 begin perform public.teacher_add_teacher('21000000-0000-4000-8000-000000000001','x@example.invalid'); raise exception 'pupil invited'; exception when sqlstate 'PT404' then null; end;
end $$;

-- Owner hands over to Mr Patel; Ms Hart can then leave, and the class stays with him.
select pg_temp.claim('11000000-0000-4000-8000-000000000001');
do $$ begin
 begin perform public.teacher_stop_teaching('21000000-0000-4000-8000-000000000001'); raise exception 'owner left'; exception when sqlstate 'PT400' then null; end;
 perform public.teacher_make_owner('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000002');
 perform public.teacher_stop_teaching('21000000-0000-4000-8000-000000000001');
 begin perform public.teacher_class('21000000-0000-4000-8000-000000000001'); raise exception 'left teacher read'; exception when sqlstate 'PT404' then null; end;
end $$;
reset role;
do $$ begin
 assert (select teacher_id from ppp_teacher_private.classes where id='21000000-0000-4000-8000-000000000001') = '11000000-0000-4000-8000-000000000002';
 assert (select count(*) from ppp_teacher_private.class_teachers where class_id='21000000-0000-4000-8000-000000000001') = 1;
end $$;

-- Owner removes a teacher; a removed teacher loses access.
set local role authenticated;
select pg_temp.claim('11000000-0000-4000-8000-000000000002');
select public.teacher_add_teacher('21000000-0000-4000-8000-000000000001','lee@example.invalid');
select pg_temp.claim('11000000-0000-4000-8000-000000000005');
select public.teacher_answer_invite('21000000-0000-4000-8000-000000000001', true);
select pg_temp.claim('11000000-0000-4000-8000-000000000002');
select public.teacher_remove_teacher('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000005');
select pg_temp.claim('11000000-0000-4000-8000-000000000005');
do $$ begin
 begin perform public.teacher_class('21000000-0000-4000-8000-000000000001'); raise exception 'removed teacher read'; exception when sqlstate 'PT404' then null; end;
end $$;

-- If the owner deletes their account, another teacher takes the class over; homework they set survives.
reset role;
insert into ppp_teacher_private.class_teachers(class_id,teacher_id) values ('21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000004');
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at) values
 ('31000000-0000-4000-8000-000000000002','21000000-0000-4000-8000-000000000001','11000000-0000-4000-8000-000000000002','Set by Patel','mistakes','S','[]','[]',3,now()+interval '2 days');
delete from auth.users where id = '11000000-0000-4000-8000-000000000002';
do $$ begin
 assert (select teacher_id from ppp_teacher_private.classes where id='21000000-0000-4000-8000-000000000001') = '11000000-0000-4000-8000-000000000004';
 assert (select role from ppp_teacher_private.class_teachers where class_id='21000000-0000-4000-8000-000000000001' and teacher_id='11000000-0000-4000-8000-000000000004') = 'owner';
 assert (select teacher_id from ppp_homework_private.personalised where id='31000000-0000-4000-8000-000000000002') is null;
end $$;
rollback;
