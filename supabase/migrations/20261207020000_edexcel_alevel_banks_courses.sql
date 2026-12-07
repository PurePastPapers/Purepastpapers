-- Edexcel A-level sciences, languages, Psychology, Statistics, Music and Fine Art (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('EDX_ALEVEL_BIOA_9BI0', 'a-level-biology'),
  ('EDX_ALEVEL_CHEM_9CH0', 'a-level-chemistry'),
  ('EDX_ALEVEL_FINEART_9FA0', 'a-level-art-and-design-fine-art'),
  ('EDX_ALEVEL_FREN_9FR0', 'a-level-french'),
  ('EDX_ALEVEL_GERM_9GN0', 'a-level-german'),
  ('EDX_ALEVEL_MUSIC_9MU0', 'a-level-music'),
  ('EDX_ALEVEL_PSYCH_9PS0', 'a-level-psychology'),
  ('EDX_ALEVEL_STATS_9ST0', 'a-level-statistics')
on conflict (subject_id) do update set course = excluded.course;
