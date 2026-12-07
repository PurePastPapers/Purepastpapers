import re as _re
SUBJECT = 'EDX_GCSE_MUSIC_1MU0'; STEM = 'EDX_1MU0'
OLD_RX = r'^EDX_GCSE_MUSIC_1MU0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Music (1MU0) Component 3 Appraising: the four areas of study and their eight set works, melodic/rhythmic dictation and the unfamiliar-piece essay; tagged by set-work names'
SECTIONS = [{'code': 'AP', 'title': 'Component 3: Appraising', 'components': None, 'topics': [
 {'code': '1', 'title': 'Area of study 1: Instrumental music 1700-1820', 'points': [
  ('1A', 'J S Bach: 3rd movement from Brandenburg Concerto no. 5 in D major', r'bach|brandenburg'),
  ('1B', "L van Beethoven: 1st movement from Piano Sonata no. 8 in C minor 'Pathétique'", r'beethoven|path[eé]tique')]},
 {'code': '2', 'title': 'Area of study 2: Vocal music', 'points': [
  ('2A', 'H Purcell: Music for a While', r'purcell|music for a while'),
  ('2B', 'Queen: Killer Queen', r'queen\b|killer queen')]},
 {'code': '3', 'title': 'Area of study 3: Music for stage and screen', 'points': [
  ('3A', 'S Schwartz: Defying Gravity (from Wicked)', r'schwartz|defying gravity|wicked'),
  ('3B', 'J Williams: Main title/rebel blockade runner (Star Wars Episode IV)', r'williams|star wars|rebel blockade')]},
 {'code': '4', 'title': 'Area of study 4: Fusions', 'points': [
  ('4A', 'Afro Celt Sound System: Release', r'afro celt|release'),
  ('4B', 'Esperanza Spalding: Samba Em Preludio', r'spalding|samba em')]},
 {'code': '5', 'title': 'Dictation and unfamiliar music', 'points': [
  ('5A', 'Melodic and rhythmic dictation', r'dictation|complete the (melody|rhythm)|missing notes|fill in the missing|notation'),
  ('5B', 'Extended response comparing a set work with an unfamiliar piece', r'unfamiliar|evaluate how|compare')]}]}]
FIXED_BASIS = 'Section B is the unfamiliar-piece comparison'
def FIXED(q):
    return 'AP_5B' if (q.get('section') or '').startswith('Section B') else None
