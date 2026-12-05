-- Register AQA PE and Food with their existing GCSE courses.
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_PE_8582', 'gcse-physical-education-pe'),
  ('AQA_GCSE_FOOD_8585', 'gcse-food-preparation-and-nutrition')
on conflict (subject_id) do nothing;
