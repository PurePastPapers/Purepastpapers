-- Schools step 3, exam board choices: rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('15000000-0000-4000-8000-000000000001','owner@example.invalid','{"display_name":"Owner"}'),
 ('15000000-0000-4000-8000-000000000002','reach.slt@example.invalid','{"display_name":"Reach SLT"}'),
 ('15000000-0000-4000-8000-000000000003','reach.teacher@example.invalid','{"display_name":"Reach Teacher"}'),
 ('15000000-0000-4000-8000-000000000004','oak.slt@example.invalid','{"display_name":"Oak SLT"}'),
 ('15000000-0000-4000-8000-000000000005','reach.pupil@example.invalid','{"display_name":"Reach Pupil"}'),
 ('15000000-0000-4000-8000-000000000006','loose@example.invalid','{"display_name":"No School"}');
insert into ppp_teacher_private.schools(id, name, domain) values ('oak', 'Oak Test School', 'oak.example.invalid');
insert into public.site_owners(user_id) values ('15000000-0000-4000-8000-000000000001');
update ppp_teacher_private.staff set school_id = null where user_id = '15000000-0000-4000-8000-000000000001';
insert into ppp_teacher_private.staff(user_id, school_id, role) values
 ('15000000-0000-4000-8000-000000000002','reach','slt'),('15000000-0000-4000-8000-000000000003','reach','teacher'),
 ('15000000-0000-4000-8000-000000000004','oak','slt');
insert into ppp_teacher_private.school_pupils(user_id, school_id, joined_via) values ('15000000-0000-4000-8000-000000000005','reach','class');

-- The course map has every subject; English Literature A and B are one course with the other
-- boards'. Same sets as tests/school-courses.test.mjs, which checks the map against subjects.json.
do $$ begin
 assert (select course from ppp_teacher_private.course_subjects where subject_id = 'AQA_ALEVEL_PHYS_7408') = 'a-level-physics';
 assert (select array_agg(subject_id order by subject_id collate "C") from ppp_teacher_private.course_subjects where course = 'a-level-physics')
   = array['AQA_ALEVEL_PHYS_7408','EDX_ALEVEL_PHYS_9PH0','OCR_ALEVEL_PHYS_H556','OCR_ALEVEL_PHYS_H557'];
 assert (select array_agg(subject_id order by subject_id collate "C") from ppp_teacher_private.course_subjects where course = 'a-level-english-literature')
   = array['AQA_ALEVEL_ENGLIT_7712','AQA_ALEVEL_ENGLIT_7717','EDUQAS_ALEVEL_ENGLIT_A720QS','EDX_ALEVEL_ENGLIT_9ET0','OCR_ALEVEL_ENGLIT_H472'];
end $$;

create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;

-- Reach's SLT picks AQA for Physics and both OCR Psychology specs for the changeover.
select pg_temp.claim('15000000-0000-4000-8000-000000000002');
do $$ declare r jsonb; begin
 assert public.my_school()->>'role' = 'slt' and public.my_school()->>'school_id' = 'reach';
 r := public.slt_set_course('a-level-physics', array['AQA_ALEVEL_PHYS_7408']);
 assert (r->>'can_edit')::boolean;
 assert jsonb_array_length(r->'choices') = 1 and r->'choices'->0->>'set_by_name' = 'Reach SLT';
 r := public.slt_set_course('a-level-psychology', array['OCR_ALEVEL_PSYCH_H567','OCR_ALEVEL_PSYCH_H569']);
 assert jsonb_array_length(r->'choices') = 3;
 -- Changing Physics to OCR replaces AQA.
 r := public.slt_set_course('a-level-physics', array['OCR_ALEVEL_PHYS_H556']);
 assert (select count(*) from jsonb_array_elements(r->'choices') c where c->>'course' = 'a-level-physics') = 1;
 assert exists (select 1 from jsonb_array_elements(r->'choices') c where c->>'subject_id' = 'OCR_ALEVEL_PHYS_H556');
 -- A spec from another course, or an unknown course, is refused.
 begin perform public.slt_set_course('a-level-physics', array['AQA_ALEVEL_CHEM_7405']); raise exception 'wrong course accepted';
   exception when sqlstate 'PT400' then null; end;
 begin perform public.slt_set_course('a-level-basket-weaving', array['AQA_ALEVEL_PHYS_7408']); raise exception 'unknown course accepted';
   exception when sqlstate 'PT400' then null; end;
 -- SLT cannot reach another school by naming it; naming their own works.
 begin perform public.school_courses('oak'); raise exception 'read other school'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_set_course('a-level-biology', array['AQA_ALEVEL_BIO_7402'], 'oak'); raise exception 'wrote other school';
   exception when sqlstate 'PT403' then null; end;
 assert public.school_courses('reach')->>'school_id' = 'reach';
 -- An empty list opens Psychology again.
 r := public.slt_set_course('a-level-psychology', '{}');
 assert not exists (select 1 from jsonb_array_elements(r->'choices') c where c->>'course' = 'a-level-psychology');
end $$;

-- A Reach teacher and pupil can read the choices but not change them.
select pg_temp.claim('15000000-0000-4000-8000-000000000003');
do $$ declare r jsonb; begin
 assert public.my_school()->>'role' = 'teacher';
 r := public.school_courses();
 assert not (r->>'can_edit')::boolean and jsonb_array_length(r->'choices') = 1;
 begin perform public.slt_set_course('a-level-physics', array['AQA_ALEVEL_PHYS_7408']); raise exception 'teacher changed boards';
   exception when sqlstate 'PT403' then null; end;
end $$;
select pg_temp.claim('15000000-0000-4000-8000-000000000005');
do $$ declare r jsonb; begin
 assert public.my_school()->>'role' = 'pupil' and public.my_school()->>'school' = 'Reach Free School';
 r := public.school_courses();
 assert r->>'school_id' = 'reach' and not (r->>'can_edit')::boolean;
 begin perform public.slt_set_course('a-level-physics', '{}'); raise exception 'pupil changed boards';
   exception when sqlstate 'PT403' then null; end;
end $$;

-- Oak's SLT sees only Oak's choices (none, since Reach's SLT could not write to Oak).
select pg_temp.claim('15000000-0000-4000-8000-000000000004');
do $$ declare r jsonb; begin
 r := public.school_courses();
 assert r->>'school_id' = 'oak' and r->'choices' = '[]'::jsonb;
end $$;

-- An account with no school gets nothing.
select pg_temp.claim('15000000-0000-4000-8000-000000000006');
do $$ begin
 assert public.my_school() is null;
 assert public.school_courses() is null;
 begin perform public.slt_set_course('a-level-physics', '{}'); raise exception 'no-school account changed boards';
   exception when sqlstate 'PT403' then null; end;
end $$;

-- A site owner with no school of their own can read and set any school's boards.
select pg_temp.claim('15000000-0000-4000-8000-000000000001');
do $$ declare r jsonb; begin
 assert (public.my_school()->>'is_admin')::boolean and jsonb_array_length(public.my_school()->'schools') = 2;
 r := public.slt_set_course('a-level-biology', array['EDX_ALEVEL_BIOL_9BN0'], 'oak');
 assert r->>'school_id' = 'oak' and jsonb_array_length(r->'choices') = 1 and (r->>'can_edit')::boolean;
 assert jsonb_array_length(public.school_courses('reach')->'choices') = 1;
 begin perform public.school_courses('nowhere'); raise exception 'unknown school read'; exception when sqlstate 'PT404' then null; end;
end $$;

-- Browser roles cannot read the tables directly; anon cannot call the functions.
do $$ begin
 begin perform * from ppp_teacher_private.school_courses; raise exception 'school_courses exposed'; exception when insufficient_privilege then null; end;
 begin perform * from ppp_teacher_private.course_subjects; raise exception 'course_subjects exposed'; exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role anon;
do $$ begin
 assert not has_function_privilege(current_user, 'public.school_courses(text)', 'execute');
 assert not has_function_privilege(current_user, 'public.slt_set_course(text,text[],text)', 'execute');
 assert not has_function_privilege(current_user, 'public.my_school()', 'execute');
end $$;
reset role;
rollback;
