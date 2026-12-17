#!/usr/bin/env python3
"""Build OCR GCSE paper catalogues, subject rows and specs from OCR's public assessment pages.

Usage: python3 -m tools.boards.ocr.gcse_catalogue CODE [CODE ...] --sources DIR [--pages DIR] [--fetch]

For each CODE in gcse_quals.json the assessment page is read (cached as <path>.html in --pages, or
fetched), every written question paper is paired with its mark scheme (and insert, when listed),
and the PDFs (cached by file name in --sources) give the cover total and time allowed. Specimens
are single PDFs: the scheme starts at the page printing "MARK SCHEME" with "Maximum mark".
Writes data/papers/<SID>.json, data/specs/<SID>.json, data/questions/<SID>.json (empty: packs
carry questions) and the subject row in data/subjects.json. Papers start resources_only; the
chopper (gcse_written_bank.py) switches each one it builds.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.boards.common.packs import ROOT, write_json
from tools.boards.ocr.discover import entries, kind_of

QUALS = Path(__file__).resolve().parent / 'gcse_quals.json'
BASE = 'https://www.ocr.org.uk/qualifications/{}/{}/assessment/'

TOTAL = re.compile(r'total mark for this paper is (\d+)', re.I)
TIME = re.compile(r'Time allowed:?\s*(?:(\d+)\s*hours?)?\s*(?:(\d+)\s*minutes?)?', re.I)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get(url, dest):
    path = dest / url.rsplit('/', 1)[-1]
    if not path.exists():
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(['curl', '-sfL', '-m', '180', '-o', str(path), url], check=False)
    return path if path.exists() and path.stat().st_size > 1000 else None


def cover(pdf_path):
    """(total, minutes, cover_page, scheme_page) from the PDF's printed pages."""
    import pdfplumber
    total = minutes = cover_page = scheme_page = None
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ''
            if cover_page is None and (t := TOTAL.search(text)):
                total, cover_page = int(t.group(1)), i + 1
                m = TIME.search(text)
                if m and (m.group(1) or m.group(2)):
                    minutes = int(m.group(1) or 0) * 60 + int(m.group(2) or 0)
            elif cover_page and re.search(r'MARK SCHEME', text) and re.search(r'Maximum mark', text, re.I):
                scheme_page = i + 1
                break
    return total, minutes, cover_page, scheme_page


def base_url(cfg):
    """Assessment page: GCSE by default; A-level configs set "qual_path": "as-and-a-level"."""
    return BASE.format(cfg.get('qual_path', 'gcse'), cfg['path'])


def title_of(label):
    t = re.sub(r'^(Question paper|Mark scheme)\s*-\s*', '', label, flags=re.I)
    t = re.split(r'\s+[JH]\d{3}\b', t)[0]
    return t.replace(' insert', '').strip()


def papers_for(code, cfg, page, sources):
    groups = {}
    comp_re = re.compile(rf'{code}/(\d{{2}})')
    for series, label, url in entries(page):
        kind = kind_of(label, series)
        m = comp_re.search(label)
        if m and cfg.get('components') and m.group(1) not in cfg['components']:
            continue
        if not m or kind not in ('question_paper', 'mark_scheme', 'insert', 'sample_paper_and_scheme'):
            continue
        key = (series, m.group(1))
        g = groups.setdefault(key, {'label': label})
        g.setdefault(kind, url)
        if kind in ('question_paper', 'sample_paper_and_scheme'):
            g['label'] = label
    out, skipped = [], []
    for (series, comp), g in sorted(groups.items(), key=lambda kv: (kv[0][0] == 'Sample', kv[0][0] if kv[0][0] != 'Sample' else (0, ''), kv[0][1])):
        sample = series == 'Sample'
        qurl = g.get('sample_paper_and_scheme') if sample else g.get('question_paper')
        msurl = qurl if sample else g.get('mark_scheme')
        if not qurl or not msurl:
            skipped.append(f'{series} {comp}: no paper/scheme pair')
            continue
        qp, ms = get(qurl, sources), get(msurl, sources)
        if not qp or not ms:
            skipped.append(f'{series} {comp}: download failed')
            continue
        total, minutes, cover_page, scheme_page = cover(qp)
        # Music papers print no time ("the duration of the music track"): the config gives the spec's.
        # Some covers are scanned images with no text layer: the spec's total and time stand in.
        total = total or cfg.get('totals', {}).get(comp)
        minutes = minutes or cfg.get('minutes', {}).get(comp)
        if not total or not minutes:
            skipped.append(f'{series} {comp}: cover total/time not printed')
            continue
        if sample:
            if not scheme_page:
                skipped.append(f'{series} {comp}: specimen scheme page not found')
                continue
            msurl = f'{qurl}#page={scheme_page}'
        title = title_of(g['label'])
        year, sname = (None, 'Sample') if sample else series
        pid = f"OCR_{code}_{'SAMPLE' if sample else f'{year}_{sname.upper()}'}_{comp}"
        paper = {
            'subject_id': cfg['sid'], 'subject': cfg['subject'], 'board': 'OCR', 'level': cfg.get('level', 'GCSE'), 'spec_code': code,
            'paper_id': pid, 'is_as': False, 'paper_type': 'real_past_paper', 'qualification_code': code,
            'paper_code': comp, 'official_paper_code': f'{code}/{comp}',
            'title': f"{'Official specimen' if sample else f'{sname} {year}'} · {title}",
            'total_marks': total, 'duration_minutes': minutes, 'year': year, 'series': sname,
            'is_official_sample': sample, 'is_sample': False, 'question_ids': [], 'catalogue_verified': True,
            'resources_only': True, 'official_source_url': qurl, 'full_paper_pdf_url': qurl,
            'full_mark_scheme_pdf_url': msurl, 'question_source_sha256': sha(qp), 'scheme_source_sha256': sha(ms),
        }
        if g.get('insert'):
            paper['insert_pdf_url'] = g['insert']
        paper['assessment_note'] = 'Use the official OCR links to practise on paper and check your answers.'
        if pid == 'OCR_J351_2025_JUNE_01':
            # The standard link is a duplicate 2024 booklet. Keep the verified
            # archive reference when refreshing the paper list independently.
            pack = ROOT / 'data/packs' / cfg['slug'] / f'{pid}.json'
            corrected = json.loads(pack.read_text())['papers'][0]
            for field in ('full_paper_pdf_url', 'official_source_url', 'question_source_sha256',
                          'assessment_resources', 'assessment_note'):
                paper[field] = corrected[field]
        out.append(paper)
    return out, skipped


def spec_for(code, cfg):
    prefix = cfg['sid'].rsplit('_', 1)[0]
    topics = [{'id': f'{prefix}_{t}', 'code': t, 'title': title,
               'points': [{'id': f'{prefix}_{t}.{i}', 'code': f'{t}.{i}', 'title': p}
                          for i, p in enumerate(cfg['points'][t], start=1)]}
              for t, title in cfg['topics'].items()]
    return {'subject_id': cfg['sid'], 'title': f"OCR {cfg.get('level', 'GCSE').replace('A-Level', 'A-level')} {cfg['subject']} ({code})",
            'source_url': cfg.get('spec_url') or base_url(cfg).replace('/assessment/', '/specification-at-a-glance/'),
            'sections': [{'id': f'{prefix}_WRITTEN', 'code': '', 'title': 'Written assessment content', 'topics': topics}]}


def subject_row(code, cfg, papers):
    prefix = cfg['sid'].rsplit('_', 1)[0]
    series = sorted({p['year'] for p in papers if p['year']})
    return {
        'subject_id': cfg['sid'], 'level': cfg.get('level', 'GCSE'), 'subject': cfg['subject'], 'board': 'OCR', 'spec_code': code,
        'spec_notes': cfg['notes'], 'subject_category': cfg['category'], 'sp_prefix': prefix, 'id_stem': f'OCR_{code}',
        'official_url': base_url(cfg), 'category_group': cfg['group'], 'practice_modes': [],
        'grade_scheme': cfg.get('grade_scheme', 'gcse'), 'has_written_exam': True, 'extra_hard': False, 'has_catalogue': True,
        'catalogue_note': cfg.get('catalogue_note') or (f"Official OCR question papers and mark schemes, {series[0]}–{series[-1]}, plus specimens." if series else
                          'Official OCR specimen question papers and mark schemes.'),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('codes', nargs='+')
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--pages', type=Path)
    a = ap.parse_args()
    quals = json.loads(QUALS.read_text())
    subjects_path = ROOT / 'data/subjects.json'
    subjects = json.loads(subjects_path.read_text())
    for code in a.codes:
        cfg = quals[code]
        cached = a.pages / f"{cfg['path']}.html" if a.pages else None
        if cached and cached.exists():
            page = cached.read_text()
        else:
            page = subprocess.run(['curl', '-sfL', '-m', '60', base_url(cfg)], capture_output=True, text=True).stdout
        papers, skipped = papers_for(code, cfg, page, a.sources)
        sid = cfg['sid']
        papers_path = ROOT / f'data/papers/{sid}.json'
        if papers_path.exists():  # keep pack state of papers already built
            old = {p['paper_id']: p for p in json.loads(papers_path.read_text())}
            for p in papers:
                if p['paper_id'] in old:
                    p['resources_only'] = old[p['paper_id']].get('resources_only', True)
        write_json(papers_path, papers)
        write_json(ROOT / f'data/specs/{sid}.json', spec_for(code, cfg))
        qpath = ROOT / f'data/questions/{sid}.json'
        if not qpath.exists():
            qpath.write_text('[]\n')
        row = subject_row(code, cfg, papers)
        old = next((s for s in subjects if s['subject_id'] == sid), None)
        if old:
            row['practice_modes'] = old.get('practice_modes', [])
            old.clear()
            old.update(row)
        else:
            subjects.append(row)
        print(f'{code} {sid}: {len(papers)} papers' + (f"; skipped {len(skipped)}: {'; '.join(skipped)}" if skipped else ''))
    write_json(subjects_path, subjects)


if __name__ == '__main__':
    sys.exit(main())
