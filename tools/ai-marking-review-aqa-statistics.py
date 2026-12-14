"""Replay the source-verified scheme-only AQA Statistics repairs.

Supply the pinned official PDFs as CACHE/<paper>/paper.pdf and scheme.pdf.
Without --write, require the exact repaired rows and assets already in the pack.
"""
import argparse
from base64 import b64decode, b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.science_render import render  # noqa: E402

BANK = 'aqagcsestats'
SUBJECT = 'AQA_GCSE_STATS_8382'
# Each page range was checked against both table boundaries and the full
# rubric, including continuations and alternative methods.
ROWS = {
    'AQA_8382_SAMPLE_1F': (
        '6c790cf33f4a3d30554b222623d0ed82a7c86faccbf5cca25d06e1af5fd38c72',
        'f39184cbdeb3d66748b20eba4ecb0c64a79de5a80b09c0fc0dce11a006eacef3',
        {
            'Q01_P01': ('1(a)', 1, ((5, 132, 159),)),
            'Q01_P02': ('1(b)', 1, ((5, 172, 199),)),
            'Q03_P08': ('3(c)', 2, ((6, 145, 210),)),
            'Q04_P10': ('4(a)', 2, ((6, 263, 321),)),
            'Q06_P16': ('6(a)', 3, ((7, 132, 279),)),
            'Q06_P17': ('6(b)', 2, ((7, 291, 400),)),
            'Q08_P27': ('8(c)', 4, ((9, 132, 285),)),
            'Q09_P33': ('9(a)', 1, ((10, 145, 284),)),
            'Q09_P34': ('9(b)', 1, ((10, 296, 361),)),
            'Q12_P44': ('12', 1, ((11, 426, 470),)),
            'Q01_P03': ('1(c)', 2, ((5, 212, 239),)),
            'Q02_P04': ('2(a)', 4, ((5, 251, 447),)),
            'Q02_P05': ('2(b)', 1, ((5, 459, 531),)),
            'Q03_P06': ('3(a)', 2, ((5, 543, 709),)),
            'Q03_P07': ('3(b)', 1, ((5, 721, 748),)),
            'Q03_P09': ('3(d)', 1, ((6, 222, 250),)),
            'Q04_P11': ('4(b)', 1, ((6, 334, 378),)),
            'Q04_P12': ('4(c)', 1, ((6, 390, 430),)),
            'Q05_P13': ('5(a)', 3, ((6, 442, 521),)),
            'Q05_P14': ('5(b)', 2, ((6, 533, 586),)),
            'Q05_P15': ('5(c)', 1, ((6, 598, 657),)),
            'Q06_P18': ('6(c)', 3, ((7, 412, 624),)),
            'Q07_P23': ('7(e)', 1, ((8, 352, 393),)),
            'Q08_P25': ('8(a)', 1, ((8, 551, 579),)),
            'Q08_P26': ('8(b)', 2, ((8, 591, 656),)),
            'Q09_P28': ('8(d)', 2, ((9, 297, 376),)),
            'Q09_P29': ('8(e)', 2, ((9, 388, 441),)),
            'Q09_P30': ('8(f)(i)', 1, ((9, 453, 493),)),
            'Q09_P31': ('8(g)', 1, ((9, 505, 543),)),
            'Q09_P32': ('8(h)', 1, ((9, 554, 595),)),
            'Q09_P35': ('9(c)', 1, ((10, 374, 401),)),
            'Q10_P36': ('10(a)', 1, ((10, 413, 441),)),
            'Q10_P37': ('10(b)', 2, ((10, 453, 568),)),
            'Q10_P38': ('10(c)', 2, ((10, 580, 634),)),
            'Q10_P39': ('10(d)', 1, ((10, 646, 687),)),
            'Q11_P40': ('11(a)', 1, ((11, 132, 160),)),
            'Q11_P41': ('11(b)', 1, ((11, 172, 200),)),
            'Q11_P42': ('11(c)', 2, ((11, 212, 277),)),
            'Q11_P43': ('11(d)', 1, ((11, 289, 414),)),
            'Q13_P45': ('13(a)', 1, ((11, 482, 587),)),
            'Q13_P46': ('13(b)', 1, ((11, 599, 691),)),
        },
    ),
    'AQA_8382_2020_NOVEMBER_2H': (
        'e4af04ada558d5280dcaf5615061331a2ff57c2e916745d4609ee635455936c7',
        '709260aa8866eb4006fa80d4ab53ef87d84b9c33b14f87d7d0eeaa7859c52d52',
        {
            'Q07_P22': ('7(b)', 3, ((16, 84, 669),)),
            'Q05_P09': ('5(a)(ii)', 2, ((6, 84, 770),)),
            'Q08_P23': ('8', 5, ((17, 84, 775), (18, 84, 309))),
            'Q09_P26': ('9(c)', 3, ((20, 84, 452),)),
        },
    ),
    'AQA_8382_2020_NOVEMBER_1H': (
        'fa81ab7d72605756ff37335fd7315a753afdd54611558982381a3eb1f18ea094',
        '1b8b8a6365a0b6aca719d607d3d4184d41902c6c247ef1d5b3fde06719ccb3de',
        {
            'Q04_P04': ('4', 1, ((4, 364, 399),)),
            'Q05_P05': ('5(a)', 3, ((5, 84, 782), (6, 84, 216))),
        },
    ),
    'AQA_8382_2022_JUNE_1H': (
        '9827753a6587886ce14295427e559d361dae87024e5b195573c1fe71e827e0cb',
        '354f41dd5689c02210d090adc127aa07b9d1656e0e147879deef7c528de940a6',
        {
            'Q05_P05': ('5(a)', 1, ((5, 330, 378),)),
            'Q05_P06': ('5(b)', 2, ((5, 388, 663), (6, 84, 558))),
            'Q08_P15': ('8(b)', 1, ((12, 359, 406),)),
            'Q08_P16': ('8(c)', 2, ((12, 416, 588), (13, 84, 717))),
            'Q15_P39': ('15(c)(ii)', 1, ((28, 84, 404),)),
            'Q15_P40': ('15(d)(i)', 5, ((29, 84, 410), (30, 84, 490))),
        },
    ),
    'AQA_8382_2025_JUNE_1H': (
        'a7594cb9b781200b8ef50f5233b1d463223ff170c00611b587a9dd1c772ea1db',
        'bc2c682d2299a4cd6a81e68e8218366f3cfe7979c977129ca4de977987200abf',
        {
            'Q10_P16': ('10(b)', 3, ((17, 84, 750), (18, 84, 408))),
        },
    ),
    'AQA_8382_2025_JUNE_2H': (
        '64537f4ad46017d22f918dcd65a60a654fe69762164a5005414b78a3e58401c2',
        'e8d664eaaca85016f5e3b69a63a8320590b411ff18d11191aa71d165f19eac4c',
        {
            'Q15_P44': ('15', 4, ((29, 84, 502), (30, 84, 654))),
        },
    ),
}
# Exact parts whose supplied long-form or short written answer can be marked
# from the current complete question, printed context and part scheme.
MARKABLE = {
    'AQA_8382_2020_NOVEMBER_1H_Q04_P04',
    'AQA_8382_2020_NOVEMBER_1H_Q05_P05',
    'AQA_8382_2020_NOVEMBER_2H_Q07_P22',
    'AQA_8382_SAMPLE_1F_Q09_P33',
    'AQA_8382_SAMPLE_1F_Q12_P44',
    'AQA_8382_SAMPLE_1F_Q02_P05',
    'AQA_8382_SAMPLE_1F_Q03_P06',
    'AQA_8382_SAMPLE_1F_Q03_P09',
    'AQA_8382_SAMPLE_1F_Q04_P11',
    'AQA_8382_SAMPLE_1F_Q04_P12',
    'AQA_8382_SAMPLE_1F_Q05_P14',
    'AQA_8382_SAMPLE_1F_Q08_P25',
    'AQA_8382_SAMPLE_1F_Q09_P35',
    'AQA_8382_SAMPLE_1F_Q10_P36',
    'AQA_8382_SAMPLE_1F_Q10_P39',
    'AQA_8382_SAMPLE_1F_Q13_P45',
    'AQA_8382_SAMPLE_1F_Q13_P46',
    'AQA_8382_2025_JUNE_2H_Q15_P44',
}
# This specimen bank previously attached these printed Q8 parts to its Q9
# group. Preserve the saved catalogue identity while scoping the scheme to Q8.
LEGACY_PART_LABELS = {
    'AQA_8382_SAMPLE_1F_Q09_P28': '9',
    'AQA_8382_SAMPLE_1F_Q09_P29': '9#1',
    'AQA_8382_SAMPLE_1F_Q09_P30': '9#2',
    'AQA_8382_SAMPLE_1F_Q09_P31': '9#3',
    'AQA_8382_SAMPLE_1F_Q09_P32': '9#4',
}
LEFT_LABEL = re.compile(r'\d{1,2}(?:\([a-h]\))?(?:\([ivx]+\))?(?:\s+cont\.?)?', re.I)


def read(path):
    return json.loads(path.read_text())


def check_source(path, expected):
    raw = path.read_bytes()
    if not raw.startswith(b'%PDF-') or sha256(raw).hexdigest() != expected:
        raise ValueError(f'{path}: official PDF differs from the reviewed source')


def source_regions(doc, paper, label, ranges):
    left_rail = 71 if 'SAMPLE' in paper else 97 if '_2022_' in paper else 87.5
    found, regions = [], []
    for page_number, top, bottom in ranges:
        page = doc[page_number - 1]
        for line in page.get_textbox(fitz.Rect(15, top, left_rail, bottom)).splitlines():
            line = line.strip()
            if LEFT_LABEL.fullmatch(line):
                found.append(line.split()[0])
        regions.append({'page': page_number, 'bbox': [
            round(15 / page.rect.width, 6), round(top / page.rect.height, 6),
            round(581 / page.rect.width, 6), round(bottom / page.rect.height, 6),
        ]})
    if not found or any(seen != label for seen in found):
        raise ValueError(f'{paper} {label}: unexpected official scheme labels {found}')
    return regions


def pinned_asset(assets, prefix, path):
    if not path.startswith(prefix):
        raise ValueError(f'Unexpected evidence route {path}')
    name = path.removeprefix(prefix)
    item = assets[name]
    digest = sha256(b64decode(item['base64'], validate=True)).hexdigest()
    if digest != item['sha256']:
        raise ValueError(f'Mismatched evidence checksum {path}')
    return name, digest


def replay(cache, paper, source_question, source_scheme, targets, write):
    pack_path = ROOT / 'data/packs' / BANK / f'{paper}.json'
    bundle_path = ROOT / 'data' / f'{BANK}-assets' / f'{paper}.json'
    pack, bundle = read(pack_path), read(bundle_path)
    questions = {q['question_id']: q for q in pack['questions']}
    metadata, = pack['papers']
    prefix = f'assets/{BANK}/{paper}/'
    qpdf, spdf = cache / paper / 'paper.pdf', cache / paper / 'scheme.pdf'
    check_source(qpdf, source_question)
    check_source(spdf, source_scheme)
    evidence = {}

    with fitz.open(spdf) as official:
        for suffix, (label, marks, clip_ranges) in targets.items():
            qid = f'{paper}_{suffix}'
            q = questions[qid]
            p = q['provenance']
            if (q['paper_id'] != paper or q['subject_id'] != SUBJECT or q['qualification_code'] != '8382'
                    or q['part_label'] != LEGACY_PART_LABELS.get(qid, label) or q['marks'] != marks
                    or p['question_paper_sha256'] != source_question or p['mark_scheme_sha256'] != source_scheme):
                raise ValueError(f'{qid}: catalogue identity or printed tariff differs')
            regions = source_regions(official, paper, label, clip_ranges)
            crop = render(official, regions)
            name = f'{suffix}_official_scheme.webp'
            path = prefix + name
            asset = {'sha256': sha256(crop).hexdigest(), 'base64': b64encode(crop).decode()}
            if write:
                if name in bundle['assets'] and bundle['assets'][name] != asset:
                    raise ValueError(f'{qid}: repaired asset already exists with different bytes')
                bundle['assets'][name] = asset
                q['content']['mark_scheme_image_url'] = path
                q['scheme_scope'] = 'part'
                q['scheme_question_number'] = label
                p['scheme_regions'] = regions
            if (q['content']['mark_scheme_image_url'] != path or q['scheme_scope'] != 'part'
                    or q['scheme_question_number'] != label or p['scheme_regions'] != regions
                    or bundle['assets'].get(name) != asset):
                raise ValueError(f'{qid}: generated scheme evidence does not match the pack')
            if qid not in MARKABLE:
                continue
            context = q.get('context', {})
            if (q['source_type'] != 'real_past_paper' or q.get('depends_on_question_ids')
                    or q.get('response_type') or set(context) - {'intros'}):
                raise ValueError(f'{qid}: the reviewed written response evidence changed')
            sources = {
                'question_source_sha256': source_question,
                'scheme_source_sha256': source_scheme,
                'question_source_url': metadata['full_paper_pdf_url'] + '#page=' + str(p['question_regions'][0]['page']),
                'scheme_source_url': metadata['full_mark_scheme_pdf_url'] + '#page=' + str(regions[0]['page']),
                'review_status': 'model_reviewed',
                'printed_tariffs': [marks],
            }
            if write:
                p.update(sources)
            if any(p.get(key) != value for key, value in sources.items()):
                raise ValueError(f'{qid}: reviewed provenance is missing or changed')
            prompt = q['content']['question_image_url']
            paths = [prompt, path, *(item['image_url'] for item in context.get('intros', []))]
            assets = dict(pinned_asset(bundle['assets'], prefix, item) for item in paths)
            if len(assets) != len(paths):
                raise ValueError(f'{qid}: duplicated source evidence')
            evidence[qid] = {
                'subject': SUBJECT, 'paper': paper, 'partLabel': label,
                'questionSource': source_question, 'schemeSource': source_scheme,
                'marks': marks, 'questionPath': prompt, 'schemePath': path,
                'introPaths': paths[2:], 'assets': assets,
            }

    if write:
        line = pack_path.read_text().splitlines()[1]
        indent = len(line) - len(line.lstrip())
        pack_path.write_text(json.dumps(pack, indent=indent, ensure_ascii=False) + '\n')
        bundle_path.write_text(json.dumps(bundle, separators=(',', ':'), ensure_ascii=False) + '\n')
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--write', action='store_true', help='Apply the exact scheme repairs to a working checkout.')
    args = parser.parse_args()
    records = {}
    for paper, (question_hash, scheme_hash, targets) in ROWS.items():
        records.update(replay(args.cache, paper, question_hash, scheme_hash, targets, args.write))
    if set(records) != MARKABLE:
        raise ValueError('One or more exact approvals are missing')
    print(json.dumps(records, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
