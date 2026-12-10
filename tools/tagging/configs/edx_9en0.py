from _fixed import sec
from _prop import qnum
SUBJECT = 'EDX_ALEVEL_ENGLANG_9EN0'; STEM = 'EDX_9EN0'
SOURCE_NOTE = 'Edexcel A-level English Language 9EN0 content by component and Component 3 sub-topic; questions tagged by their position on the paper'
C3 = [('GLOBAL', 'Global English'), ('POWER', 'Language and power'), ('JOURN', 'Language and journalism'), ('GENDER', 'Language and gender identity'), ('REGION', 'Regional language variation')]
SECTIONS = [sec('C1', 'Language variation', ['01'], [('IND', 'Individual variation: personal and social identity'), ('TIME', 'Variation over time')]),
            sec('C2', 'Child language', ['02'], [('CLA', 'Child language: spoken language and literacy development')]),
            sec('C3', 'Investigating language', ['03'], C3)]
def RESTRICT_FN(q):
    n = qnum(q)
    if q['component'] == '01': return ['C1_IND' if n == 1 else 'C1_TIME']
    if q['component'] == '02': return ['C2_CLA']
    if q['component'] == '03' and n: return ['C3_' + C3[(n - 1) % 5][0]]
