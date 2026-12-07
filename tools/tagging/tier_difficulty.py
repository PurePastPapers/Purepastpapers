"""Re-rate difficulty for a tiered GCSE maths bank from tier, position and tariff.

GCSE maths papers rise in demand through the paper, and the Higher tier starts
where Foundation ends (grades 4-5 overlap), so a mark-only estimate rates late
Higher questions too low. Score = position in paper (0-1) + 0.7 for Higher
+ 0.15 * min(marks, 6) / 6; easy < 0.55 <= medium < 1.2 <= hard.
Usage: python3 tools/tagging/tier_difficulty.py OCR_GCSE_MATHS_J560 [--write]
"""
import json, sys, collections
sys.path.insert(0, __import__('os').path.dirname(__file__))
from textclf import pack_files
BASIS = 'Tier, position in paper and printed tariff'
sid = sys.argv[1]
change = collections.Counter()
for f in pack_files(sid):
    raw = f.read_text(); d = json.loads(raw)
    last = collections.defaultdict(int)
    for q in d['questions']:
        last[q['paper_id']] = max(last[q['paper_id']], int(q['question_number']))
    for q in d['questions']:
        if q.get('tier') not in ('Foundation', 'Higher'):
            continue
        s = int(q['question_number']) / last[q['paper_id']] + (0.7 if q['tier'] == 'Higher' else 0) + 0.15 * min(q.get('marks') or 1, 6) / 6
        new = 'easy' if s < 0.55 else 'medium' if s < 1.2 else 'hard'
        change[(q['tier'], q['difficulty'], new)] += 1
        q['difficulty'] = new
        q.setdefault('provenance', {})['difficulty_basis'] = BASIS
    if '--write' in sys.argv:
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2 if raw.startswith('{\n') else None) + ('\n' if raw.endswith('\n') else ''))
for k in sorted(change): print(k, change[k])
