-- Schools step 2, keeping schools apart: rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('14000000-0000-4000-8000-000000000001','owner@example.invalid','{"display_name":"Owner"}'),
 ('14000000-0000-4000-8000-000000000002','reach.teacher@example.invalid','{"display_name":"Reach Teacher"}'),
 ('14000000-0000-4000-8000-000000000003','oak.teacher@example.invalid','{"display_name":"Oak Teacher"}'),
 ('14000000-0000-4000-8000-000000000004','reach.pupil@example.invalid','{"display_name":"Reach Pupil"}'),
 ('14000000-0000-4000-8000-000000000005','reach.second@example.invalid','{"display_name":"Reach Second"}'),
 ('14000000-0000-4000-8000-000000000006','oak.second@example.invalid','{"display_name":"Oak Second"}');
insert into ppp_teacher_private.schools(id, name, domain) values ('oak', 'Oak Test School', 'oak.example.invalid');
insert into public.site_owners(user_id) values ('14000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.staff(user_id, school_id) values
 ('14000000-0000-4000-8000-000000000002','reach'),('14000000-0000-4000-8000-000000000003','oak'),
 ('14000000-0000-4000-8000-000000000005','reach'),('14000000-0000-4000-8000-000000000006','oak');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;

-- Each school's teacher makes a class; a Reach pupil joins Reach's.
select pg_temp.claim('14000000-0000-4000-8000-000000000002');
do $$ declare c jsonb; begin
 c := public.teacher_create_class('Reach class', 'GCSE_MATHS');
 perform set_config('test.reach_class', c->>'id', true);
 perform set_config('test.reach_code', c->>'join_code', true);
end $$;
select pg_temp.claim('14000000-0000-4000-8000-000000000003');
do $$ declare c jsonb; begin
 c := public.teacher_create_class('Oak class', 'GCSE_MATHS');
 perform set_config('test.oak_class', c->>'id', true);
 perform set_config('test.oak_code', c->>'join_code', true);
end $$;
select pg_temp.claim('14000000-0000-4000-8000-000000000004');
do $$ begin
 perform public.teacher_join_class(current_setting('test.reach_code'));
 -- The pupil cannot also join Oak's class, and keeps their Reach class.
 begin perform public.teacher_join_class(current_setting('test.oak_code')); raise exception 'pupil joined a second school';
   exception when sqlstate 'PT409' then null; end;
 assert jsonb_array_length(public.teacher_my_classes()) = 1;
end $$;

-- Co-teacher invites: a Reach teacher cannot invite a teacher who is at Oak.
select pg_temp.claim('14000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.teacher_add_teacher(current_setting('test.reach_class')::uuid, 'Oak.Second@example.invalid');
   raise exception 'cross-school co-teacher invited'; exception when sqlstate 'PT409' then null; end;
 -- A same-school colleague and the site owner can be invited.
 perform public.teacher_add_teacher(current_setting('test.reach_class')::uuid, 'reach.second@example.invalid');
 perform public.teacher_add_teacher(current_setting('test.reach_class')::uuid, 'owner@example.invalid');
end $$;
select pg_temp.claim('14000000-0000-4000-8000-000000000005');
do $$ begin
 assert jsonb_array_length(public.teacher_invites()) = 1;
 perform public.teacher_answer_invite(current_setting('test.reach_class')::uuid, true);
 assert (public.teacher_class(current_setting('test.reach_class')::uuid)->>'name') = 'Reach class';
end $$;
reset role;

-- An invite written before this step (or for someone who became an Oak teacher after being
-- invited) is hidden from them and cannot be accepted.
insert into ppp_teacher_private.class_teacher_invites(class_id, email, invited_by)
 values (current_setting('test.reach_class')::uuid, 'oak.second@example.invalid', '14000000-0000-4000-8000-000000000002');
-- A cross-school co-teacher row from before this step stops working.
insert into ppp_teacher_private.class_teachers(class_id, teacher_id, role)
 values (current_setting('test.reach_class')::uuid, '14000000-0000-4000-8000-000000000003', 'teacher');
set local role authenticated;
select pg_temp.claim('14000000-0000-4000-8000-000000000006');
do $$ begin
 assert public.teacher_invites() = '[]'::jsonb;
 begin perform public.teacher_answer_invite(current_setting('test.reach_class')::uuid, true);
   raise exception 'cross-school invite accepted'; exception when sqlstate 'PT409' then null; end;
 -- Declining still clears it.
 perform public.teacher_answer_invite(current_setting('test.reach_class')::uuid, false);
end $$;

-- The Oak teacher, even with a stale co-teacher row, sees nothing of Reach's class.
select pg_temp.claim('14000000-0000-4000-8000-000000000003');
do $$ declare c uuid := current_setting('test.reach_class')::uuid; begin
 assert not exists (select 1 from jsonb_array_elements(public.teacher_classes()) x where (x->>'id')::uuid = c);
 begin perform public.teacher_class(c); raise exception 'read other school class'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_student_summary(c, '14000000-0000-4000-8000-000000000004'); raise exception 'read other school pupil';
   exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_pupil_progress(c, '14000000-0000-4000-8000-000000000004'); raise exception 'read other school progress';
   exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_list_homework(c); raise exception 'read other school homework';
   exception when insufficient_privilege then null; end;
 begin perform public.teacher_remove_member(c, '14000000-0000-4000-8000-000000000004'); raise exception 'removed other school pupil';
   exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_add_teacher(c, 'someone@example.invalid'); raise exception 'invited to other school class';
   exception when sqlstate 'PT404' then null; end;
 -- Their own class still works.
 assert (public.teacher_class(current_setting('test.oak_class')::uuid)->>'name') = 'Oak class';
 -- And they cannot join Reach's class as a pupil. (Their stale co-teacher row makes the join
 -- refuse first, with PT404; the no-stale-row case is in schools.sql, refused with PT409.)
 begin perform public.teacher_join_class(current_setting('test.reach_code')); raise exception 'teacher joined other school';
   exception when sqlstate 'PT404' then null; end;
end $$;
reset role;
do $$ begin
 assert exists (select 1 from ppp_teacher_private.members
   where class_id = current_setting('test.reach_class')::uuid and student_id = '14000000-0000-4000-8000-000000000004');
end $$;

-- Site owners still work across schools: the owner accepts the Reach invite and joins Oak's class.
set local role authenticated;
select pg_temp.claim('14000000-0000-4000-8000-000000000001');
do $$ begin
 perform public.teacher_answer_invite(current_setting('test.reach_class')::uuid, true);
 assert (public.teacher_class(current_setting('test.reach_class')::uuid)->>'name') = 'Reach class';
 perform public.teacher_join_class(current_setting('test.oak_code'));
end $$;
reset role;
do $$ begin
 assert not exists (select 1 from ppp_teacher_private.school_pupils where user_id = '14000000-0000-4000-8000-000000000001');
 assert (select school_id from ppp_teacher_private.school_pupils where user_id = '14000000-0000-4000-8000-000000000004') = 'reach';
end $$;
rollback;
