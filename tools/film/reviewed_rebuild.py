"""Protect reviewed Film enrichment when the historic importers regenerate packs."""
import copy
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlparse
from verify_reviewed import ROOT, verify

SOURCE_DIR = Path('/tmp/film-src')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_name(paper, kind):
    pid = paper['paper_id']
    if 'SAM2017' in pid:
        return 'sam2017.pdf'
    if 'SAM2023' in pid:
        return 'sample1.pdf' if pid.endswith('C1') else 'sample2.pdf'
    key = 'full_paper_pdf_url' if kind == 'q' else 'full_mark_scheme_pdf_url'
    return unquote(urlparse(paper[key]).path.lstrip('/')).replace('/', '_')


def prepare_reviewed_rebuild(kind):
    """Validate all reviewed files and all relevant source hashes before any write."""
    verify()
    reviewed = {}
    for path in sorted((ROOT / 'data/packs/film').glob('*.json')):
        pack = json.loads(path.read_text())
        paper = pack['papers'][0]
        sample = '_SAM' in paper['paper_id']
        if sample != (kind == 'sample'):
            continue
        first = pack['questions'][0]
        for source_kind, hash_key in [('q', 'question_source_sha256'), ('ms', 'scheme_source_sha256')]:
            file = SOURCE_DIR / source_name(paper, source_kind)
            expected = first['provenance'][hash_key]
            if not file.exists() or sha(file) != expected:
                raise SystemExit(f'{file}: missing or source hash mismatch; no Film packs written')
            if any(q['provenance'][hash_key] != expected for q in pack['questions']):
                raise SystemExit(f"{paper['paper_id']}: inconsistent recorded source hashes")
        reviewed[paper['paper_id']] = {q['question_id']: q for q in pack['questions']}
    if len(reviewed) != (4 if kind == 'sample' else 14):
        raise SystemExit('Unexpected reviewed Film pack count; no Film packs written')
    return reviewed


def retain_reviewed(pack_id, questions, reviewed):
    originals = reviewed.get(pack_id)
    if originals is None or set(originals) != {q['question_id'] for q in questions}:
        raise SystemExit(f'{pack_id}: reviewed question IDs do not match; refusing overwrite')
    for q in questions:
        old = originals[q['question_id']]
        for key in ('question_source_sha256', 'scheme_source_sha256'):
            if q['provenance'][key] != old['provenance'][key]:
                raise SystemExit(f"{q['question_id']}: {key} mismatch; refusing overwrite")
        for key in ('shared_stem_html', 'official_scheme_required', 'mark_scheme_resources'):
            q['context'][key] = copy.deepcopy(old['context'][key])
        q['content']['mark_scheme_html'] = old['content']['mark_scheme_html']
        q['provenance']['scheme_source_url'] = old['provenance']['scheme_source_url']
    return questions
