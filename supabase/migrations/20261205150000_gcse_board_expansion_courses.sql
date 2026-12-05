-- New GCSE boards join their existing courses (generated rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_FOOD_8585', 'gcse-food-preparation-and-nutrition'),
  ('AQA_GCSE_HIST_8145', 'gcse-history'),
  ('AQA_GCSE_PE_8582', 'gcse-physical-education-pe'),
  ('EDUQAS_GCSE_RS_C120QS', 'gcse-religious-studies-re'),
  ('EDX_GCSE_GEOG_1GA0', 'gcse-geography'),
  ('EDX_GCSE_GEOG_1GB0', 'gcse-geography'),
  ('EDX_GCSE_HIST_1HI0', 'gcse-history')
on conflict (subject_id) do update set course = excluded.course;
