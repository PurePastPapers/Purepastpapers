import re as _re
SUBJECT = 'EDUQAS_GCSE_HIST_C100QS'; STEM = 'EDUQAS_C100QS'
SOURCE_NOTE = 'Eduqas GCSE History (C100QS) key issues within each option; thematic studies question 6 is the historic site; other questions tagged by keyword rules (names, events and dates) and a text model within the option'

def opt(code, title, pts):
    return {'code': code, 'title': title, 'components': [code], 'topics': [{'code': code, 'title': title, 'points': pts}]}

SECTIONS = [
 opt('1A', 'Conflict and Upheaval: England, 1337-1381', [
  ('K1', 'Edward III and the Hundred Years War', r'edward iii|hundred years|cr[eé]cy|poitiers|black prince|sluys|calais|longbow|france|french|chevauch|war'),
  ('K2', 'The Black Death and its impact', r'black death|plague|pestilence|1348|1349|flagellant|labour shortage|statute of labourers|ordinance of labourers|wages'),
  ('K3', 'The Peasants\' Revolt of 1381', r'peasants.? revolt|1381|wat tyler|john ball|poll tax|smithfield|richard ii|mile end|rebel'),
  ('K4', 'Church, religion and society', r'church|wycliffe|lollard|pope|priest|monaster|religio|society|villein|serf|manor|feudal')]),
 opt('1B', 'The Elizabethan Age, 1558-1603', [
  ('K1', 'Elizabethan government, the court and marriage', r'government|parliament|privy council|cecil|walsingham|court|progress|marriage|succession|image|portrait|propaganda|monopol|essex'),
  ('K2', 'Lifestyles of the rich and poor; poverty and the Poor Law', r'poor|poverty|vagabond|vagrant|beggar|poor law|1601|1572|rich|gentry|house|houses|fashion|lifestyle|wealthy|hardwick'),
  ('K3', 'Popular entertainment and the theatre', r'entertainment|theatre|globe|playhouse|shakespeare|cock-?fight|bear-?bait|bull-?bait|sport|pastime|music|dance|football'),
  ('K4', 'The religious settlement and the Puritan challenge', r'religio|settlement|middle way|puritan|act of supremacy|act of uniformity|recusan|church|bishop'),
  ('K5', 'The Catholic threat and Mary, Queen of Scots', r'catholic|mary,? queen of scots|plot|ridolfi|throckmorton|babington|northern (earls|rising|rebellion)|northumberland|westmorland|jesuit|seminary|excommunicat|execution of mary'),
  ('K6', 'The Spanish Armada and war with Spain', r'armada|spain|spanish|philip|drake|fireship|gravelines|medina sidonia|1588|privateer|netherlands')]),
 opt('1C', 'Empire, Reform and War: Britain, 1890-1918', [
  ('K1', 'Poverty and the Liberal reforms', r'poverty|booth|rowntree|liberal|reform|old age pension|national insurance|school meals|medical inspection|labour exchange|lloyd george|people.s budget|welfare|children'),
  ('K2', 'The British Empire and the Boer War', r'empire|imperial|boer|jubilee|colon|africa|india|recruits|kitchener.{0,20}boer'),
  ('K3', 'Votes for women', r'suffrag|women.s (vote|suffrage)|pankhurst|wspu|nuwss|fawcett|vote|davison|force.?feed|cat and mouse|militan'),
  ('K4', 'The impact of the First World War on Britain', r'first world war|great war|1914|1915|1916|1917|1918|dora|recruit|conscription|propaganda|ration|munition|women.{0,20}work|home front|zeppelin|conscientious|pals')]),
 opt('1D', 'Austerity, Affluence and Discontent: Britain, 1951-1979', [
  ('K1', 'Austerity, recovery and the affluent society', r'austerity|ration|affluen|never had it so good|macmillan|consumer|television|car ownership|standard of living|prosperity|1950s|housing|new town|festival of britain|coronation'),
  ('K2', 'Immigration and race relations', r'immigra|windrush|commonwealth|race relations|notting hill|powell|rivers of blood|racism|caribbean|asian|kenyan|ugandan'),
  ('K3', 'Youth culture and the 1960s', r'youth|teenager|teddy boy|mods|rockers|beatles|rolling stones|swinging|1960s|sixties|permissive|fashion|music|pop|skinhead|punk'),
  ('K4', 'Discontent in the 1970s', r'1970s|strike|three-?day week|winter of discontent|trade union|miners|inflation|heath|callaghan|wilson|northern ireland|troubles|ira|discontent|unemploy')]),
 opt('1E', 'The Crusades, c.1095-1149', [
  ('K1', 'Causes of the First Crusade', r'urban ii|clermont|alexius|byzantin|seljuk|manzikert|pilgrim|indulgence|cause|motive|reasons? (for|why)'),
  ('K2', "The People's Crusade and the First Crusade", r'people.s crusade|peter the hermit|first crusade|nicaea|dorylaeum|antioch|jerusalem|1099|godfrey|bohemond|raymond|siege|massacre'),
  ('K3', 'The crusader states and military orders', r'crusader state|outremer|edessa|tripoli|kingdom of jerusalem|templar|hospitaller|military order|castle|krak|baldwin|settle'),
  ('K4', 'The Second Crusade and the Muslim response', r'second crusade|1144|1145|1147|1148|bernard|clairvaux|damascus|louis vii|conrad|zengi|nur ad-?din|jihad|muslim|saladin')]),
 opt('1F', 'The Voyages of Discovery and Conquest of the Americas, 1492-1522', [
  ('K1', 'Reasons for and technology of exploration', r'reason|motive|technolog|caravel|carrack|astrolabe|compass|quadrant|map|navigat|spice|trade|gold|god|glory|henry the navigator|ship'),
  ('K2', 'The voyages of Columbus and other explorers', r'columbus|1492|santa maria|hispaniola|tordesillas|vasco da gama|cabot|vespucci|isabella|ferdinand|voyage'),
  ('K3', 'The Spanish conquest of the Aztecs', r'cort[eé]s|montezuma|moctezuma|aztec|tenochtitlan|noche triste|malinche|conquest|conquistador|1519|1520|1521'),
  ('K4', 'Magellan and the circumnavigation', r'magellan|circumnavigat|el?cano|pacific|strait|philippines|1522|victoria'),
  ('K5', 'Impact on the native peoples', r'native|indigenous|ta[ií]no|encomienda|smallpox|disease|slave|las casas|treatment|impact|missionar|convert')]),
 opt('1G', 'Germany in Transition, 1919-1939', [
  ('K1', 'The Weimar Republic: problems and recovery', r'weimar|versailles|spartac|kapp|hyperinflation|ruhr|stresemann|dawes|young plan|locarno|golden age|article 48|1919|192\d'),
  ('K2', 'The rise of the Nazis and Hitler in power', r'munich putsch|mein kampf|depression|unemployment|hindenburg|chancellor|reichstag fire|enabling act|night of the long knives|1933|1934|rise|election'),
  ('K3', 'Nazi control: terror and propaganda', r'gestapo|\bss\b|propaganda|goebbels|censorship|rally|radio|church|concentration camp|opposition|control|police state|terror'),
  ('K4', 'Life in Nazi Germany: women, youth, work', r'women|hitler youth|bdm|youth|education|school|employment|unemploy|strength through joy|kdf|rad\b|autobahn|living standards|family|children'),
  ('K5', 'Persecution of minorities', r'jew|kristallnacht|nuremberg law|persecut|boycott|minorit|gypsies|roma|disabled|anti-?semit|eugenic')]),
 opt('1H', 'The USA: A Nation of Contrasts, 1910-1929', [
  ('K1', 'Immigration and the Red Scare', r'immigra|quota|open door|literacy test|sacco|vanzetti|red scare|palmer|ellis island|melting pot'),
  ('K2', 'Racial tension and the Ku Klux Klan', r'ku klux|kkk|klan|jim crow|lynch|black american|african american|great migration|harlem|naacp|garvey|segregat'),
  ('K3', 'Prohibition and organised crime', r'prohibition|volstead|18th amendment|speakeas|bootleg|moonshine|capone|gangster|organised crime|valentine|alcohol'),
  ('K4', 'The economic boom', r'boom|mass production|ford|model t|assembly line|consumer|hire purchase|credit|advertis|stock market|shares|electric|car|republican|laissez|tariff|prosperity|farmers'),
  ('K5', 'Popular culture, women and the Roaring Twenties', r'jazz|flapper|cinema|hollywood|film|radio|dance|charleston|women|roaring|entertainment|sport|scopes|monkey trial|fundamental')]),
 opt('2A', 'The Development of the USA, 1929-2000', [
  ('K1', 'The Depression and the New Deal', r'depression|wall street|crash|1929|hoover|roosevelt|new deal|alphabet agenc|tva|hooverville|dust bowl|unemploy'),
  ('K2', 'The Second World War and post-war USA', r'second world war|pearl harbor|1941|truman|post-?war|baby boom|suburb'),
  ('K3', 'Civil rights and protest', r'civil rights|segregat|brown v|montgomery|rosa parks|martin luther king|malcolm x|black power|sit-?in|freedom rider|march on washington|voting rights|women.s (liberation|movement)|feminis|protest'),
  ('K4', 'The USA and the wider world', r'cold war|korea|vietnam|cuba|missile|nato|containment|truman doctrine|marshall|reagan|soviet|nixon|d[eé]tente|gulf war|world'),
  ('K5', 'Political and social change', r'mccarthy|watergate|kennedy|johnson|great society|clinton|carter|counterculture|hippie|youth|television|culture|politic|society')]),
 opt('2B', 'The Development of Germany, 1919-1991', [
  ('K1', 'Weimar and Nazi Germany, 1919-45', r'weimar|versailles|hyperinflation|stresemann|hitler|nazi|1933|third reich|second world war|holocaust|192\d|193\d'),
  ('K2', 'Defeat, occupation and division, 1945-49', r'1945|defeat|occupation|zone|denazif|nuremberg trial|potsdam|berlin blockade|airlift|1949|division|divided'),
  ('K3', 'East Germany (GDR)', r'east germany|gdr|stasi|ulbricht|honecker|berlin wall|1953|uprising|sed\b|communis'),
  ('K4', 'West Germany (FRG) and the economic miracle', r'west germany|frg|federal republic|adenauer|erhard|economic miracle|wirtschaftswunder|brandt|ostpolitik|guest worker|baader|eec|nato'),
  ('K5', 'Reunification, 1989-91', r'reunif|unif|1989|1990|fall of the (berlin )?wall|kohl|gorbachev|peaceful revolution|monday demonstration')]),
 opt('2C', 'The Development of the USSR, 1924-1991', [
  ('K1', "Stalin's rule", r'stalin|collectivi|five-?year plan|kulak|purge|show trial|gulag|nkvd|cult of personality|famine|1930s'),
  ('K2', 'The USSR in the Second World War', r'second world war|great patriotic|barbarossa|stalingrad|leningrad|1941|1945|nazi'),
  ('K3', 'Khrushchev and de-Stalinisation', r'khrushchev|de-?stalin|secret speech|virgin lands|hungar|1956|cuba|sputnik|gagarin|space'),
  ('K4', 'Brezhnev and stagnation', r'brezhnev|stagnation|prague|czech|afghanistan|dissident|d[eé]tente|1968|197\d'),
  ('K5', 'Gorbachev and the collapse of the USSR', r'gorbachev|glasnost|perestroika|chernobyl|1991|collapse|yeltsin|coup|end of the ussr')]),
 opt('2D', 'The Development of the UK, 1919-1990', [
  ('K1', 'Interwar Britain: depression and the General Strike', r'general strike|1926|depression|unemploy|jarrow|means test|1920s|1930s|interwar|appeasement'),
  ('K2', 'Britain in the Second World War', r'second world war|blitz|evacuat|dunkirk|churchill|battle of britain|home front|ration|1939|1940|1945'),
  ('K3', 'The welfare state', r'welfare|beveridge|nhs|national health|attlee|labour government|nationalis|housing|education act|1948'),
  ('K4', 'Britain and the wider world', r'empire|decoloni|india|suez|eec|europe|falklands|commonwealth|nato|nuclear|cold war'),
  ('K5', 'Social change and Thatcher\'s Britain', r'thatcher|privatis|miners.? strike|1984|immigra|race|youth|1960s|women|social change|permissive|television')]),
 opt('2E', 'Changes in Crime and Punishment in Britain, c.500 to the present day', [
  ('K1', 'Causes and types of crime', r'cause|types? of crime|heresy|witch|vagabond|vagran|smuggl|poach|highway|treason|car crime|cyber|terroris|crime (in|during)|nature of crime'),
  ('K2', 'Enforcing law and order and combating crime', r'law and order|enforc|combat|polic|tithing|hue and cry|watchm|constable|bow street|thief-?taker|peel|metropolitan|detective|forensic|neighbourhood watch'),
  ('K3', 'Methods of punishment', r'punish|ordeal|stocks|pillory|execution|hang|bloody code|transportation|prison|gaol|pentonville|fry|howard|death penalty|capital punishment|borstal|probation|community'),
  ('K4', 'Attitudes to crime and punishment', r'attitude|changing views|reform|rehabilit|deterr|retribution'),
  ('HE', 'Historic site study (question 6: e.g. East End, Eyam, Blitz, Blackpool)', r'east end|whitechapel|ripper')]),
 opt('2F', 'Changes in Health and Medicine in Britain, c.500 to the present day', [
  ('K1', 'Causes of illness and disease', r'cause|four humours|humour|miasma|germ theory|pasteur|koch|god|astrolog|bacteria|disease (was|is) caused'),
  ('K2', 'Medical knowledge and treatment', r'treatment|medical knowledge|surgery|anaesthe|antiseptic|lister|simpson|vesalius|harvey|penicillin|fleming|antibiotic|herbal|remed|bleeding|transplant|x-?ray'),
  ('K3', 'Public health and prevention of disease', r'public health|prevent|black death|cholera|snow|public health act|vaccin|jenner|smallpox|sanitation|sewer|chadwick|clean air|welfare'),
  ('K4', 'Hospitals and care', r'hospital|nurs|nightingale|nhs|national health|care|doctor|physician|monaster|almshouse'),
  ('HE', 'Historic site study (question 6: e.g. East End, Eyam, Blitz, Blackpool)', r'eyam|great plague|1665')]),
 opt('2G', 'The Development of Warfare in Britain, c.500 to the present day', [
  ('K1', 'Causes of war and the nature of warfare', r'cause|nature of warfare|battle|tactic|cavalry|knight|castle|siege|trench|blitzkrieg|naval|navy|ship|air|aircraft|nuclear'),
  ('K2', 'Weapons and technology', r'weapon|technolog|longbow|sword|gunpowder|cannon|musket|rifle|machine gun|tank|bomb|missile|drone'),
  ('K3', 'Recruitment and training of troops', r'recruit|training|conscript|volunteer|militia|fyrd|army|soldier|professional|new model|regiment'),
  ('K4', 'Impact of war on civilians', r'civilian|home front|evacuat|ration|propaganda|refugee|impact of war|women'),
  ('HE', 'Historic site study (question 6: e.g. East End, Eyam, Blitz, Blackpool)', r'bombing of london|blitz|london')]),
 opt('2H', 'Changes in Entertainment and Leisure in Britain, c.500 to the present day', [
  ('K1', 'Sport and pastimes', r'sport|football|cricket|blood sport|cock-?fight|bear-?bait|hunting|tournament|joust|olympic|pastime|games'),
  ('K2', 'Theatre, music and popular entertainment', r'theatre|music|music hall|cinema|film|radio|television|tv|stage|screen|entertainment|dance|concert|minstrel|pop'),
  ('K3', 'Holidays and tourism', r'holiday|seaside|resort|tourism|package|butlin|railway|travel|spa|bank holiday'),
  ('K4', 'Leisure time and how it has changed', r'leisure|free time|working hours|technolog|internet|computer|gaming|change'),
  ('HE', 'Historic site study (question 6: e.g. East End, Eyam, Blitz, Blackpool)', r'blackpool')]),
]
_THEM = {'2E', '2F', '2G', '2H'}
FIXED_BASIS = 'thematic studies question 6 is the historic site'
def FIXED(q):
    c = q.get('component')
    if c in _THEM and str(q.get('question_number')) == '6':
        return f'{c}_HE'
    return None
