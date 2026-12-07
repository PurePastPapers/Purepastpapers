def mfl(paper1_kw, theme_kws, works_kw, translate_kw):
    return [
     {'code': 'THEME', 'title': 'Themes (listening, reading and translation)', 'components': ['1'], 'topics': [
      {'code': '1', 'title': 'Social issues and trends', 'points': theme_kws[:6]},
      {'code': '2', 'title': 'Political and artistic culture', 'points': theme_kws[6:]},
      {'code': '3', 'title': 'Translation', 'points': [('TR', 'Translation', translate_kw)]}]},
     {'code': 'WORKS', 'title': 'Works: literary texts and films (writing)', 'components': ['2'], 'topics': [
      {'code': '4', 'title': 'Works', 'points': [
        ('LIT', 'Literary texts', works_kw[0]),
        ('FILM', 'Films', works_kw[1])]}]}]
