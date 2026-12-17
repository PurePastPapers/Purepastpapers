"""2026 AQA GCSE themes. Retain the point keys students already have."""

def gcse(patterns, translation):
    def point(key, name):
        return key, name, patterns[key]
    return [{'code': 'THEME', 'title': 'Themes', 'components': None, 'topics': [
        {'code': '1', 'title': 'Theme 1: People and lifestyle', 'points': [
            point('I1', 'Identity and relationships with others'),
            point('L2', 'Healthy living and lifestyle'),
            point('S1', 'Education and work · School and studies'),
            point('S2', 'Education and work · Jobs and career plans')]},
        {'code': '2', 'title': 'Theme 2: Popular culture', 'points': [
            point('I3', 'Free-time activities'),
            point('I4', 'Customs, festivals and celebrations'),
            point('I5', 'Celebrity culture')]},
        {'code': '3', 'title': 'Theme 3: Communication and the world around us', 'points': [
            point('L4', 'Travel and tourism, including places of interest'),
            point('I2', 'Media and technology'),
            point('L1', 'The environment · Where people live'),
            point('L3', 'The environment · Environmental issues')]},
        {'code': '4', 'title': 'Skills and mixed topics', 'points': [
            ('TR', 'Translation', translation),
            ('DICT', 'Dictation', r'\bdictation\b'),
            ('PHOTO', 'Describe a photo', r'what is in this photo|describe the photo'),
            ('GRAM', 'Grammar', r'using your knowledge of grammar'),
            ('MIX', 'Mixed topics', r'(?!)')]}]}]
