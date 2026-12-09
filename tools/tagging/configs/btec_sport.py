SUBJECT = 'BTEC_L3_SPORT'; STEM = 'BTEC_L3_SPORT'
OLD_RE = r'^BTEC_L3_SPORT_(U\d+)$'
SOURCE_NOTE = 'BTEC Nationals Sport Unit 1 Anatomy and Physiology learning aims A-E (Pearson specification); questions tagged by keyword rules and a text model'
SECTIONS = [{'code': 'U1', 'title': 'Unit 1: Anatomy and Physiology', 'components': None, 'topics': [
 {'code': 'A', 'title': 'The skeletal system', 'points': [('A1', 'Structure and function of the skeletal system, joints and responses to exercise', r'bone|skelet|joint|synovial|ligament|cartilage|vertebra|femur|tibia|humerus|scapula|patella|osteo|flexion|extension|abduction|adduction|rotation|hinge|ball and socket|pivot|bone density')]},
 {'code': 'B', 'title': 'The muscular system', 'points': [('B1', 'Structure and function of the muscular system, fibre types and responses to exercise', r'muscle|muscular|fibre type|type i|type ii|slow twitch|fast twitch|agonist|antagonist|isometric|isotonic|concentric|eccentric|hypertrophy|doms|tendon|quadricep|hamstring|bicep|tricep|gastrocnemius|deltoid|sliding filament|myosin|actin')]},
 {'code': 'C', 'title': 'The respiratory system', 'points': [('C1', 'Structure and function of the respiratory system and responses to exercise', r'respirat|lung|breath|alveol|diaphragm|tidal volume|vital capacity|gaseous exchange|trachea|bronch|intercostal|minute ventilation|asthma|oxygen uptake|vo2')]},
 {'code': 'D', 'title': 'The cardiovascular system', 'points': [('D1', 'Structure and function of the cardiovascular system and responses to exercise', r'heart|cardi|blood|artery|arteries|vein|capillar|stroke volume|heart rate|cardiac output|vascular|plasma|haemoglobin|red blood|bradycardia|atri|ventric')]},
 {'code': 'E', 'title': 'Energy systems', 'points': [('E1', 'ATP and the three energy systems; responses to exercise', r'energy system|atp|creatine phosphate|\bpc\b|phosphocreatine|lactate|lactic|glycoly|aerobic|anaerobic|krebs|electron transport|glycogen|oxygen debt|epoc')]},
 {'code': 'F', 'title': 'Synoptic: training adaptations across systems', 'points': [('F1', 'Long-term training adaptations across the body systems', r'training programme|long-term|adaptation|tested his fitness|tested her fitness|years|months')]}]}]
_MAP = {'Section A': 'U1_A1', 'Section B': 'U1_B1', 'Section C': 'U1_C1', 'Section D': 'U1_D1', 'Section E': 'U1_E1'}
_MAP['Section F'] = 'U1_F1'
RESTRICT_FN = lambda q: [_MAP[q['section']]] if q.get('section') in _MAP else None
