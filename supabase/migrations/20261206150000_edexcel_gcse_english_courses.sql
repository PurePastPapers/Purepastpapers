-- Edexcel GCSE English Language 1EN0 and English Literature 1ET0 (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('EDX_GCSE_ENGLANG_1EN0', 'gcse-english-language'),
  ('EDX_GCSE_ENGLIT_1ET0', 'gcse-english-literature')
on conflict (subject_id) do update set course = excluded.course;
