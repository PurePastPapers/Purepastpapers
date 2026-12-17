"""Infer DfE GCSE maths content tags for a bank that only has component tags.

Usage: python3 tools/tagging/tag_gcse_maths.py OCR_GCSE_MATHS_J560 OCR_J560 [--cv] [--write]
Trains on Edexcel 1MA1 and AQA 8300 reviewed tags.
"""
import json, re, sys, random
sys.path.insert(0, __import__('os').path.dirname(__file__))
from textclf import DATA, questions, with_context, clean, build_model, predict, pack_files
from gcse_maths_rules import RULES

TRAIN = ['EDX_GCSE_MATH_1MA1', 'AQA_GCSE_MATH_8300']
code = re.compile(r'_([NARGPS]\d+)$')

def training():
    X, Y = [], []
    for sid in TRAIN:
        items = list(questions(sid))
        ctx = with_context(items)
        for q, t in zip(items, ctx):
            cs = [m.group(1) for i in q['primary_spec_points'] if (m := code.search(i))]
            if cs and t:
                X.append(t); Y.append(cs)
    return X, Y

def main():
    sid, stem = sys.argv[1], sys.argv[2]
    X, Y = training()
    if '--cv' in sys.argv:
        idx = list(range(len(X))); random.seed(0); random.shuffle(idx)
        hit = n = 0
        for k in range(5):
            te = set(idx[k::5])
            vec, clf = build_model([X[i] for i in idx if i not in te], [Y[i][0] for i in idx if i not in te])
            tl = sorted(te)
            pr = predict(vec, clf, [X[i] for i in tl], RULES, [X[i].split(' || ')[0] for i in tl])
            hit += sum(p[0][0] in Y[i] for p, i in zip(pr, tl)); n += len(tl)
        print('cv top1', round(hit / n, 3), n)
        return
    vec, clf = build_model(X, [y[0] for y in Y])
    spec = json.loads((DATA / 'specs' / f'{sid}.json').read_text())
    tiers = {pt['id']: pt.get('tiers') for section in spec['sections']
             for topic in section['topics'] for pt in topic.get('points', [])}
    changed = 0
    for f in pack_files(sid):
        d = json.loads(f.read_text())
        items = d['questions']
        ctx = with_context(items)
        pr = predict(vec, clf, ctx, RULES, [clean(q.get('preview_text', '')) for q in items])
        for q, (labs, conf, basis) in zip(items, pr):
            old = q.get('primary_spec_points') or []
            if old and not all('_COMPONENT' in o for o in old):
                continue
            tier = q.get('tier')
            points = [f'{stem}_{label}' for label in labs]
            supported = [pid for pid in points if pid in tiers and
                         (not tier or not tiers[pid] or tier in tiers[pid])]
            if not supported:
                print('Review topic for', q['question_id'], tier, points)
                continue
            q['primary_spec_points'] = supported
            q['crossover_spec_points'] = [c for c in (q.get('crossover_spec_points') or []) if '_COMPONENT' not in c]
            prov = q.setdefault('provenance', {})
            prov['tag_review'] = 'model_inferred'
            prov['tag_basis'] = f'{basis}; trained on Edexcel 1MA1 and AQA 8300 reviewed tags'
            prov['tag_confidence'] = round(conf, 2)
            changed += 1
            if '--show' in sys.argv and random.random() < 0.01:
                print(labs, round(conf, 2), '|', clean(q.get('preview_text', ''))[:100])
        if '--write' in sys.argv:
            f.write_text(json.dumps(d, ensure_ascii=False, indent=2 if f.read_text().startswith('{\n') else None) + ('\n' if f.read_text().endswith('\n') else ''))
    print('tagged', changed)

main()
