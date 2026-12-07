SUBJECT = 'EDX_GCSE_PE_1PE0'; STEM = 'EDX_1PE0'
OLD_RX = r'^EDX_GCSE_PE_1PE0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Physical Education (1PE0) Component 1 topics 1-4 and Component 2 topics 1-4; questions tagged by keyword rules and a text model'
SECTIONS = [
 {'code': 'C1', 'title': 'Component 1: Fitness and body systems', 'components': ['01'], 'topics': [
  {'code': '1', 'title': 'Topic 1: Applied anatomy and physiology', 'points': [
   ('1A', 'The skeletal system: bones, joints and movement', r'bone|skelet|joint|ball and socket|hinge|pivot|condyloid|saddle|gliding|cartilage|ligament|tendon|synovial|flexion|extension|abduction|adduction|rotation|circumduction|dorsi|plantar|vertebra|femur|humerus|scapula|patella|tibia|radius|ulna'),
   ('1B', 'The muscular system and antagonistic pairs', r'muscle|muscular|antagonist|agonist|biceps|triceps|quadriceps|hamstring|gastrocnemius|deltoid|pectoral|latissimus|trapezius|gluteus|abdominal|hip flexor|rotator cuff|fast twitch|slow twitch|fibre type|tibialis|isometric|isotonic|concentric|eccentric'),
   ('1C', 'The cardiovascular and respiratory systems', r'heart|cardiac|stroke volume|heart rate|blood|vein|artery|arteries|capillar|vascular|vasoconstrict|vasodilat|vascular shunt|lung|breath|alveol|gaseous exchange|tidal volume|vital capacity|respirat|oxygen|carbon dioxide|haemoglobin|red blood|diaphragm|intercostal|plasma|platelet'),
   ('1D', 'Energy systems and the effects of exercise', r'aerobic|anaerobic|energy (source|system)|lactic|lactate|oxygen debt|epoc|carbohydrate.{0,20}fuel|fat.{0,20}fuel|short-?term effect|long-?term effect|immediate effect|recovery|fatigue|doms|cool down|hypertrophy|bradycardia')]},
  {'code': '2', 'title': 'Topic 2: Movement analysis', 'points': [
   ('2A', 'Lever systems, planes and axes of movement', r'lever|fulcrum|effort|load|mechanical advantage|first class|second class|third class|plane|axis|axes|sagittal|frontal|transverse|longitudinal')]},
  {'code': '3', 'title': 'Topic 3: Physical training', 'points': [
   ('3A', 'Health, fitness, components of fitness and fitness testing', r'component of fitness|components of fitness|agility|balance|coordination|power|reaction time|speed|cardiovascular fitness|muscular endurance|muscular strength|flexibility|body composition|fitness test|cooper|sit and reach|grip dynamometer|illinois|vertical jump|30m sprint|ruler drop|stork|harvard|one minute|press-?up|sit-?up|norm|validity|reliab'),
   ('3B', 'Principles and methods of training', r'principle|progressive overload|specificity|individual needs|fitt|reversibility|thresholds? of training|target zone|training zone|karvonen|interval|continuous|fartlek|circuit|weight training|plyometric|static stretching|altitude|seasonal|pre-?season|peak|training method|one rep|1rm|training session|training programme|heart rate zone'),
   ('3C', 'Injury prevention, warm-up and performance-enhancing drugs', r'injur|warm.?up|cool.?down|fracture|sprain|strain|concussion|dislocat|rice|tennis elbow|risk|protective|ped\b|peds\b|drug|steroid|stimulant|beta blocker|diuretic|blood doping|epo|narcotic|peptide|hormone')]},
  {'code': '4', 'title': 'Topic 4: Use of data', 'points': [
   ('4A', 'Use of data (Component 1)', r'data|graph|table|chart|qualitative|quantitative|mean|mode|median|trend|analys')]}]},
 {'code': 'C2', 'title': 'Component 2: Health and performance', 'components': ['02'], 'topics': [
  {'code': '1', 'title': 'Topic 1: Health, fitness and well-being', 'points': [
   ('5A', 'Physical, emotional and social health and lifestyle choices', r'physical health|emotional health|mental health|social health|well-?being|lifestyle|sedentary|obes|overweight|smok|alcohol|sleep|stress|work.?life|somatotype|ectomorph|endomorph|mesomorph|diabet|cholesterol|heart disease|life expectancy'),
   ('5B', 'Diet, nutrition and energy balance', r'diet|nutri|carbohydrate|protein|fat|fibre|vitamin|mineral|water|hydrat|dehydrat|energy balance|calori|carbo-?load|balanced diet|macro|micro')]},
  {'code': '2', 'title': 'Topic 2: Sport psychology', 'points': [
   ('6A', 'Classification of skills, guidance, feedback and goal setting', r'skill|classification|open|closed|basic|complex|low organisation|high organisation|self-?paced|externally paced|gross|fine|guidance|visual|verbal|manual|mechanical|feedback|knowledge of (results|performance)|intrinsic|extrinsic|goal|smart|target|motivation|arousal|inverted u|mental rehearsal|imagery|visualisation|selective attention|positive self-?talk|aggression|introvert|extrovert|personality|mental preparation')]},
  {'code': '3', 'title': 'Topic 3: Socio-cultural influences', 'points': [
   ('7A', 'Participation, commercialisation, sportsmanship and deviance', r'participat|engagement|gender|ethnic|religion|culture|age|disabilit|family|peer|role model|socio|commerciali|sponsor|media|television|golden triangle|sportsmanship|gamesmanship|deviance|cheat|violen|hooligan|spectator|technology|tmo|var\b|hawk-?eye|funding|elite|professional|amateur')]},
  {'code': '4', 'title': 'Topic 4: Use of data', 'points': [
   ('8A', 'Use of data (Component 2)', r'data|graph|table|chart|qualitative|quantitative|mean|mode|median|trend|analys')]}]}]
