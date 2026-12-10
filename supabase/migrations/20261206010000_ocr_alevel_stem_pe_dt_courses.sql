-- OCR A-level Maths A/MEI, Chemistry B, Biology B, Physics B, Geology, PE and D&T (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('OCR_ALEVEL_BIO_H422', 'a-level-biology'),
  ('OCR_ALEVEL_CHEM_H433', 'a-level-chemistry'),
  ('OCR_ALEVEL_DT_H404', 'a-level-design-and-technology-design-engineering'),
  ('OCR_ALEVEL_DT_H405', 'a-level-design-and-technology-fashion-and-textiles'),
  ('OCR_ALEVEL_DT_H406', 'a-level-design-and-technology-product-design'),
  ('OCR_ALEVEL_GEOL_H414', 'a-level-geology'),
  ('OCR_ALEVEL_MATH_H240', 'a-level-mathematics'),
  ('OCR_ALEVEL_MATH_H640', 'a-level-mathematics'),
  ('OCR_ALEVEL_PE_H555', 'a-level-physical-education-pe'),
  ('OCR_ALEVEL_PHYS_H557', 'a-level-physics')
on conflict (subject_id) do update set course = excluded.course;
