SUBJECT = 'EDX_GCSE_CS_1CP2'; STEM = 'EDX_1CP2'
OLD_RX = r'^EDX_GCSE_CS_1CP2_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Computer Science (1CP2) topics 1-6 (Paper 1: topics 1-5, Paper 2 on-screen programming: topics 1 and 6); questions tagged by keyword rules and a text model'
SECTIONS = [
 {'code': 'C', 'title': 'Computer science', 'components': None, 'topics': [
  {'code': '1', 'title': 'Topic 1: Computational thinking', 'points': [
   ('1A', 'Decomposition, abstraction and algorithms', r'decompos|abstraction|algorithm|flowchart|pseudo-?code|trace table|dry run|subprogram|sequence|selection|iteration'),
   ('1B', 'Searching, sorting and errors in algorithms', r'search|sort|bubble|merge sort|linear|binary search|logic error|syntax error|runtime error|efficien'),
   ('1C', 'Truth tables and logic', r'truth table|logic|\band\b.{0,10}\bor\b.{0,10}\bnot\b|boolean')]},
  {'code': '2', 'title': 'Topic 2: Data', 'points': [
   ('2A', 'Binary, hexadecimal, binary arithmetic and shifts', r'binary|hexadecimal|denary|two.s complement|overflow|shift|nibble|signed|unsigned|integer'),
   ('2B', 'Data representation: characters, images, sound and file sizes', r'ascii|unicode|character set|pixel|bitmap|resolution|colour depth|sample rate|sampling|bit depth|sound|image|file size|kibibyte|kilobyte|megabyte|mebibyte'),
   ('2C', 'Data compression and encryption', r'compress|lossy|lossless|run.?length|rle|encrypt|caesar|cipher|key')]},
  {'code': '3', 'title': 'Topic 3: Computers', 'points': [
   ('3A', 'Hardware: von Neumann, CPU, memory and storage', r'von neumann|cpu|processor|alu|control unit|register|clock|fetch|decode|execute|ram|rom|cache|virtual memory|storage|magnetic|optical|solid.?state|flash|hard disk|embedded|cloud storage'),
   ('3B', 'Software: operating systems and utility software', r'operating system|utility|defrag|file management|user management|backup|software|application|simulation|model'),
   ('3C', 'Programming languages: high-level, low-level, translators', r'high.?level|low.?level|machine code|assembl|compiler|interpreter|translator')]},
  {'code': '4', 'title': 'Topic 4: Networks', 'points': [
   ('4A', 'Networks: types, topologies, protocols and the internet', r'network|lan\b|wan\b|pan\b|topology|star|mesh|bus\b|protocol|tcp|ip\b|http|smtp|pop3|imap|ftp|ethernet|wi-?fi|router|switch|packet|internet|web|bandwidth|latency|wired|wireless|mac address|ip address|layer'),
   ('4B', 'Network security', r'security|malware|virus|worm|trojan|phishing|social engineering|hack|firewall|authenticat|password|brute force|denial of service|penetration test|anti-?malware|vulnerab|cyber|backdoor|ransomware|spyware|access control')]},
  {'code': '5', 'title': 'Topic 5: Issues and impact', 'points': [
   ('5A', 'Environmental, ethical, legal and privacy issues', r'environment|e-?waste|recycl|energy consumption|ethic|legal|law|privacy|personal data|data protection|copyright|patent|licen[cs]e|open source|proprietary|artificial intelligence|\bai\b|bias|surveillance|stakeholder|digital divide|impact')]}]},
 {'code': 'P', 'title': 'Programming (Paper 2)', 'components': ['02'], 'topics': [
  {'code': '6', 'title': 'Topic 6: Problem solving with programming', 'points': [
   ('6A', 'Programming: develop, test and debug code', r'program|python|code|function|procedure|parameter|return|variable|constant|list|array|string|file|record|input|output|validation|turtle|loop|while|for\b|if\b|test data|debug|random|round')]}]}]
# Paper 2 is the on-screen programming paper: every question is topic 6
FIXED_BASIS = 'Paper 2 is the programming paper (topic 6)'
def FIXED(q):
    return 'P_6A' if q.get('component') == '02' else None
