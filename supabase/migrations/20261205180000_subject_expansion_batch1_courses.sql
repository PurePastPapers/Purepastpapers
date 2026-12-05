-- Subject expansion batch 1: AQA GCSE French, German, Sociology and A-level Economics, Business, English Language (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_ALEVEL_BUS_7132', 'a-level-business'),
  ('AQA_ALEVEL_ECON_7136', 'a-level-economics'),
  ('AQA_ALEVEL_ENGLANG_7702', 'a-level-english-language'),
  ('AQA_GCSE_FREN_8652', 'gcse-french'),
  ('AQA_GCSE_GERM_8662', 'gcse-german'),
  ('AQA_GCSE_SOC_8192', 'gcse-sociology')
on conflict (subject_id) do update set course = excluded.course;
