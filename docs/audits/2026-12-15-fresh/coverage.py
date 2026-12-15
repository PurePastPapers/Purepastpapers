"""Summarise adjudicated outcomes separately from assignments and automatic checks."""
from collections import Counter, defaultdict
import csv
import json

SEVERITIES = ('critical','high','medium','low')
CATEGORIES = ('visuals','structure','scheme','report','metadata','delivery')


def coverage(doc, manifest, ledger, decisions):
    for filename, fields in [('coverage','subject board level qualification subject_id'),
                             ('subject-board','subject board')]:
        rollup(doc, manifest, ledger, decisions, filename, fields)


def rollup(doc, manifest, ledger, decisions, filename, fields):
    by_bank = defaultdict(list)
    for entry in ledger:
        row = manifest[entry[0]]
        by_bank[tuple(row[field] for field in fields.split())].append(entry)
    triage = {}
    if (doc/'automation/triage.csv').is_file():
        with (doc/'automation/triage.csv').open(encoding='utf-8',newline='') as f:
            triage = {r['question_id']:r['priority'] for r in csv.DictReader(f)}
        assert set(triage)==set(manifest)
    checked = set()
    if (doc/'local-retests.json').is_file():
        items = json.loads((doc/'local-retests.json').read_bytes())['items']
        checked = {r['question_id'] for r in items if r['fix']=='local regression checked'}
        assert all(decisions[key].get('defects') for key in checked)
    headings = (fields+' sampled_ids printed_questions '
                'pending_assignment assigned_awaiting_pair dual_reviewed awaiting_reconciliation '
                'fully_passed confirmed_affected_ids confirmed_affected_printed_questions defect_instances '
                'visuals structure scheme report metadata delivery fixed_and_independently_retested '
                'disputed unverified unresolved_among_dual still_open recommended_deeper_qa '
                'highest_critical highest_high highest_medium highest_low affected_per_dual provisional_priority '
                'automated_ids high_risk_flags locally_fixed_and_regression_checked').split()
    tmp = doc/(filename+'.tmp')
    results=[]
    ranks={}
    with tmp.open('w',encoding='utf8',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(headings)
        def parent(key):
            return manifest[key]['parent_question_id'] or key
        for group, entries in sorted(by_bank.items()):
            decisions_count = Counter(r[6] for r in entries)
            grouped = Counter('submitted' if r[4]=='submitted' else
                              'assigned' if r[2] or r[3] else 'pending' for r in entries)
            success = decisions_count['pass']
            fixed = decisions_count['retested']
            dual = grouped['submitted']
            affected, problems, gaps = set(), Counter(), set()
            worst = Counter()
            for key, *_ in entries:
                detail = decisions.get(key,{})
                defects = detail.get('defects',[])
                if detail.get('decision') in ('defect','retested'):
                    assert defects, key
                if defects:
                    affected.add(key)
                    worst[min((d['severity'] for d in defects),key=SEVERITIES.index)]+=1
                for problem in defects:
                    assert problem['dimension'] in CATEGORIES
                    assert problem['severity'] in ('low','medium','high','critical')
                    assert problem['evidence'].strip()
                    problems[problem['dimension']] += 1
                if detail.get('decision') == 'unverified' or detail.get('unverified'):
                    gaps.add(key)
            unresolved = dual - success - fixed
            advice = ('Resolve confirmed '+', '.join(d for d in CATEGORIES if problems[d])+' issues'
                      if problems and unresolved else
                      'Adjudicate conflicting findings' if decisions_count['disputed'] else
                      'Obtain missing source or rendering evidence' if gaps else
                      'Reconcile blind evidence' if decisions_count['awaiting reconciliation'] else
                      'Complete independent review before ranking' if dual<len(entries) else
                      'Check unsampled papers for confirmed patterns' if problems else
                      'No confirmed pattern in reviewed sample')
            risks = sum(triage.get(r[0])=='high' for r in entries)
            if risks:
                advice = 'Verify flagged source access and scheme alignment first. '+advice
            result = [*group,len(entries),len({parent(r[0]) for r in entries}),
                      grouped['pending'],grouped['assigned'],dual,decisions_count['awaiting reconciliation'],
                      success,len(affected),len({parent(k) for k in affected}),sum(problems.values()),
                      *[problems[d] for d in CATEGORIES],fixed,decisions_count['disputed'],len(gaps),
                      unresolved,len(entries)-success-fixed,advice]
            counts=[worst[level] for level in SEVERITIES]
            assert sum(counts)==len(affected)<=dual
            if affected:
                ranks[group]=tuple(n/dual for n in counts)
            result.extend([*counts, format(len(affected)/dual,'.4f') if dual else ''])
            results.append((group,result,risks,len(affected & checked)))
        # Rank only groups with evidence. Ties receive the same priority.
        priorities={key:i+1 for i,key in enumerate(sorted(set(ranks.values()), reverse=True))}
        for group, result, risks, local in results:
            result.append(priorities.get(ranks.get(group),''))
            result.extend([result[len(group)] if triage else '', risks if triage else '', local])
            assert len(result) == len(headings)
            out.writerow(result)
    tmp.replace(doc/(filename+'.csv'))
