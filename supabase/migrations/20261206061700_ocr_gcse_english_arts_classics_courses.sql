-- OCR GCSE English Language, English Literature, Drama, Food, D&T, Latin, Classical Civilisation and Ancient History (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('OCR_GCSE_ANCHIST_J198', 'gcse-ancient-history'),
  ('OCR_GCSE_CLASSCIV_J199', 'gcse-classical-civilisation'),
  ('OCR_GCSE_DRAMA_J316', 'gcse-drama'),
  ('OCR_GCSE_DT_J310', 'gcse-design-and-technology'),
  ('OCR_GCSE_ENGLANG_J351', 'gcse-english-language'),
  ('OCR_GCSE_ENGLIT_J352', 'gcse-english-literature'),
  ('OCR_GCSE_FOOD_J309', 'gcse-food-preparation-and-nutrition'),
  ('OCR_GCSE_LATIN_J282', 'gcse-latin')
on conflict (subject_id) do update set course = excluded.course;
