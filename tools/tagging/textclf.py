"""Shared helpers for inferring fine spec-point tags from preview text.

Train on banks that already carry reviewed fine tags, then predict for banks
that only carry paper/component tags. Keyword rules override weak predictions.
"""
import json, re
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_union

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'


def pack_files(subject_id):
    idx = json.loads((DATA / 'packs/index.json').read_text())['packs']
    return [DATA / 'packs' / p['file'] for p in idx if p['subject_id'] == subject_id]


def questions(subject_id):
    for f in pack_files(subject_id):
        for q in json.loads(f.read_text())['questions']:
            yield q


def clean(text):
    t = text or ''
    t = re.sub(r'\.{3,}|…+|_{2,}', ' ', t)
    t = re.sub(r'\[\d+\]', ' ', t)
    t = re.sub(r'\((?:[a-z]|i{1,3}|iv|v)\)\s*\((?:i{1,3}|iv|v)\)', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def with_context(items):
    """Prefix each part with its parent question's first-part stem."""
    first = {}
    for q in items:
        pid = q.get('parent_question_id')
        if pid and pid not in first:
            first[pid] = q.get('preview_text', '')
    out = []
    for q in items:
        own = clean(q.get('preview_text', ''))
        stem = first.get(q.get('parent_question_id'))
        out.append(own if not stem or stem == q.get('preview_text') else own + ' || ' + clean(stem)[:160])
    return out


def build_model(texts, labels, C=20):
    vec = make_union(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, token_pattern=r'[A-Za-z]+|\d+|[^\sA-Za-z\d.]'),
        TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), sublinear_tf=True, min_df=2))
    clf = LogisticRegression(C=C, max_iter=4000)
    clf.fit(vec.fit_transform(texts), labels)
    return vec, clf


def predict(vec, clf, texts, rules=(), own_texts=None):
    """Returns list of (labels, confidence, basis)."""
    P = clf.predict_proba(vec.transform(texts))
    cls = list(clf.classes_)
    out = []
    for i, t in enumerate(texts):
        order = np.argsort(-P[i])
        top, p1, p2 = cls[order[0]], P[i, order[0]], P[i, order[1]]
        own = (own_texts or texts)[i]
        hit = next((lab for pat, lab in rules if re.search(pat, own, re.I)), None)
        if hit is None:
            hit = next((lab for pat, lab in rules if re.search(pat, t, re.I)), None)
        if hit and (p1 < 0.6 or hit == top):
            labs = [hit] + ([top] if top != hit and p1 >= 0.3 else [])
            out.append(([str(l) for l in labs], max(p1, 0.6) if hit == top else 0.55, 'keyword rule + text model'))
        else:
            labs = [top] + ([cls[order[1]]] if p2 >= 0.3 else [])
            out.append(([str(l) for l in labs], float(p1), 'text model'))
    return out


def dump_like(raw, data):
    """Serialise data with the same indent and trailing newline as raw."""
    indent = None
    if raw.startswith('{\n'):
        line = raw.split('\n', 2)[1]
        indent = len(line) - len(line.lstrip(' ')) or None
    return json.dumps(data, ensure_ascii=False, indent=indent) + ('\n' if raw.endswith('\n') else '')
