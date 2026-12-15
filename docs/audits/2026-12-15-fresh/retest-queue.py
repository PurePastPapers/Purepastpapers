"""Record items that need an independent check on the final branch, including earlier work."""
import csv
import json
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from ledger import DOC, data, sample, lines
from draw import PIN, save_json

def build():
    manifest = sample()
    tasks = defaultdict(lambda:defaultdict(set))
    earlier = DOC.parent/'2026-12-14-stratified'
    for row in map(json.loads,(earlier/'findings.jsonl').read_text().splitlines()):
        if row['lead_decision']=='repair':
            tasks[row['question_id']]['checkpoint'].update(row['issues'])
    assert len(tasks)==83
    assert set(tasks)=={r['question_id'] for r in map(json.loads,(earlier/'retests.jsonl').read_text().splitlines())}
    def report_key(key, section, page):
        tasks[key]['report'].add(section+' p.'+str(page))
    for paper in data('report-joins.json')['reports']:
        if 'dashContinuation' in paper:
            dash=paper['dashContinuation']
            assert dash['question_id'] in manifest
            report_key(dash['question_id'],dash['section'],dash['page'])
        for section, _, page, _, _, sampled, outside in paper['joins']:
            for key in sampled:
                assert key in manifest
                report_key(key,section,page)
            for key in outside:
                assert key not in manifest
                report_key(key,section,page)
    tasks['EDX_9MA0_2024_JUNE_31_Q02_U04']['prompt'].add('QP p.6 scatter diagram')
    tasks['EDX_9MA0_2024_JUNE_31_Q06_U03']['scheme'].add('MS p.11 one-mark row and note')
    for n in range(1,6):
        tasks[f'EDX_9BN0_2017_JUNE_02_Q03_U{n:02}']['scheme'].add('MS p.10 whole total discrepancy notice')
    for row in data('scheme-footers.json'):
        assert row['question_id'] not in manifest
        tasks[row['question_id']]['scheme'].add('MS p.'+str(row['page'])+' final footer removed')
    for change in data('history-trims.json'):
        key=change['question_id']
        assert (key in manifest)==(change['scope']=='sampled')
        tasks[key]['scheme'].add('Start at the indicative content border on MS p.'+str(change['source_page']))
    for row in lines('decisions.jsonl'):
        for issue in row.get('defects',[]):
            if issue['systemic'] in ('geography-figure-text','geography-prompt-text'):
                tasks[row['question_id']]['delivery'].add('Accessible prompt and any figure alternatives')
            if issue['systemic']=='geography-margin':
                tasks[row['question_id']]['prompt'].add('Remove margin fragments and any clipped insert footer')
            if issue['systemic']=='tally-over-controls':
                tasks[row['question_id']]['delivery'].add('Single-card Save results and score controls')
    for entry in data('biology-trims.json')['schemes']:
        paper=entry['paper']
        path=DOC.parents[2]/'data/packs/biology'/(paper+'.json')
        for question in json.loads(path.read_bytes())['questions']:
            if str(question['question_number'])!=entry['number']:
                continue
            key=question['question_id']
            location='default' if key in entry['direct'] else 'expanded'
            tasks[key]['scheme'].add(location+' whole scheme ends before MS p.'+str(entry['excluded_page']))
    for entry in data('biology-headings.json')['schemes']:
        paper=entry['paper']
        label='Part' if entry['part'] else 'Whole'
        for q in json.loads((DOC.parents[2]/'data/packs/biology'/(paper+'.json')).read_bytes())['questions']:
            if int(q['question_number'])!=entry['number'] or entry['part'] not in (None,q['question_id']):
                continue
            tasks[q['question_id']]['scheme'].add(label+' table headings on MS p.'+str(entry['page']))
    for n in [10,11,12]:
        tasks[f'EDX_9BN0_2018_JUNE_03_Q07_U{n}']['scheme'].add('Separate table on MS pp. 26–27, self-marking only')
    for n in [5,7]:
        tasks[f'EDX_9BN0_2018_JUNE_03_Q07_U{n:02}']['delivery'].add('Results status clear of scheme')
    for part in ['Q02_P02','Q05_P01','Q05_P04','Q05_P05','Q06_P01','Q06_P02','Q06_P05']:
        tasks['AQA_7037_2021_NOVEMBER_01_'+part]['prompt'].add('Accessible wording and any insert figures')
    for part in ('Q05_U02','Q05_U03'):
        tasks['EDX_9MA0_2024_JUNE_32_'+part]['prompt'].add('QP p.12 projectile assumptions and variables')
    tasks['EDX_9MA0_2024_JUNE_32_Q01_U01']['metadata'].add('Weight, equilibrium, friction and textbook mapping')
    for entry in data('mechanics.json'):
        paper=entry['paper']
        pack=DOC.parents[2]/'data/packs/maths'/(paper+'.json')
        for q in json.loads(pack.read_bytes())['questions']:
            if not q.get('historical_only'):
                tasks[q['question_id']]['delivery'].add('Mechanics g and rounding instructions')
    booklet = data('booklet.json')
    exposed = []
    for paper in booklet['packPapers']:
        folder = 'fmaths' if 'FM0' in paper else 'maths'
        pack = DOC.parents[2]/'data/packs'/folder/(paper+'.json')
        exposed.extend(q['question_id'] for q in json.loads(pack.read_bytes())['questions'] if not q.get('historical_only'))
    assert hashlib.sha256(('\n'.join(sorted(exposed))+'\n').encode()).hexdigest()==booklet['eligibleIdsSha256']
    for key in exposed:
        tasks[key]['delivery'].add('Pearson P54458A booklet link')
    output = DOC/'retest-queue.tmp'
    counters = defaultdict(Counter)
    with output.open('w',newline='',encoding='utf8') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['question_id','scope','changes_before_draw','changes_after_draw','final_retest'])
        for key, work in sorted(tasks.items()):
            scope='sampled' if key in manifest else 'outside'
            early='|'.join(sorted(work.get('checkpoint',[])))
            fixes=' / '.join(k+' '+'|'.join(sorted(v)) for k,v in sorted(work.items()) if k!='checkpoint')
            writer.writerow([key,scope,early,fixes,'pending'])
            counters[scope]['distinctIds']+=1
            counters[scope]['priorFix']+=bool(early)
            counters[scope]['newFix']+=bool(fixes)
            counters[scope]['both']+=bool(early and fixes)
            for kind in work:
                if kind!='checkpoint':
                    counters[scope][kind]+=1
    output.replace(DOC/'retest-queue.csv')
    save_json(DOC/'retest-counts.json',dict(baseline=PIN,scope='Independent final retest backlog. No review, pass or retest credit.', counts=counters))
    print(dict(counters))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    build()
