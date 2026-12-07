from _prop import group_map, qnum
SUBJECT = 'EDUQAS_ALEVEL_ENGLIT_A720QS'; STEM = 'EDUQAS_A720QS'
SOURCE_NOTE = 'Eduqas A-level English Literature A720QS set texts by component and section; questions tagged by question position on the paper, set-text names and a text model'
POETRY_PRE = [('PRE_CHAUCER', 'Chaucer: The Merchant’s Prologue and Tale', r'chaucer|merchant|januarie|may\b'),
 ('PRE_DONNE', 'Donne: selected poems', r'donne'), ('PRE_MILTON', 'Milton: Paradise Lost Book IX', r'milton|paradise lost'),
 ('PRE_BLAKE', 'Blake: Songs of Innocence and of Experience', r'blake'), ('PRE_KEATS', 'Keats: selected poems', r'keats'), ('PRE_ROSSETTI', 'Christina Rossetti: selected poems', r'rossetti')]
POETRY_POST = [('POST_HARDY_ELIOT', 'Hardy and Eliot', r'hardy|eliot'), ('POST_LAWRENCE_CLARKE', 'Lawrence and Clarke', r'lawrence|clarke'),
 ('POST_YEATS_ABSE', 'Yeats and Abse', r'yeats|abse'), ('POST_HUGHES_PLATH', 'Hughes and Plath', r'hughes|plath'),
 ('POST_LARKIN_DUFFY', 'Larkin and Duffy', r'larkin|duffy'), ('POST_HEANEY_SHEERS', 'Heaney and Sheers', r'heaney|sheers')]
SHAKES = [('SH_LEAR', 'King Lear', r'lear|cordelia|goneril|regan'), ('SH_ANTONY', 'Antony and Cleopatra', r'antony|cleopatra'),
 ('SH_HAMLET', 'Hamlet', r'hamlet|claudius|gertrude|ophelia'), ('SH_HENRY4', 'Henry IV Part 1', r'henry iv|falstaff|hotspur|prince hal'),
 ('SH_TEMPEST', 'The Tempest', r'tempest|prospero|ariel|caliban|miranda')]
DRAMA = [('DR_FAUSTUS_ENRON', 'Doctor Faustus and Enron', r'faustus|marlowe|enron|prebble'), ('DR_MALFI_STREETCAR', 'The Duchess of Malfi and A Streetcar Named Desire', r'malfi|webster|streetcar|blanche|williams'),
 ('DR_REVENGER_LOOT', 'The Revenger’s Tragedy and Loot', r'revenger|middleton|loot|orton'), ('DR_WINDERMERE_BETRAYAL', 'Lady Windermere’s Fan and Betrayal', r'windermere|wilde|betrayal|pinter'),
 ('DR_MEASURE_JUDGES', 'Measure for Measure and Murmuring Judges', r'measure for measure|isabella|angelo|murmuring|hare\b')]
UNSEEN = [('UN_PROSE', 'Unseen prose (1880-1910)', None), ('UN_POETRY', 'Unseen poetry', None)]

def sec(code, title, comp, pts):
    return {'code': code, 'title': title, 'components': [comp], 'topics': [{'code': code, 'title': title, 'points': [(p[0], p[1], r'(?!x)x') for p in pts]}]}
SECTIONS = [sec('C1A', 'Component 1 Section A: poetry pre-1900', '1', POETRY_PRE), sec('C1B', 'Component 1 Section B: poetry post-1900 (pairs)', '1', POETRY_POST),
 sec('C2A', 'Component 2 Section A: Shakespeare', '2', SHAKES), sec('C2B', 'Component 2 Section B: drama (pairs)', '2', DRAMA),
 sec('C3', 'Component 3: unseen texts', '3', UNSEEN)]

def _fixed(q):
    if q['component'] == '3': return 'C3_' + ('UN_PROSE' if qnum(q) <= 2 else 'UN_POETRY')
    return None
_rules = ([('C1A_' + s, r) for s, _, r in POETRY_PRE] + [('C1B_' + s, r) for s, _, r in POETRY_POST]
          + [('C2A_' + s, r) for s, _, r in SHAKES] + [('C2B_' + s, r) for s, _, r in DRAMA])
_ok = lambda q, sfx: sfx.startswith('C%s%s' % (q['component'], 'A' if qnum(q) <= 5 else 'B'))
def _clean(m):
    return {k: v for k, v in m.items() if v}
_by_q = group_map(SUBJECT, _rules, lambda q: (q['paper_id'], qnum(q)) if q['component'] in '12' else None, _fixed)
_by_pair = group_map(SUBJECT, _rules, lambda q: (q['paper_id'], (qnum(q) - 6) // 2) if q['component'] in '12' and 6 <= qnum(q) <= 15 and '2022_SUMMER_1' not in q['paper_id'] else None)
MAP = {}
for qid in set(_by_q) | set(_by_pair):
    MAP[qid] = _by_q.get(qid) or _by_pair.get(qid)
def RESTRICT_FN(q):
    r = MAP.get(q['question_id'])
    if r and (q['component'] == '3' or _ok(q, r[0])):
        return r
    return None
