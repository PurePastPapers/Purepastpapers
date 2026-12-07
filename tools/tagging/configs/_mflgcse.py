def gcse(themes, tr):
    return [{'code': 'THEME', 'title': 'Themes', 'components': None, 'topics': [
      {'code': '1', 'title': 'Identity and culture', 'points': themes[:4]},
      {'code': '2', 'title': 'Local, national, international and global areas of interest', 'points': themes[4:8]},
      {'code': '3', 'title': 'Current and future study and employment', 'points': themes[8:]},
      {'code': '4', 'title': 'Translation', 'points': [('TR', 'Translation', tr)]}]}]
