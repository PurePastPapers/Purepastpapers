-- Register the Edexcel resource route with the existing GCSE Art & Design course.
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('EDX_GCSE_ART_1AD0', 'gcse-art-and-design')
on conflict (subject_id) do nothing;
