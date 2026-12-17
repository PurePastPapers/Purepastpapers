"""Inventory figure fields. This is a triage check, not a judgment of accessibility."""
from collections import Counter
import json
from pathlib import Path
import sys

from draw import file_hash, save_json, INVENTORY
from ledger import DOC, sample

def inspect(inventory):
    assert file_hash(inventory) == INVENTORY
    eligible = {json.loads(row)['question_id'] for row in inventory.open()
                if 'AQA_7037_' in row or 'AQA_7036_' in row}
    manifest = sample()
    seen, counts, targets = set(), {'sampled':Counter(), 'outside':Counter()}, {}
    for pack in sorted((DOC.parents[2]/'data/packs/geography').glob('AQA_*.json')):
        for q in json.loads(pack.read_bytes())['questions']:
            key = q['question_id']
            if key not in eligible:
                continue
            assert key not in seen
            seen.add(key)
            bucket = 'sampled' if key in manifest else 'outside'
            stats = counts[bucket]
            stats['ids'] += 1
            figures = [f for f in q['context'].get('figures',[]) if f.get('image_url')]
            if figures:
                stats['withImages'] += 1
            stats['images'] += len(figures)
            labels = [f['label'] for f in figures if not any(f.get(k) for k in ('alt_text','transcript','data_table'))]
            if labels:
                stats['withLabelOnly'] += 1
                stats['labelOnlyImages'] += len(labels)
                targets[key] = dict(scope=bucket, figures=labels)
    assert seen == eligible
    return dict(description='Remaining AQA Geography figure labels without a dedicated text field. Check the prompt, other resources and publication rights before deciding.', counts=counts, candidates=targets)

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        sys.exit('Supply the pinned inventory.jsonl with assertions enabled.')
    result = inspect(Path(sys.argv[1]))
    print(result['counts'])
    save_json(DOC/'geography-alternatives.json',result)
