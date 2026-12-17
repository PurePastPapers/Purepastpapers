"""Check the official instructions for each current Edexcel Maths Mechanics component."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

import fitz

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
# Combined papers print this on Section B. Samples use the publisher's PDF page numbers.
PAGES = {'8MA0_2018_JUNE_02': 16, '9MA0_2018_JUNE_03': 18,
         '8MA0_SAMPLE_02': 68, '9MA0_SAMPLE_03': 112}


def inspect(sources, archive):
    sample = {row['question_id'] for row in csv.DictReader((AUDIT/'sample/manifest.csv').open())}
    rows = []
    for path in sorted((ROOT/'data/packs/maths').glob('EDX_*.json')):
        pack = json.loads(path.read_bytes())
        paper, = pack['papers']
        name = paper['paper_id']
        if (paper['spec_code'], paper['paper_code']) not in (
                ('9MA0','32'), ('8MA0','22'), ('9MA0','03'), ('8MA0','02')):
            continue
        source = paper.get('full_paper_pdf_url')
        if paper.get('is_official_sample'):
            source = paper['source_bundle_url']
            with ZipFile(archive) as sam:
                member, = [p for p in sam.namelist() if p.startswith(paper['spec_code'] + ' ')]
                raw = sam.read(member)
                source += '#' + member
        else:
            raw = (sources/(name+'-question_paper.pdf')).read_bytes()
        source_hash = sha256(raw).hexdigest()
        assert {q['provenance']['original_question_source_sha256'] for q in pack['questions']} == {source_hash}
        page = PAGES.get(name.removeprefix('EDX_'), 1)
        with fitz.open(stream=raw, filetype='pdf') as pdf:
            sheet = pdf[page-1]
            text = ' '.join(sheet.get_text().lower().split())
            # The June 2019 cover uses non-extractable type. The original was checked visually.
            visual = name == 'EDX_9MA0_2019_JUNE_32'
            if not visual:
                assert re.search(r'9\.8\s*m\s*s\s*[−–-]\s*2', text), name
                assert '2 significant figures or 3 significant figures' in text, name
                assert 'unless otherwise' in text, name
        keys = {q['question_id'] for q in pack['questions'] if not q.get('historical_only')}
        rows.append(dict(paper=name, source=source, sha256=source_hash, page=page,
                         verification='visual' if visual else 'text',
                         sampled=len(keys & sample), outside=len(keys - sample)))
    assert len(rows) == 18
    return rows


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 3:
        sys.exit('Use Python with assertions, followed by sources folder and Pearson SAMs ZIP.')
    print(json.dumps(inspect(Path(sys.argv[1]), Path(sys.argv[2])), ensure_ascii=False, indent=2))
