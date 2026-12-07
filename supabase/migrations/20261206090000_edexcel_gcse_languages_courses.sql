-- Edexcel GCSE French 1FR1, German 1GN1, Italian 1IN0, Chinese 1CN0, Arabic 1AA0, Urdu 1UR0 (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('EDX_GCSE_ARAB_1AA0', 'gcse-arabic'),
  ('EDX_GCSE_CHIN_1CN0', 'gcse-chinese'),
  ('EDX_GCSE_FREN_1FR1', 'gcse-french'),
  ('EDX_GCSE_GERM_1GN1', 'gcse-german'),
  ('EDX_GCSE_ITAL_1IN0', 'gcse-italian'),
  ('EDX_GCSE_URDU_1UR0', 'gcse-urdu')
on conflict (subject_id) do update set course = excluded.course;
