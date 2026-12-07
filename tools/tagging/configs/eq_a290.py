SUBJECT = 'EDUQAS_ALEVEL_PSYCH_A290QS'; STEM = 'EDUQAS_A290QS'
SOURCE_NOTE = 'Eduqas A-level Psychology A290 content areas; questions tagged by keyword rules and a text model'
SECTIONS = [
 {'code': 'C1', 'title': 'Past to present', 'components': ['1'], 'topics': [
  {'code': '1', 'title': 'Approaches and classic evidence', 'points': [
   ('A1', 'Biological approach', r'biological|neuro|gene|hormone|brain|evolution|raine|murderer|pet scan|twin'),
   ('A2', 'Psychodynamic approach', r'psychodynamic|freud|unconscious|id\b|ego|superego|defence mechanism|psychosexual|little hans|dream'),
   ('A3', 'Behaviourist approach', r'behaviouris|conditioning|reinforcement|bandura|social learning|watson|skinner|pavlov|bobo|imitation|systematic desensiti'),
   ('A4', 'Positive approach', r'positive psychology|seligman|well-?being|happiness|mindfulness|myers|diener|virtues'),
   ('A5', 'Cognitive approach', r'cognitive|schema|memory|loftus|eyewitness|information processing|cbt\b|cognitive behavioural'),
   ('A6', 'Classic evidence: Milgram, Rosenhan and others', r'milgram|obedience|rosenhan|sane in insane|insane|kohlberg|moral development|gottesman|gardner'),
   ('A7', 'Contemporary debates and therapies', r'therap|debate|ethic(s|al) of|nature|nurture|free will|determinism|reductionis|treatment')]}]},
 {'code': 'C2', 'title': 'Investigating behaviour', 'components': ['2'], 'topics': [
  {'code': '2', 'title': 'Research methods', 'points': [
   ('R1', 'Designing investigations: hypotheses, variables, sampling', r'hypothes|variable|sampl|participant|experimental design|repeated measures|independent groups|matched pairs|pilot|control'),
   ('R2', 'Data analysis: descriptive and inferential statistics', r'mean|median|mode|range|standard deviation|statistic|significan|mann|wilcoxon|spearman|chi|sign test|graph|table|data|calculate|quantitative|qualitative|correlation'),
   ('R3', 'Methods, reliability, validity and ethics', r'interview|questionnaire|observation|experiment|case study|content analysis|reliab|valid|ethic|consent|deception|confidential|peer review|investigation')]}]},
 {'code': 'C3', 'title': 'Implications in the real world', 'components': ['3'], 'topics': [
  {'code': '3', 'title': 'Behaviours and controversies', 'points': [
   ('B1', 'Addictive behaviour', r'addict|gambling|smoking|alcohol|drug'),
   ('B2', 'Autistic spectrum behaviours', r'autis|asd\b|asperger'),
   ('B3', 'Bullying behaviours', r'bully'),
   ('B4', 'Criminal behaviour', r'crim|offend|aggress'),
   ('B5', 'Schizophrenia', r'schizophren|hallucinat|delusion'),
   ('B6', 'Stress', r'stress|anxiety'),
   ('B7', 'Controversies', r'controvers|scientific|culture bias|ethnocentr|sexism|ethical implications|research on animals|social sensitiv|economic implications|replicat')]}]},
]
