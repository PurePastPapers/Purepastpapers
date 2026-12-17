import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
import json, sys, os
pid = sys.argv[1]; d = json.load(open(os.path.join(_OUT, f'{pid}.json')))
os.makedirs(f'/tmp/ek/blind_{pid}', exist_ok=True)
q = []; s = []
for o in d:
    for sh in o['shadows']:
        q.append({'id': sh['shadow_id'], 'level': f"{o['board']} {o['level']} {o.get('tier') or ''} {'calculator' if o.get('calculator') else 'non-calculator' if o.get('calculator') is False else ''}".strip(), 'marks': sh['marks'], 'question_text': sh['question_text'], 'figures': sh['figures']})
        s.append({'id': sh['shadow_id'], 'mark_scheme': sh['mark_scheme']})
json.dump(q, open(f'/tmp/ek/blind_{pid}/questions.json', 'w'), indent=1, ensure_ascii=False)
json.dump(s, open(f'/tmp/ek/blind_{pid}/schemes.json', 'w'), indent=1, ensure_ascii=False)
print(len(q))
