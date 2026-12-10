-- Disposable database only. Synthetic identities; everything rolls back.
-- Whole-school progress for SLT: own school only, pupils who agreed to the 2026-12-03 policy only,
-- marks only (never answer text), practice in every subject, and unlinking on leaving.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('17000000-0000-4000-8000-000000000001','authenticated','authenticated','reach.slt@example.invalid','{}','{"display_name":"Reach SLT"}',now(),now()),
 ('17000000-0000-4000-8000-000000000002','authenticated','authenticated','reach.teacher@example.invalid','{}','{"display_name":"Reach Teacher"}',now(),now()),
 ('17000000-0000-4000-8000-000000000003','authenticated','authenticated','oak.slt@example.invalid','{}','{"display_name":"Oak SLT"}',now(),now()),
 ('17000000-0000-4000-8000-000000000004','authenticated','authenticated','owner@example.invalid','{}','{"display_name":"Owner"}',now(),now()),
 ('17000000-0000-4000-8000-000000000011','authenticated','authenticated','ann@example.invalid','{}','{"display_name":"Ann"}',now(),now()),
 ('17000000-0000-4000-8000-000000000012','authenticated','authenticated','bob@example.invalid','{}','{"display_name":"Bob"}',now(),now()),
 ('17000000-0000-4000-8000-000000000013','authenticated','authenticated','cat@example.invalid','{}','{"display_name":"Cat"}',now(),now()),
 ('17000000-0000-4000-8000-000000000014','authenticated','authenticated','dan@example.invalid','{}','{"display_name":"Dan"}',now(),now());
insert into ppp_teacher_private.schools(id, name, domain) values ('oak', 'Oak Test School', 'oak.example.invalid');
insert into ppp_teacher_private.staff(user_id, school_id, role) values
 ('17000000-0000-4000-8000-000000000001','reach','slt'),('17000000-0000-4000-8000-000000000002','reach','teacher'),
 ('17000000-0000-4000-8000-000000000003','oak','slt');
insert into public.site_owners(user_id) values ('17000000-0000-4000-8000-000000000004');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code,subject_id) values
 ('27000000-0000-4000-8000-000000000001','17000000-0000-4000-8000-000000000002','Reach maths','ABCDEF7101','GCSE_MATHS'),
 ('27000000-0000-4000-8000-000000000002','17000000-0000-4000-8000-000000000003','Oak maths','ABCDEF7102','GCSE_MATHS');
insert into ppp_teacher_private.members(class_id,student_id,sharing) values
 ('27000000-0000-4000-8000-000000000001','17000000-0000-4000-8000-000000000011',true),
 ('27000000-0000-4000-8000-000000000001','17000000-0000-4000-8000-000000000012',false),
 ('27000000-0000-4000-8000-000000000001','17000000-0000-4000-8000-000000000013',true),
 ('27000000-0000-4000-8000-000000000002','17000000-0000-4000-8000-000000000014',true);
-- Ann, Bob and Dan agreed to the new policy. Cat only agreed to the old one.
insert into public.privacy_acceptances(user_id, policy_version, age_confirmed, method) values
 ('17000000-0000-4000-8000-000000000011','2026-12-03',true,'prompt'),('17000000-0000-4000-8000-000000000012','2026-12-03',true,'prompt'),
 ('17000000-0000-4000-8000-000000000013','2026-11-30',true,'signup'),('17000000-0000-4000-8000-000000000014','2026-12-03',true,'prompt');
insert into public.user_progress(user_id,progress) values
 ('17000000-0000-4000-8000-000000000011','{"question_attempts":[
   {"question_id":"p1","subject_id":"GCSE_MATHS","timestamp":"2026-11-30T10:00:00Z","marks_awarded":3,"max_marks":4,"marked_by":"ai-suggested","answer":"ann secret practice"},
   {"question_id":"x1","subject_id":"AQA_ALEVEL_PHYS_7408","timestamp":"2026-11-30T10:00:00Z","marks_awarded":1,"max_marks":4}]}'),
 ('17000000-0000-4000-8000-000000000012','{"question_attempts":[
   {"question_id":"p2","subject_id":"GCSE_MATHS","timestamp":"2026-11-30T10:00:00Z","marks_awarded":0,"max_marks":4}]}'),
 ('17000000-0000-4000-8000-000000000013','{"question_attempts":[
   {"question_id":"p3","subject_id":"GCSE_MATHS","timestamp":"2026-11-30T10:00:00Z","marks_awarded":4,"max_marks":4}]}'),
 ('17000000-0000-4000-8000-000000000014','{"question_attempts":[
   {"question_id":"p4","subject_id":"GCSE_MATHS","timestamp":"2026-11-30T10:00:00Z","marks_awarded":2,"max_marks":4}]}');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;

-- Reach's teacher sets maths homework; Ann, Bob and Cat hand it in.
select pg_temp.claim('17000000-0000-4000-8000-000000000002');
select set_config('test.hw',public.teacher_create_homework('27000000-0000-4000-8000-000000000001','Hub','test',now()+interval '1 day',
 '{"subjectId":"GCSE_MATHS","groups":[{"parts":[{"id":"q1","maxMarks":2},{"id":"q2","maxMarks":1}]}],"choices":[]}'::jsonb,true,null,'self','each')::text,true);
do $$ declare p text; begin
 foreach p in array array['17000000-0000-4000-8000-000000000011','17000000-0000-4000-8000-000000000012','17000000-0000-4000-8000-000000000013'] loop
  perform pg_temp.claim(p);
  perform public.student_start_homework(current_setting('test.hw')::uuid);
  perform public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q1','typed algebra answer',null);
  perform public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q2','typed geometry answer',null);
  perform public.student_submit_homework(current_setting('test.hw')::uuid,'{"q1":1,"q2":1}');
 end loop;
end $$;

-- Reach's SLT sees Ann and Bob (Cat has not agreed), marks only.
select pg_temp.claim('17000000-0000-4000-8000-000000000001');
do $$ declare s jsonb; d jsonb; r jsonb; begin
 s := public.slt_school_summary();
 if s->>'school_id' <> 'reach' or (s->>'linked')::int <> 3 or (s->>'waiting')::int <> 1 then raise exception 'Wrong school or count: %', s; end if;
 if jsonb_array_length(s->'classes') <> 1 or s->'classes'->0->>'subject_id' <> 'GCSE_MATHS' or s->'classes'->0->'teachers' <> '["Reach Teacher"]'::jsonb
   or s->'pupils'->0->'classes' <> '["27000000-0000-4000-8000-000000000001"]'::jsonb then raise exception 'Wrong classes: %', s; end if;
 if jsonb_array_length(s->'pupils') <> 2 or s->'pupils'->0->>'display_name' <> 'Ann' or s->'pupils'->1->>'display_name' <> 'Bob' then
   raise exception 'Wrong pupils: %', s->'pupils'; end if;
 if s::text like '%typed%' or s::text like '%secret%' or s::text like '%example.invalid%' or s::text like '%Cat%' or s::text like '%Dan%' then
   raise exception 'Answer text, email or excluded pupil leaked: %', s; end if;
 -- Ann maths: q1 (1/2), q2 (1/1), practice p1 (3/4); Ann physics practice x1. Bob maths: q1, q2 and
 -- practice p2 (0/4), although Bob does not share with his class teacher. Three rows.
 select x into r from jsonb_array_elements(s->'rows') x where x->>'student_id' = '17000000-0000-4000-8000-000000000011' and x->>'subject_id' = 'GCSE_MATHS';
 if jsonb_array_length(s->'rows') <> 3 or (r->>'questions')::int <> 3 or (r->>'marks')::int <> 5 or (r->>'max')::int <> 7
   or (r->>'homework')::int <> 2 or (r->>'answers')::int <> 3 then raise exception 'Wrong rows: %', s->'rows'; end if;
 select x into r from jsonb_array_elements(s->'rows') x where x->>'student_id' = '17000000-0000-4000-8000-000000000012';
 if (r->>'questions')::int <> 3 or (r->>'marks')::int <> 2 or (r->>'max')::int <> 7 then raise exception 'Bob wrong: %', r; end if;
 d := public.slt_school_subject('GCSE_MATHS');
 -- Records are [pupil index, question id, marks, max, source].
 if jsonb_array_length(d->'pupils') <> 2 or jsonb_array_length(d->'records') <> 6 or d::text like '%typed%' or d::text like '%secret%' then
   raise exception 'Wrong subject records: %', d; end if;
 if exists (select 1 from jsonb_array_elements(d->'records') x where x->>1 in ('p3','p4','x1')) then
   raise exception 'Unagreed, other-school or other-subject practice included: %', d; end if;
 select x into r from jsonb_array_elements(d->'records') x where x->>1 = 'p1';
 if d->'pupils'->((r->>0)::int) <> '"17000000-0000-4000-8000-000000000011"'::jsonb or (r->>2)::int <> 3 or (r->>3)::int <> 4 or r->>4 <> 'p' then
   raise exception 'Record shape wrong: %', r; end if;
 if jsonb_array_length(public.slt_school_subject('AQA_ALEVEL_PHYS_7408')->'records') <> 1 then raise exception 'Physics practice missing'; end if;
 begin perform public.slt_school_summary('oak'); raise exception 'SLT read another school'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_school_subject('GCSE_MATHS', 'oak'); raise exception 'SLT read another school subject'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_school_subject(null); raise exception 'Empty subject accepted'; exception when sqlstate 'PT400' then null; end;
end $$;

-- Oak's SLT sees only Dan.
select pg_temp.claim('17000000-0000-4000-8000-000000000003');
do $$ declare s jsonb; begin
 s := public.slt_school_summary();
 if s->>'school_id' <> 'oak' or jsonb_array_length(s->'pupils') <> 1 or s->'pupils'->0->>'display_name' <> 'Dan' then raise exception 'Oak wrong: %', s; end if;
 begin perform public.slt_school_summary('reach'); raise exception 'Oak SLT read Reach'; exception when sqlstate 'PT403' then null; end;
end $$;

-- An ordinary teacher and a pupil are refused; a site owner can name any school.
do $$ declare p text; begin
 foreach p in array array['17000000-0000-4000-8000-000000000002','17000000-0000-4000-8000-000000000011'] loop
  perform pg_temp.claim(p);
  begin perform public.slt_school_summary(); raise exception 'Not SLT but read summary: %', p; exception when sqlstate 'PT403' then null; end;
  begin perform public.slt_school_subject('GCSE_MATHS'); raise exception 'Not SLT but read subject: %', p; exception when sqlstate 'PT403' then null; end;
 end loop;
 perform pg_temp.claim('17000000-0000-4000-8000-000000000004');
 if jsonb_array_length(public.slt_school_summary('reach')->'pupils') <> 2 then raise exception 'Owner cannot read Reach'; end if;
 begin perform public.slt_school_summary(); raise exception 'Owner with no school got a summary'; exception when sqlstate 'PT403' then null; end;
end $$;

-- The class sharing switch is about the class teacher; SLT still see practice marks.
select pg_temp.claim('17000000-0000-4000-8000-000000000011');
select public.teacher_set_sharing('27000000-0000-4000-8000-000000000001',false);
select pg_temp.claim('17000000-0000-4000-8000-000000000001');
do $$ begin
 if jsonb_array_length(public.slt_school_subject('GCSE_MATHS')->'records') <> 6 then raise exception 'Practice hidden from SLT'; end if;
end $$;
reset role;

-- Leaving the last class unlinks the pupil; SLT stop seeing them.
delete from ppp_teacher_private.members where student_id = '17000000-0000-4000-8000-000000000012';
do $$ begin
 if exists (select 1 from ppp_teacher_private.school_pupils where user_id = '17000000-0000-4000-8000-000000000012') then
   raise exception 'Pupil still linked after leaving'; end if;
 if not exists (select 1 from ppp_teacher_private.school_pupils where user_id = '17000000-0000-4000-8000-000000000011') then
   raise exception 'Other pupil unlinked'; end if;
end $$;
-- An admin link stays when the pupil leaves.
update ppp_teacher_private.school_pupils set joined_via = 'admin' where user_id = '17000000-0000-4000-8000-000000000011';
delete from ppp_teacher_private.members where student_id = '17000000-0000-4000-8000-000000000011';
do $$ begin
 if not exists (select 1 from ppp_teacher_private.school_pupils where user_id = '17000000-0000-4000-8000-000000000011') then
   raise exception 'Admin link removed'; end if;
end $$;
set local role authenticated;
select pg_temp.claim('17000000-0000-4000-8000-000000000001');
do $$ begin
 if jsonb_array_length(public.slt_school_summary()->'pupils') <> 1 then raise exception 'Unlinked pupil still listed'; end if;
end $$;
reset role;

-- Not callable signed out, and the private helpers are not callable from the browser.
set local role anon;
do $$ begin
 begin perform public.slt_school_summary(); raise exception 'anon read summary'; exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role authenticated;
do $$ begin
 begin perform ppp_teacher_private.school_records('reach'); raise exception 'private records callable'; exception when insufficient_privilege then null; end;
end $$;
reset role;
rollback;
