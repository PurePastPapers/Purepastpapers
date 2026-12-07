from _fixed import sec
from _prop import group_map, qnum
SUBJECT = 'OCR_ALEVEL_ENGLIT_H472'; STEM = 'OCR_H472'
OLD_RE = r'^OCR_H472_(\d\d)_'
SOURCE_NOTE = 'OCR A-level English Literature H472: Shakespeare plays, pre-1900 drama and poetry, and Component 2 topic areas; questions tagged by set-text and author names on the paper'
SHAKES = [('COR', 'Coriolanus', r'coriolanus|volumnia|aufidius'), ('HAM', 'Hamlet', r'hamlet|claudius|gertrude|ophelia|polonius'), ('MFM', 'Measure for Measure', r'measure for measure|isabella|angelo|duke vincentio'),
          ('R3', 'Richard III', r'richard iii|gloucester|buckingham|clarence|richmond'), ('TEMP', 'The Tempest', r'tempest|prospero|ariel|caliban|miranda'), ('TN', 'Twelfth Night', r'twelfth night|malvolio|viola|olivia|orsino')]
TOPICS = [('AMER', 'American literature 1880-1940', r'american literature|gatsby|fitzgerald|steinbeck|grapes of wrath|wharton|age of innocence|twain|huckleberry|hemingway|faulkner|of mice'),
          ('GOTH', 'The Gothic', r'gothic|dracula|stoker|bloody chamber|carter|frankenstein|shelley|dorian|poe\b|rebecca|du maurier|beloved|morrison'),
          ('DYST', 'Dystopia', r'dystop|orwell|nineteen eighty|1984|atwood|handmaid|huxley|brave new world|ishiguro|never let me go|fahrenheit|bradbury|the road\b'),
          ('WOMEN', 'Women in literature', r'women in literature|austen|sense and sensibility|woolf|dalloway|bront|jane eyre|tess\b|female characters|wide sargasso'),
          ('IMM', 'The immigrant experience', r'immigra|call it sleep|roth|reluctant fundamentalist|hamid|namesake|lahiri|brick lane|small island|levy|americanah')]
SECTIONS = [sec('SH', 'Shakespeare', ['01'], SHAKES), sec('PRE', 'Drama and poetry pre-1900', ['01'], [('CMP', 'Comparing a pre-1900 play and pre-1900 poetry')]),
            sec('CC', 'Comparative and contextual study', ['02'], TOPICS)]
_rules = [('SH_' + c, r) for c, _, r in SHAKES] + [('CC_' + c, r) for c, _, r in TOPICS]
MAP = group_map(SUBJECT, _rules, lambda q: (q['paper_id'], qnum(q)) if q['section'] != '2' else None,
                lambda q: 'PRE_CMP' if q['component'] == 'H472/01' and q['section'] == '2' else None)
def RESTRICT_FN(q):
    r = MAP.get(q['question_id'])
    if r and r[0].startswith('SH' if q['component'] == 'H472/01' and q['section'] == '1' else 'PRE' if q['component'] == 'H472/01' else 'CC'):
        return r
ONE_PRIMARY = True
