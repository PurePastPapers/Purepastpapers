from _fixed import sec
SUBJECT = 'OCR_ALEVEL_MEDIA_H409'; STEM = 'OCR_H409'
OLD_RE = r'^OCR_H409_(\d\d)_'
SOURCE_NOTE = 'OCR A-level Media Studies H409 sections (official specification); questions tagged by paper section'
SECTIONS = [sec('MSG', 'Media messages', ['01'], [('A', 'News (print and online)'), ('B', 'Media language and representation')]),
            sec('EVO', 'Evolving media', ['02'], [('A', 'Media industries and audiences'), ('B', 'Long form television drama')])]
RESTRICT = {('01', 'A'): ['MSG_A'], ('01', 'B'): ['MSG_B'], ('02', 'A'): ['EVO_A'], ('02', 'B'): ['EVO_B']}
ONE_PRIMARY = True
