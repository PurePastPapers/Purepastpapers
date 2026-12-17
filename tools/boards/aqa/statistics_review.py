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
    '2019_JUNE_2F': {'9(f)': ['9(e)(ii)']},
    '2020_NOVEMBER_1H': {
        '16(e)': ['16(d)'], '16(g)': ['16(d)'], '16(h)': ['16(g)'],
    },
    '2020_NOVEMBER_2F': {
        '5(d)': ['5(a)'], '8(b)(ii)': ['8(b)(i)'], '8(b)(iii)': ['8(b)(ii)'],
        '8(b)(iv)': ['8(b)(ii)'], '8(b)(v)': ['8(b)(iv)'],
    },
    '2020_NOVEMBER_2H': {'5(c)(ii)': ['5(c)(i)'], '12(b)(iii)': ['12(b)(ii)']},
    '2021_NOVEMBER_2F': {'12(d)': ['12(a)'], '12(e)(iv)': ['12(e)(iii)']},
    '2021_NOVEMBER_2H': {
        '10(c)': ['10(b)'], '10(d)': ['10(c)'], '10(e)': ['10(d)'],
        '10(f)(i)': ['10(d)'], '10(f)(ii)': ['10(f)(i)'],
    },
    '2022_JUNE_1F': {'10(b)(ii)': ['10(a)']},
    '2022_JUNE_1H': {
        '12(c)': ['12(b)'], '14(c)(ii)': ['14(c)(i)'], '15(c)(ii)': ['15(c)(i)'],
    },
    '2022_JUNE_2F': {'6(c)': ['6(a)', '6(b)'], '6(d)': ['6(c)'], '11(b)': ['11(a)']},
    '2022_JUNE_2H': {'10(b)': ['10(a)(i)']},
    '2023_JUNE_1F': {'6(c)(iii)': ['6(b)'], '10(b)': ['10(a)']},
    '2023_JUNE_1H': {'15(c)': ['15(a)', '15(b)']},
    '2023_JUNE_2H': {'5(d)': ['5(b)(i)', '5(c)'], '11(b)(ii)': ['11(b)(i)']},
    '2025_JUNE_1H': {'5(c)': ['5(b)(i)']},
    'SAMPLE_1F': {'5(c)': ['5(a)', '5(b)']},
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
    '2025_JUNE_1F': {'6(c)(ii)': ['6(c)(i)'], '6(g)(ii)': ['6(g)(i)'],
                     '8(c)(ii)': ['8(c)(i)'], '11(c)': ['11(b)(i)']},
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
    '2019_JUNE_2F': [
        ('estimated_mean', '9(f)', 'Given estimated mean for the over-50s', 19, 212, 250, 96, 538),
    ],
    '2020_NOVEMBER_1H': [
        ('low_score', '16(g)', 'Lowest score in Round 1', 25, 478, 502, 80, 538),
        ('round_two', '16(g)', 'Scores in Round 2', 26, 62, 399),
    ],
    '2020_NOVEMBER_2F': [
        ('javelin', '5(b)', 'Asha’s javelin throws', 4, 60, 170),
        ('mean_ratings', '8(b)(iv)', 'Given means, excluding the outlier', 9, 102, 165),
    ],
    '2020_NOVEMBER_2H': [
        ('council', '5(a)(ii)', 'Grace’s sample for the council survey', 6, 60, 225),
    ],
    '2021_NOVEMBER_2F': [
        ('voters', '8(c)(ii) 8(d)', 'What the election percentages represent', 8, 62, 102),
        ('kez', '8(c)(ii)', 'Kez’s comparison of two groups of voters', 9, 62, 117),
        ('january', '12(e)(iv)', 'Given January average spend', 17, 396, 451),
    ],
    '2021_NOVEMBER_2H': [
        ('sales_graph', '10(c)', 'Quarterly sales and graph for plotting the moving averages', 12, 60, 595),
    ],
    '2022_JUNE_2F': [
        ('vizslas', '6(e)', 'Recorded mass and height of the nine dogs', 6, 61, 190),
    ],
    '2025_JUNE_1F': [
        ('cakes', '4(c)', 'Pictogram of cake preferences', 4, 373, 650),
    ],
    '2023_JUNE_1F': [
        ('class_sizes', '10(c)', 'Sample of woodwork classes', 22, 73, 331),
    ],
    '2023_JUNE_1H': [
        ('forecast', '18(b)(iii)', 'The forecast for Q1 2020', 25, 60, 120),
    ],
    '2023_JUNE_2H': [
        ('given_iqr', '5(d)', 'Given spread of the app scores', 5, 619, 663),
    ],
    'SAMPLE_1F': [
        ('brothers', '1(b) 1(c)', 'Tom’s survey about brothers', 2, 86, 111),
        ('pack_contents', '3(b) 3(c)', 'Pack label and recorded numbers of bars', 4, 48, 382),
        ('covers', '6(b)', 'Josh’s phone cover colours', 8, 48, 186),
        ('phone_brands', '8(b) 8(c) 8(d)', 'Phone brands in Samantha’s class', 12, 48, 337),
        ('interviews', '9(b)', 'David’s proposed way of collecting data', 16, 48, 114),
        ('travel', '10(b) 10(c)', 'Weather and Imran’s journey to work', 17, 48, 159),
        ('readings', '11(b) 11(c) 11(d)', 'Table of blood pressure readings', 18, 48, 256),
        ('town', '13(b)', 'Birth and death rates and Quinlan’s claim', 20, 48, 119),
    ],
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
    '2020_NOVEMBER_1H': {'16(g)': (27, 61, 412), '16(h)': (27, 428, 474)},
    '2020_NOVEMBER_2F': {'8(b)(ii)': (9, 62, 100)},
    # The linked predecessor already includes the work space and complete table.
    '2021_NOVEMBER_1F': {'8(b)': (9, 61, 116)},
    '2021_NOVEMBER_2H': {'10(f)(i)': (14, 61, 252), '10(f)(ii)': (14, 416, 460)},
    '2022_JUNE_1H': {'9(a)': (10, 61, 515), '12(c)': (15, 60, 105)},
    '2022_JUNE_2F': {'6(e)': (7, 438, 618), '11(b)': (13, 411, 765)},
    '2023_JUNE_1F': {'10(b)': (23, 73, 462)},
    '2023_JUNE_1H': {'18(b)(ii)': (25, 61, 115), '18(d)': (27, 61, 536)},
    '2025_JUNE_1H': {'5(c)': (7, 292, 746)},
    'SAMPLE_1F': {
        # The choice rows sit below the mark allocation in this specimen.
        '1(a)': (2, 86, 214), '1(b)': (2, 263, 367), '1(c)': (2, 418, 547),
        '4(a)': (6, 47, 132),
        '2(a)': (3, 47, 513), '3(c)': (5, 48, 388),
        '5(a)': (7, 47, 189), '6(a)': (8, 48, 386), '8(b)': (12, 471, 611),
        '8(c)': (13, 47, 790), '11(a)': (18, 47, 300),
    },
    '2021_NOVEMBER_1H': {'9(c)': (16, 60, 299), '9(d)': (16, 300, 383)},
    '2023_JUNE_2F': {'8(b)(i)': (12, 500, 546), '11(b)': (21, 62, 458)},
    '2025_JUNE_1F': {'11(c)': (23, 290, 746)},
    'SAMPLE_1H': {'7(b)': (8, 522, 669), '14(d)': (19, 47, 790)},
    'SAMPLE_2H': {'11(b)': (14, 599, 647)},
}


# Course point corrections based on the assessed operation, not a keyword in its setting.
TOPICS = {
    '2020_NOVEMBER_2F': {'R4': '8(b)(i) 8(b)(ii) 8(b)(iv) 8(b)(v) 8(c)'},
    '2021_NOVEMBER_2F': {'R3': '12(e)(i) 12(e)(iii) 12(e)(iv)'},
    '2021_NOVEMBER_2H': {'R5': '10(b) 10(c) 10(d) 10(e) 10(f)(i) 10(f)(ii)'},
    '2022_JUNE_2F': {'R4': '6(a) 6(c) 6(d) 6(e)', 'R2': '11(a) 11(b)'},
    '2022_JUNE_2H': {'R2': '10(a)(i) 10(a)(ii)'},
    '2023_JUNE_1F': {'R2': '10(a) 10(b)'},
    '2023_JUNE_1H': {'R5': '18(b)(i) 18(b)(ii) 18(b)(iii) 18(c)(i) 18(c)(ii) 18(d) 18(e)(i) 18(e)(ii)'},
    'SAMPLE_1F': {'R1': '2(a) 3(c) 6(a) 6(c) 8(c)', 'R3': '5(a) 5(b) 5(c)', 'C2': '8(e) 8(h)'},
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
    if edition == 'SAMPLE_1F':
        # The five continuation labels were mistaken for numbers in the next exercise.
        # Preserve the original keys, including the Q09 prefix used in saved attempts.
        by_id = {q['question_id']: q for q in questions}
        for index, suffix in enumerate('defgh', 28):
            q = by_id[f'{pid}_Q09_P{index}']
            name = '8(' + suffix + ')'
            if q['scheme_question_number'] != (name + '(i)' if suffix == 'f' else name):
                raise ValueError('Check the specimen scheme before correcting ' + name)
            q.update(question_number='8', parent_question_id=pid + '_Q08', part_label=name)
    by_label = {q['part_label']: q for q in questions}
    for point, labels in TOPICS.get(edition, {}).items():
        for name in labels.split():
            q = by_label[name]
            spec = 'AQA_8382_ST_' + point
            if q['primary_spec_points'] != [spec]:
                q['primary_spec_points'] = [spec]
                q['provenance']['tag_basis'] = 'Reviewed against the printed task and marking guidance'
    if len(by_label) != len(questions):
        raise ValueError('Ambiguous labels ' + pid)
    file_root = 'assets/' + BANK + '/' + pid + '/'
    for target, labels in LINKS.get(edition, {}).items():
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

    # A previously reviewed copy can already be present in a published bank.
    # Keep the original file on those units, including its grading evidence.
    equivalents = {
        'club_study': 'q09_league_price_investigation.webp', 'businesses': 'q14_business_features_venn.webp',
        'spinner': 'q08_spinner_and_die.webp', 'weather': 'q06_imran_weather_rules.webp',
        'readings': 'q11_blood_pressure_reading_table.webp', 'town': 'q13_original_town_population_claim.webp',
    }
    for name, labels, caption, *coords in SETUP.get(edition, []):
        for label in labels.split():
            q = by_label[label]
            items = q['context'].get('intros', [])
            files = [Path(item['image_url']).name for item in items]
            filename = 'given_' + name + '.webp'
            if equivalents.get(name) in files:
                if filename in files:
                    index = files.index(filename)
                    items.pop(index)
                    q['provenance']['context_regions'].pop(index)
                continue
            intro(q, filename, caption, qp, region(*coords))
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
    # Part labels can be centred halfway down multi-row methods. Use the
    # printed table boundaries, including guidance after the last award.
    from tools.boards.common import table_rows
    table_rows.apply('8382', pid, questions, assets, qp, ms)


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
