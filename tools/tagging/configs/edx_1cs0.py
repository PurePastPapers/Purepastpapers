import re as _re
SUBJECT = 'EDX_GCSE_CITIZ_1CS0'; STEM = 'EDX_1CS0'
OLD_RX = r'^EDX_GCSE_CITIZ_1CS0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Citizenship Studies (1CS0) themes A-E; paper sections fix the theme where a section examines one theme, keywords and a text model pick the point'
SECTIONS = [
 {'code': 'A', 'title': 'Theme A: Living together in the UK', 'components': None, 'topics': [{'code': 'A', 'title': 'Living together in the UK', 'points': [
  ('A1', 'Population change, migration and identities in the UK', r'migra|immigra|population|identit|british|ethnic|census|multicultur|nation|asylum|refugee'),
  ('A2', 'Diversity, shared democratic values, rights and mutual respect', r'freedom|right|democratic values|rule of law|divers|respect|toleran|values|communit|cohesion|discriminat|equalit|prejudice|faith|religio'),
  ('A3', 'Local and regional government and services', r'local (council|government|authorit|elect)|council|mayor|councillor|local services|parish|combined authorit|devolved|council tax|budget')]}]},
 {'code': 'B', 'title': 'Theme B: Democracy at work in the UK', 'components': None, 'topics': [{'code': 'B', 'title': 'Democracy at work in the UK', 'points': [
  ('B1', 'Elections, voting systems and political parties', r'elect|vot|ballot|first past the post|fptp|proportional|referendum|turnout|candidate|constituen|manifesto|political part'),
  ('B2', 'Parliament, government and how laws are made', r'parliament|house of commons|house of lords|\bmp\b|\bmps\b|prime minister|cabinet|government|minister|bill|legislat|scrutin|select committee|opposition|whip|backbench|civil serv'),
  ('B3', 'The constitution, devolution and the monarchy', r'constitution|devolution|devolved|scottish parliament|senedd|welsh|northern ireland assembly|monarch|crown|sovereign|separation of powers|head of state'),
  ('B4', 'Public spending, taxation and the economy', r'tax|budget|public spending|spend|economy|welfare|benefit|national debt|chancellor|revenue|public services|nhs')]}]},
 {'code': 'C', 'title': 'Theme C: Law and justice', 'components': None, 'topics': [{'code': 'C', 'title': 'Law and justice', 'points': [
  ('C1', 'The rule of law, rights and responsibilities', r'rule of law|right|responsibilit|freedom|liberty|legal age|age of criminal|presumption of innocence|equality before'),
  ('C2', 'The legal system: courts, judges, juries and civil and criminal law', r'court|judge|jury|juries|magistrat|tribunal|civil law|criminal law|solicitor|barrister|appeal|legal aid|supreme court|crown court|county court|ombudsman|mediation|arbitration'),
  ('C3', 'Crime, police, punishment and youth justice', r'crime|criminal|police|punish|sentenc|prison|probation|youth (justice|offend|court)|reoffend|rehabilit|restorative|community order|offender|victim'),
  ('C4', 'Human rights and international law', r'human rights|echr|european convention|universal declaration|udhr|geneva|international law|un convention|rights of the child|international criminal')]}]},
 {'code': 'D', 'title': 'Theme D: Power and influence', 'components': None, 'topics': [{'code': 'D', 'title': 'Power and influence', 'points': [
  ('D1', 'Citizen participation, campaigns, pressure groups and trade unions', r'campaign|pressure group|protest|petition|lobby|trade union|strike|volunteer|charit|participat|demonstrat|boycott|interest group|employer'),
  ('D2', 'The media, the free press and public opinion', r'media|press|newspaper|journalis|social media|online|news|broadcast|bbc|censor|public opinion|opinion poll|fake news|leveson|ipso|ofcom'),
  ('D3', 'The UK and international organisations', r'united nations|\bun\b|nato|european union|\beu\b|commonwealth|council of europe|world trade|wto|international organi|g7|g20|aid|international'),
 ]}]},
 {'code': 'E', 'title': 'Theme E: Taking citizenship action', 'components': None, 'topics': [{'code': 'E', 'title': 'Taking citizenship action', 'points': [
  ('E1', 'Planning, carrying out and evaluating a citizenship action', r'citizenship action|your group|your action|investigation|your issue|your campaign|target audience|primary research|secondary research|evaluat')]}]}]
_SEC = {('01', 'A'): ['A'], ('01', 'B'): ['B'], ('01', 'C'): ['C'], ('02', 'A'): ['E']}
def ALLOW(q):
    m = _re.match(r'Section ([A-D])', q.get('section') or '')
    return _SEC.get((q.get('component'), m.group(1))) if m else None
