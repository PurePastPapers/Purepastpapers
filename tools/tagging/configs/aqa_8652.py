from _mflgcse import gcse
SUBJECT = 'AQA_GCSE_FREN_8652'; STEM = 'AQA_8652'
SOURCE_NOTE = 'AQA GCSE French 8652 themes; questions tagged by keyword rules (on OCR text of question images) and a text model'
SECTIONS = gcse([
 ('I1', 'Me, my family and friends; relationships, marriage', r'famille|ami|frère|sœur|soeur|parent|mari|relation|family|friend|brother|sister|marriage'),
 ('I2', 'Technology in everyday life', r'portable|internet|réseau|ordinateur|technolog|phone|online|social media|computer'),
 ('I3', 'Free-time activities: music, cinema, TV, food, sport', r'musique|film|cinéma|télé|sport|manger|nourriture|restaurant|loisir|music|television|tv|food|eat|hobby|free time'),
 ('I4', 'Customs and festivals', r'fête|noël|festival|tradition|célébr|christmas|celebrat|custom'),
 ('L1', 'Home, town, neighbourhood and region', r'maison|ville|quartier|région|habite|home|town|house|live|area|village'),
 ('L2', 'Social issues: charity, healthy living', r'santé|bénévol|charit|sans-abri|fumer|healthy|health|volunteer|homeless|smok|diet'),
 ('L3', 'Global issues: environment, poverty', r'environnement|pollution|recycl|pauvreté|planète|climat|environment|poverty|planet|climate|global'),
 ('L4', 'Travel and tourism', r'vacances|voyage|hôtel|tourisme|plage|holiday|travel|hotel|tourism|beach|trip'),
 ('S1', 'My studies and life at school/college', r'école|collège|lycée|matière|prof|uniforme|school|subject|teacher|uniform|lesson|exam'),
 ('S2', 'Education post-16, jobs, career choices and ambitions', r'travail|métier|emploi|université|avenir|job|work|career|university|future|apprentice')],
 r'tradui|translate|into english|into french|en anglais|en français')
