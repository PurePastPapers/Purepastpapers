"""Rebuild GCSE AQA science examiner links without distributing report text.

Run python -m tools.reports.aqa_science_archives DIR [--write]. DIR holds
SHA-256-named PDFs. Verify the source catalogue, report identity and sitting
before matching the actual printed headings to current part labels.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re

import fitz

from tools.boards.aqa.science_layout import lines, canonical_label
from tools.boards.aqa.science_reports import GENERAL, END
from tools.boards.common.packs import ROOT, write_json

DATA = ROOT / 'data'
PINNED = json.loads(Path(__file__).with_name('aqa-science-sources.json').read_bytes())
OFFICIAL = ROOT / 'docs/audits/gcse-aqa-stem/official-resources.json'
QUESTION = re.compile(r'^Question\s+(\d{1,2})(?:\s*[:.–-]?\s*\([^)]{1,70}\))?[.:]?\s*$', re.I)
PART = re.compile(r'^(?:Question\s+|Q\s*)?(\d{1,2}\.\d{1,2})(?![\d.]\d)(?=\s|[.:–—-]|$)(.*)$', re.I)


def check_identity(paper, resource, raw, cover):
    pid = paper['paper_id']
    code, component, year = paper['spec_code'], paper['paper_code'], paper['year']
    series = {'June': '06', 'November': '11'}[paper['series']]
    expected = (code, component, f'{year}-{series}', 'examiner_report')
    if tuple(resource[k] for k in ('sourceSpec', 'component', 'series', 'kind')) != expected:
        raise ValueError(f'{pid}: publisher identity mismatch')
    if (sha256(raw).hexdigest() != PINNED[pid] or sha1(raw).hexdigest() != resource['sha1']
            or len(raw) != resource['bytes']):
        raise ValueError(f'{pid}: report bytes changed')
    # The Trilogy PDF prints e.g. 8464/B/1H, where the register lists B1H.
    # The 2024 covers say Published August. The publisher record supplies June.
    component_pattern = re.escape(component)
    if code == '8464' and re.fullmatch('[BCP][12][FH]', component):
        component_pattern = component[0] + '/?' + component[1:]
    if (not re.search(rf'(?<!\d){code}/{component_pattern}(?![\dA-Z])', cover)
            or str(year) not in cover or 'report on the exam' not in cover.lower()):
        raise ValueError(f'{pid}: mismatched report cover')


def headings(doc, labels):
    parents = {label.split('.')[0] for label in labels}
    pages = defaultdict(set)
    for page in list(doc)[2:]:
        text = ' '.join(page.get_text().split())
        if 'Contents' in text[:350] or 'table is interactive' in text[:480]:
            continue
        for row in sorted(lines(page), key=lambda r: (r.box.y0, r.box.x0)):
            if not (35 < row.box.x0 < 91 and 53 < row.box.y0 < page.rect.height - 46):
                continue
            if END.match(row.text):
                break
            if GENERAL.fullmatch(row.text):
                pages['general'].add(page.number + 1)
                continue
            parent = QUESTION.fullmatch(row.text)
            if parent:
                key = canonical_label(parent[1])
                if key in parents:
                    pages[key].add(page.number + 1)
                continue
            part = PART.fullmatch(row.text)
            if not part:
                continue
            # A percentage, statistic or reference embedded in prose is
            # not an examiner heading. Some heading labels share a text
            # line with the first sentence of the comment.
            tail = part[2].strip(' .:–—-')
            bold = 'bold' in row.font.lower()
            if re.match(r'(?:(?:to|and|or)\s+)?\d{1,2}\.\d{1,2}\b', tail, re.I):
                continue  # Group heading. Do not claim a specific part comment.
            if tail and not bold and not (part[1].startswith('0') and tail[0].isupper()):
                continue
            key = canonical_label(part[1])
            if key in labels:
                pages[key].add(page.number + 1)
    return pages


def build(pack, source, path):
    paper = pack['papers'][0]
    pid = paper['paper_id']
    raw = path.read_bytes()
    labels = {q['part_label'] for q in pack['questions'] if not q.get('historical_only')}
    with fitz.open(stream=raw, filetype='pdf') as doc:
        check_identity(paper, source, raw, ' '.join(doc[0].get_text().split()))
        pages = headings(doc, labels)
        count = len(doc)
    sections = []
    general = sorted(pages.pop('general', []))
    for label, positions in sorted(pages.items(), key=lambda item: tuple(map(int, item[0].split('.')))):
        key, _, part = label.partition('.')
        target = {'q': str(int(key)), **({'part': label} if part else {})}
        sections.append({'id': 'q-' + label, 'heading': 'Question ' + label, 'targets': [target],
                         'pages': sorted(positions), 'paras': []})
    return {'format': 'examiner-report-text-v1', 'source_kind': 'examiner_report',
            'extractor_version': 'aqa-gcse-science-heading-pages-v1', 'source_host': 'official',
            'paper_id': pid, 'subject_id': paper['subject_id'], 'source_url': source['url'],
            'source_sha256': PINNED[pid], 'source_pages': count,
            'coverage_status': 'page_only' if sections else 'pdf_only',
            'general': {'pages': general, 'paras': []}, 'sections': sections}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--paper', action='append')
    args = parser.parse_args()
    registry = json.loads(OFFICIAL.read_bytes())['qualifications']
    resources = {v['url']: v for k, obj in registry.items() if k in ('8461','8462','8463','8464','8465')
                 for v in obj['resources'] if v['kind'] == 'examiner_report'}
    files = {Path(p['file']).stem: p['file'] for p in json.loads((DATA / 'packs/index.json').read_bytes())['packs']}
    index = DATA / 'reports/index.json'
    catalogue = json.loads(index.read_bytes())
    counts = Counter()
    for pid in sorted(args.paper or PINNED):
        rel = files[pid]
        pack = json.loads((DATA / 'packs' / rel).read_bytes())
        paper = pack['papers'][0]
        url = paper['examiner_report_url']
        if pid in catalogue.get('unavailable', {}) or pid != paper['paper_id']:
            raise ValueError(f'{pid}: conflicting availability or source')
        report = build(pack, resources[url], args.cache / (PINNED[pid] + '.pdf'))
        path = DATA / 'reports' / rel
        # The pack already supplies the identical URL. Match extract.write_index.
        entry = {'file': rel, 'sections': len(report['sections']),
                 'source_kind': report['source_kind'], 'source_host': report['source_host']}
        if args.write:
            if path.exists() and json.loads(path.read_bytes()).get('extractor_version') != report['extractor_version']:
                raise ValueError(f'{pid}: preserve existing report')
            write_json(path, report)
            catalogue['papers'][pid] = entry
        elif catalogue['papers'].get(pid) != entry or report != json.loads(path.read_bytes()):
            raise ValueError(f'{pid}: stale report or index')
        counts[report['coverage_status']] += 1
        for section in report['sections']:
            counts['parts' if 'part' in section['targets'][0] else 'whole'] += 1
    if args.write:
        index.write_text(json.dumps(catalogue, ensure_ascii=False, indent=1) + '\n')
    print(dict(counts))


if __name__ == '__main__':
    main()
