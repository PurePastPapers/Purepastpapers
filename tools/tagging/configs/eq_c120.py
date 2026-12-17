from _rs import build
SUBJECT = 'EDUQAS_GCSE_RS_C120QS'; STEM = 'EDUQAS_C120QS'
SOURCE_NOTE = 'Full-course themes and religious traditions from the printed headings and task wording.'
SECTIONS = build({'U10': ('Route A · Religious, Philosophical and Ethical Studies in the Modern World', 'pre'), 'U20': ('Route A · Study of Christianity', 'rel'), 'U30': ('Route A · Buddhism', 'rel'), 'U40': ('Route A · Hinduism', 'rel'), 'U50': ('Route A · Islam', 'rel'), 'U60': ('Routes A and B · Judaism', 'rel'), 'U70': ('Route A · Sikhism', 'rel'), 'U80': ('Route B · Foundational Catholic Theology', 'rel'), 'U90': ('Route B · Applied Catholic Theology', 'pre')})


# Keep existing progress records addressable even where the former keyword
# match (e.g. conflict of conscience as 'Peace and conflict') had no valid rows.
KEEP_POINTS = {STEM + '_U10_TGOD', STEM + '_U10_TPEACE'}
for section in SECTIONS:
    unit = section['code']
    points = section['topics'][0]['points']
    if unit == 'U30':
        points[0] = ('GOD', 'Buddhist beliefs and teachings about reality', points[0][2])
    if unit == 'U80':
        points.extend([('ORIGINS', 'Origins and Meaning', r'origins and meaning'),
                       ('TGOOD', 'Good and Evil', r'good and evil')])
    if unit == 'U90':
        points.append(('SIN', 'Sin and Forgiveness', r'sin and forgiveness'))
    if unit in ('U10', 'U20', 'U80', 'U90'):
        points.append(('SKILL_SPAG', 'Spelling, punctuation and grammar', r'spelling, punctuation and grammar'))
