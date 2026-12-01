-- Synthetic, rollback-only checks for progress, both homework kinds and review chronology.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('41000000-0000-4000-8000-000000000001','teacher@example.invalid','{}'),
 ('41000000-0000-4000-8000-000000000002','pupil@example.invalid','{}');
insert into ppp_teacher_private.staff(user_id) values ('41000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values ('42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000001','Class','12345ABCDE');
insert into ppp_teacher_private.members(class_id,student_id) values ('42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000002');
insert into ppp_homework_private.homework(id,class_id,teacher_id,title,kind,due_at,snapshot) values
 ('43000000-0000-4000-8000-000000000001','42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000001','Fixed','test',now(),'{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}');
insert into ppp_homework_private.recipient(homework_id,student_id,class_id,started_at,submitted_at) values
 ('43000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001','2026-01-01','2026-01-02');
insert into ppp_homework_private.answer(homework_id,student_id,question_id,typed_answer,mark) values
 ('43000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000002','a','',1);
insert into ppp_homework_private.review(homework_id,student_id,question_id,teacher_id,mark,feedback,updated_at) values
 ('43000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000002','a','41000000-0000-4000-8000-000000000001',4,'','2026-02-01');
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at) values
 ('43000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000001','Old','topic','s','["point"]','[]',3,now()),
 ('43000000-0000-4000-8000-000000000003','42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000001','Mistakes','mistakes','s','["point"]','[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"b","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"c","maxMarks":4}]}]}]',3,now()),
 ('43000000-0000-4000-8000-000000000004','42000000-0000-4000-8000-000000000001','41000000-0000-4000-8000-000000000001','Unseen','topic','s','["point"]','[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"b","maxMarks":4}]}]},{"subjectId":"s","groups":[{"parts":[{"id":"c","maxMarks":4}]}]}]',3,now());
insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id,snapshot,pinned_at,started_at,submitted_at) values
 ('43000000-0000-4000-8000-000000000002','41000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001','{"subjectId":"s","groups":[{"parts":[{"id":"b","maxMarks":4}]}]}','2026-01-01','2026-01-01','2026-01-02');
insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id) values
 ('43000000-0000-4000-8000-000000000003','41000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001'),
 ('43000000-0000-4000-8000-000000000004','41000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001');
insert into ppp_homework_private.personalised_answer(homework_id,student_id,question_id,typed_answer,mark) values
 ('43000000-0000-4000-8000-000000000002','41000000-0000-4000-8000-000000000002','b','',4);
insert into ppp_homework_private.personalised_review(homework_id,student_id,question_id,teacher_id,mark,feedback,updated_at) values
 ('43000000-0000-4000-8000-000000000002','41000000-0000-4000-8000-000000000002','b','41000000-0000-4000-8000-000000000001',1,'','2026-02-01');
insert into public.user_progress(user_id,progress) values ('41000000-0000-4000-8000-000000000002','{"question_attempts":[{"question_id":"c","subject_id":"s","timestamp":"2026-01-01T00:00:00Z","marks_awarded":4,"max_marks":4}]}');
-- A later practice score must beat an older teacher review, while retaining the
-- independently reviewed score on another question.
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,candidates,question_count,due_at)
 select '43000000-0000-4000-8000-000000000005',class_id,teacher_id,'Later','mistakes',subject_id,spec_points,candidates,question_count,due_at from ppp_homework_private.personalised where id='43000000-0000-4000-8000-000000000003';
insert into ppp_homework_private.personalised_recipient(homework_id,student_id,class_id) values ('43000000-0000-4000-8000-000000000005','41000000-0000-4000-8000-000000000002','42000000-0000-4000-8000-000000000001');
set local role authenticated;
select set_config('request.jwt.claim.sub','41000000-0000-4000-8000-000000000002',true);
do $$ declare r jsonb; begin
 r:=public.student_pin_personalised_homework('43000000-0000-4000-8000-000000000003');
 assert jsonb_array_length(r->'snapshot'->'groups')=1;
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='b';
 r:=public.student_pin_personalised_homework('43000000-0000-4000-8000-000000000004');
 assert r->'snapshot'='null'::jsonb;
end $$;
reset role;
update public.user_progress set progress=jsonb_set(progress,'{question_attempts}',(progress->'question_attempts') || '[{"question_id":"a","subject_id":"s","timestamp":"2027-01-01T00:00:00Z","marks_awarded":0,"max_marks":4}]'::jsonb) where user_id='41000000-0000-4000-8000-000000000002';
set local role authenticated;
select set_config('request.jwt.claim.sub','41000000-0000-4000-8000-000000000002',true);
do $$ declare r jsonb; begin
 r:=public.student_pin_personalised_homework('43000000-0000-4000-8000-000000000005');
 assert jsonb_array_length(r->'snapshot'->'groups')=2;
 assert r->'snapshot'->'groups'->0->'parts'->0->>'id'='a';
end $$;
rollback;
