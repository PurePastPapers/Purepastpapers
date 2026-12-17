r"""Give component-only banks fine topic tags from a per-subject keyword config.

Usage: python3 tools/tagging/tag_keyword_bank.py <config module in configs/> [--write] [--show N]

Config module defines SUBJECT, STEM, SOURCE_NOTE and SECTIONS:
  [{'code', 'title', 'components': [component codes] or None,
    'topics': [{'code', 'title', 'points': [(code, title, regex), ...]}]}]
Each question is scored against points of the sections its paper component
allows (own text weighted above parent stem). Questions with no keyword hit
are tagged by a text model trained on the keyword-tagged questions of the same
bank (restricted to allowed sections). Optional OLD_RE: regex for the bank's old paper/component point ids, group 1
= component code (default r'_COMPONENT_(\w+)$'). Writes the spec (component points
dropped), sets sp_prefix to STEM and records provenance.
"""
import json, re, sys, importlib, random, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'configs'))
import numpy as np
from textclf import DATA, pack_files, clean, build_model, dump_like

cfg = importlib.import_module(sys.argv[1])
WRITE = '--write' in sys.argv
SHOW = int(sys.argv[sys.argv.index('--show') + 1]) if '--show' in sys.argv else 0
pid = lambda sec, pt: f"{cfg.STEM}_{sec['code']}_{pt[0]}"

points = []  # (id, section, regex)
for sec in cfg.SECTIONS:
    for t in sec['topics']:
        for pt in t['points']:
            points.append((pid(sec, pt), sec, re.compile(pt[2], re.I)))
ids = [p[0] for p in points]
assert len(set(ids)) == len(ids), 'duplicate point ids'

OLD_RE = re.compile(getattr(cfg, 'OLD_RE', getattr(cfg, 'OLD_RX', r'_COMPONENT_(\w+)$')))  # OLD_RX: older name, no group; old paper/component point ids; group 1 = component

def comp_of(q):
    for o in q.get('primary_spec_points') or []:
        m = OLD_RE.search(o)
        if m and OLD_RE.groups:
            return m.group(1)
    return str(q.get('component') or '')

RESTRICT = getattr(cfg, 'RESTRICT', {})  # {(component, section): [point suffixes, main topic first]}

RESTRICT_FN = getattr(cfg, 'RESTRICT_FN', None)  # optional q -> [point suffixes, main topic first] or None

def restrict_of(q):
    if RESTRICT_FN:
        r = RESTRICT_FN(q)
        if r:
            return r
    return RESTRICT.get((comp_of(q), q.get('section') or ''))

def allowed(comp, q=None):
    out = [p for p in points if p[1].get('components') is None or comp in p[1]['components']]
    if q is not None and hasattr(cfg, 'ALLOW'):  # optional q -> section codes the question may be tagged to
        ok = cfg.ALLOW(q)
        if ok:
            out = [p for p in out if p[1]['code'] in ok]
    r = restrict_of(q) if q is not None else None
    if r:
        out = [p for p in out if any(p[0].endswith('_' + x) for x in r)]
    return out

files = pack_files(cfg.SUBJECT)
packs = [(f, json.loads(f.read_text())) for f in files]
ocr_path = Path(__file__).parent / 'ocr_cache' / f'{cfg.SUBJECT}.json'
OCR = json.loads(ocr_path.read_text()) if ocr_path.exists() else {}
for _, d in packs:
    for q in d['questions']:
        if not q.get('preview_text') and q['question_id'] in OCR:
            q['_ocr'] = OCR[q['question_id']]
items = [q for _, d in packs for q in d['questions']
         if all(OLD_RE.search(o) for o in (q.get('primary_spec_points') or []))]
first = {}
for q in items:
    first.setdefault(q.get('parent_question_id'), q.get('preview_text') or q.get('_ocr', ''))
def texts(q):
    own = clean(q.get('preview_text') or q.get('_ocr', ''))
    stem = first.get(q.get('parent_question_id')) if q.get('parent_question_id') else None
    return own, (clean(stem) if stem and stem != q.get('preview_text') else '')

result = {}
FIXED = getattr(cfg, 'FIXED', None)  # optional q -> point suffix(es), from paper structure (e.g. question number)
for q in items:
    if FIXED:
        fx = FIXED(q)
        if fx:
            fx = [fx] if isinstance(fx, str) else list(fx)
            result[q['question_id']] = ([f"{cfg.STEM}_{x}" for x in fx], 0.95, getattr(cfg, 'FIXED_BASIS', 'paper structure'))
            continue
    own, stem = texts(q)
    sc = collections.Counter()
    for i, sec, rx in allowed(comp_of(q), q):
        n = len(rx.findall(own)) * 2 + len(rx.findall(stem))
        if n: sc[i] = n
    if sc:
        best = sc.most_common(2)
        labs = [best[0][0]] + ([best[1][0]] if len(best) > 1 and best[1][1] >= best[0][1] and best[1][1] >= 2 else [])
        if getattr(cfg, 'SINGLE', False): labs = labs[:1]  # each question is about exactly one point
        result[q['question_id']] = (labs, 0.7 if best[0][1] >= 2 else 0.5, 'keyword rules')

# model fallback, trained on keyword-tagged questions
train = [(texts(q)[0] + ' ' + texts(q)[1], result[q['question_id']][0][0]) for q in items if q['question_id'] in result and result[q['question_id']][2] == 'keyword rules']
n_keyword = len(train)
rest = []
for q in items:
    if q['question_id'] in result:
        continue
    r = restrict_of(q)
    if r:
        result[q['question_id']] = ([f"{cfg.STEM}_{r[0]}"], 0.6, 'paper section topic')
    else:
        rest.append(q)
train = [(texts(q)[0] + ' ' + texts(q)[1], result[q['question_id']][0][0]) for q in items if q['question_id'] in result]
if rest and len(set(l for _, l in train)) > 1:
    vec, clf = build_model([t for t, _ in train], [l for _, l in train], C=5)
    cls = list(clf.classes_)
    P = clf.predict_proba(vec.transform([' '.join(texts(q)) for q in rest]))
    for q, row in zip(rest, P):
        ok = {i for i, _, _ in allowed(comp_of(q), q)}
        order = [j for j in np.argsort(-row) if cls[j] in ok]
        if order:
            result[q['question_id']] = ([cls[order[0]]], round(float(row[order[0]]), 2), 'text model trained on keyword-tagged questions in this bank')

cov = collections.Counter(l for v in result.values() for l in v[0][:1])
print(cfg.SUBJECT, 'items', len(items), 'keyword', n_keyword, 'other', len(result) - n_keyword, 'untagged', len(items) - len(result))
unused = [i for i in ids if i not in cov]
print('points never used:', len(unused), unused[:15])
if SHOW:
    print('first-tag counts:', ', '.join(f"{k.split('_', 2)[-1]}={v}" for k, v in sorted(cov.items())))
    random.seed(3)
    for q in random.sample(items, min(SHOW, len(items))):
        r = result.get(q['question_id'])
        print(' ', r and [x.split('_', 2)[-1] for x in r[0]], r and r[2][:4], '|', texts(q)[0][:100])

if WRITE:
    for f, d in packs:
        raw = f.read_text()
        for q in d['questions']:
            q.pop('_ocr', None)
            if q.get("provenance", {}).get("tag_review") == "source_reviewed":
                continue
            r = result.get(q['question_id'])
            if not r: continue
            one = getattr(cfg, 'ONE_PRIMARY', False)  # some bank tests expect a single primary point
            q['primary_spec_points'] = r[0][:1] if one else r[0]
            q['crossover_spec_points'] = (r[0][1:] if one else []) + [c for c in (q.get('crossover_spec_points') or []) if not OLD_RE.search(c)]
            prov = q.setdefault('provenance', {})
            prov['tag_review'] = 'model_inferred'
            prov['tag_basis'] = r[2]
            prov['tag_confidence'] = r[1]
        f.write_text(dump_like(raw, d))
    sp = DATA / 'specs' / f'{cfg.SUBJECT}.json'
    spec = json.loads(sp.read_text())
    spec['content_basis'] = cfg.SOURCE_NOTE
    spec['sections'] = [{'id': f"{cfg.STEM}_{s['code']}", 'code': s['code'], 'title': s['title'],
                         'topics': [{'id': f"{cfg.STEM}_{s['code']}_T{k+1}", 'code': t['code'], 'title': t['title'],
                                     'points': [{'id': pid(s, p), 'code': p[0], 'title': p[1]} for p in t['points']]}
                                    for k, t in enumerate(s['topics'])]} for s in cfg.SECTIONS]
    # drop points (and emptied topics/sections) that no question in the bank uses
    used = {i for _, d in packs for q in d['questions'] for i in (q.get('primary_spec_points') or []) + (q.get('crossover_spec_points') or [])}
    used.update(getattr(cfg, 'KEEP_POINTS', ()))
    for sec in spec['sections']:
        for t in sec['topics']:
            t['points'] = [p for p in t['points'] if p['id'] in used]
        sec['topics'] = [t for t in sec['topics'] if t['points']]
        # A board can also use T1 etc as a point code. Keep scored ids unchanged.
        for t in sec['topics']:
            if t['id'] in used and t['id'] in ids:
                t['id'] += '_TOPIC'
    spec['sections'] = [sec for sec in spec['sections'] if sec['topics']]
    spec['point_order'] = [i for i in ids if i in used]
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    subj = (DATA / 'subjects.json').read_text()
    subj = re.sub(r'("subject_id": "%s",(?:(?!"subject_id").)*?"sp_prefix": ")[^"]*"' % cfg.SUBJECT, r'\g<1>%s"' % cfg.STEM, subj, count=1, flags=re.S)
    (DATA / 'subjects.json').write_text(subj)
