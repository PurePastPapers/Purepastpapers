import re as _re
SUBJECT = 'AQA_GCSE_DRAMA_8261'; STEM = 'AQA_8261'
SOURCE_NOTE = 'AQA GCSE Drama (8261) Component 1 Understanding drama: Section A theatre roles and terminology, Section B one point per set play (from the question-to-play table printed in each paper), Section C live theatre'
PLAYS = [('CRU', 'The Crucible (Arthur Miller)'), ('BB', 'Blood Brothers (Willy Russell)'), ('S39', 'The 39 Steps (Patrick Barlow)'),
         ('HG', 'Hansel and Gretel (Kneehigh)'), ('NC', 'Noughts & Crosses (Dominic Cooke)'), ('MND', "A Midsummer Night's Dream (Shakespeare)"),
         ('AW', 'Around the World in 80 Days (Laura Eason)'), ('TIK', 'Things I Know To Be True (Andrew Bovell)'), ('RJ', 'Romeo and Juliet (Shakespeare)'),
         ('TOH', 'A Taste of Honey (Shelagh Delaney)'), ('EMP', 'The Empress (Tanika Gupta)'), ('GW', 'The Great Wave (Francis Turnly)')]
SECTIONS = [
 {'code': 'A', 'title': 'Section A: Theatre roles and terminology', 'components': None, 'topics': [{'code': 'A', 'title': 'Theatre roles and terminology', 'points': [
  ('TRT', 'Theatre roles, stage spaces and terminology', r'(?!x)x')]}]},
 {'code': 'B', 'title': 'Section B: Study of a set play', 'components': None, 'topics': [{'code': 'B', 'title': 'Set plays', 'points': [
  (c, t, r'(?!x)x') for c, t in PLAYS]}]},
 {'code': 'C', 'title': 'Section C: Live theatre production', 'components': None, 'topics': [{'code': 'C', 'title': 'Live theatre production', 'points': [
  ('LT', 'Analysing and evaluating a live theatre production', r'(?!x)x')]}]}]
# question number -> play, from the "If you have studied ... Go to Question N" table on each paper
OLD = {5: 'CRU', 6: 'BB', 7: 'S39', 8: 'HG', 9: 'NC', 10: 'MND'}
NEW = {5: 'CRU', 6: 'BB', 7: 'AW', 8: 'TIK', 9: 'NC', 10: 'RJ', 11: 'TOH', 12: 'EMP', 13: 'GW'}
SAMPLE = {5: 'CRU', 6: 'BB', 7: 'NC', 8: 'TOH', 9: 'RJ', 10: 'TIK', 11: 'AW', 12: 'EMP', 13: 'GW'}
def _table(pid):
    if 'SAMPLE' in pid: return SAMPLE
    if '2020_' in pid or '2021_' in pid: return OLD
    return NEW
FIXED_BASIS = 'paper section and the question-to-play table printed in the paper'
def FIXED(q):
    s = q.get('section') or ''
    if s.startswith('Section A'): return 'A_TRT'
    if s.startswith('Section C'): return 'C_LT'
    if s.startswith('Section B'):
        m = _re.match(r'0*(\d+)', str(q.get('question_number') or ''))
        p = m and _table(q['paper_id']).get(int(m.group(1)))
        return f'B_{p}' if p else None
    return None
