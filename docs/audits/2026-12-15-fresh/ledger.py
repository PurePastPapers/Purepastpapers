"""Validate the frozen sample and rebuild its per-item review ledger.

Runs offline from the repository root. Only paired, quality-checked reviews
belong in reviews.jsonl. Keep individual blind submissions private until then.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import sys

from draw import PIN, SEED, SIZE, file_hash, save_json
from coverage import coverage

DOC = Path(__file__).resolve().parent
MANIFEST = '03607c850a6ac0599afbf64a4112752b86d7156d71742e14c5f781f1a8d204e7'
DIMENSIONS = ('visuals', 'structure', 'scheme', 'report', 'metadata', 'delivery')


def table(filename, key):
    with (DOC/filename).open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    result = {r[key]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError('Duplicate keys in ' + filename)
    return result


def data(filename):
    return json.loads((DOC/filename).read_bytes())


def lines(filename):
    path = DOC/filename
    return [json.loads(line) for line in path.read_bytes().splitlines()] if path.is_file() else []


def sample():
    meta = data('sample/draw.json')
    assert meta['catalogueCommit'] == PIN and meta['seed'] == SEED
    assert meta['manifestSha256'] == file_hash(DOC/'sample/manifest.csv') == MANIFEST
    for key in ('strata', 'counts'):
        suffix = 'csv' if key == 'strata' else 'json'
        assert file_hash(DOC/f'sample/{key}.{suffix}') == meta[key+'Sha256']
    manifest = table('sample/manifest.csv', 'question_id')
    assert len(manifest) == SIZE == meta['drawn']
    cells = table('sample/strata.csv', 'stratum')
    assert len(cells) == meta['strata']
    assert sum(int(x['population']) for x in cells.values()) == meta['eligible']
    assert Counter(r['stratum'] for r in manifest.values()) == {i:int(x['drawn']) for i,x in cells.items()}
    for r in manifest.values():
        cell = cells[r['stratum']]
        assert all(cell[k] == r[k] for k in meta['stratifyBy'])
        assert 0 < int(cell['drawn']) <= int(cell['population'])
    assert set(table('automation/by-id.csv', 'question_id')) == set(manifest)
    auto = data('automation/summary.json')
    assert auto['manifestSha256'] == MANIFEST and auto['catalogueCommit'] == PIN
    assert auto['ids'] == SIZE and auto['papers'] == meta['distinctPapers']
    return manifest


def assignments(manifest):
    launches = data('launches.json')
    assert launches['newDrawLaunches'] == len(launches['events'])
    assert launches['cumulativeMinimum'] == launches['historicalMinimum'] + len(launches['events'])
    rejected = {r['agent']:r for r in data('rejected.json')}
    assert len(rejected)==len(data('rejected.json'))
    agents, roles = set(), defaultdict(dict)
    retest_ids = set(table('retest-queue.csv', 'question_id'))
    for i, event in enumerate(launches['events'], 1):
        assert event['number'] == i
        agent, role = event['agent'], event['role']
        assert agent not in agents and event['model'] == 'gpt-6-luna' and event['effort'] == 'max'
        agents.add(agent)
        assert role in ('A','B','third','resource','edge','retest','fix')
        assert event['ids'] and len(set(event['ids'])) == len(event['ids'])
        if agent in rejected:
            invalid = rejected[agent]
            assert role in ('A','B') and invalid['role']==role and invalid['packet']==event['packet']
            assert set(invalid['receiptSha256'])==set(event['ids']) <= manifest.keys()
            assert invalid['reason'] and all(len(h)==64 for h in invalid['receiptSha256'].values())
            continue
        for key in event['ids']:
            assert key in (retest_ids if role=='retest' else manifest) and role not in roles[key], (key, role)
            assert agent not in roles[key].values()
            roles[key][role] = agent
    assert set(rejected) <= agents
    return roles, launches


def validate_record(record):
    assert record['baseline'] == PIN and set(record['dimensions']) == set(DIMENSIONS)
    for dim in DIMENSIONS:
        item = record['dimensions'][dim]
        assert item['status'] in ('pass','defect','unverified')
        assert item['severity'] in ('none','low','medium','high','critical','unknown')
        assert item['evidence'].strip()
        if item['status']=='pass':
            assert item['severity']=='none'
        if item['status'] == 'defect':
            assert item.get('fix') and item['severity'] != 'none'


def build():
    manifest = sample()
    roles, launches = assignments(manifest)
    receipts = data('receipts.json') if (DOC/'receipts.json').exists() else {}
    for key, records in receipts.items():
        assert key in manifest and set(records) <= {roles[key].get(n) for n in ('A','B')}
        assert all(len(h)==64 for h in records.values())
    reviews = defaultdict(dict)
    refs, submitted = set(), set()
    for record in lines('reviews.jsonl'):
        key, agent = record['question_id'], record['reviewer']
        role = next(n for n in ('A','B') if roles[key].get(n) == agent)
        assert (key, agent) not in submitted
        validate_record(record)
        evidence = tuple(record['dimensions'][d]['evidence'] for d in DIMENSIONS)
        assert evidence not in refs, (key, agent, 'duplicate review')
        refs.add(evidence)
        submitted.add((key,agent))
        reviews[key][role] = record
    assert all(set(pair) == {'A','B'} for pair in reviews.values())
    adjudicated = defaultdict(dict)
    for record in lines('adjudications.jsonl'):
        key, dim = record['question_id'], record['dimension']
        assert key in reviews and dim in DIMENSIONS and dim not in adjudicated[key]
        assert record['baseline'] == PIN and record['reviewer'] == roles[key]['third']
        assert record['evidence'] and record['rationale'].strip()
        assert record['status'] in ('pass','defect','unverified')
        if record['status']=='defect':
            assert record['fix'] and record['severity'] in ('low','medium','high','critical')
        adjudicated[key][dim] = record['status']
    supplemental = {}
    for record in lines('resource-checks.jsonl') + lines('edge-checks.jsonl'):
        key, dim = record['question_id'], record['dimension']
        assert key in reviews and dim in ('delivery','visuals') and (key,dim) not in supplemental
        role = 'resource' if dim=='delivery' else 'edge'
        assert record['baseline']==PIN and record['reviewer']==roles[key][role]
        assert record['evidence'] and record['rationale'].strip()
        assert record['status'] in ('defect','pass','unverified')
        if record['status']=='defect':
            assert record['fix'] and record['severity'] in ('low','medium','high','critical')
        supplemental[key,dim]=role,record['status']
    decisions = {}
    for item in lines('decisions.jsonl'):
        key = item['question_id']
        assert key not in decisions and key in reviews
        assert item['decision'] in ('pass','defect','unverified','disputed','retested')
        if item.get('third'):
            assert item['third'] == roles[key]['third'] and item['reason'].strip() and adjudicated[key]
        if 'reopened' in item and item['decision'] != 'disputed' and isinstance(item['reopened'],dict):
            assert (key,item['reopened']['scope']) in supplemental
        if item['decision'] != 'disputed':
            result = {}
            for dim in DIMENSIONS:
                states = {r['dimensions'][dim]['status'] for r in reviews[key].values()}
                if (key,dim) in supplemental:
                    role, result[dim]=supplemental[key,dim]
                    assert item[role]==roles[key][role] and item['reopened']['scope']==dim
                elif dim in adjudicated[key]:
                    assert item.get('third')
                    result[dim] = adjudicated[key][dim]
                else:
                    assert len(states)==1, (key,dim,'unresolved disagreement')
                    result[dim] = next(iter(states))
            defects = {d for d,v in result.items() if v=='defect'}
            gaps = {d for d,v in result.items() if v=='unverified'}
            assert defects == {r['dimension'] for r in item.get('defects',[])}, key
            assert gaps == set(item.get('unverified',[])), key
            if item['decision']=='retested':
                assert defects and not gaps and item.get('retestEvidence','').strip(), key
            else:
                assert item['decision'] == ('defect' if defects else 'unverified' if gaps else 'pass'), key
        if item['decision'] == 'retested':
            assert roles[key]['retest'] == item['retest'] and item['retest'] != item['writer']
        decisions[key] = item
    ledger, stats = [], Counter()
    for key, r in manifest.items():
        role = roles[key]
        pair = reviews.get(key)
        state = 'assigned' if any(n in role for n in ('A','B')) else 'pending'
        third = role.get('third','')
        if pair:
            state = 'submitted'
            verdict = decisions.get(key, {})
            conclusion = verdict.get('decision', 'awaiting reconciliation')
            disagree = any(pair['A']['dimensions'][d]['status'] != pair['B']['dimensions'][d]['status']
                           for d in DIMENSIONS)
            if disagree and not verdict.get('third'):
                assert conclusion in ('disputed', 'awaiting reconciliation')
            if conclusion == 'pass' and not verdict.get('third'):
                assert all(v['status']=='pass' for a in pair.values() for v in a['dimensions'].values())
        else:
            conclusion = 'pending'
        stats[state] += 1
        def private_state(n):
            if pair:
                return 'submitted'
            if n not in role:
                return 'pending'
            return 'received' if role[n] in receipts.get(key,{}) else 'assigned'
        ledger.append([key,r['paper_id'],role.get('A',''),role.get('B',''),
                       private_state('A'),private_state('B'),conclusion,third,role.get('retest',''),role.get('resource') or role.get('edge','')])
    coverage(DOC, manifest, ledger, decisions)
    tmp = DOC/'ledger.tmp'
    with tmp.open('w', encoding='utf8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow('question_id paper_id A B review_A review_B decision third retest supplemental'.split())
        writer.writerows(ledger)
    tmp.replace(DOC/'ledger.csv')
    progress = dict(label='NEW DRAW', seed=SEED, catalogueCommit=PIN, manifestSha256=MANIFEST,
                    ledgerSha256=file_hash(DOC/'ledger.csv'), coverageSha256=file_hash(DOC/'coverage.csv'),
                    subjectBoardSha256=file_hash(DOC/'subject-board.csv'),
                    launchLogSha256=file_hash(DOC/'launches.json'),
                    sample=SIZE, requiredIndependentReviews=SIZE*2,
                    privateRecordsAwaitingAcceptance=sum(len(r) for k,r in receipts.items() if k not in reviews),
                    privatePairsAwaitingAcceptance=sum(len(r)==2 and k not in reviews for k,r in receipts.items()),
                    acceptedIndependentReviews=len(submitted), dualSubmitted=stats['submitted'],
                    assignedAwaitingAcceptedPair=stats['assigned'], unassigned=stats['pending'],
                    decisions=dict(Counter(r[6] for r in ledger)), newDrawLaunches=launches['newDrawLaunches'],
                    cumulativeLaunchMinimum=launches['cumulativeMinimum'], historicalExact=launches['historicalExact'],
                    liveCap=launches['liveCap'], availableSubagentSlots=launches['platformSubagentSlots'])
    progress['evidenceSha256'] = {name:file_hash(DOC/name) for name in (
        'evidence.json','receipts.json','reviews.jsonl','adjudications.jsonl','decisions.jsonl',
        'iteration-checks.json','decode.json','viewport-checks.json','packets.csv','report-joins.json','example-summary.json','statistics-patterns.json',
        'resource-checks.jsonl','edge-checks.jsonl','booklet.json','history-edges.json','history-trims.json','scheme-footers.json','geography-patterns.json','geography-alternatives.json','mechanics.json','biology-trims.json','biology-headings.json',
        'local-retests.json','automation/triage.json','automation/triage.csv','automation/priority.csv','automation/links.csv','retest-queue.csv','retest-counts.json','rejected.json') if (DOC/name).is_file()}
    progress['rejectedReviews'] = sum(len(r['receiptSha256']) for r in data('rejected.json'))
    progress['assignedWithoutReceipt'] = stats['assigned'] - sum(k not in reviews for k in receipts)
    progress['idsWithOneReceipt'] = sum(len(v)==1 and k not in reviews for k,v in receipts.items())
    progress['idsWithConfirmedDefects'] = sum(bool(r.get('defects')) for r in decisions.values())
    progress['printedQuestionsWithConfirmedDefects'] = len({
        manifest[k]['parent_question_id'] or k for k,v in decisions.items() if v.get('defects')})
    progress['pendingFinalRetest'] = dict(Counter(
        r['scope'] for r in table('retest-queue.csv','question_id').values() if r['final_retest']=='pending'))
    progress['confirmedPatternCount'] = len({issue['systemic'] for r in decisions.values() for issue in r.get('defects',[])})
    progress['defectInstances'] = sum(len(r.get('defects',[])) for r in decisions.values())
    assert (progress['idsWithOneReceipt'] + progress['privatePairsAwaitingAcceptance']
            + progress['assignedWithoutReceipt'] + stats['pending'] + stats['submitted']) == SIZE
    save_json(DOC/'progress.tmp',progress)
    (DOC/'progress.tmp').replace(DOC/'progress.json')
    print(json.dumps(progress,indent=2))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Python assertions must be enabled')
    build()
