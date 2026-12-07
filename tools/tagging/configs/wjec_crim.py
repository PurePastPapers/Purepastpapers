SUBJECT = 'WJEC_L3_CRIM'; STEM = 'WJEC_L3_CRIM'
OLD_RE = r'^WJEC_L3_CRIM_(U\d+)$'
SOURCE_NOTE = 'WJEC Level 3 Applied Diploma in Criminology Units 2 and 4 learning outcomes (WJEC specification); questions tagged by keyword rules and a text model'
SECTIONS = [
 {'code': 'U2', 'title': 'Unit 2: Criminological theories', 'components': ['U2'], 'topics': [
  {'code': 'LO1', 'title': 'Social constructions of criminality', 'points': [
   ('1', 'Criminal behaviour, deviance and the social construction of criminality', r'deviance|deviant|social construct|norm|value|culture|time|place|legal but|illegal but|homosexual|drink|drug|historical|differ(ent)? (societ|cultur)|labell?ed as')]},
  {'code': 'LO2', 'title': 'Theories of criminality', 'points': [
   ('2A', 'Biological theories', r'biolog|genetic|gene\b|twin|adoption|lombroso|atavis|brain|neuro|hormone|testosterone|xyy|chromosom|serotonin|physiolog|somatotyp|sheldon|mednick|jacobs'),
   ('2B', 'Individualistic theories', r'individualistic|psycholog|learning theory|social learning|bandura|eysenck|personality|psychodynamic|freud|bowlby|maternal|operant|cognitive|kohlberg|moral development|extravert|neurotic'),
   ('2C', 'Sociological theories', r'sociolog|merton|strain|anomie|subcultur|cohen|marx|left realis|right realis|functionalis|durkheim|labelling|becker|interactionis|feminis|social control theory|hirschi|differential association|sutherland|relative deprivation')]},
  {'code': 'LO3', 'title': 'Causes of criminality', 'points': [
   ('3', 'Applying and evaluating theories in situations of criminality', r'apply|applied|scenario|situation|effectiveness of|evaluate|explain .{0,30}behaviour|case of')]},
  {'code': 'LO4', 'title': 'Causes of policy change', 'points': [
   ('4', 'Theories informing policy, social change and campaigns', r'polic(y|ies)|campaign|social change|law change|zero tolerance|mayor|government|crime control|crime prevention|cctv|parenting|asbo')]}]},
 {'code': 'U4', 'title': 'Unit 4: Crime and punishment', 'components': ['U4'], 'topics': [
  {'code': 'LO1', 'title': 'The criminal justice system in England and Wales', 'points': [
   ('1A', 'Process of law making', r'law making|legislat|parliament|bill\b|act of parliament|judicial precedent|precedent|statutory|judge-made|green paper|white paper|royal assent'),
   ('1B', 'Organisation of the criminal justice system and models of justice', r'organisation|criminal justice system|cps\b|crown prosecution|court|magistrate|jury|judge|crown court|appeal|due process|crime control model|model of (criminal )?justice|probation service|police and prison')]},
  {'code': 'LO2', 'title': 'The role of punishment', 'points': [
   ('2', 'Forms of social control, aims and forms of punishment', r'punish|sentenc|aims of|retribution|deterren|rehabilitat|incapacitat|reparation|community order|custod|prison|fine\b|fines|discharge|social control|internal|external|probation order')]},
  {'code': 'LO3', 'title': 'Measures used in social control', 'points': [
   ('3', 'Agencies of social control: role, contribution and effectiveness', r'agenc|police|charit|cps|judiciary|prison service|probation|nacro|limitation|effectiveness|achiev(e|ing) social control')]}]},
]
