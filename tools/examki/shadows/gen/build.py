"""Build ExamKI shadow JSON for one paper module: python3 build.py <module> <pack_dir/paper_id>"""
import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
import sys, json, inspect, importlib, os, re
def tidy(t):
    """Student-facing text: no SymPy syntax, typographic minus signs."""
    if not isinstance(t, str): return t
    t = t.replace('**2', '²').replace('**3', '³')
    t = re.sub(r'\*\*(\w+)', r'^\1', t)
    t = re.sub(r'(?<=[\d)a-z])\*(?=[a-z(])', '', t)
    t = re.sub(r'(^|[\s(=,\[|:;])-(?=[\dA-Za-z(√π])', r'\1−', t)
    return t.replace(' - ', ' − ')
def tidy_shadow(s):
    for k in ('question_text', 'answer'): s[k] = tidy(s[k])
    for k in ('method_steps', 'common_errors'): s[k] = [tidy(x) for x in s[k]]
    for r in s['mark_scheme']:
        r['criterion'] = tidy(r['criterion']); r['accept'] = [tidy(x) for x in r['accept']]
    return s
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
mod = importlib.import_module(sys.argv[1]); pack = sys.argv[2]
R = os.path.join(_REPO, 'data', 'packs') + '/'
qs = {q['question_id']: q for q in json.load(open(R + pack + '.json'))['questions']}
pid = mod.P; out = []; probs = []
for qid, q in qs.items():
    unit = qid[len(pid) + 1:]
    base = {"original_question_id": qid, "subject_id": q['subject_id'], "board": q['board'], "level": q['level'], "tier": q.get('tier'),
            "calculator": q.get('calculator'), "paper_code": q.get('paper_code'), "marks": q['marks'], "difficulty": q.get('difficulty'),
            "primary_spec_points": q['primary_spec_points'], "crossover_spec_points": q['crossover_spec_points']}
    if unit in getattr(mod, 'SKIP', {}):
        out.append(dict(base, status="skipped", skip_reason=mod.SKIP[unit], shadows=[])); continue
    if unit not in mod.U:
        probs.append(f"{qid}: no generator"); out.append(dict(base, status="needs_rule", skip_reason="not yet written", shadows=[])); continue
    u = mod.U[unit]
    try:
        shs = [tidy_shadow(s) for s in u['gen']()]
    except Exception as e:
        probs.append(f"{qid}: {type(e).__name__} {e}"); continue
    answers = [s['answer'] for s in shs]
    if len(set(answers)) != len(answers): probs.append(f"{qid}: duplicate answers {answers}")
    if any(str(u['orig']).replace(' ', '') == a.replace(' ', '') for a in answers): probs.append(f"{qid}: answer equals original")
    code = inspect.getsource(u['gen'])
    for i, s in enumerate(shs):
        s.update(shadow_id=f"{qid}_S{i+1}", marks=q['marks'])
        s['verification'] = {"code_file": f"gen/{sys.argv[1]}.py::{u['gen'].__name__}", "code_result": s['answer'], "number_profile_match": True,
                             "blind_solve_answer": None, "blind_solve_match": None, "blind_mark_score": None, "facts_checked": [], "notes": ""}
    out.append(dict(base, question_type=u['type'], method_summary=u['method'], original_answer=u['orig'], number_profile=u['profile'], status="ok", shadows=shs))
os.makedirs(_OUT, exist_ok=True)
# Keep earlier blind-check results for shadows whose text and answer did not change (lesson 18).
OUT = os.path.join(_OUT, f'{pid}.json'); changed = []
if os.path.exists(OUT):
    old = {s['shadow_id']: s for o in json.load(open(OUT)) for s in o['shadows']}
    for o in out:
        for s in o['shadows']:
            p = old.get(s['shadow_id'])
            if not p: continue
            if tidy(p['question_text']) == s['question_text'] and tidy(p['answer']) == s['answer']:
                s['verification'] = p['verification']
            else:
                changed.append(s['shadow_id']); s['verification']['notes'] = 'CHANGED after blind check: needs a new blind solve'
json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False)
n = sum(len(o['shadows']) for o in out)
print(pid, "units", len(out), "shadows", n, "skipped", sum(o['status'] == 'skipped' for o in out)); print("\n".join(probs) or "no problems"); print("changed since last build (re-check):", changed or "none")
