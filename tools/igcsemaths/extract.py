#!/usr/bin/env python3
"""4MA1 question-paper extraction: tools/gcsemaths/extract.py plus one 4MA1 repair.

Some 2019 4MA1 papers set a part label in a font without a ToUnicode map, so
pdfplumber reads "(c)" as "(cid:11)(cid:70)(cid:12)" and the label is lost (the
paper then fails with repeated_tariff_after_label). That font's glyph ids are the
character code minus 29: (cid:11) "(", (cid:70) "c", (cid:12) ")". Only a token that
starts with such an encoded "(x)" label is decoded, to that label alone; other text
is left as extracted. Displayed questions are always source pixels.

2025 June 1HR Q23 prints its total line without a readable "(", so the line
"Total for Question 23 is 5 marks)" is not taken as that single-part question's
tariff. A "Total" followed on its line by "for" is read as "(Total".

Some 4BS1 booklets kern a part label apart ("(f" then ")"); adjacent pieces on one
line are joined back into "(f)".

    python3 tools/igcsemaths/extract.py SOURCES --output DIR [--workers N]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcsemaths'))
import extract as base  # noqa: E402

ENCODED_LABEL = re.compile(r'^\(cid:11\)\(cid:(\d+)\)\(cid:12\)')
_words_for = base.words_for


def words_for(page):
    out = []
    for w in _words_for(page):
        m = ENCODED_LABEL.match(w['text'])
        letter = chr(int(m.group(1)) + 29) if m else ''
        if m and 'a' <= letter <= 'h':
            w = {**w, 'text': f'({letter})', 'x1': w['x0'] + 12, 'decoded_label': True}
        out.append(w)
    joined = []
    for w in out:
        prev = joined[-1] if joined else None
        if prev and w['text'] == ')' and re.fullmatch(r'\*?\(([a-h]|[ivx]{1,4})', prev['text']) \
                and abs(prev['top'] - w['top']) < 2 and 0 <= w['x0'] - prev['x1'] < 3:
            joined[-1] = {**prev, 'text': prev['text'] + ')', 'x1': w['x1']}
            continue
        joined.append(w)
    out = joined
    for i, w in enumerate(out):
        if w['text'] == 'Total' and any(o['text'] == 'for' and abs(o['top'] - w['top']) < 2 and o['x0'] > w['x1']
                                        for o in out):
            out[i] = {**w, 'text': '(Total', 'decoded_total': True}
    return out


base.words_for = words_for
base.VERSION = base.VERSION + '+4ma1-cid-labels'

if __name__ == '__main__':
    base.main()
