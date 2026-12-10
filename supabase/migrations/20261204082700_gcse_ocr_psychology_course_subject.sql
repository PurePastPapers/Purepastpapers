-- Register OCR Psychology with the existing GCSE Psychology course.
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('OCR_GCSE_PSYCH_J203', 'gcse-psychology')
on conflict (subject_id) do nothing;
