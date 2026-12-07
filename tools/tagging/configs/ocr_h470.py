from _fixed import sec
SUBJECT = 'OCR_ALEVEL_ENGLANG_H470'; STEM = 'OCR_H470'
OLD_RE = r'^OCR_H470_(\d\d)_'
SOURCE_NOTE = 'OCR A-level English Language H470 sections (official specification); questions tagged by paper section'
SECTIONS = [sec('EXP', 'Exploring language', ['01'], [('A', 'Language under the microscope'), ('B', 'Writing about language'), ('C', 'Comparing and contrasting texts')]),
            sec('DIM', 'Dimensions of linguistic variation', ['02'], [('A', 'Child language acquisition'), ('B', 'Language in the media'), ('C', 'Language change')])]
RESTRICT = {(c, s): [('EXP_' if c == '01' else 'DIM_') + s] for c in ('01', '02') for s in 'ABC'}
ONE_PRIMARY = True
