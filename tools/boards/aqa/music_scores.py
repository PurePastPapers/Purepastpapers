"""Replay the reviewed Section B scores and recording links for AQA 7272/W.

Use the AQA source filenames or SHA-256 names in --sources. This archive
contains partial choice groups. Rebuilding it by matching raw mark sums
would lose the score questions or enable incomplete Section A sittings.
"""
import argparse
import hashlib
import json
from pathlib import Path

import fitz

from tools.boards.common import reviewed_regions, table_rows
from tools.boards.common.packs import ROOT, write_json

TRACKS = 'https://cdn.sanity.io/files/p28bar15/green/904998d1db05f0c16371ce92e38656b38b6a3c1a.zip'
TRACKS_HASH = 'e78361544a5a9580af11ee42d40ee3335870e151e13061d9740775ffa2ded99d'
EDITIONS = json.loads(Path(__file__).with_name('music-scores.json').read_text())


def apply(paper, questions):
    pid = paper['paper_id']
    review = EDITIONS[pid]
    audio = paper['year'] == 2025
    if (paper['question_source_sha256'] != review['qp'] or paper['scheme_source_sha256'] != review['ms']
            or paper['available_marks'] != (98 if audio else 64) or paper['coverage_status'] != 'partial'
            or paper.get('insert_pdf_url') not in (None, review['url'])):
        raise ValueError(f'Recheck AQA music sources for {pid}')
    url = review['url']
    paper['insert_pdf_url'] = url
    size = 'enlarged ' if paper['year'] == 2022 else ''
    links = [r for r in paper.get('assessment_resources', []) if r['url'] not in (url, TRACKS)]
    links.append(dict(kind='insert', label=f'Section B scores ({size}PDF)', url=url))
    if audio:
        links.append(dict(kind='listening_audio', label='AQA tracks 1–24 · Sections A and B (ZIP)', url=TRACKS))
    paper['assessment_resources'] = links
    paper['choice_note'] = ('For Section B, answer two of Questions 22–24 in 40 minutes. '
                            'For Section C, answer one of Questions 25–30 in 45 minutes.')
    paper['practice_coverage_note'] = (
        'Section A includes selected listening questions. Open the ZIP and play the matching track. '
        'AQA omits the printed lyrics for Question 6.' if audio else
        'Use the score booklet for Section B practice. AQA’s recording for Sections A and B is unavailable here. '
        'Section A is left out of practice.')
    for q in questions:
        if q.get('historical_only'):
            continue
        n = int(q['question_number'])
        ctx = q['context']
        resources = [r for r in ctx.get('official_resources', []) if r['url'].split('#')[0] not in (url, TRACKS)]
        if q['section'] == 'Section B':
            page, work = review['questions'][str(n)]
            q['practice_work'] = work
            label = f'Q{n} score ({size}PDF page {page})'
            if not audio:
                label += ' · audio unavailable'
            resources.append(dict(kind='source_booklet', label=label, url=f'{url}#page={page}'))
        if q['section'] == 'Section C':
            if not 25 <= n <= 30 or q['marks'] != 30:
                raise ValueError(f'Check the essay options for {pid}')
            q['estimated_minutes'] = 45
        elif audio:
            label = f'Track {n} (AQA ZIP)'
            if n == 6:
                label += ' · printed lyrics omitted by AQA'
            resources.append(dict(kind='audio_archive', label=label, url=TRACKS))
        ctx['official_resources'] = resources


def verified(directory, url, digest):
    for filename in (Path(url).name, digest + Path(url).suffix):
        path = directory / filename
        if path.is_file():
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f'Changed AQA music source {path}')
            return path
    return None


def replay(sources, write=False, available_only=False):
    checked = []
    for pid, metadata in EDITIONS.items():
        path = ROOT / 'data/packs/aqaalmusic' / (pid + '.json')
        pack = json.loads(path.read_text())
        paper, = pack['papers']
        files = [verified(sources, paper['full_paper_pdf_url'], metadata['qp']),
                 verified(sources, paper['full_mark_scheme_pdf_url'], metadata['ms']),
                 verified(sources, metadata['url'], metadata['score'])]
        if paper['year'] == 2025:
            files.append(verified(sources, TRACKS, TRACKS_HASH))
        if not all(files):
            if available_only:
                continue
            raise FileNotFoundError(f'Provide the paper, mark scheme, scores and any recording for {pid}')
        with fitz.open(files[2]) as scores:
            for n, (page, _) in metadata['questions'].items():
                if f'Question {n}' not in ' '.join(scores[page - 1].get_text().split()):
                    raise ValueError(f'{pid} score page {page} does not identify Q{n}')
        apply(paper, pack['questions'])
        # Note-reading solutions may be entirely graphical. A text-only
        # rebuild would keep the six-mark rubric and omit the actual notes.
        updated = {}
        table_rows.apply('aqa-alevel', pid, pack['questions'], updated, files[0], files[1])
        if updated:
            images = ROOT / 'data/aqaalmusic-assets' / (pid + '.json')
            atlas = json.loads(images.read_bytes())
            if reviewed_regions.update_assets(atlas, updated):
                if not write:
                    raise ValueError(f'{pid}: stale notation in the mark scheme')
                write_json(images, atlas, compact=True)
        if write:
            write_json(path, pack)
        elif pack != json.loads(path.read_text()):
            raise ValueError(f'{pid} needs its score and recording links refreshed')
        checked.append(pid)
    return checked


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    print(replay(args.sources, args.write))
