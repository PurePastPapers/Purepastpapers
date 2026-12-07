"""Re-tag OCR A-level Maths H240 / MEI H640 questions to DfE content topics.

Usage: python3 tools/tagging/tag_alevel_maths.py [--cv] [--show N] [--write]
The OCR banks are image-only, so question text comes from tools/tagging/ocr_cache
(tools/tagging/ocr_question_text.py). A text model is trained on the reviewed
topic tags of AQA 7357 and Edexcel 9MA0 (both follow the DfE content letters
A-S, which are the OCR topics TP1-TM4), and predictions are limited to the
sections each OCR paper covers. Replaces the earlier keyword tags where the model is confident (MIN_CONF).
"""
import json, re, sys, random, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from textclf import questions, with_context, clean, build_model, pack_files, dump_like

TOPICS = ['TP1', 'TP2', 'TP3', 'TP4', 'TP5', 'TP6', 'TP7', 'TP8', 'TP9', 'TP10', 'TS1', 'TS2', 'TS3', 'TS4', 'TS5', 'TM1', 'TM2', 'TM3', 'TM4']
AQA = dict(zip('ABCDEFGHIJKLMNOPQRS', TOPICS))
EDX = dict(zip(['PURE_PROOF', 'PURE_ALG', 'PURE_COORD', 'PURE_SEQ', 'PURE_TRIG', 'PURE_EXP', 'PURE_DIFF', 'PURE_INT', 'PURE_NUM', 'PURE_VEC',
                'STATS_SAMP', 'STATS_DATA', 'STATS_PROB', 'STATS_DIST', 'STATS_HYP', 'MECH_UNITS', 'MECH_KIN', 'MECH_FORCES', 'MECH_MOM'], TOPICS))
PAPERS = {'OCR_ALEVEL_MATH_H240': ('OCR_H240', {'01': 'P', '02': 'PS', '03': 'PM'}),
          'OCR_ALEVEL_MATH_H640': ('OCR_H640', {'01': 'PM', '02': 'PS', '03': 'P'})}
OCR = Path(__file__).parent / 'ocr_cache'
MIN_CONF = 0.4  # replace an existing tag only when the model is at least this sure


def label(sid, pid):
    if sid.startswith('AQA'):
        m = re.match(r'AQA_MATH_([A-S])\d', pid)
        return AQA.get(m.group(1)) if m else None
    m = re.match(r'EDX_MATH_([A-Z]+_[A-Z]+)', pid)
    return EDX.get(m.group(1)) if m else None


def training():
    X, Y = [], []
    for sid in ['AQA_ALEVEL_MATH_7357', 'EDX_ALEVEL_MATH_9MA0']:
        items = list(questions(sid))
        for q, t in zip(items, with_context(items)):
            labs = [l for p in q.get('primary_spec_points') or [] if (l := label(sid, p))]
            if labs and len(t) > 20:
                X.append(t); Y.append(labs)
    return X, Y


def ocr_text(q, cache):
    t = q.get('preview_text') or ''
    return clean(cache.get(q['question_id'], '') if len(t) < 30 else t)


def main():
    X, Y = training()
    if '--cv' in sys.argv:
        idx = list(range(len(X))); random.seed(0); random.shuffle(idx)
        hit = n = 0
        for k in range(5):
            te = set(idx[k::5])
            vec, clf = build_model([X[i] for i in idx if i not in te], [Y[i][0] for i in idx if i not in te], C=10)
            tl = sorted(te)
            P = clf.predict(vec.transform([X[i] for i in tl]))
            hit += sum(p in Y[i] for p, i in zip(P, tl)); n += len(tl)
        print('cv top1', round(hit / n, 3), n)
    vec, clf = build_model(X, [y[0] for y in Y], C=10)
    cls = list(clf.classes_)
    show = int(sys.argv[sys.argv.index('--show') + 1]) if '--show' in sys.argv else 0
    for sid, (stem, comps) in PAPERS.items():
        cache = json.loads((OCR / f'{sid}.json').read_text())
        moved = collections.Counter(); total = 0; samples = []
        for f in pack_files(sid):
            raw = f.read_text(); d = json.loads(raw)
            items = d['questions']
            first = {}
            for q in items:
                first.setdefault(q.get('parent_question_id') or q['question_id'].rsplit('_', 1)[0], ocr_text(q, cache))
            for q in items:
                own = ocr_text(q, cache)
                stem_t = first.get(q.get('parent_question_id') or q['question_id'].rsplit('_', 1)[0], '')
                text = own if stem_t == own else own + ' || ' + stem_t[:160]
                if len(own) < 8:
                    continue
                ok = comps.get(str(q.get('component')), 'PSM')
                p = clf.predict_proba(vec.transform([text]))[0]
                order = [j for j in np.argsort(-p) if cls[j][1] in ok]
                top = cls[order[0]]
                labs = [top] + ([cls[order[1]]] if p[order[1]] >= 0.3 else [])
                new = [f'{stem}_{l}' for l in labs]
                old = q.get('primary_spec_points') or []
                total += 1
                if p[order[0]] < MIN_CONF and old:
                    continue  # weak prediction: keep the earlier keyword tag
                if new[0] not in old:
                    moved[(old[0].rsplit('_', 1)[-1] if old else '-', top)] += 1
                    samples.append((old, new, round(float(p[order[0]]), 2), own[:110]))
                q['primary_spec_points'] = new[:1]  # OCR bank tests expect one primary topic
                q['crossover_spec_points'] = new[1:]
                prov = q.setdefault('provenance', {})
                prov['tag_review'] = 'model_inferred'
                prov['tag_basis'] = 'text model on OCR question text, trained on AQA 7357 and Edexcel 9MA0 reviewed topic tags; limited to the topics the paper covers'
                prov['tag_confidence'] = round(float(p[order[0]]), 2)
            if '--write' in sys.argv:
                f.write_text(dump_like(raw, d))
        print(sid, 'tagged', total, 'changed', sum(moved.values()))
        print('  top moves', moved.most_common(12))
        random.seed(1)
        for s in random.sample(samples, min(show, len(samples))):
            print('  ', [o.rsplit('_', 1)[-1] for o in s[0]], '->', [o.rsplit('_', 1)[-1] for o in s[1]], s[2], '|', s[3])


main()
