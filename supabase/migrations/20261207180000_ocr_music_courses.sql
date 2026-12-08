-- OCR GCSE Music J536 and A-level Music H543 question banks (7 Dec 2026).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('OCR_ALEVEL_MUSIC_H543', 'a-level-music'),
  ('OCR_GCSE_MUSIC_J536', 'gcse-music')
on conflict (subject_id) do update set course = excluded.course;
