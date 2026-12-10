-- AQA GCSE Business 8132 joins the site; it shares the gcse-business course with Edexcel 1BS0.
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_BUS_8132', 'gcse-business')
on conflict (subject_id) do update set course = excluded.course;
