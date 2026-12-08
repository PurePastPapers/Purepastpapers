-- AQA GCSE Citizenship Studies 8100 course map row (tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_CITIZ_8100', 'gcse-citizenship-studies')
on conflict (subject_id) do update set course = excluded.course;
