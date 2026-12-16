SUBJECT = 'EDUQAS_GCSE_ENGLANG_C700QS'; STEM = 'EDUQAS_C700QS'
SOURCE_NOTE = 'Eduqas GCSE English Language (C700QS) Component 1 and 2 reading skills and writing tasks; tagged by the question wording (keyword rules) and a text model'
SECTIONS = [
 {'code': 'C1', 'title': 'Component 1: 20th Century Literature Reading and Creative Prose Writing', 'components': ['U10'], 'topics': [
  {'code': 'C1', 'title': 'Component 1', 'points': [
   ('R1', 'Reading: retrieve information (prose fiction)', r'list (five|ten)|what do you learn|five things|find and list'),
   ('R2', 'Reading: impressions and how the writer uses language and structure', r'impression|how does the writer|how has the writer|show|create|what do you think and feel|thoughts and feelings|tension|atmosphere|mood'),
   ('R3', 'Reading: critical evaluation of the text', r'to what extent|critical|evaluat|how far|you should write about|statement|a student'),
   ('W1', 'Writing: creative prose', r'creative|write (a|about|an) (story|account)|title:?|the (visit|decision|journey|mistake|secret)|begins|ends with|narrative|describe|write about a time|choose one of the following titles|story')]}]},
 {'code': 'C2', 'title': 'Component 2: 19th and 21st Century Non-Fiction Reading and Transactional/Persuasive Writing', 'components': ['U20'], 'topics': [
  {'code': 'C2', 'title': 'Component 2', 'points': [
   ('R4', 'Reading: retrieve and interpret information (non-fiction)', r'list|what do you learn|according to|find|explain|identify'),
   ('R5', 'Reading: analyse how the writer uses language and structure', r'how does .{0,30}(persuade|try to|show|create|interest|make)|how has the writer|language|structure|tone|impression|feelings|attitude|thoughts'),
   ('R6', 'Reading: evaluate the text critically', r'evaluat|to what extent|how successful|how effective|how far'),
   ('R7', 'Reading: synthesise and compare the two texts', r'both texts|compare|comparison|two texts|similar|different|similarit|differen|texts? (a|b) and|in both'),
   ('W2', 'Writing: transactional and persuasive writing', r'write (a|an|the) (letter|article|speech|report|review|leaflet|guide|essay)|letter|article|speech|report|review|leaflet|your (local|school)|newspaper|magazine|blog|headteacher|council|persuad|argue|you have been asked|write a text')]}]}]
# Every paper uses the same fixed question numbering, so the question number gives the skill
_MAP = {('U10', '1'): 'C1_R1', ('U10', '2'): 'C1_R2', ('U10', '3'): 'C1_R2', ('U10', '4'): 'C1_R2', ('U10', '5'): 'C1_R3', ('U10', '11'): 'C1_W1',
        ('U20', '11'): 'C2_R4', ('U20', '13'): 'C2_R4', ('U20', '12'): 'C2_R5', ('U20', '14'): 'C2_R6',
        ('U20', '15'): 'C2_R7', ('U20', '16'): 'C2_R7', ('U20', '21'): 'C2_W2', ('U20', '22'): 'C2_W2'}
FIXED_BASIS = 'question number (fixed paper structure)'
def FIXED(q):
    return _MAP.get((q.get('component'), str(q.get('question_number'))))
