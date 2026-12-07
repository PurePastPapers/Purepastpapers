SUBJECT = 'BTEC_L3_IT'; STEM = 'BTEC_L3_IT'
OLD_RE = r'^BTEC_L3_IT_(U\d+)$'
SOURCE_NOTE = 'BTEC Nationals IT Unit 1 Information Technology Systems learning aims A-F (Pearson specification); questions tagged by keyword rules and a text model'
SECTIONS = [{'code': 'U1', 'title': 'Unit 1: Information Technology Systems', 'components': None, 'topics': [
 {'code': 'A', 'title': 'Digital devices in IT systems', 'points': [
  ('A1', 'Digital devices, their functions and uses', r'device|laptop|tablet|smartphone|desktop|server|wearable|camera|games console|embedded|navigation|kiosk|point of sale|smart'),
  ('A2', 'Peripheral devices, storage and media', r'peripheral|printer|scanner|monitor|keyboard|mouse|sensor|storage|hard drive|hdd|ssd|solid state|flash|usb|optical|blu-?ray|memory card|backup media'),
  ('A3', 'Computer software: operating systems, utilities and applications', r'software|operating system|\bos\b|utility|application|app\b|driver|open source|proprietary|bespoke|off-the-shelf|programming|upgrade|licen[cs]e'),
  ('A4', 'Emerging technologies, choosing systems and accessibility', r'emerging|virtual reality|augmented|artificial intelligence|\bai\b|internet of things|iot|accessib|disab|choos|factors|user experience|purchase cost')]},
 {'code': 'B', 'title': 'Transmitting data', 'points': [
  ('B1', 'Connectivity: wired and wireless, protocols and networks', r'network|lan\b|wan\b|pan\b|wireless|wi-?fi|bluetooth|ethernet|cable|fibre|4g|5g|mobile data|protocol|tcp|router|switch|hotspot|connect|topolog|vpn|bandwidth'),
  ('B2', 'Data transmission issues: bandwidth, latency, compression', r'latency|compression|lossy|lossless|transmission|data transfer|speed|bit rate|codec')]},
 {'code': 'C', 'title': 'Operating online', 'points': [
  ('C1', 'Online systems: cloud storage and computing', r'cloud|online storage|online system|remote|web-?based|saas|online software'),
  ('C2', 'Online communities, communication and collaboration', r'online communit|social media|social network|forum|blog|wiki|video conferenc|instant messag|email|collaborat|online meeting|teleconferenc')]},
 {'code': 'D', 'title': 'Protecting data and information', 'points': [
  ('D1', 'Threats to data, information and systems', r'threat|virus|malware|ransom|spyware|trojan|worm|phishing|hack|social engineering|attack|denial of service|ddos|man-in-the-middle|shoulder surf'),
  ('D2', 'Protecting data: security measures and encryption', r'protect|security|firewall|antivirus|anti-virus|encrypt|password|biometric|authenticat|access (right|level)|permission|back ?up|physical security')]},
 {'code': 'E', 'title': 'Impact of IT systems', 'points': [
  ('E1', 'Online services and impact on individuals and organisations', r'online (shop|bank|service|retail)|e-commerce|impact|organisation|business|customer|benefit|drawback|working from home|remote working|flexible working|productiv'),
  ('E2', 'Using data and information: data flow, presenting information', r'data flow|flowchart|information flow|spreadsheet|chart|graph|present|dashboard|big data|data mining|analys|database')]},
 {'code': 'F', 'title': 'Issues', 'points': [
  ('F1', 'Moral, ethical and environmental issues', r'moral|ethic|environment|privacy|digital divide|surveillance|equal|disposal|energy|carbon|recycl'),
  ('F2', 'Legal issues and legislation', r'legal|legislation|law|act\b|data protection|gdpr|computer misuse|copyright|intellectual property|freedom of information|equality act|health and safety')]}]}]
