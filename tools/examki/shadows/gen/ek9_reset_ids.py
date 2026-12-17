import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
import json, sys
pid = sys.argv[1]; ids = set(sys.argv[2:]); p = os.path.join(_OUT, f'{pid}.json'); d = json.load(open(p))
for o in d:
    for s in o['shadows']:
        if s['shadow_id'] in ids:
            s['verification'].update(blind_solve_answer=None, blind_solve_match=None, blind_mark_score=None, notes='CHANGED after blind check: needs a new blind solve')
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False); print('reset', len(ids))
