import re as _re
from _pearson_written import HISTORY_SKILLS, reviewed_point
SUBJECT = 'EDX_GCSE_HIST_1HI0'; STEM = 'EDX_1HI0'
SOURCE_NOTE = 'Pearson Edexcel GCSE History (1HI0) key topics within each option (Papers 1-3); Paper 1 questions 1-2 are the historic environment; other questions tagged by keyword rules (names, events and dates) and a text model within the option'

def opt(code, title, comps, kts):
    return {'code': code, 'title': title, 'components': comps,
            'topics': [{'code': code, 'title': title, 'points': kts}]}

P2 = ['20', '21', '22', '23', '24', '25', '26', '27', '28', '29']
SECTIONS = [
 opt('10', 'Crime and punishment in Britain, c1000-present, and Whitechapel, c1870-c1900', ['10'], [
  ('KT1', 'c1000-c1500: Crime and punishment in medieval England', r'c1000|c1500|medieval|anglo-saxon|saxon|norman|wergild|tithing|hue and cry|ordeal|church court|sanctuary|benefit of the clergy|forest law|murdrum|outlaw|frankpledge|king.s peace|1066|1100|12\d\d|13\d\d|14\d\d'),
  ('KT2', 'c1500-c1700: Crime and punishment in early modern England', r'c1500|c1700|heresy|heretic|treason|vagabond|vagrant|witch|hopkins|gunpowder plot|town watch|1500|15\d\d|16\d\d|tudor|stuart|elizabeth|henry viii'),
  ('KT3', 'c1700-c1900: Crime and punishment in the 18th and 19th centuries', r'c1700|c1900|bloody code|highway|smuggl|poach|transportation|pentonville|separate system|silent system|elizabeth fry|john howard|robert peel|peel|metropolitan police|bow street|fielding|tolpuddle|17\d\d|18\d\d|hanging|public execution'),
  ('KT4', 'c1900-present: Crime and punishment in modern Britain', r'c1900.{0,5}present|present day|20th|twentieth|car crime|driving|computer|cyber|terroris|hate crime|people smuggl|death penalty|abolition|derek bentley|timothy evans|ruth ellis|conscientious objector|borstal|open prison|probation|community service|youth offend|19\d\d|20\d\d|cid|neighbourhood watch|forensic|dna|domestic'),
  ('HE', 'Whitechapel, c1870-c1900: crime, policing and the inner city', r'whitechapel|ripper|h division|peabody|workhouse|lodging house|rookeries|anarchist|bertillon|east end|1888|vigilance committee|leman street|policing in whitechapel')]),
 opt('11', 'Medicine in Britain, c1250-present, and the British sector of the Western Front, 1914-18', ['11'], [
  ('KT1', 'c1250-c1500: Medicine in medieval England', r'c1250|c1500|medieval|humour|galen|hippocrates|miasma|black death|1348|barber|apothecar|astrolog|urine|bleeding|leech|monaster|hospital.{0,20}church|zodiac'),
  ('KT2', 'c1500-c1700: The Medical Renaissance in England', r'c1500|c1700|vesalius|harvey|circulation|sydenham|great plague|1665|printing press|royal society|renaissance|16\d\d|15\d\d'),
  ('KT3', 'c1700-c1900: Medicine in 18th- and 19th-century Britain', r'c1700|c1900|jenner|vaccin|smallpox|germ theory|pasteur|koch|nightingale|simpson|chloroform|anaesthe|antiseptic|lister|cholera|john snow|public health act|great stink|chadwick|17\d\d|18\d\d'),
  ('KT4', 'c1900-present: Medicine in modern Britain', r'c1900.{0,5}present|present day|penicillin|fleming|florey|chain|nhs|national health|dna|lung cancer|smoking|lloyd george|liberal reform|ct scan|mri|chemotherapy|clean air|transplant|antibiotic|magic bullet|ehrlich|salvarsan|19[4-9]\d|20\d\d'),
  ('HE', 'The British sector of the Western Front, 1914-18: injuries, treatment and the trenches', r'western front|trench|ypres|somme|arras|cambrai|thomas splint|ramc|fany|casualty clearing|dressing station|base hospital|regimental aid|gas attack|shell shock|trench foot|x-ray|blood transfusion|brodie|1914|1915|1916|1917|1918')]),
 opt('12', 'Warfare and British society, c1250-present, and London and the Second World War, 1939-45', ['12'], [
  ('KT1', 'c1250-c1500: Medieval warfare and English society', r'c1250|c1500|medieval|longbow|falkirk|agincourt|cr[eé]cy|knight|feudal|cannon|gunpowder|archer|1298|1346|1415|13\d\d|14\d\d'),
  ('KT2', 'c1500-c1700: Warfare and English society in the early modern period', r'c1500|c1700|naseby|civil war|new model army|musket|pike|cavalry|cromwell|parliamentarian|royalist|1645|16\d\d|15\d\d'),
  ('KT3', 'c1700-c1900: Warfare and British society in the 18th and 19th centuries', r'c1700|c1900|waterloo|wellington|balaclava|crimea|cardwell|rifle|napoleon|telegraph|russell|fenton|press gang|1815|1854|17\d\d|18\d\d'),
  ('KT4', 'c1900-present: Warfare and British society in modern times', r'c1900.{0,5}present|present day|first world war|second world war|conscription|dora|home front|nuclear|drone|iraq|afghanistan|gulf war|desert storm|propaganda|19\d\d|20\d\d|recruitment'),
  ('HE', 'London and the Second World War, 1939-45', r'london|blitz|evacuat|underground|shelter|anderson|morrison|v1|v2|arp|bethnal green|balham|war rooms|1940|1941|1944')]),
 opt('13', 'Migrants in Britain, c800-present, and Notting Hill, c1948-c1970', ['13'], [
  ('KT1', 'c800-c1500: Migration in medieval England', r'c800|c1500|viking|danelaw|york|norman|jew|flemish|lombard|weaver|medieval|1066|1290|9\d\d|1[0-4]\d\d'),
  ('KT2', 'c1500-c1700: Migration in early modern England', r'c1500|c1700|huguenot|african|blackamoor|romani|gypsies|palatine|east india|walloon|strangers|15\d\d|16\d\d'),
  ('KT3', 'c1700-c1900: Migration in 18th- and 19th-century Britain', r'c1700|c1900|irish|liverpool|ayah|lascar|german|italian|slave|abolition|empire|17\d\d|18\d\d|eastern european|pogrom'),
  ('KT4', 'c1900-present: Migration in modern Britain', r'c1900.{0,5}present|present day|windrush|commonwealth|kenya|uganda|bangladesh|pakistan|india|european union|polish|race relations|immigrants act|powell|rivers of blood|19\d\d|20\d\d'),
  ('HE', 'Notting Hill, c1948-c1970', r'notting hill|carnival|rachman|kelso cochrane|1958 riot|mangrove|claudia jones|crichlow|caribbean')]),
 opt('P1', "Spain and the 'New World', c1490-c1555", ['P1'] + P2, [
  ('KT1', 'Spain reaching the New World, c1490-c1512', r'columbus|isabella|ferdinand|tordesillas|hispaniola|caribbean|1492|1494|1496|149\d|150\d|151[0-2]|santa maria|granada|taino'),
  ('KT2', 'The conquistadors, 1513-c1528', r'cort[eé]s|montezuma|moctezuma|aztec|tenochtitlan|cuba|vel[aá]zquez|balboa|conquistador|151[3-9]|152\d|mexico|noche triste'),
  ('KT3', 'The Spanish Empire, c1528-c1555', r'pizarro|inca|atahualpa|peru|new laws|encomienda|las casas|potos[ií]|silver|council of the indies|viceroy|153\d|154\d|155\d|cuzco')]),
 opt('P2', 'British America, 1713-83: empire and revolution', ['P2'] + P2, [
  ('KT1', 'Britain and the American colonies, 1713-63', r'utrecht|seven years|french and indian|navigation act|triangular|slave|tobacco|plantation|17[1-5]\d|176[0-3]|quebec|wolfe|colonial assembl'),
  ('KT2', 'The growing tensions in America, 1763-74', r'stamp act|townshend|boston massacre|tea party|intolerable|coercive|proclamation|sugar act|sons of liberty|176[3-9]|177[0-4]|quartering|declaratory'),
  ('KT3', 'The War of Independence, 1775-83', r'lexington|concord|bunker hill|declaration of independence|saratoga|yorktown|treaty of paris|continental (army|congress)|washington|177[5-9]|178\d|loyalist|valley forge')]),
 opt('P3', 'The American West, c1835-c1895', ['P3'] + P2, [
  ('KT1', 'The early settlement of the West, c1835-c1862', r'oregon|mormon|gold rush|1849|1851|fort laramie treaty \(1851\)|indian appropriations|donner|permanent indian frontier|183\d|184\d|185\d|186[0-2]|pioneer|wagon train|salt lake'),
  ('KT2', 'Development of the Plains, c1862-c1876', r'homestead|railroad|cattle|abilene|cowboy|little crow|sand creek|red cloud|fort laramie treaty \(1868\)|bozeman|186[2-9]|187[0-6]|long drive|goodnight|mccoy|cow town|chisholm'),
  ('KT3', 'Conflicts and conquest, c1876-c1895', r'little big ?horn|wounded knee|dawes|reservation|johnson county|wyatt earp|billy the kid|buffalo|exoduster|oklahoma|land rush|187[6-9]|188\d|189\d|ghost dance|sitting bull|crazy horse|custer')]),
 opt('P4', 'Superpower relations and the Cold War, 1941-91', ['P4'] + P2, [
  ('KT1', 'The origins of the Cold War, 1941-58', r'tehran|yalta|potsdam|long telegram|novikov|truman doctrine|marshall|berlin blockade|airlift|nato|warsaw pact|hungar|nagy|arms race|cominform|comecon|194\d|195[0-8]|iron curtain'),
  ('KT2', 'Cold War crises, 1958-70', r'berlin wall|berlin crisis|khrushchev.s ultimatum|cuban missile|bay of pigs|prague spring|dub[cč]ek|brezhnev doctrine|hotline|test ban|1958|1959|196\d|1970|castro|refugee'),
  ('KT3', 'The end of the Cold War, 1970-91', r'd[eé]tente|salt|helsinki|afghanistan|reagan|second cold war|sdi|star wars|gorbachev|inf treaty|fall of the berlin wall|collapse of the soviet|olympic|197\d|198\d|1991|carter doctrine|solidarity')]),
 opt('P5', 'Conflict in the Middle East, 1945-95', ['P5'] + P2, [
  ('KT1', 'The birth of the state of Israel, 1945-63', r'mandate|partition|1948|creation of israel|suez|nasser|deir yassin|king david hotel|irgun|haganah|194\d|195\d|196[0-3]|arab-israeli war|refugee'),
  ('KT2', 'The escalating conflict, 1964-79', r'plo|six day|1967|yom kippur|1973|black september|munich|camp david|sadat|begin|arafat|fatah|resolution 242|196[4-9]|197\d|occupied territor|hijack'),
  ('KT3', 'Attempts to find a peaceful solution, 1979-95', r'lebanon|1982|intifada|oslo|madrid|rabin|sabra|shatila|hamas|peres|1979|198\d|199\d|gulf war')]),
 opt('B1', 'Anglo-Saxon and Norman England, c1060-88', ['B1'] + P2, [
  ('KT1', 'Anglo-Saxon England and the Norman Conquest, 1060-66', r'anglo-saxon|edward the confessor|godwin|earl|harold|tostig|hardrada|stamford bridge|hastings|witan|fulford|fyrd|burh|shire|thegn|1066|106\d|monarch'),
  ('KT2', 'William I in power: securing the kingdom, 1066-87', r'edgar|aethling|harrying|harrying of the north|rebellion|revolt|hereward|ely|revolt of the earls|1075|castle|berkhamsted|motte|submission|1068|1069|107\d'),
  ('KT3', 'Norman England, 1066-88', r'feudal|tenants?-in-chief|knight|church|lanfranc|domesday|forest|murdrum|odo|robert curthose|william rufus|sheriff|norman government|108\d|norman')]),
 opt('B2', 'The reigns of King Richard I and King John, 1189-1216', ['B2'] + P2, [
  ('KT1', 'Life and government in England, 1189-1216', r'feudal|coronation|justiciar|chancellor|longchamp|tax|scutage|jews|york|hubert walter|exchequer|sheriff|forest|towns|charter'),
  ('KT2', 'Involvement overseas, 1190-1204', r'crusade|acre|saladin|arsuf|jaffa|captur|ransom|ch[aâ]teau gaillard|normandy|arthur|philip|119\d|120[0-4]|aquitaine'),
  ('KT3', "King John's downfall, 1205-16", r'magna carta|innocent|interdict|excommunicat|langton|baron|bouvines|runnymede|first barons|louis|120[5-9]|121\d')]),
 opt('B3', 'Henry VIII and his ministers, 1509-40', ['B3'] + P2, [
  ('KT1', 'Henry VIII and Wolsey, 1509-29', r'wolsey|field of (the )?cloth of gold|amicable grant|eltham|treaty of london|star chamber|cardinal|legate|15[01]\d|152\d|1509'),
  ('KT2', 'Henry VIII and Cromwell, 1529-40', r'cromwell|annulment|catherine of aragon|anne boleyn|supremacy|break with rome|jane seymour|anne of cleves|succession|treason|great matter|cranmer|1529|153\d|1540'),
  ('KT3', 'The Reformation and its impact, 1529-40', r'dissolution|monaster|pilgrimage of grace|valor ecclesiasticus|english bible|tyndale|protestant|lincolnshire rising|aske|reformation|ten articles|abbey')]),
 opt('B4', 'Early Elizabethan England, 1558-88', ['B4'] + P2, [
  ('KT1', 'Queen, government and religion, 1558-69', r'religious settlement|uniformity|supremacy|puritan|catholic|mary,? queen of scots|legitimacy|privy council|cecil|marriage|parliament|gentry|crucifix|vestment|1558|1559|156\d'),
  ('KT2', 'Challenges to Elizabeth at home and abroad, 1569-88', r'revolt of the northern earls|northern rebellion|ridolfi|throckmorton|babington|execution of mary|armada|drake|netherlands|leicester|nonsuch|papal bull|excommunicat|1569|157\d|158\d|walsingham|spain'),
  ('KT3', 'Elizabethan society in the Age of Exploration, 1558-88', r'education|school|leisure|sport|theatre|poor|vagabond|poverty|poor law|explor|circumnavigat|raleigh|virginia|roanoke|hawkins|voyage|ship|navigation')]),
 opt('30', 'Russia and the Soviet Union, 1917-41', ['30'], [
  ('KT1', 'The Revolutions of 1917', r'february revolution|abdicat|provisional government|kornilov|april theses|october revolution|petrograd soviet|1917|kerensky|dual power|july days'),
  ('KT2', 'The Bolsheviks in power, 1917-24', r'civil war|constituent assembly|brest-litovsk|war communism|nep|new economic policy|cheka|kronstadt|red army|trotsky|execution of the tsar|191[89]|192[0-4]|whites|greens'),
  ('KT3', "The Stalin dictatorship, 1924-41", r'power struggle|purge|show trial|kirov|gulag|nkvd|cult of personality|yezhov|1936 constitution|stalin|zinoviev|kamenev|bukharin|censorship|socialist realism'),
  ('KT4', 'Economic and social changes, 1928-41', r'collectivi|five-?year plan|kulak|magnitogorsk|stakhanov|famine|women|education|industrial|kolkhoz|living conditions|workers|192[89]|193\d')]),
 opt('31', 'Weimar and Nazi Germany, 1918-39', ['31'], [
  ('KT1', 'The Weimar Republic, 1918-29', r'versailles|spartac|kapp|hyperinflation|ruhr|stresemann|dawes|young plan|locarno|article 48|constitution|rentenmark|kellogg|league of nations|weimar|191[89]|192\d|golden age|november criminals'),
  ('KT2', "Hitler's rise to power, 1919-33", r'munich putsch|beer hall|mein kampf|\bsa\b|depression|wall street|hindenburg|papen|schleicher|nsdap|dap\b|chancellor|1923|1924|1925|193[0-3]|unemployment'),
  ('KT3', 'Nazi control and dictatorship, 1933-39', r'reichstag fire|enabling act|night of the long knives|gestapo|\bss\b|propaganda|goebbels|censorship|church|concordat|niem[oö]ller|edelweiss|swing youth|f[uü]hrer|concentration camp|rally|opposition|trade union|police state'),
  ('KT4', 'Life in Nazi Germany, 1933-39', r'women|hitler youth|league of german maidens|bdm|education|school|employment|rad\b|kdf|strength through joy|kristallnacht|nuremberg law|jew|persecution|living standards|beauty of labour|autobahn|rearmament')]),
 opt('32', "Mao's China, 1945-76", ['32'], [
  ('KT1', 'Establishing communist rule, 1945-59', r'civil war|gmd|guomindang|kuomintang|jiang jieshi|chiang|pla\b|hundred flowers|three antis|five antis|agrarian reform|land reform|1949|194[5-9]|195\d|landlord|anti-rightist'),
  ('KT2', 'The economy and the Great Leap Forward, 1949-65', r'five-?year plan|great leap|commune|famine|backyard furnace|liu shaoqi|deng|co-?operative|1958|1959|196[0-5]|industri|agricultur|soviet'),
  ('KT3', 'The Cultural Revolution, 1966-76', r'cultural revolution|red guard|little red book|gang of four|lin biao|jiang qing|down to the countryside|four olds|196[6-9]|197\d|wuhan'),
  ('KT4', "Life in Mao's China, 1949-76", r'marriage law|women|education|health|barefoot doctor|family|religion|propaganda|culture|literacy|danwei|hukou')]),
 opt('33', 'The USA, 1954-75: conflict at home and abroad', ['33'], [
  ('KT1', 'The development of the civil rights movement, 1954-60', r'1950s|brown v|little rock|montgomery|rosa parks|emmett till|ku klux|kkk|jim crow|civil rights act of 1957|segregat|195[4-9]|1960|naacp|white citizens'),
  ('KT2', 'Protest, progress and radicalism, 1960-75', r'sit-?in|freedom rider|birmingham|march on washington|civil rights act|voting rights|selma|malcolm x|black power|black panther|assassinat|mississippi|freedom summer|kerner|martin luther king|196[0-9]|nation of islam|riot'),
  ('KT3', 'US involvement in the Vietnam War, 1954-75', r'gulf of tonkin|rolling thunder|tet|my lai|vietnami[sz]ation|viet ?cong|ho chi minh|search and destroy|dien bien phu|domino|guerrilla|escalat|operation|napalm|agent orange'),
  ('KT4', 'Reactions to, and the end of, US involvement in Vietnam, 1964-75', r'anti-?war|kent state|draft|media|protest|paris peace|fall of saigon|hawks|doves|fulbright|cambodia|opposition|withdraw|television')]),
]
SECTIONS.append(HISTORY_SKILLS)
_P1 = {'10', '11', '12', '13'}
FIXED_BASIS = 'Printed task and assessment grid'
def FIXED(q):
    if point := reviewed_point(q):
        return point
    c = q.get('component')
    if c in _P1:
        m = _re.match(r'0*(\d+)', str(q.get('question_number') or ''))
        if m and int(m.group(1)) <= 2:
            return f'{c}_HE'
    return None
def ALLOW(q):
    c = q.get('component')
    if c in _P1:
        return [c]
    return None
