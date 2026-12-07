SUBJECT = 'AQA_GCSE_DANCE_8236'; STEM = 'AQA_8236'
SOURCE_NOTE = 'AQA GCSE Dance 8236 Component 1 written paper areas; questions tagged by keyword rules (on OCR text of question images) and a text model'
SECTIONS = [{'code': 'DA', 'title': 'Dance appreciation', 'components': None, 'topics': [
 {'code': '1', 'title': 'Knowledge and understanding of choreographic processes and performing skills', 'points': [
  ('P1', 'Performing skills: physical, technical, expressive, mental', r'physical skill|technical skill|expressive|mental skill|posture|alignment|balance|coordination|flexibility|strength|stamina|extension|isolation|mobility|control|timing|rhythm|projection|focus|spatial awareness|facial|musicality|sensitivity|commitment|concentration|confidence|rehearsal|safe|warm|cool|nutrition|hydration'),
  ('P2', 'Choreographic processes and devices', r'choreograph|stimulus|motif|improvis|structure|binary|ternary|rondo|narrative|episodic|unison|canon|contrast|climax|highlight|repetition|transition|action|space|dynamic|relationship|formation')]},
 {'code': '2', 'title': 'Critical appreciation of own work and the anthology', 'points': [
  ('A1', 'Critical appreciation of the professional dance works (anthology)', r'anthology|artificial things|a linha curva|infra|emancipation of expressionism|shadows|within her eyes|costume|lighting|set\b|staging|aural setting|dancers|professional work'),
  ('A2', 'Critical appreciation of own work', r'your own|your performance|your choreography|you have performed|you created')]}]}]
RESTRICT = {('W', 'Section A'): ['DA_P1', 'DA_P2'], ('W', 'Section B'): ['DA_A2'], ('W', 'Section C'): ['DA_A1']}
