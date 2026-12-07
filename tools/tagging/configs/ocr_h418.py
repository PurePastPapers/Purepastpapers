import copy
from aqa_7162 import SECTIONS as AQA
SUBJECT = 'OCR_ALEVEL_LAW_H418'; STEM = 'OCR_H418'
OLD_RE = r'^OCR_H418_(\d\d)_'
SOURCE_NOTE = 'OCR A-level Law H418 content areas (legal system, criminal law, tort, nature of law, human rights, contract); questions tagged by keyword rules and a text model'
_s = {s['code']: copy.deepcopy(s) for s in AQA}
_opt = _s['OPT']
# tort point codes T1-T3 would clash with the topic id <section>_T1, so rename them TO1-TO3
_s['TORT']['topics'][0]['points'] = [('TO' + c[1:], t, r) for c, t, r in _s['TORT']['topics'][0]['points']]
SECTIONS = [dict(_s['ELS'], components=None), dict(_s['CRIM'], components=['01']), dict(_s['TORT'], components=['02']),
 dict(_opt, code='HR', title='Human rights law', components=['03'], topics=[_opt['topics'][1]]),
 dict(_opt, code='CON', title='Law of contract', components=['04'], topics=[_opt['topics'][0]])]
ONE_PRIMARY = True
