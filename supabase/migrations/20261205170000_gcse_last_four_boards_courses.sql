-- Last four GCSE expansion boards join their existing courses (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_DRAMA_8261', 'gcse-drama'),
  ('AQA_GCSE_ENGLIT_8702', 'gcse-english-literature'),
  ('AQA_GCSE_SPAN_8692', 'gcse-spanish'),
  ('EDUQAS_GCSE_ENGLANG_C700QS', 'gcse-english-language')
on conflict (subject_id) do update set course = excluded.course;
