"""Source-pinned AQA 8382 corrections shared by the importer and the in-place replay.

The units in LINKS require an earlier response. Printed facts, including data that
let a learner recompute an optional follow-through result, belong in SETUP instead.
Coordinates are in points from the top of the supplied A4 PDF. No scheme answers
are copied into the questions. Run this module on an existing bank with --sources
pointing at the same publisher filenames used by written_bank.py.
"""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
BANK = 'aqagcsestats'
INSERT = 'https://cdn.sanity.io/files/p28bar15/green/da90138ff9331b0e07354413c1e6e7e8cacf9a33.pdf'
INSERT_HASH = '138063dbff20df3db627fb3dde1a99d1942c97389f85f4f7eb26ef43eb33221d'
PINS = json.loads(Path(__file__).with_name('statistics_sources.json').read_text())

# The earlier scored work is selected in printed order, even for non-adjacent parts.
LINKS = {
    '2020_NOVEMBER_1F': {
        '9(f)(ii)': ['9(f)(i)'], '9(f)(iii)': ['9(f)(i)'], '9(f)(iv)': ['9(f)(iii)'],
    },
    '2021_NOVEMBER_1F': {'8(b)': ['8(a)']},
    '2021_NOVEMBER_1H': {
        '9(c)': ['9(a)', '9(b)'], '9(e)': ['9(c)'], '10(c)': ['10(a)', '10(b)'],
    },
    '2023_JUNE_2F': {
        '9(a)(ii)': ['9(a)(i)'], '11(b)': ['11(a)'],
        '13(d)': ['13(b)(i)', '13(b)(ii)', '13(c)'],
    },
    '2025_JUNE_1F': {'8(c)(ii)': ['8(c)(i)'], '11(c)': ['11(b)(i)']},
    'SAMPLE_1H': {
        '7(c)': ['7(a)'], '9(b)(ii)': ['9(b)(i)'], '14(e)': ['14(a)', '14(d)'],
    },
    'SAMPLE_2F': {
        '5(b)': ['5(a)'], '6(d)': ['6(b)', '6(c)'], '9(e)': ['9(a)', '9(d)'],
        '9(f)': ['9(e)'], '9(g)': ['9(e)'], '10(f)': ['10(a)'],
    },
    'SAMPLE_2H': {
        '5(b)(ii)': ['5(b)(i)'], '13(b)': ['13(a)'], '13(c)': ['13(b)'], '13(d)': ['13(c)'],
    },
}

# key, recipients, label, source page, top, bottom, optional left and right.
SETUP = {
    '2020_NOVEMBER_1F': [
        ('season_prices', '9(b)(i) 9(b)(ii)', 'Home games and season ticket prices', 9, 60, 269),
        ('miss_game', '9(b)(ii)', 'Chance of missing a home game', 9, 371, 401),
        ('club_study', '9(d) 9(e)', 'The comparison Poppy wants to make', 10, 318, 376),
        ('businesses', '14(b) 14(c) 14(d)', 'Business survey and Venn diagram', 18, 60, 404),
    ],
    '2021_NOVEMBER_1H': [
        ('visits', '8(b)(iii)', 'Recorded waiting times', 12, 243, 516),
        ('later_visits', '8(b)(iii)', 'Waiting times later in the day', 13, 60, 138),
        ('new_customers', '9(d)', 'Rewards in the new sample', 15, 60, 281),
    ],
    '2023_JUNE_2F': [
        ('cinema', '4(c) 4(d)', 'Cinema survey responses', 4, 60, 215),
        ('spinner', '8(b)(i) 8(b)(ii) 8(c)', 'Spinner and dice', 12, 59, 242),
    ],
    'SAMPLE_1H': [
        ('weather', '6(b) 6(c) 6(d)', 'Travel rules and weather probabilities', 6, 48, 160),
        ('sales', '7(b)', 'Console sales for 2015', 8, 46, 139),
        ('pay', '7(c)', 'Monthly pay per console', 8, 522, 546, 88, 537),
        ('beijing', '14(e)', '2008 qualifying-round histogram', 18, 259, 570),
    ],
    'SAMPLE_2F': [
        ('jon', '7(b) 7(c)', 'Games in Jon’s box', 6, 49, 85),
        ('sandra', '7(c)', 'Games in Sandra’s box', 6, 270, 326),
        ('questionnaire', '10(f)', 'Sian’s questionnaire', 12, 210, 270),
    ],
    'SAMPLE_2H': [
        ('metals', '7(b)', 'Alloy weights and index numbers', 7, 49, 231),
        ('visitors', '11(b) 11(c)(i) 11(c)(ii) 11(c)(iii)', 'Countries visited in the survey', 14, 47, 222),
        ('selection', '11(c)(ii) 11(c)(iii)', 'Random selection and probability instruction', 15, 47, 101),
    ],
}

# Include response surfaces. Keep the box-plot grid with (c), out of the prompt for (d).
PROMPTS = {
    '2021_NOVEMBER_1H': {'9(c)': (16, 60, 299), '9(d)': (16, 300, 383)},
    '2023_JUNE_2F': {'8(b)(i)': (12, 500, 546), '11(b)': (21, 62, 458)},
    '2025_JUNE_1F': {'11(c)': (23, 290, 718)},
    'SAMPLE_1H': {'7(b)': (8, 522, 669), '14(d)': (19, 47, 790)},
    'SAMPLE_2H': {'11(b)': (14, 599, 647)},
}


def apply(paper, questions, assets, sources, render):
    """Apply only to the exact reviewed source pair. 'assets' maps filenames to bytes."""
    pid = paper['paper_id']
    edition = pid.removeprefix('AQA_8382_')
    if edition not in PINS:
        return
    qp, ms = [sources / Path(paper[k]).name for k in ('full_paper_pdf_url', 'full_mark_scheme_pdf_url')]
    if [sha256(p.read_bytes()).hexdigest() for p in (qp, ms)] != PINS[edition]:
        raise ValueError('Changed Statistics sources require review for ' + pid)
    by_label = {q['part_label']: q for q in questions}
    if len(by_label) != len(questions):
        raise ValueError('Ambiguous labels ' + pid)
    file_root = 'assets/' + BANK + '/' + pid + '/'
    for target, labels in LINKS[edition].items():
        q = by_label[target]
        deps = set(q.get('depends_on_question_ids', []))
        deps.update(by_label[name]['question_id'] for name in labels)
        q['depends_on_question_ids'] = [part['question_id'] for part in questions if part['question_id'] in deps]
        if len(q['depends_on_question_ids']) != len(deps):
            raise ValueError('Missing prerequisite for ' + q['question_id'])

    def region(page, top, bottom, left=36, right=539):
        return {'page': page, 'bbox': [round(x, 7) for x in
                (left/595.32, top/841.92, right/595.32, bottom/841.92)]}

    def intro(q, name, caption, source, loc):
        if name not in assets:
            assets[name] = render(source, [loc], scale=2.0)
        items = q['context'].setdefault('intros', [])
        url = file_root + name
        match = next((i for i, item in enumerate(items) if item.get('image_url') == url), None)
        if match is not None:
            if source == qp:
                q['provenance']['context_regions'][match] = loc
            else:
                q['provenance']['insert_regions'] = [loc]
        else:
            items.append({'label': caption, 'image_url': url})
            provenance = q['provenance']
            if source == qp:
                provenance.setdefault('context_regions', []).append(loc)
            else:
                provenance.update(insert_regions=[loc], insert_sha256=INSERT_HASH, insert_url=INSERT)

    for name, labels, caption, *coords in SETUP.get(edition, []):
        for label in labels.split():
            intro(by_label[label], 'given_' + name + '.webp', caption, qp, region(*coords))
    for target, coords in PROMPTS.get(edition, {}).items():
        q = by_label[target]
        name = q['question_id'][len(pid)+1:] + '_task.webp'
        areas = [region(*coords)]
        assets[name] = render(qp, areas, scale=2.0)
        q['content']['question_image_url'] = file_root + name
        q['provenance']['question_regions'] = areas
    if edition == 'SAMPLE_1H':
        booklet = sources / Path(INSERT).name
        if sha256(booklet.read_bytes()).hexdigest() != INSERT_HASH:
            raise ValueError('Unrecognised 8382 1H sample data booklet')
        paper['assessment_resources'] = [{'kind': 'insert', 'label': 'Insert (PDF)', 'url': INSERT}]
        # The generic catalogue passes every insert to every question. This one is Q14 only.
        for q in questions:
            context = q['context']
            others = [r for r in context.get('official_resources', []) if r['url'].split('#')[0] != INSERT]
            if q['question_number'] == '14':
                page = 5 if q['part_label'] in ('14(d)', '14(e)') else 2
                others.append({'label': 'Question 14 data booklet · ' + ('2012 qualifying round' if page == 5 else 'Discus results'),
                               'url': INSERT + '#page=' + str(page)})
            if others:
                context['official_resources'] = others
            else:
                context.pop('official_resources', None)
        intro(by_label['14(d)'], 'given_london.webp', '2012 qualifying round · Data booklet page 5',
              booklet, region(5, 69, 772, 104, 463))


def replay(sources, write=False, available_only=False):
    """Retain unrelated fixes already present in the published packs."""
    sys.path.insert(0, str(ROOT))
    from tools.boards.aqa.written_bank import VERSION, render
    from tools.boards.common.packs import write_json
    done = []
    for edition in PINS:
        pid = 'AQA_8382_' + edition
        path = ROOT / 'data/packs' / BANK / (pid + '.json')
        images = ROOT / 'data' / (BANK + '-assets') / (pid + '.json')
        pack = json.loads(path.read_bytes())
        original = json.loads(path.read_bytes())
        catalogue = json.loads(images.read_bytes())
        new_assets = {}
        paper = pack['papers'][0]
        if available_only and any(not (sources / Path(paper[key]).name).is_file()
                                  for key in ('full_paper_pdf_url', 'full_mark_scheme_pdf_url')):
            continue
        apply(paper, pack['questions'], new_assets, sources, render)
        done.append(pid)
        changes = sum(q != old for q, old in zip(pack['questions'], original['questions']))
        modified = any(catalogue['assets'].get(key, {}).get('sha256') != sha256(data).hexdigest()
                       for key, data in new_assets.items())
        if changes or modified or paper != original['papers'][0]:
            if not write:
                raise ValueError('Stale reviewed content ' + pid)
            pack['build_signature'] = sha256(json.dumps([paper, pack['questions']], sort_keys=True).encode() +
                                             VERSION.encode()).hexdigest()
            indent = 1 if path.read_text().startswith('{\n "') else 2
            path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + '\n')
            if modified:
                for key, data in new_assets.items():
                    catalogue['assets'][key] = {'sha256': sha256(data).hexdigest(), 'base64': b64encode(data).decode()}
                write_json(images, catalogue, compact=True)
        print(pid, changes, 'updated')
    return done


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--write', action='store_true')
    arguments = parser.parse_args()
    replay(arguments.sources, arguments.write)
