"""Additional automated triage. Run from the pinned worktree with an external source cache.

Usage: python3 -B /path/to/screen.py /path/to/sources /path/to/probes [--probe]
No network by default. Reuse the frozen inventory, region flags, image validation and
the latest recorded HTTP observations. Counts are leads, never content verdicts.
"""
import argparse
import csv
import hashlib
import json
import re
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit, urldefrag, unquote, quote
from urllib.request import HTTPRedirectHandler, Request, build_opener
from scan import DOC, check_source, read
from draw import file_hash, PIN
from ledger import sample

OUT = DOC / 'automation'
HOSTS = {'qualifications.pearson.com', 'www.ocr.org.uk', 'cdn.sanity.io', 'www.aqa.org.uk',
         'www.eduqas.co.uk', 'pastpapers.download.wjec.co.uk', 'filestore.aqa.org.uk',
         'www.wjec.co.uk', 'ocr.org.uk', 'www.cambridgeinternational.org',
         'pmt.physicsandmathstutor.com', 'pastpapers.papacambridge.com', 'cdn.savemyexams.com',
         'www.oxfordaqa.com', 'revisionworld.com', 'imslp.org', 'acechemistry.co.uk', 'pastpapers.co'}
LIMIT = defaultdict(lambda: threading.BoundedSemaphore(3))
COOLDOWN = set()
TYPES = {'full_paper_pdf_url':'paper', 'full_mark_scheme_pdf_url':'scheme',
         'examiner_report_url':'report', 'question_source_url':'paper',
         'scheme_source_url':'scheme', 'source_bundle_url':'bundle',
         'source_paper_url':'paper', 'source_mark_scheme_url':'scheme'}
CACHE = {'paper':'question_paper', 'scheme':'mark_scheme', 'report':'examiner_report',
         'insert_pdf_url':'insert', 'insert_url':'insert'}
SHA = {'paper':'question_source_sha256', 'scheme':'scheme_source_sha256',
       'report':'report_source_sha256', 'insert_pdf_url':'insert_source_sha256',
       'insert_url':'insert_source_sha256'}


def allowed(url):
    u = urlsplit(url)
    return u.scheme == 'https' and u.hostname in HOSTS and not u.username and not u.password and u.port in (None,443)


class ListedHostsOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError('unverified destination')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def probe(url):
    host = urlsplit(url).hostname
    with LIMIT[host]:
        if host in COOLDOWN:
            return 'rate-limited'
        time.sleep(.28)
        try:
            # Browsers percent-encode spaces and Unicode in pasted publisher links.
            req = Request(quote(url, safe=":/?&=%+;,@!$'()*-._~"), headers={'Range':'bytes=0-1023', 'Accept-Encoding':'identity',
                                        'User-Agent':'PurePastPapers public document link check/1.0'})
            with build_opener(ListedHostsOnly).open(req, timeout=8) as resp:
                start = resp.read(1024)
                if b'%PDF-' in start:
                    return 'pdf-header'
                if start.startswith(b'PK\x03\x04'):
                    return 'zip-header'
                return 'other-response'
        except HTTPError as e:
            if e.code == 429:
                COOLDOWN.add(host)
            return 'http-' + str(e.code)
        except (OSError, ValueError, EOFError):
            return 'unreachable'


def records(path):
    with path.open(encoding='utf-8',newline='') as f:
        yield from csv.DictReader(f)


def save(name, rows, fields):
    dest = OUT/name
    tmp = dest.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as f:
        writer = csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(dest)


def walk_urls(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if isinstance(v,str) and (k.endswith('_url') or k in ('url','href')) and not v.endswith('.webp'):
                yield TYPES.get(k,k),v
            elif isinstance(v,(list,dict)):
                yield from walk_urls(v)
    elif isinstance(obj,list):
        for v in obj:
            yield from walk_urls(v)


def fingerprint(url):
    return hashlib.sha256(url.encode()).hexdigest()


def scan(args):
    check_source()
    manifest = sample()
    cached = {r['question_id']:r for r in records(OUT/'by-id.csv')}
    auto = read(OUT/'summary.json')
    decoded = read(DOC/'decode.json')
    assert set(cached)==set(manifest) and auto['catalogueCommit']==decoded['baseline']==PIN
    assert auto['manifestSha256']==decoded['manifestSha256']==file_hash(DOC/'sample/manifest.csv')
    assert decoded['entries']==decoded['decoded']==auto['assets']['verifiedKeys'] and not decoded['failures']
    interleaved = {r[k] for r in auto['interleavedSchemeCandidates'] for k in ('inside','surrounding')}
    reports = read('data/reports/index.json')['papers']
    papers = {p['paper_id']:p for sid in sorted({r['subject_id'] for r in manifest.values()})
              for p in read(Path('data/papers')/(sid+'.json'))}
    grouped = defaultdict(dict)
    for p in records(OUT/'papers.csv'):
        grouped[p['pack']][p['paper_id']]=p
    flags = defaultdict(set)
    links = defaultdict(set)
    uses = defaultdict(set)
    files = {}
    names = {}
    matched = defaultdict(set)
    for file,meta in sorted(grouped.items()):
        path = Path('data/packs')/file
        assert file_hash(path)==next(iter(meta.values()))['pack_sha256']
        pack=read(path)
        for p in pack['papers']:
            pid = p['paper_id']
            if pid in meta:
                papers[pid]={**papers.get(pid,{}),**p}
        for q in pack['questions']:
            key=q['question_id']
            if key not in manifest or q['paper_id'] not in meta:
                continue
            assert key not in names
            row=manifest[key]
            pid=names[key]=row['paper_id']
            assert q['paper_id']==pid
            p=papers[pid]
            pv=q.get('provenance') or {}
            c=q.get('content') or {}
            ctx=q.get('context') or {}
            f=flags[key]
            base=cached[key]
            if base['flags']:
                f.add('baseline-flag')
            for field,flag in [('shared_prompt','shared-prompt'),('broad_report_candidate','report-scope'),
                               ('requires_linked_context','linked-part')]:
                if base[field]=='1':
                    f.add(flag)
            if key in interleaved:
                f.add('interleaved-scheme')
            if not int(base['asset_keys']):
                f.add('non-catalogue-display')
            # Compare to the printed reference only where the scheme gives a question number.
            ref=str(q.get('scheme_question_number') or '').strip()
            number=str(row['question_number'])
            m=re.match(r'^Q?0*(\d+)(?:[.(a-z ]|$)',ref,re.I)
            if m and number.isdigit() and int(m[1])!=int(number):
                f.add('scheme-number')
            if q.get('part_label') and q.get('scheme_scope') in ('full_question','parent_part'):
                f.add('broader-scheme')
            if pv.get('part_scheme_tariff_discrepancy') or pv.get('scheme_fallback'):
                f.add('scheme-exception')
            if q.get('scheme_marks') is not None and str(q['scheme_marks'])!=str(row['marks']):
                f.add('tariff-difference')
            if ctx.get('required_stimulus_unavailable'):
                f.add('unavailable-stimulus')
            for item in ctx.get('figures') or []:
                if isinstance(item,dict) and item.get('source')=='insert' and not any(item.get(k) for k in ('image_url','url','transcript','data_table')):
                    f.add('unresolved-insert')
            text=' '.join(str(x or '') for x in (q.get('preview_text'),c.get('question_html'),c.get('question_image_alt')))
            # Ignore instructions such as "give your answer in years" and rounding rules.
            earlier = re.search(r'\b(?:your (?:answer|result) (?:from|(?:to|in) (?:part\b|\())|using (?:the )?result (?:from|in)|previous part\b|using (?:your )?(?:answer (?:to|from) )?part\b)', text, re.I)
            if earlier:
                context = (q.get('depends_on_question_ids') or ctx.get('stem_image_url') or
                           ctx.get('stem_html') or ctx.get('shared_stem_html') or pv.get('context_regions'))
                f.add('check-prerequisite' if not context else 'verify-stem')
            resources=list(walk_urls(p))+list(walk_urls(ctx))+list(walk_urls(pv))+list(walk_urls(c))
            if re.search(r'\b(?:insert|source booklet|resource booklet|pre-release article)\b',text,re.I) and not (ctx.get('figures') or ctx.get('official_resources') or any(re.search('insert|booklet|article',k) for k,v in resources)):
                f.add('check-insert')
            if pid in reports and reports[pid].get('source_url'):
                resources.append(('report',reports[pid]['source_url']))
                if p.get('examiner_report_url') and urldefrag(p['examiner_report_url'])[0]!=urldefrag(reports[pid]['source_url'])[0]:
                    f.add('report-url-variant')
            for kind,url in set(resources):
                url=urldefrag(url.strip())[0]
                if not url or url.startswith(('data:','blob:')) or url.endswith('.webp'):
                    continue
                if url.startswith('assets/'):
                    if not Path(url).is_file():
                        f.add('missing-local-resource')
                    continue
                if not url.startswith(('http://','https://')):
                    f.add('relative-resource')
                    continue
                links[key].add((kind,url))
                uses[url].add((pid,kind))
                if kind in CACHE:
                    src=args.sources/(pid+'-'+CACHE[kind]+'.pdf')
                    if src.is_file():
                        if src not in files:
                            files[src]=file_hash(src)
                        expected=pv.get(SHA[kind])
                        if expected and files[src]==expected:
                            matched[key].add(kind)
                name=unquote(urlsplit(url).path.rsplit('/',1)[-1]).lower()
                if ((kind=='paper' and re.search(r'[-_](?:rms|ms|pef|er)[-_.]',name)) or
                    (kind=='scheme' and re.search(r'[-_](?:que|qp|pef|er)[-_.]',name))):
                    f.add('document-role')
            for field in ['source_regions','part_scheme_regions','scheme_regions','context_regions']:
                for b in pv.get(field) or []:
                    box=b.get('bbox') if isinstance(b,dict) else None
                    if not isinstance(box,list) or len(box)!=4 or not all(isinstance(i,(float,int)) for i in box):
                        continue
                    l,t,r,bottom=box
                    if not (l<r and t<bottom):
                        f.add('empty-crop')
                    elif max(box)<=1.001 and (min(box)<0 or r-l<.055 or bottom-t<.018):
                        f.add('crop-edge')
    assert set(names)==set(manifest)
    args.cache.mkdir(exist_ok=True,parents=True)
    log=args.cache/'observations.jsonl'
    states={r['digest']:r['state'] for r in records(OUT/'links.csv')} if (OUT/'links.csv').exists() else {}
    if log.exists():
        states.update(dict(json.loads(line) for line in log.read_text().splitlines()))
    queue=sorted((u for u in uses if allowed(u) and states.get(fingerprint(u)) in (None,'unchecked','request-error-InvalidURL','outside-publisher-list')),key=fingerprint)
    if args.probe:
        print('Unique links',len(uses),'observations needed',len(queue),flush=True)
        with ThreadPoolExecutor(12) as pool,log.open('a') as dest:
            jobs={pool.submit(probe,u):u for u in queue}
            for i,job in enumerate(as_completed(jobs),1):
                digest=fingerprint(jobs[job])
                try:
                    states[digest]=job.result()
                except Exception as exc:
                    # A malformed or interrupted response leaves that URL unverified.
                    states[digest]='request-error-'+type(exc).__name__
                print(json.dumps([digest,states[digest]]),file=dest,flush=True)
                if i in (10,50) or i%500==0:
                    print(i,dict(Counter(states.values())),flush=True)
    audit=[]
    for url,objects in uses.items():
        digest=fingerprint(url)
        state=states.get(digest,'unchecked' if allowed(url) else 'outside-publisher-list')
        states[digest]=state
        audit.append(dict(digest=digest,state=state,host=urlsplit(url).hostname,
                          roles='|'.join(sorted({k for pid,k in objects})),papers=len({pid for pid,k in objects})))
    save('links.csv',sorted(audit,key=lambda r:r['digest']),['digest','state','host','roles','papers'])
    high={'document-access','interleaved-scheme','scheme-exception','baseline-flag','unavailable-stimulus','unresolved-insert','missing-local-resource','empty-crop',
          'document-role','tariff-difference','scheme-number','check-insert','check-prerequisite','document-not-found'}
    result=[]
    for key in sorted(manifest):
        for kind,url in links[key]:
            state=states[fingerprint(url)]
            if state in ('http-404','http-410'):
                flags[key].add('report-not-found' if kind=='report' else 'document-not-found')
            elif state not in ('pdf-header','zip-header','other-response'):
                if kind in ('paper','scheme','insert_pdf_url','insert_url','bundle'):
                    flags[key].add('document-access')
                elif kind=='report':
                    flags[key].add('report-access')
        result.append(dict(question_id=key,priority='high' if flags[key]&high else 'review' if flags[key] else 'no-additional-flag',
                           flags='|'.join(sorted(flags[key])),cached_sha_matches='|'.join(sorted(matched[key])),
                           link_states='|'.join(sorted({kind+'='+states[fingerprint(url)] for kind,url in links[key]}))))
    save('triage.csv',result,list(result[0]))
    priority=[dict(subject=manifest[r['question_id']]['subject'], board=manifest[r['question_id']]['board'],
                   **r) for r in result if r['priority']=='high']
    save('priority.csv',priority,['subject','board',*result[0]])
    summary=dict(baseline=PIN,manifestSha256=auto['manifestSha256'],automatedIds=len(result),
                 reusedDecodeCount=decoded['decoded'],uniqueLinks=len(audit),states=Counter(r['state'] for r in audit),
                 priorities=Counter(r['priority'] for r in result),flags=Counter(x for items in flags.values() for x in items),
                 locallyMatchedSources=Counter(x for items in matched.values() for x in items),
                 scope='Triage only. A header does not verify document identity, completeness, access in the app or visual quality. Network errors are unverified.')
    (OUT/'triage.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(summary)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources',type=Path)
    parser.add_argument('cache',type=Path)
    parser.add_argument('--probe',action='store_true')
    if not __debug__:
        parser.error('Enable assertions')
    scan(parser.parse_args())
