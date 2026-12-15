"""Plan blind work by paper. A packet is a worklist, never a review assignment."""
from collections import defaultdict
from pathlib import Path
import csv
import sys

from ledger import DOC, data, sample

BENCHMARKS = {
    'H01':['AQA_7037_2022_JUNE_01','EDX_9HI0_2019_JUNE_1H'],
    'M01':['EDX_9MA0_2019_JUNE_01'],
    'B01':['EDX_9BN0_2023_JUNE_03'],
    'M02':['EDX_9MA0_2024_JUNE_31'],
    'B02':['EDX_9BN0_2017_JUNE_02'],
    'H02':['EDX_9HI0_2020_OCTOBER_2H','EDX_9HI0_2020_OCTOBER_33','EDX_9HI0_2024_JUNE_2H',
           'EDX_9HI0_2025_JUNE_1H','EDX_9HI0_2025_JUNE_33'],
    'G02':['AQA_7037_2023_JUNE_02'],
    'M03':['EDX_9MA0_2024_JUNE_32','EDX_9MA0_2023_JUNE_32'],
    'B03':['EDX_9BN0_2022_JUNE_03'],
    'B04':['EDX_9BN0_2022_JUNE_01','EDX_9BN0_2025_JUNE_01'],
    'G03':['AQA_7037_2021_NOVEMBER_01'],
    'M04':['EDX_9MA0_2018_JUNE_02','EDX_9MA0_2019_JUNE_31','EDX_9MA0_2021_NOVEMBER_31',
           'EDX_9MA0_2024_JUNE_02','EDX_9MA0_2025_JUNE_01','EDX_9MA0_2025_JUNE_31'],
    'B05':['EDX_9BN0_2018_JUNE_03'],
    'B06':['EDX_9BN0_2024_JUNE_02'],
    'M05':['EDX_9MA0_2023_JUNE_01'],
    'M06':['EDX_9MA0_2020_OCTOBER_32','EDX_9MA0_2021_NOVEMBER_02'],
    'M07':['EDX_9MA0_SAMPLE_02'],
    'M08':['EDX_9MA0_SAMPLE_03'],
    'B07':['EDX_9BN0_SAMPLE_01'],
}


def group_units(rows):
    # Share one card's full dependencies and never split its sampled part IDs.
    groups = defaultdict(list)
    for r in rows:
        groups[r['card_id']].append(r['question_id'])
    batches = [[]]
    for card in groups.values():
        if batches[-1] and len(batches[-1]) + len(card) > 9:
            batches.append([])
        batches[-1].extend(card)
    return batches


def plan():
    rows = sample()
    by_paper = defaultdict(list)
    for row in rows.values():
        by_paper[row['paper_id']].append(row)
    packets = {}
    for name, papers in BENCHMARKS.items():
        values = sorted([r for p in papers for r in by_paper.pop(p)], key=lambda r:r['question_id'])
        if name=='G02':
            packets['G02p'] = [r['question_id'] for r in values[:5]]
            packets['G02q'] = [r['question_id'] for r in values[5:]]
        else:
            chunks = group_units(values)
            for i,batch in enumerate(chunks,1):
                packets[name if len(chunks)==1 else name+'_'+str(i)] = batch
    assert sum(map(len,packets.values())) == 222
    idx=0
    for pid, units in sorted(by_paper.items()):
        for batch in group_units(units):
            idx+=1
            packets[f'P{idx:04d}'] = batch
    all_ids = [k for batch in packets.values() for k in batch]
    assert len(all_ids) == len(set(all_ids)) == len(rows) and set(rows)==set(all_ids)
    for event in data('launches.json')['events']:
        if event['role'] in ('A','B'):
            assert set(event['ids'])==set(packets[event['packet']])
    return packets


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Python assertions must be enabled')
    packets = plan()
    path = DOC/'packets.tmp'
    with path.open('w',encoding='utf8',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['packet','ids','question_ids'])
        for name, ids in packets.items():
            writer.writerow([name,len(ids),'|'.join(ids)])
    path.replace(DOC/'packets.csv')
    if len(sys.argv)>1:
        work = Path(sys.argv[1])
        work.mkdir(parents=True,exist_ok=True)
        for name,ids in packets.items():
            dest=work/(name+'.txt')
            if dest.exists():
                assert set(dest.read_text().splitlines())==set(ids),name
            else:
                dest.write_text(''.join(k+'\n' for k in ids))
    print(len(packets),'packets,',max(map(len,packets.values())),'maximum sampled IDs per packet')
