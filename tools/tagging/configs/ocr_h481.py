SUBJECT = 'OCR_ALEVEL_GEOG_H481'; STEM = 'OCR_H481'
OLD_RE = r'^OCR_H481_(\d\d)_'
SOURCE_NOTE = 'OCR A-level Geography H481 topics and options (official specification); questions tagged by paper section, keyword rules and a text model'
SECTIONS = [
 {'code': 'PHYS', 'title': 'Physical systems', 'components': ['01'], 'topics': [
  {'code': '1', 'title': 'Landscape systems (option)', 'points': [
   ('L1', 'Coastal landscapes', r'coast|beach|cliff|wave|tid(e|al)|spit|longshore|shore|sediment cell|estuar|salt ?marsh|sand dune'),
   ('L2', 'Glaciated landscapes', r'glaci|ice sheet|cirque|corrie|arete|drumlin|moraine|periglacial|ice\b|fluvio-?glacial|erratic|esker|kame'),
   ('L3', 'Dryland landscapes', r'dryland|desert|arid|aeolian|dune|wadi|pediment|playa|inselberg|mesa|butte|yardang|alluvial fan|bajada|desertification|ephemeral'),
   ('L4', 'Landscape systems, processes and change', r'landscape system|system|energy|flows?|equilibrium|feedback|landform|weathering|mass movement')]},
  {'code': '2', 'title': "Earth's life support systems", 'points': [
   ('E1', 'The water cycle', r'water cycle|hydrolog|precipitation|evapo|infiltration|runoff|drainage basin|cryosphere|cloud|condensation|discharge|groundwater|store.*water|water store'),
   ('E2', 'The carbon cycle', r'carbon|co2|photosynth|respiration|decomposition|fossil fuel|sequest|peat|lithosphere|weathering of rock'),
   ('E3', 'Linking the water and carbon cycles: tropical rainforest, Arctic tundra and human impacts', r'rainforest|tundra|arctic|amazon|permafrost|deforest|afforest|land-use|land use|both cycles|water and carbon')]}]},
 {'code': 'HUM', 'title': 'Human interactions', 'components': ['02'], 'topics': [
  {'code': '3', 'title': 'Changing spaces; making places', 'points': [
   ('C1', 'Place profiles, identity and perception', r'place profile|identity|perception|sense of place|meaning|representation|insider|outsider|demographic|character of place|rural|urban'),
   ('C2', 'Economic change, inequality and the players in placemaking', r'rebrand|regenerat|placemaking|place-making|player|structural economic|economic change|inequalit|deprivation|investment|flows of money|dockland|gentrif')]},
  {'code': '4', 'title': 'Global connections (option)', 'points': [
   ('G1', 'Trade in the contemporary world', r'trade|export|import|tariff|wto|tnc|transnational|commodit|supply chain|globalisation'),
   ('G2', 'Global migration', r'migra|refugee|remittance|diaspora|asylum'),
   ('G3', 'Human rights', r'human rights|gender|women|rights|un\b|united nations|intervention|governance'),
   ('G4', 'Power and borders', r'sovereign|border|territor|geopolit|nation state|conflict|power')]}]},
 {'code': 'DEB', 'title': 'Geographical debates (two options)', 'components': ['03'], 'topics': [
  {'code': '5', 'title': 'Geographical debates', 'points': [
   ('D1', 'Climate change', r'climate change|global warming|greenhouse|energy balance|anthropocene|geoengineering|mitigat|adapt|emission|ice core|paleo|past climate|ipcc|carbon'),
   ('D2', 'Disease dilemmas', r'disease|pandemic|epidemic|malaria|cholera|ebola|hiv|aids|vaccin|eradicat|infect|health|influenza|covid|vector|pathogen'),
   ('D3', 'Exploring oceans', r'ocean|marine|sea\b|seas\b|fish|coral|deep sea|plastic|tidal|acidification|unclos|eez|shipping|maritime'),
   ('D4', 'Future of food', r'food|agricultur|farm|crop|hunger|famine|nutrition|organic|gm\b|genetically modified|livestock|irrigation|land grab|diet'),
   ('D5', 'Hazardous Earth', r'tecton|plate|volcan|earthquake|seismic|tsunami|eruption|hazard|magma|lava|subduction|fault|lahar|pyroclastic')]}]},
]
ONE_PRIMARY = True
