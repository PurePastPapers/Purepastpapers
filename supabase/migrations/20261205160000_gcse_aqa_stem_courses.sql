-- AQA GCSE STEM boards join their existing courses (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('AQA_GCSE_BIOL_8461', 'gcse-biology-triple-separate-science'),
  ('AQA_GCSE_CHEM_8462', 'gcse-chemistry-triple-separate-science'),
  ('AQA_GCSE_COMBSCI_8464', 'gcse-combined-science-double-award'),
  ('AQA_GCSE_COMBSCI_8465', 'gcse-combined-science-double-award'),
  ('AQA_GCSE_CS_8525', 'gcse-computer-science'),
  ('AQA_GCSE_MATH_8300', 'gcse-mathematics'),
  ('AQA_GCSE_PHYS_8463', 'gcse-physics-triple-separate-science')
on conflict (subject_id) do update set course = excluded.course;
