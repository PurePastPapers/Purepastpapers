from _fixed import sec
from _prop import group_map, qnum
SUBJECT = 'OCR_ALEVEL_LATIN_H443'; STEM = 'OCR_H443'
OLD_RE = r'^OCR_H443_(\d\d)_'
SOURCE_NOTE = 'OCR A-level Latin H443: unseen translation and prescribed authors (set texts change by exam year); questions tagged by author names in the same paper section'
PROSE = [('CIC', 'Cicero', r'cicero|pro caelio|pro cluentio|pro milone|philippic|catilin|in verrem'), ('TAC', 'Tacitus', r'tacitus|annals|histories|agricola|claudius|tiberius|nero\b|agrippina|germanicus|sejanus|consulibus'),
         ('LIV', 'Livy', r'livy|\blivius|ab urbe'), ('PLI', 'Pliny', r'pliny|letters'), ('APU', 'Apuleius', r'apuleius|metamorphos|cupid and psyche|golden ass'), ('SAL', 'Sallust and Seneca', r'sallust|seneca')]
VERSE = [('VIR', 'Virgil', r'virgil|vergil|aeneid|georgic|eclogue'), ('OVI', 'Ovid', r'ovid|penelope|ulixe|heroides|amores|fasti|ars amatoria|metamorphoses'), ('CAT', 'Catullus', r'catullus|lesbia'),
         ('HOR', 'Horace', r'horace|odes|satires'), ('PRO', 'Propertius and Tibullus', r'propertius|tibullus|cynthia'), ('LUC', 'Lucan and Juvenal', r'lucan|juvenal|pharsalia')]
SECTIONS = [sec('UNS', 'Unseen translation', ['01', '02'], [('PROSE', 'Unseen prose translation and comprehension'), ('VERSE', 'Unseen verse translation and scansion')]),
            sec('PL', 'Prose literature', ['03'], PROSE), sec('VL', 'Verse literature', ['04'], VERSE)]
_rules = [('PL_' + c, r) for c, _, r in PROSE] + [('VL_' + c, r) for c, _, r in VERSE]
def _key(q):
    return (q['paper_id'], q['section'], qnum(q)) if q['component'] in ('H443/03', 'H443/04') else None
_fix = lambda q: ('UNS_VERSE' if q['section'] == 'B' else 'UNS_PROSE') if q['component'] in ('H443/01', 'H443/02') else None
MAP = group_map(SUBJECT, _rules, _key, _fix)
_sec_map = group_map(SUBJECT, _rules, lambda q: (q['paper_id'], q['section']) if q['component'] in ('H443/03', 'H443/04') else None)
def RESTRICT_FN(q):
    r = MAP.get(q['question_id'])
    if r and (r[0].startswith('UNS') or r[0].startswith('PL' if q['component'] == 'H443/03' else 'VL')):
        return r
ONE_PRIMARY = True
