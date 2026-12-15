"""Register actual launches only. Reads each packet from a text file of IDs."""
from datetime import datetime, timezone
from pathlib import Path
from argparse import ArgumentParser
from draw import save_json
from ledger import DOC, assignments, sample, table


def register(folder, events):
    manifest = sample()
    roles, log = assignments(manifest)
    retest_ids = set(table('retest-queue.csv','question_id'))
    names = {item['agent'] for item in log['events']}
    for arg in events:
        agent, packet, role = arg.split(':')
        if role not in ('A','B','third','resource','edge','fix','retest') or agent in names:
            raise ValueError('Unknown role or duplicate launch')
        names.add(agent)
        ids = (folder/(packet+'.txt')).read_text().splitlines()
        if not ids or len(set(ids))!=len(ids) or set(ids)-(retest_ids if role=='retest' else manifest.keys()):
            raise ValueError('Invalid packet')
        for key in ids:
            if role in roles[key]:
                raise ValueError('Already assigned '+key+' to '+roles[key][role])
            roles[key][role] = agent
        log['newDrawLaunches'] += 1
        log['cumulativeMinimum'] = log['historicalMinimum'] + log['newDrawLaunches']
        log['events'].append(dict(number=log['newDrawLaunches'],agent=agent,packet=packet,role=role,
                                  model='gpt-6-luna',effort='max',logged=datetime.now(timezone.utc).isoformat(
                                      timespec='seconds'),ids=ids))
    save_json(DOC/'launches.tmp',log)
    (DOC/'launches.tmp').replace(DOC/'launches.json')
    print(log['newDrawLaunches'],'new launches, cumulative minimum',log['cumulativeMinimum'])


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('event',nargs='+',metavar='AGENT:PACKET:ROLE')
    if not __debug__:
        parser.error('Python assertions must be enabled')
    args = parser.parse_args()
    register(args.folder,args.event)
