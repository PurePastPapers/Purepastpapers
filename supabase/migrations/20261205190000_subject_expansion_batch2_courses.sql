-- Subject expansion batch 2: twenty more AQA GCSE and A-level specifications (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_ALEVEL_ACC_7127', 'a-level-accounting'),
  ('AQA_ALEVEL_DANCE_7237', 'a-level-dance'),
  ('AQA_ALEVEL_DT_7552', 'a-level-design-and-technology-product-design'),
  ('AQA_ALEVEL_ENVSCI_7447', 'a-level-environmental-science'),
  ('AQA_ALEVEL_FMATH_7367', 'a-level-further-mathematics'),
  ('AQA_ALEVEL_FREN_7652', 'a-level-french'),
  ('AQA_ALEVEL_GERM_7662', 'a-level-german'),
  ('AQA_ALEVEL_LAW_7162', 'a-level-law'),
  ('AQA_ALEVEL_MEDIA_7572', 'a-level-media-studies'),
  ('AQA_ALEVEL_MUSIC_7272', 'a-level-music'),
  ('AQA_ALEVEL_PE_7582', 'a-level-physical-education-pe'),
  ('AQA_ALEVEL_PHIL_7172', 'a-level-philosophy'),
  ('AQA_ALEVEL_RS_7062', 'a-level-religious-studies'),
  ('AQA_GCSE_DANCE_8236', 'gcse-dance'),
  ('AQA_GCSE_DT_8552', 'gcse-design-and-technology'),
  ('AQA_GCSE_ECON_8136', 'gcse-economics'),
  ('AQA_GCSE_FMATH_8365', 'gcse-level-2-further-mathematics'),
  ('AQA_GCSE_MEDIA_8572', 'gcse-media-studies'),
  ('AQA_GCSE_MUSIC_8271', 'gcse-music'),
  ('AQA_GCSE_STATS_8382', 'gcse-statistics')
on conflict (subject_id) do update set course = excluded.course;
