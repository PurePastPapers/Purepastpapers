-- Synthetic identities and snapshots only; run against a disposable database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('31000000-0000-4000-8000-000000000001','teacher1@example.invalid','{}'),
 ('31000000-0000-4000-8000-000000000002','teacher2@example.invalid','{}'),
 ('31000000-0000-4000-8000-000000000003','pupil1@example.invalid','{}'),
 ('31000000-0000-4000-8000-000000000004','pupil2@example.invalid','{}'),
 ('31000000-0000-4000-8000-000000000005','outsider@example.invalid','{}');
insert into ppp_teacher_private.staff(user_id) values ('31000000-0000-4000-8000-000000000001'),('31000000-0000-4000-8000-000000000002');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values ('32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000001','Class','ABCDEF1234');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000003'),
 ('32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000004');
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at) values
 ('33000000-0000-4000-8000-000000000001','32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000001','Test','topic','s','["point"]','[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"b","maxMarks":4}]}]}]',1,now());
insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id) select '33000000-0000-4000-8000-000000000001',student_id,class_id from ppp_teacher_private.members;
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at) values
 ('33000000-0000-4000-8000-000000000002','32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000001','Mistakes','mistakes','s','["point"]','[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"b","maxMarks":4}]}]}]',2,now());
insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id) select '33000000-0000-4000-8000-000000000002',student_id,class_id from ppp_teacher_private.members;
insert into public.user_progress(user_id,progress) values
 ('31000000-0000-4000-8000-000000000004','{"question_attempts":[{"question_id":"a","subject_id":"s","marks_awarded":1,"max_marks":4,"timestamp":"2026-01-01"},{"question_id":"b","subject_id":"s","marks_awarded":0,"max_marks":4,"timestamp":"2026-01-01"},{"question_id":"b","subject_id":"s","marks_awarded":4,"max_marks":4,"timestamp":"2026-01-02"}]}');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;
select pg_temp.claim('31000000-0000-4000-8000-000000000003');
do $$ declare r jsonb; begin
 r:=public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001');
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='a';
 r:=public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001');
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='a';
 perform public.student_reveal_personalised_answer('33000000-0000-4000-8000-000000000001','a','answer',null);
 perform public.student_submit_personalised_homework('33000000-0000-4000-8000-000000000001','{"a":2}');
end $$;
select pg_temp.claim('31000000-0000-4000-8000-000000000004');
do $$ declare r jsonb; begin
 r:=public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001');
 assert r->'snapshot'='null'::jsonb; -- both candidate questions already completed
 r:=public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000002');
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='a'; -- latest b is full marks
 assert jsonb_array_length(r->'snapshot'->'groups')=1;
 begin perform public.student_reveal_personalised_answer('33000000-0000-4000-8000-000000000002','b','',null); raise exception 'other snapshot accepted'; exception when invalid_parameter_value then null; end;
end $$;
select pg_temp.claim('31000000-0000-4000-8000-000000000005');
do $$ begin
 assert public.student_list_personalised_homework()='[]';
 begin perform public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001'); raise exception 'outsider access'; exception when insufficient_privilege then null; end;
end $$;
select pg_temp.claim('31000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.teacher_personalised_results('33000000-0000-4000-8000-000000000001'); raise exception 'other teacher access'; exception when insufficient_privilege then null; end;
end $$;
select pg_temp.claim('31000000-0000-4000-8000-000000000001');
do $$ declare created uuid; begin
 created:=public.teacher_create_personalised_homework('32000000-0000-4000-8000-000000000001','New','topic','s','["point"]',1,now(),false,array['31000000-0000-4000-8000-000000000003'::uuid], '[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','self','each');
 assert created is not null;
 begin perform public.teacher_create_personalised_homework('32000000-0000-4000-8000-000000000001','Bad','topic','s','["point"]',1,now(),false,array['31000000-0000-4000-8000-000000000003'::uuid], '[{"subjectId":"other","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','self','each'); raise exception 'foreign subject accepted'; exception when invalid_parameter_value then null; end;
end $$;
do $$ declare r jsonb; begin
 r:=public.teacher_personalised_results('33000000-0000-4000-8000-000000000001');
 assert r->>'marking'='self';
 assert r::text not like '%typed_answer%';
 assert r->'recipients'->0->'answers'->0->>'mark'='2';
 assert r->'recipients'->1->'snapshot'='null'::jsonb;
end $$;
reset role;
delete from ppp_teacher_private.members where class_id='32000000-0000-4000-8000-000000000001' and student_id='31000000-0000-4000-8000-000000000003';
set local role authenticated;
select pg_temp.claim('31000000-0000-4000-8000-000000000003');
do $$ begin
 assert public.student_list_personalised_homework()='[]';
 begin perform public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001'); raise exception 'removed pupil access'; exception when insufficient_privilege then null; end;
end $$;
reset role;
insert into ppp_teacher_private.members(class_id,student_id) values ('32000000-0000-4000-8000-000000000001','31000000-0000-4000-8000-000000000003');
set local role authenticated;
select pg_temp.claim('31000000-0000-4000-8000-000000000003');
do $$ declare r jsonb; begin
 r:=public.student_pin_personalised_homework('33000000-0000-4000-8000-000000000001');
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='a';
 assert r->>'submitted_at' is not null;
end $$;
rollback;
