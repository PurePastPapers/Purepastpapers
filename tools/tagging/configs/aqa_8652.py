from _mflgcse import gcse
SUBJECT = 'AQA_GCSE_FREN_8652'
STEM = 'AQA_8652'
SOURCE_NOTE = 'AQA GCSE French (8652, first exams 2026) themes and topics. Specimens reviewed against the printed exercises.'
SECTIONS = gcse({
    'I1': r'famille|ami|frère|sœur|soeur|parent|mari|relation|family|friend|brother|sister|marriage',
    'I2': r'portable|internet|réseau|ordinateur|technolog|phone|online|social media|computer',
    'I3': r'musique|film|cinéma|télé|sport|manger|nourriture|restaurant|loisir|music|television|tv|food|eat|hobby|free time',
    'I4': r'fête|noël|festival|tradition|célébr|christmas|celebrat|custom',
    'L1': r'maison|ville|quartier|région|habite|home|town|house|live|area|village',
    'L2': r'santé|bénévol|charit|sans-abri|fumer|healthy|health|volunteer|homeless|smok|diet',
    'L3': r'environnement|pollution|recycl|pauvreté|planète|climat|environment|poverty|planet|climate|global',
    'L4': r'vacances|voyage|hôtel|tourisme|plage|holiday|travel|hotel|tourism|beach|trip',
    'S1': r'école|collège|lycée|matière|prof|uniforme|school|subject|teacher|uniform|lesson|exam',
    'S2': r'travail|métier|emploi|université|avenir|job|work|career|university|future|apprentice',
    'I5': r'célébrit|vedette|prominent|berühmt|celebrity|famous|influencer',
}, r'tradui|translate|into english|into french|en anglais|en français')
