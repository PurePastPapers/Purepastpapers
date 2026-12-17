from _mflgcse import gcse
SUBJECT = 'AQA_GCSE_GERM_8662'
STEM = 'AQA_8662'
SOURCE_NOTE = 'AQA GCSE German (8662, first exams 2026) themes and topics. Specimens reviewed against the printed exercises.'
SECTIONS = gcse({
    'I1': r'familie|freund|bruder|schwester|eltern|ehe|family|friend|brother|sister|marriage',
    'I2': r'handy|internet|netzwerk|medien|technologie|phone|online|social media|computer',
    'I3': r'musik|kino|fernseh|sport|freizeit|music|television|tv|hobby|free time',
    'I4': r'weihnachten|feiern|fest|tradition|christmas|celebrat|custom',
    'L1': r'stadt|dorf|wohnen|heimat|haus|home|town|house|live|area|village',
    'L2': r'gesund|ernährung|rauchen|gesundheit|healthy|health|smok|diet',
    'L3': r'umwelt|müll|klima|recycl|environment|pollution|planet|climate',
    'L4': r'urlaub|ferien|reise|strand|hotel|tourismus|holiday|travel|hotel|tourism|beach|trip',
    'S1': r'schule|fach|lehrer|stunde|uniform|school|subject|teacher|lesson|exam',
    'S2': r'arbeit|beruf|zukunft|ausbildung|job|work|career|university|future|apprentice',
    'I5': r'célébrit|vedette|prominent|berühmt|celebrity|famous|influencer',
}, r'übersetz|translate|into english|into german|ins englische|ins deutsche')
