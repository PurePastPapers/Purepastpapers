-- Level 3 vocational: Pearson BTEC Nationals (2016) Applied Science, Business, Sport, IT and WJEC Level 3 Criminology (rows from tools/schools/course-subjects.mjs).
insert into ppp_teacher_private.course_subjects(subject_id, course) values
  ('BTEC_L3_APPSCI', 'level-3-applied-science'),
  ('BTEC_L3_BUS', 'level-3-business'),
  ('BTEC_L3_IT', 'level-3-information-technology'),
  ('BTEC_L3_SPORT', 'level-3-sport'),
  ('WJEC_L3_CRIM', 'level-3-criminology')
on conflict (subject_id) do update set course = excluded.course;
