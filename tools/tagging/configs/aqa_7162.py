SUBJECT = 'AQA_ALEVEL_LAW_7162'; STEM = 'AQA_7162'
SOURCE_NOTE = 'AQA A-level Law 7162 content areas; questions tagged by keyword rules and a text model'
SECTIONS = [
 {'code': 'ELS', 'title': 'The English legal system and nature of law', 'components': None, 'topics': [
  {'code': '1', 'title': 'Law making and the legal system', 'points': [
   ('E1', 'Parliamentary law making and delegated legislation', r'parliament|act of parliament|bill\b|green paper|white paper|delegated legislation|statutory instrument|by-?law|order in council|parliamentary sovereignty|enabling act'),
   ('E2', 'Statutory interpretation and judicial precedent', r'statutory interpretation|literal rule|golden rule|mischief|purposive|precedent|stare decisis|ratio decidendi|obiter|overrul|distinguish|supreme court|court of appeal|binding'),
   ('E3', 'Law reform and the EU', r'law reform|law commission|european union|eu law|codification'),
   ('E4', 'Courts, juries, legal personnel, access to justice', r'magistrate|jury|juries|judge|judiciary|barrister|solicitor|legal executive|legal aid|access to justice|tribunal|adr\b|mediation|arbitration|conciliation|civil court|criminal court|appeal|sentenc'),
   ('E5', 'Nature of law: law and morality, justice, society', r'morality|moral|justice|society|fault|balance|interests|rule of law|nature of law')]}]},
 {'code': 'CRIM', 'title': 'Criminal law', 'components': None, 'topics': [
  {'code': '2', 'title': 'Criminal law', 'points': [
   ('C1', 'Elements of crime: actus reus, mens rea, causation', r'actus reus|mens rea|causation|omission|intention|recklessness|strict liability|transferred malice|coincidence|novus actus|thin skull'),
   ('C2', 'Fatal offences: murder and manslaughter', r'murder|manslaughter|loss of control|diminished responsibility|gross negligence|unlawful act|killed|death|died'),
   ('C3', 'Non-fatal offences against the person', r'assault|battery|abh|gbh|wounding|grievous|actual bodily|section (18|20|47)|s\s*(18|20|47)\b'),
   ('C4', 'Property offences: theft and robbery', r'theft|robbery|steal|stole|appropriat|dishonest|property belonging'),
   ('C5', 'Defences: insanity, automatism, intoxication, self-defence, duress, consent', r'insanity|automatism|intoxicat|self-defence|duress|necessity|consent|defence'),
   ('C6', 'Preliminary offences: attempts', r'attempt')]}]},
 {'code': 'TORT', 'title': 'Law of tort', 'components': None, 'topics': [
  {'code': '3', 'title': 'Tort', 'points': [
   ('T1', 'Negligence: duty, breach, damage', r'negligen|duty of care|breach|caparo|reasonable person|remoteness|psychiatric|economic loss|res ipsa'),
   ('T2', 'Occupiers\' liability, nuisance and Rylands v Fletcher', r'occupier|visitor|trespasser|nuisance|rylands|escape'),
   ('T3', 'Vicarious liability, defences and remedies in tort', r'vicarious|employer|contributory|volenti|damages|injunction|remed')]}]},
 {'code': 'OPT', 'title': 'Option: contract law or human rights', 'components': ['3A', '3B'], 'topics': [
  {'code': '4', 'title': 'Contract law', 'points': [
   ('K1', 'Formation: offer, acceptance, consideration, intention', r'offer|acceptance|consideration|intention to create|invitation to treat|revocation|privity'),
   ('K2', 'Terms, misrepresentation, discharge and remedies', r'contract|term|condition|warranty|innominate|exclusion clause|consumer rights|misrepresentation|economic duress|frustration|discharge|breach of contract|repudiat')]},
  {'code': '5', 'title': 'Human rights law', 'points': [
   ('H1', 'Human rights: ECHR articles, privacy, freedom of expression and assembly', r'human rights|echr|article \d|convention|privacy|freedom of expression|assembly|association|liberty|police powers|arrest|stop and search|detention|defamation|harassment')]}]},
]
