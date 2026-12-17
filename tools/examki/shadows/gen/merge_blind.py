import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
import json, sys, shutil
pid = sys.argv[1]; p = os.path.join(_OUT, f'{pid}.json'); b = f'/tmp/ek/blind_{pid}/'
d = json.load(open(p)); a = {x['id']: x for x in json.load(open(b + 'answers.json'))}; m = {x['id']: x for x in json.load(open(b + 'marking.json'))}
bad = []
for o in d:
    for s in o['shadows']:
        i = s['shadow_id']; v = s['verification']
        if i not in a or i not in m: bad.append(i + " missing"); continue
        v['blind_solve_answer'] = a[i].get('final_answer', a[i].get('answer')); v['blind_mark_score'] = f"{m[i]['marks_awarded']}/{m[i]['marks_total']}"
        v['blind_solve_match'] = m[i]['marks_awarded'] == m[i]['marks_total']
        if a[i].get('ambiguities'): v['notes'] = ("blind checker: " + str(a[i]['ambiguities']))[:300]
        if not v['blind_solve_match']: bad.append(i)
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
for f in ('answers.json', 'marking.json'): shutil.copy(b + f, os.path.join(_OUT, f'{pid}.blind-{f}'))
print("not full marks / missing:", bad or "none")
