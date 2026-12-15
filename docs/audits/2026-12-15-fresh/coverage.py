"""Summarise adjudicated outcomes separately from assignments and automatic checks."""
from collections import Counter, defaultdict
import csv

CATEGORIES = ('visuals','structure','scheme','report','metadata','delivery')


def coverage(doc, manifest, ledger, decisions):
    by_bank = defaultdict(list)
    for entry in ledger:
        row = manifest[entry[0]]
        by_bank[row['subject'],row['board'],row['level'],row['qualification'],row['subject_id']].append(entry)
    headings = ('subject board level qualification subject_id sampled_ids printed_questions '
                'pending_assignment assigned_awaiting_pair dual_reviewed awaiting_reconciliation '
                'fully_passed confirmed_affected_ids confirmed_affected_printed_questions defect_instances '
                'visuals structure scheme report metadata delivery fixed_and_independently_retested '
                'disputed unverified unresolved_among_dual still_open recommended_deeper_qa').split()
    tmp = doc/'coverage.tmp'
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
            for key, *_ in entries:
                detail = decisions.get(key,{})
                defects = detail.get('defects',[])
                if detail.get('decision') in ('defect','retested'):
                    assert defects, key
                if defects:
                    affected.add(key)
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
            result = [*group,len(entries),len({parent(r[0]) for r in entries}),
                      grouped['pending'],grouped['assigned'],dual,decisions_count['awaiting reconciliation'],
                      success,len(affected),len({parent(k) for k in affected}),sum(problems.values()),
                      *[problems[d] for d in CATEGORIES],fixed,decisions_count['disputed'],len(gaps),
                      unresolved,len(entries)-success-fixed,advice]
            assert len(result) == len(headings)
            out.writerow(result)
    tmp.replace(doc/'coverage.csv')
