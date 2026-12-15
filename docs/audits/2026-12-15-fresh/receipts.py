"""Record a digest and ID only. Does not accept, score or publish a blind verdict."""
import json
from hashlib import sha256
from pathlib import Path
import sys
from draw import save_json
from ledger import DOC, assignments, sample, data, lines


def receive(folder):
    roles, log = assignments(sample())
    accepted = {(r['question_id'],r['reviewer']) for r in lines('reviews.jsonl')}
    stored = DOC/'receipts.json'
    records = data(stored.name) if stored.exists() else {}
    rejected = {r['agent'] for r in data('rejected.json')}
    for event in log['events']:
        agent, role = event['agent'], event['role']
        path = folder/agent/'verdicts.jsonl'
        if agent in rejected or not path.exists() or role not in ('A','B'):
            continue
        keys = set()
        for line in path.read_bytes().splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            key = record['question_id']
            assert key not in keys and roles[key].get(role)==agent==record['reviewer'].removeprefix('/root/')
            keys.add(key)
            digest = sha256(line).hexdigest()
            if (key,agent) in accepted and agent in records.get(key,{}):
                assert records[key][agent]==digest, (key,agent,'submission changed after acceptance')
            records.setdefault(key,{})[agent] = digest
    ordered = {key:dict(sorted(records[key].items())) for key in sorted(records)}
    save_json(stored.with_suffix('.tmp'),ordered)
    stored.with_suffix('.tmp').replace(stored)
    print(sum(map(len,records.values())),'private records,',len(records),'IDs,',
          sum(len(v)==2 for v in records.values()),'potential pairs for quality checks')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Python assertions must be enabled')
    receive(Path(sys.argv[1]))
