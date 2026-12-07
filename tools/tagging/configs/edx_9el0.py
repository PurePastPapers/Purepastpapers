from _fixed import sec
from _prop import qnum
SUBJECT = 'EDX_ALEVEL_ENGLANGLIT_9EL0'; STEM = 'EDX_9EL0'
SOURCE_NOTE = 'Edexcel A-level English Language and Literature 9EL0: anthology, drama set texts and Component 2 themes; questions tagged by their position on the paper'
DRAMA = [('MILLER', 'All My Sons (Miller)'), ('WILLIAMS', 'A Streetcar Named Desire (Williams)'), ('KWEIARMAH', 'Elmina’s Kitchen (Kwei-Armah)'),
         ('SHAFFER', 'Equus (Shaffer)'), ('BENNETT', 'The History Boys (Bennett)'), ('CHURCHILL', 'Top Girls (Churchill)'), ('FRIEL', 'Translations (Friel)')]
THEMES = [('SOC', 'Society and the individual'), ('LOVE', 'Love and loss'), ('ENC', 'Encounters'), ('CROSS', 'Crossing boundaries')]
SECTIONS = [sec('C1A', 'Voices in speech and writing: 20th and 21st century voices anthology', ['01'], [('ANTH', '20th and 21st century voices (anthology)')]),
            sec('C1B', 'Voices in speech and writing: drama texts', ['01'], DRAMA),
            sec('C2', 'Varieties in language and literature: themes', ['02'], THEMES)]
def RESTRICT_FN(q):
    n = qnum(q)
    if q['component'] == '01':
        return ['C1A_ANTH'] if n == 1 else ['C1B_' + DRAMA[n - 2][0]] if 2 <= n <= 8 else None
    if q['component'] == '02' and 1 <= n <= 8:
        return ['C2_' + THEMES[(n - 1) % 4][0]]
