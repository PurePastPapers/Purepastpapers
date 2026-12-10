#!/usr/bin/env python3
"""Discover and verify assessments linked on OCR's public qualification pages."""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import html
import json
import re
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

BASE = 'https://www.ocr.org.uk'
HOSTS = {'ocr.org.uk', 'www.ocr.org.uk'}
ELEMENTS = re.compile(r'<h([34])\b[^>]*>(.*?)</h\1>|<li\b[^>]*>(.*?)</li>', re.S | re.I)
HREF = re.compile(r'<a\b[^>]*?href=["\']([^"\']+)["\']', re.I)
SERIES = re.compile(r'^(\d{4})\s*[-–]\s*([A-Za-z]+) series\b')


def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', text)).split())


def public_url(url, pdf=False):
    parts = urlparse(url)
    if parts.scheme != 'https' or parts.netloc not in HOSTS:
        raise ValueError(f'Expected a public OCR URL: {url}')
    if pdf and not re.fullmatch(r'/Images/[^/]+\.pdf', parts.path, re.I):
        raise ValueError(f'Expected an OCR Images PDF: {url}')
    return url


class PublicRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public_url(newurl, pdf=urlparse(req.full_url).path.lower().endswith('.pdf'))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def retrieve(url, pdf=False):
    public_url(url, pdf=pdf)
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for attempt in range(3):
        try:
            with urllib.request.build_opener(PublicRedirect()).open(request, timeout=45) as response:
                public_url(response.url, pdf=pdf)
                data = response.read()
                if pdf and not data.startswith(b'%PDF-'):
                    raise ValueError(f'Unexpected response while reading {url}')
                return data, response.headers.get('Last-Modified')
        except (OSError, ValueError):
            if attempt == 2:
                raise


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        file.write(data)
        temporary = Path(file.name)
    temporary.replace(path)


def write_json(path, value):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def entries(page):
    section, series = None, None
    for level, heading, li in ELEMENTS.findall(page):
        if level == '3':
            title = clean(heading).lower()
            section = ('live' if title.startswith('question papers, mark schemes')
                       else 'sample' if 'sample assessment' in title else None)
            series = 'Sample' if section == 'sample' else None
        elif level == '4':
            if section == 'live' and series and re.match(r'(?:unit group|other links)\b', clean(heading), re.I):
                continue  # H505 nests "Unit group N" lists inside each exam series
            match = SERIES.match(clean(heading))
            series = ((int(match[1]), match[2].title()) if section == 'live' and match
                      else 'Sample' if section == 'sample' else None)
        elif series and (link := HREF.search(li)):
            url = urljoin(BASE, html.unescape(link[1]))
            try:
                public_url(url, pdf=True)
            except ValueError:
                continue
            yield series, clean(li), url


def kind_of(label, series):
    label = label.lower().replace('’', "'")
    if re.search(r'erratum|post.?exam correction|correction notice', label):
        return 'erratum'
    if series == 'Sample' and re.search(r'question paper(?:,| and| &) +mark scheme', label):
        return 'sample_paper_scheme_and_booklet' if re.search(r'answer book(?:let)?', label) else 'sample_paper_and_scheme'
    if re.search(r'advance notice', label):
        return 'advance_notice'
    if re.search(r'answer book(?:let)?|answer sheet|\bpab\b', label):
        return 'answer_booklet'
    if re.search(r'formulae|formula booklet|data (?:booklet|sheet)', label):
        return 'data_sheet'
    if re.search(r'\binsert\b|source booklet|resource booklet|pre.release', label):
        return 'insert'
    for prefix, kind in (('question paper', 'question_paper'), ('mark scheme', 'mark_scheme'),
                         ("examiners' report", 'examiner_report'), ('examiner report', 'examiner_report')):
        if label.startswith(prefix):
            return kind
    return None


def component_of(label, qualification, components):
    for component in components:
        printed = (rf'{re.escape(qualification)}[AC]?\s*/\s*0?{int(component)}' if component.isdecimal()
                   else rf'{re.escape(component)}(?:\s*/\s*01)?')
        if re.search(rf'\b{printed}\b', label, re.I):
            return component
    return None


def listed_papers(page, config):
    qualification, components = config['qualification_code'], config['components']
    groups, shared = {}, {}
    for series, label, url in entries(page):
        kind = kind_of(label, series)
        if not kind:
            continue
        component = component_of(label, qualification, components)
        doc = {'availability': 'listed_public_pdf', 'label': label, 'url': url,
               'file_name': urlparse(url).path.rsplit('/', 1)[-1]}
        if kind == 'data_sheet' and not component:
            shared.setdefault(series, doc)
        if not component:
            continue
        documents = groups.setdefault((series, component), {})
        if kind in ('sample_paper_and_scheme', 'sample_paper_scheme_and_booklet'):
            names = ('question_paper', 'mark_scheme')
            if kind == 'sample_paper_scheme_and_booklet':
                names += ('answer_booklet',)
            for name in names:
                documents.setdefault(name, doc | {'contains': list(names)})
        elif kind in documents and documents[kind]['url'] != url:
            editions = documents[kind].setdefault('other_editions', [])
            if not any(item['url'] == url for item in editions):
                editions.append(doc)
        else:
            documents.setdefault(kind, doc)

    papers = []
    for (series, component), documents in sorted(groups.items(), key=lambda item: (
            str(item[0][0]), item[0][1])):
        sample = series == 'Sample'
        year, season = (None, 'Sample') if sample else series
        cid = components[component]
        series_key = 'SAMPLE' if sample else f'{year}_{season.upper()}'
        paper = {
            'paper_id': f'OCR_{qualification}_{series_key}_{component}', 'qualification_code': qualification,
            'component': component, 'component_title': cid['title'], 'year': year, 'series': season,
            'is_sample': sample, 'is_as': bool(config.get('is_as')), 'max_marks': cid.get('marks'),
            'duration_minutes': cid.get('minutes'), 'documents': documents,
        }
        if doc := documents.get('data_sheet') or shared.get(series):
            paper['data_sheet'] = doc
        required = ['question_paper', 'mark_scheme'] + ([] if sample else ['examiner_report'])
        if missing := [kind for kind in required if kind not in documents]:
            paper['unavailable'] = missing
        papers.append(paper)
    return papers


def verify_document(doc, sources, checked):
    target = sources / doc['file_name']
    meta = target.with_suffix('.meta.json')
    if target.is_file() and meta.is_file():
        metadata = json.loads(meta.read_text())
        if metadata['url'] != doc['url']:
            raise ValueError(f'Cached filename is shared by distinct URLs: {target.name}')
        data, modified = target.read_bytes(), metadata.get('last_modified')
    else:
        data, modified = retrieve(doc['url'], pdf=True)
        atomic_write(target, data)
        write_json(meta, {'url': doc['url'], 'last_modified': modified})
    if not data.startswith(b'%PDF-'):
        raise ValueError(f'Cached source is not a PDF: {target.name}')
    return {'availability': 'verified_public_pdf', 'verified_at': checked,
            'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'last_modified': modified}


def cache_supplemental_report(doc, sources):
    """Fetch a configured archival copy only if its published-source fingerprint matches."""
    path = sources / doc['file_name']
    if path.name != doc['file_name']:
        raise ValueError('Unexpected supplemental report filename')
    if path.is_file():
        data = path.read_bytes()
    elif doc['source_host'] == 'publisher':
        data, _ = retrieve(doc['url'], pdf=True)
    else:
        url = doc['url']
        link = urlparse(url)
        if (link.scheme != 'https' or link.netloc != 'pastpapers.papacambridge.com'
                or link.path != '/directories/OCR/OCR-pastpapers/upload/' + path.name):
            raise ValueError(f'Unexpected supplemental report URL: {url}')
        # These exact, fingerprinted archive URLs serve the PDF directly.
        # Deny redirects rather than expanding the publisher discovery allowlist.
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.build_opener(NoArchiveRedirect()).open(request, timeout=45) as response:
            data = response.read()
    if not data.startswith(b'%PDF-') or hashlib.sha256(data).hexdigest() != doc['sha256']:
        raise ValueError(f'{path.name}: supplemental report differs from its source fingerprint')
    if not path.exists():
        atomic_write(path, data)


class NoArchiveRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def documents_in(paper):
    for doc in list(paper['documents'].values()) + ([paper['data_sheet']] if paper.get('data_sheet') else []):
        yield doc
        yield from doc.get('other_editions', [])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--page', type=Path, help='Use a local copy of the official assessment page')
    parser.add_argument('--paper', action='append', help='Limit discovery to this paper ID (repeatable)')
    parser.add_argument('--list-only', action='store_true', help='Inventory public links without downloading PDFs')
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    page = args.page.read_text() if args.page else retrieve(config['assessment_url'])[0].decode('utf-8', 'replace')
    papers = listed_papers(page, config)
    if not papers:
        parser.error('No listed public documents matched the qualification and components')
    if args.paper:
        ids = {item['paper_id'] for item in papers}
        if unknown := set(args.paper) - ids:
            parser.error(f'Unknown paper IDs: {sorted(unknown)}')
        papers = [item for item in papers if item['paper_id'] in args.paper]
    checked = dt.date.today().isoformat()
    if not args.list_only:
        by_url = {doc['url']: doc for paper in papers for doc in documents_in(paper)}
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
            jobs = {pool.submit(verify_document, doc, args.sources, checked): url for url, doc in by_url.items()}
            verified = {jobs[job]: job.result() for job in concurrent.futures.as_completed(jobs)}
        for paper in papers:
            for doc in documents_in(paper):
                doc.update(verified[doc['url']])
    # Some OCR-authored reports are absent from the current qualification listing.
    # Add only digest-pinned exceptions, keeping the hosting service visible.
    for extra in config.get('supplemental_reports', []):
        applicable = [p for p in papers if p['paper_id'] in extra['paper_ids'] and 'examiner_report' not in p['documents']]
        if applicable and not args.list_only:
            cache_supplemental_report(extra['document'], args.sources)
        for paper in applicable:
            paper['documents']['examiner_report'] = dict(extra['document'])
            missing = [kind for kind in paper.get('unavailable', []) if kind != 'examiner_report']
            if missing:
                paper['unavailable'] = missing
            else:
                paper.pop('unavailable', None)
    write_json(args.output, {'qualification': config['qualification_code'], 'checked_at': checked,
                             'assessment_url': config['assessment_url'], 'papers': papers})
    print(f"{config['qualification_code']}: {len(papers)} booklets, "
          f"{sum(bool(paper.get('unavailable')) for paper in papers)} with missing documents")


if __name__ == '__main__':
    main()
