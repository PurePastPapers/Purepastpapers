import re as _re
SUBJECT = 'AQA_GCSE_CITIZ_8100'; STEM = 'AQA_8100'
SOURCE_NOTE = ('AQA GCSE Citizenship Studies 8100 subject content 3.2-3.5 (spec v1.1); paper sections fix the theme '
               '(Paper 1 A Active citizenship, B Politics and participation; Paper 2 A Life in modern Britain, '
               'B Rights and responsibilities), keyword rules and a text model pick the point')
_P = lambda code, title, rx: (code, title, rx)
SECTIONS = [
 {'code': 'LMB', 'title': '3.2 Life in modern Britain', 'components': None, 'topics': [
  {'code': '3.2.1', 'title': 'Principles and values that underpin British society', 'points': [
   _P('3.2.1', 'Principles and values of British society; rights, duties, equalities and freedoms', r'british values|values|principle|freedom|liberty|equalit|tolerance|rule of law|duties|duty|rights?\b|moral')]},
  {'code': '3.2.2', 'title': 'Identity', 'points': [
   _P('3.2.2a', 'The four nations of the UK and identity debates', r'england|scotland|wales|welsh|scottish|northern ireland|national identit|four nations|union\b|british(ness)?\b|independence'),
   _P('3.2.2b', 'Migration and population change in the UK', r'migra|immigra|emigra|population|asylum|refugee|census|settle|net migration|border|visa'),
   _P('3.2.2c', 'Identity, multiple identities and mutual respect in a diverse society', r'identit|divers|multicultur|mutual respect|community cohesion|ethnic|religio|faith|integrat|assimilat|discriminat|prejudice')]},
  {'code': '3.2.3', 'title': 'The media and the free press', 'points': [
   _P('3.2.3a', 'Role of the media and free press: informing, influencing, holding power to account', r'media|press|newspaper|journalis|news|broadcast|bbc|public opinion|social media|fake news|televis'),
   _P('3.2.3b', 'Press regulation, privacy and censorship', r'regulat|ipso|ofcom|leveson|censor|privacy|phone.hacking|public interest|impress|libel|injunction|super.?injunction')]},
  {'code': '3.2.4', 'title': "The UK's role in international organisations", 'points': [
   _P('3.2.4a', 'UK relationships with the UN, NATO, EU, Council of Europe, Commonwealth and WTO', r'united nations|\bun\b|security council|nato|european union|\beu\b|brexit|council of europe|commonwealth|world trade|\bwto\b|international organi|g7|g20|unicef|who\b'),
   _P('3.2.4b', 'Resolving international disputes and conflicts; NGOs and humanitarian crises', r'conflict|dispute|peace|sanction|diplomac|military|interven|humanitarian|\bngo|non.governmental|aid\b|crisis|red cross|oxfam|famine|disaster')]},
  {'code': '3.2.5', 'title': 'How citizens make their voice heard', 'points': [
   _P('3.2.5', 'Citizen participation, groups and actions to make a difference', r'campaign|pressure group|interest group|petition|lobby|protest|demonstrat|volunteer|charit|trade union|advoca|participat|boycott|make a difference|voice')]}]},
 {'code': 'RR', 'title': '3.3 Rights and responsibilities', 'components': None, 'topics': [
  {'code': '3.3.1', 'title': 'What laws a society requires and why', 'points': [
   _P('3.3.1', 'Principles of law, fairness and balancing rights and responsibilities', r'presumption of innocence|equality before|rule of law|fair|justice\b|discriminat|equal opportunit|conflict.*rights|rights and responsibilit|balanc|individual libert|freedom of speech|free speech')]},
  {'code': '3.3.2', 'title': "Citizens' rights and responsibilities within the legal system", 'points': [
   _P('3.3.2a', 'Police, judiciary, legal representatives, courts and tribunals', r'police|stop and search|arrest|judge|judiciar|magistrat|court|solicitor|barrister|legal represent|tribunal|mediation|arbitrat|ombudsman|legal aid|appeal|crown prosecution|\bcps\b'),
   _P('3.3.2b', 'Legal ages and rights at differing ages', r'\bage\b|ages\b|years? old|age of criminal|driv|marry|vote at|join the (armed )?forces|young people'),
   _P('3.3.2c', 'Civil and criminal law', r'civil (law|case|court|action)|criminal (law|case)|sue|claimant|defendant|compensation|damages|small claims|county court|consumer'),
   _P('3.3.2d', 'Legal systems within the UK', r'legal systems?|scots law|scotland|northern ireland|england and wales|procurator|not proven|sheriff')]},
  {'code': '3.3.3', 'title': 'How the law has developed and deals with crime', 'points': [
   _P('3.3.3a', "Development of citizens' rights: Magna Carta to the Human Rights Act; common law and legislation", r'magna carta|common law|statute|legislation|precedent|act of parliament|history|1215|bill of rights|representation of the people|suffrag'),
   _P('3.3.3b', 'Trade unions and employers’ associations', r'trade union|union|employer|worker|strike|tolpuddle|match girls|\bcbi\b|tuc\b|workplace'),
   _P('3.3.3c', 'Crime in the UK: types, profile, crime rates and reduction', r'crime|criminal|offence|theft|fraud|assault|arson|burglar|cyber|crime rate|reduce crime|neighbourhood watch|antisocial'),
   _P('3.3.3d', 'Punishment, sentencing and youth justice', r'punish|sentenc|prison|custod|probation|community (order|service|sentence)|fine\b|rehabilit|deterr|retribution|reoffend|youth (court|justice|offend)|young offender|restorative|aggravating|mitigating')]},
  {'code': '3.3.4', 'title': 'Universal human rights and their protection', 'points': [
   _P('3.3.4a', 'Human rights agreements: UDHR, ECHR, UNCRC, Human Rights Act', r'human rights|udhr|universal declaration|echr|european convention|rights of the child|uncrc|human rights act|european court of human rights'),
   _P('3.3.4b', 'International law in conflict situations', r'international (humanitarian )?law|geneva|rules of war|war crime|international criminal court|\bicc\b|genocide|victims of conflict|hague')]},
  {'code': '3.3.5', 'title': 'How citizens bring about change in the legal system', 'points': [
   _P('3.3.5', 'Citizens in the legal system (juror, witness, magistrate, special constable) and campaigns for legal change', r'jur(y|or|ies)|witness|special constable|police (and crime )?commissioner|volunteer|campaign|pressure group|petition|lobby|change the law|legal change|injustice')]}]},
 {'code': 'PP', 'title': '3.4 Politics and participation', 'components': None, 'topics': [
  {'code': '3.4.1', 'title': 'Where political power resides in the UK and how it is controlled', 'points': [
   _P('3.4.1a', 'Democracy and its forms; values underpinning democracy', r'democra|representative|direct democracy|referend|theocracy|dictator|autocra|republic'),
   _P('3.4.1b', 'The British constitution: institutions and how it is changing', r'constitution|uncodified|codified|sovereign|monarch|crown|separation of powers|head of state|institution')]},
  {'code': '3.4.2', 'title': 'Local and devolved government and participation', 'points': [
   _P('3.4.2a', 'Local government: structure, services and councillors', r'local (government|council|authorit|election|services)|council\b|councillor|mayor|parish|district|county council|planning'),
   _P('3.4.2b', 'Devolved and regional government; English votes for English laws', r'devol|scottish parliament|senedd|welsh (assembly|parliament)|northern ireland assembly|stormont|holyrood|english votes|evel|regional'),
   _P('3.4.2c', 'Standing for election, who can vote, voting age and turnout', r'candidate|stand(ing)? for election|deposit|selected|who can vote|right to vote|voting age|\b16\b|turnout|apath|compulsory voting|register'),
   _P('3.4.2d', 'Taxation, public spending and budgeting', r'tax|budget|public spending|spend|revenue|welfare|nhs|health|education|elderly|pension|benefit|funding|allocation|risk')]},
  {'code': '3.4.3', 'title': 'Parliament, government and elections', 'points': [
   _P('3.4.3a', 'Voting systems: First Past the Post and proportional systems', r'first past the post|fptp|voting system|proportional|additional member|single transferable|\bstv\b|supplementary vote|list system|constituenc|general election|majority|seats'),
   _P('3.4.3b', 'Political parties and their differences', r'political part|party|conservative|labour|liberal democrat|green party|snp|reform|plaid|manifesto|left.wing|right.wing|ideolog'),
   _P('3.4.3c', 'How Parliament works: Commons, Lords, MPs, scrutiny and law-making', r'parliament|house of commons|house of lords|\bmps?\b|member of parliament|scrutin|select committee|question time|\bpmqs?\b|bill\b|legislat|speaker|black rod|whip|backbench|front.?bench|opposition|debate|peers?'),
   _P('3.4.3d', 'Government: Prime Minister, cabinet, ministers and the civil service', r'prime minister|cabinet|minister|government department|civil serv|executive|coalition|secretary of state|home secretary|chancellor')]},
  {'code': '3.4.4', 'title': 'How others govern themselves', 'points': [
   _P('3.4.4', 'Participation in a democratic and a non-democratic system outside the UK', r'outside the uk|other countr|another country|non.democratic|usa|united states|congress|president|china|russia|north korea|iran|saudi|france|germany|theocracy|dictatorship')]},
  {'code': '3.4.5', 'title': 'How citizens try to bring about political change', 'points': [
   _P('3.4.5a', 'Digital democracy and social media in political engagement', r'digital|online|social media|e.petition|internet|twitter|facebook|website|engagement'),
   _P('3.4.5b', 'Citizen actions and groups that hold power to account', r'campaign|pressure group|interest group|petition|lobby|protest|demonstrat|volunteer|charit|trade union|advoca|hold.*to account|join(ing)? a (political )?party')]}]},
 {'code': 'AC', 'title': '3.5 Active citizenship', 'components': None, 'topics': [
  {'code': '3.5', 'title': 'Active citizenship', 'points': [
   _P('3.5.1', 'Citizenship action: the actions of others', r'pressure group|campaign|action of others|citizenship action'),
   _P('3.5.2', 'The investigation: taking citizenship action', r'your (investigation|action|research|campaign|issue)|primary research|secondary research|evaluat')]}]}]
_SEC = {('1', 'Section A'): ['AC'], ('1', 'Section B'): ['PP'], ('2', 'Section A'): ['LMB'], ('2', 'Section B'): ['RR']}
def ALLOW(q):
    return _SEC.get((q.get('component'), q.get('section')))
FIXED_BASIS = 'paper structure: Paper 1 Q01 is the actions of others, Q02 is the student’s own investigation'
def FIXED(q):
    if q.get('component') == '1' and q.get('section') == 'Section A':
        return {'1': 'AC_3.5.1', '2': 'AC_3.5.2'}.get(q['question_number'])
