SUBJECT = 'AQA_GCSE_ENGLIT_8702'; STEM = 'AQA_8702'
SOURCE_NOTE = 'AQA GCSE English Literature (8702). Published tasks use the printed set text or anthology cluster and corresponding marking guidance for each sitting. Earlier choices remain searchable.'
S = r'\s*'
def w(*names):  # OCR text often drops spaces: allow optional whitespace between words
    return '|'.join(S.join(_n.split()) for _n in names)
SINGLE = True
SECTIONS = [{'code': 'EL', 'title': 'English Literature', 'components': None, 'topics': [
 {'code': 'SH', 'title': 'Shakespeare', 'points': [
  ('MAC', 'Macbeth', w('Macbeth', 'Banquo', 'Duncan', 'Macduff', 'witches')),
  ('RJ', 'Romeo and Juliet', w('Romeo', 'Juliet', 'Mercutio', 'Tybalt', 'Capulet', 'Montague', 'Friar Laurence', 'Nurse')),
  ('TEM', 'The Tempest', w('Tempest', 'Prospero', 'Caliban', 'Ariel', 'Miranda', 'Ferdinand')),
  ('MOV', 'The Merchant of Venice', w('Merchant of Venice', 'Shylock', 'Portia', 'Antonio', 'Bassanio', 'Jessica')),
  ('MA', 'Much Ado About Nothing', w('Much Ado', 'Beatrice', 'Benedick', 'Claudio', 'Hero', 'Don John', 'Dogberry')),
  ('JC', 'Julius Caesar', w('Julius Caesar', 'Brutus', 'Cassius', 'Mark Antony', 'Caesar'))]},
 {'code': 'N19', 'title': 'The 19th-century novel', 'points': [
  ('JH', 'Strange Case of Dr Jekyll and Mr Hyde', w('Jekyll', 'Hyde', 'Utterson', 'Lanyon', 'Stevenson')),
  ('ACC', 'A Christmas Carol', w('Christmas Carol', 'Scrooge', 'Cratchit', 'Marley', 'Fezziwig')),
  ('GE', 'Great Expectations', w('Great Expectations', 'Pip', 'Estella', 'Havisham', 'Magwitch', 'Joe Gargery')),
  ('JE', 'Jane Eyre', w('Jane Eyre', 'Rochester', 'Bront', 'Lowood', 'Thornfield', 'St John')),
  ('FR', 'Frankenstein', w('Frankenstein', 'Shelley', 'Walton', 'monster', 'creature')),
  ('PP', 'Pride and Prejudice', w('Pride and Prejudice', 'Elizabeth Bennet', 'Darcy', 'Austen', 'Bennet', 'Wickham', 'Bingley')),
  ('SOF', 'The Sign of Four', w('Sign of Four', 'Sherlock', 'Holmes', 'Watson', 'Conan Doyle', 'Mary Morstan'))]},
 {'code': 'MOD', 'title': 'Modern prose and drama', 'points': [
  ('AIC', 'An Inspector Calls', w('Inspector Calls', 'Priestley', 'Birling', 'Inspector Goole', 'Sheila', 'Gerald')),
  ('BB', 'Blood Brothers', w('Blood Brothers', 'Russell', 'Mickey', 'Mrs Johnstone', 'Mrs Lyons', 'Linda', 'Edward')),
  ('HB', 'The History Boys', w('History Boys', 'Bennett', 'Hector', 'Irwin', 'Dakin', 'Posner', 'Headmaster')),
  ('DNA', 'DNA', r'\bDNA\b|' + w('Kelly', 'Leah', 'Phil', 'Adam')),
  ('CI', 'The Curious Incident of the Dog in the Night-Time', w('Curious Incident', 'Christopher', 'Siobhan', 'Stephens')),
  ('TOH', 'A Taste of Honey', w('Taste of Honey', 'Delaney', 'Geof', 'Jo\b')),
  ('LOF', 'Lord of the Flies', w('Lord of the Flies', 'Golding', 'Ralph', 'Piggy', 'Jack', 'Simon', 'conch', 'island')),
  ('TT', 'AQA Anthology: Telling Tales', w('Telling Tales', 'Family Supper', 'Chemistry', 'Odour of Chrysanthemums', 'Korea', 'Invisible Mass', 'Pieces of Silver', 'Something Old', 'My Polish Teacher', 'Ishiguro.{0,20}Supper')),
  ('AF', 'Animal Farm', w('Animal Farm', 'Orwell', 'Napoleon', 'Snowball', 'Boxer', 'Squealer')),
  ('NLMG', 'Never Let Me Go', w('Never Let Me Go', 'Ishiguro', 'Kathy', 'Ruth', 'Tommy', 'Hailsham')),
  ('AM', 'Anita and Me', w('Anita and Me', 'Syal', 'Meena', 'Anita')),
  ('PH', 'Princess & The Hustler', w('Princess & The Hustler', 'Odimba')),
  ('LT', 'Leave Taking', w('Leave Taking', 'Pinnock')),
  ('MNL', 'My Name Is Leon', w('My Name Is Leon', 'Kit de Waal')),
  ('PE', 'Pigeon English', w('Pigeon English', 'Kelman', 'Harrison', 'Harri\b'))]},
 {'code': 'POE', 'title': 'Poetry', 'points': [
  ('LR', 'Poetry anthology: Love and relationships', w('When We Two Parted', "Love's Philosophy", "Porphyria", 'Sonnet 29', 'Neutral Tones', 'Letters from Yorkshire', "Farmer's Bride", 'Walking Away', 'Eden Rock', 'Follower', 'Mother, any distance', 'Before You Were Mine', 'Winter Swans', 'Singh Song', 'Climbing My Grandfather', 'Three Summers since', 'My father worked with a horse', 'We stood by a pond', "I'm ten years away", 'eighteen years ago', 'I think of thee')),
  ('PC', 'Poetry anthology: Power and conflict', w('Ozymandias', 'London', 'The Prelude', 'My Last Duchess', 'Light Brigade', 'Exposure', 'Storm on the Island', 'Bayonet Charge', 'Remains', 'Poppies', 'War Photographer', 'Tissue', 'migr[ée]e', 'Checking Out Me History', 'Kamikaze', 'Our brains ache')),
  ('WL', 'Poetry anthology: Worlds and lives', w('Worlds and lives', 'Lines Written in Early Spring', 'England in 1819', 'London Drawingroom', 'Name Journeys', 'A Wider View', 'Homing', 'A century later', 'Jewellery Maker', 'Portable Paradise', 'Like an Heiress', 'Thirteen')),
  ('UN', 'Unseen poetry', w('unseen', 'In both', 'To a Daughter Leaving Home'))]}]}]
FIXED_BASIS = 'Section C is the unseen poetry'
# 2021 November and 2022 June paper 2 print only the unseen poetry in their Section B
_UNSEEN_B = {'AQA_8702_2021_NOVEMBER_02', 'AQA_8702_2022_JUNE_02'}
def FIXED(q):
    s = q.get('section') or ''
    if s.startswith('Section C') or (s.startswith('Section B') and q['paper_id'] in _UNSEEN_B):
        return 'EL_UN'
    return None
