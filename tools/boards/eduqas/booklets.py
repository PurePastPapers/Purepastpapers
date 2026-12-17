"""Locate the separately numbered booklets bound into some Eduqas PDFs."""
import json
from pathlib import Path
from urllib.parse import urlsplit

BOOKLETS = json.loads(Path(__file__).with_name('embedded-booklets.json').read_text())


def link_booklet(paper, digest=None):
    key = paper['paper_id']
    rule = BOOKLETS.get(key)
    if not rule:
        return
    url = paper['full_paper_pdf_url'].split('#')[0]
    match = urlsplit(url)
    if (match.hostname != 'pastpapers.download.wjec.co.uk' or not match.path.endswith('/' + rule['file'])
            or (digest and rule['sha256'] != digest)):
        raise ValueError(f'Review the resource pages of the changed Eduqas edition {key}')
    page = rule['page']
    target = f'{url}#page={page}'
    items = paper.setdefault('assessment_resources', [])
    if not any(r['url'] == target for r in items):
        items.append({'kind': 'resource_booklet', 'url': target, 'label': f"{rule['label']} (PDF page {page})"})
