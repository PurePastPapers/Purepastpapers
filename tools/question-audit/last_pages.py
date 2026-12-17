"""Locate unused publisher pages after the last mapped marking row.

Repeated booklets and papers with withdrawn questions can legitimately stop
early. The output is for checking against the original source, never for
automatically attaching a page to a card.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re
import zlib

import fitz

from gaps import measure
from geometry import identify, page_index, protected, published, regions

CONTACT = re.compile(
    r'OCR (?:Customer|Contact Centre|is a)|Oxford Cambridge and RSA|01223 55|'
    r'The Triangle Building|Shaftesbury Road|Contact us|in touch|'
    r'copyright acknowledgements|BLANK PAGE|END OF MARK SCHEME|'
    r'Pearson Education Limited[.,] (?:Registered|80 Strand)|'
    r'WJEC CBAC Ltd[. ]*$|Customer Services|www\.ocr\.org\.uk', re.I)


def scan(run, cache):
    stats = Counter()
    available = {path.name.split('.')[0] for path in (cache / 'text').glob('*.json.z')}
    with (run / 'last-pages.jsonl').open('w') as out:
        for paper, questions in published():
            owners = defaultdict(dict)
            for q in questions:
                sha, offset, kind = identify(q, paper, 'ms', available, {})
                if kind not in ('pinned', 'original'):
                    continue
                for area in regions(q.get('provenance') or {}, 'ms'):
                    owners[sha][page_index(area, offset)] = q['question_id']
            for sha, used in owners.items():
                stats['documents'] += 1
                text = json.loads(zlib.decompress((cache / 'text' / (sha + '.json.z')).read_bytes()))
                final = max(used)
                doc = None
                for index in range(final + 1, len(text)):
                    lines = text[index]
                    content = ' '.join(' '.join(z[-1] for z in lines if .094 < z[1] < .9).split())
                    flag = 'text'
                    if CONTACT.search(content) and len(content) < 1000:
                        flag = 'footer'
                    elif len(content) < 85:
                        path = cache / 'pdf' / (sha + '.pdf')
                        if not path.exists():
                            flag = 'check'
                        else:
                            if doc is None:
                                if sha256(path.read_bytes()).hexdigest() != sha:
                                    raise ValueError(sha)
                                doc = fitz.open(path)
                            _, ink = measure(doc[index])
                            flag = 'graphic' if ink >= .004 else 'sparse'
                    stats[flag] += 1
                    print(json.dumps([used[final], sha, index+1, flag, len(content)],
                                     separators=(',', ':')), file=out)
                if doc is not None:
                    doc.close()
    print(json.dumps(stats, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=protected)
    parser.add_argument('cache', type=protected)
    args = parser.parse_args()
    scan(args.run, args.cache)
