"""Which OCR maths parts build on an earlier part of the same question."""
import re

PARTREF = re.compile(r'\bparts?\s*((?:\([a-h]\)(?:\s*\([ivx]+\))?(?:\s*(?:,|and|or)\s*)?)+)', re.I)
ANSREF = re.compile(r'\b(?:answers?|results?|values?|expressions?|equations?|graphs?|sketch|work)\s+(?:to|from|in|of|for)\s+(?:part\s*)?(\([a-h]\)(?:\s*\([ivx]+\))?|\([ivx]+\))', re.I)
PREV = re.compile(r'\bhence\b|\b(?:use|using|from|with|compare|comparing|explain why|check|verify|comment on|interpret|why)\s+(?:that\s+)?your\s+(?:answers?|values?|results?)\b|'
                  r'\byour (?:expansion|graph|sketch|diagram|approximation|estimate|calculation|results?|equations?|model)\b|'
                  r'\b(?:this|these|that) (?:expansion|results?|approximation|estimate|identity)\b|\bthe result above\b|\bthe values? you found\b', re.I)
LBL = re.compile(r'\(([a-h])\)|\(([ivx]+)\)')


def parse_refs(blob, q, own):
    out = []
    for grp in re.findall(r'\([a-h]\)(?:\s*\([ivx]+\))?', blob):
        out.append(q + grp.replace(' ', ''))
    return out


def deps_for(units):
    """units: list of (label, question, text). Returns {label: [earlier labels]}."""
    res = {}
    for i, (label, q, text) in enumerate(units):
        earlier = [l for l, qq, _ in units[:i] if qq == q]
        if not earlier or '(' not in label:
            continue
        t = ' '.join(text.split())
        # drop the unit's own printed label at the start
        t = re.sub(r'^\d*\s*(?:\(\s*[a-h]\s*\)\s*)?(?:\(\s*[ivx]+\s*\)\s*)?', '', t)
        hits = set()
        letter = re.match(r'\d+(\([a-h]\))?', label)[1] or ''
        for m in PARTREF.finditer(t):
            for r in parse_refs(m[1], q, label):
                hits.update(e for e in earlier if e == r or e.startswith(r))
        for m in ANSREF.finditer(t):
            ref = m[1].replace(' ', '')
            r = q + (letter + ref if re.fullmatch(r'\([ivx]+\)', ref) else ref)
            hits.update(e for e in earlier if e == r or e.startswith(r))
        m = PREV.search(t)
        if not hits and m and not (re.match(r'your (?:graph|sketch|diagram)', m[0], re.I)
                                    and re.search(r'\b(?:sketch|draw|plot)\b', t[:m.start()], re.I)):
            hits.add(earlier[-1])
        hits.discard(label)
        if hits:
            res[label] = [e for e in earlier if e in hits]
    return res


