"""Group-propagated tags for set-text / option banks.

group_map(subject, rules, key) scans the bank, finds keyword hits per question
(own text + parent stem), and gives every question in the same group (key(q),
e.g. paper + section or paper + question) the group's most common hit.
Returns {question_id: [suffix]} for use as a config RESTRICT_FN.
"""
import json, re, collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from textclf import pack_files


def bank(subject):
    for f in pack_files(subject):
        d = json.loads(f.read_text())
        for q in d['questions']:
            yield q


def qnum(q):
    m = re.match(r'\d+', str(q.get('question_number') or ''))
    return int(m.group()) if m else 0


def group_map(subject, rules, key, fixed=None):
    """rules: [(suffix, regex)]; key: q -> group key or None; fixed: q -> suffix or None (wins)."""
    rx = [(s, re.compile(r, re.I)) for s, r in rules]
    qs = list(bank(subject))
    first = {}
    for q in qs:
        first.setdefault(q.get('parent_question_id'), q.get('preview_text') or '')
    votes = collections.defaultdict(collections.Counter)
    own = {}
    out = {}
    for q in qs:
        f = fixed(q) if fixed else None
        if f:
            out[q['question_id']] = [f]
            continue
        t = (q.get('preview_text') or '') + ' ' + (first.get(q.get('parent_question_id')) or '')
        k = key(q)
        if k is None:
            continue
        hits = collections.Counter()
        for s, r in rx:
            n = len(r.findall(q.get('preview_text') or ''))
            if n:
                hits[s] = n
            n2 = len(r.findall(t))
            if n2:
                votes[k][s] += n2
        if hits:
            own[q['question_id']] = hits.most_common(1)[0][0]
    for q in qs:
        if q['question_id'] in out:
            continue
        if q['question_id'] in own:
            out[q['question_id']] = [own[q['question_id']]]
            continue
        k = key(q)
        if k is not None and votes[k]:
            out[q['question_id']] = [votes[k].most_common(1)[0][0]]
    return out
