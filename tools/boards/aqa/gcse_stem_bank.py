#!/usr/bin/env python3
"""Turn AQA GCSE STEM link-only papers into interactive practice packs.

python3 tools/boards/aqa/gcse_stem_bank.py CODE --cache DIR [--paper PAPER_ID ...] [--fetch]

CODE is 8461, 8462, 8463, 8464, 8465 or 8525. Every resources_only paper in
data/papers/<SID>.json is matched to its official question paper and mark scheme
(docs/audits/gcse-aqa-stem/official-resources.json, by URL), cut into printed scored
parts with tools/boards/aqa/science_layout.py and matched to official scheme rows with
science_schemes.py (levelled 6-mark rows use the 8461 June 2025 extended-row reader).
Specification tags are the codes printed in each scheme row's reference column.
A part becomes a practice question only when its printed tariff, scheme row and at
least one specification tag reconcile; anything else stays on the official PDF and is
listed in data/imports/<slug>/coverage-archive.json. Existing packs are never rewritten.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import urllib.request

import fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.boards.aqa import science_layout as layout  # noqa: E402
from tools.boards.aqa import science_schemes as schemes  # noqa: E402
from tools.boards.aqa import answer_format, gcse_recovery, response_areas
from tools.boards.aqa.science_render import render  # noqa: E402
from tools.boards.common.packs import write_json, write_pack  # noqa: E402
from tools.aqagcsebiojune25.build import extended_row  # noqa: E402

INDEX = ROOT / "docs/audits/gcse-aqa-stem/official-resources.json"
SUBJECTS = {
    "8461": ("AQA_GCSE_BIOL_8461", "aqagcsebio"),
    "8462": ("AQA_GCSE_CHEM_8462", "aqagcsechem"),
    "8463": ("AQA_GCSE_PHYS_8463", "aqagcsephysics"),
    "8464": ("AQA_GCSE_COMBSCI_8464", "aqatrilogy"),
    "8465": ("AQA_GCSE_COMBSCI_8465", "aqasynergy"),
    "8525": ("AQA_GCSE_CS_8525", "aqagcsecs"),
}
_lines = layout.lines


def label_baseline(spans):
    first = fitz.Rect(spans[0]["bbox"])
    # Some Synergy labels raise the second digit and dot by 2.002 pt.
    # The final part digit sits on the same baseline as the leading zero.
    final = fitz.Rect(spans[-1]["bbox"])
    if spans[-1]["text"].strip().isdigit() and 2 < final.y0 - first.y0 < 2.01:
        return fitz.Rect(first.x0, final.y0, first.x1, final.y1)
    return first


def split_label_lines(page, *, split_marking_labels=False, split_question_digits=False):
    """Some Synergy editions set "1 . 1" and the prompt in one text line (a 14pt point
    raises the line box). Emit the bold label pieces on the first digit's baseline."""
    if not split_question_digits:
        yield from _lines(page, split_marking_labels=split_marking_labels)
        return
    for row in _lines(page, split_marking_labels=split_marking_labels, split_question_digits=True):
        if (re.fullmatch(r"\d\s*\.\s*\d{1,2}", row.text) and row.box.x0 < page.rect.width * .16
                and "Bold" in row.font and row.box.height > 16):
            spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])
                     for s in ln["spans"] if fitz.Rect(ln["bbox"]) == row.box and s["text"].strip()]
            if spans:
                first = label_baseline(spans)
                yield layout.Line(row.page, fitz.Rect(row.box.x0, first.y0, row.box.x1, first.y1), row.text,
                                  row.font, spans[0]["size"])
                continue
        match = re.match(r"^(\d)\s*\.\s*(\d{1,2})\s+(\S.*)$", row.text)
        if match and row.box.x0 < page.rect.width * .16 and "Bold" in row.font:
            spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])
                     for s in ln["spans"] if fitz.Rect(ln["bbox"]) == row.box]
            bold = []
            for span in spans:
                if "Bold" not in span["font"] and span["text"].strip():
                    break
                bold.append(span)
                # "Table 1" and "Figure 3" can also be bold on this line.
                # Stop at the printed label, before the prompt can widen it
                # beyond the number rail and absorb a second marked part.
                if re.sub(r"\s+", "", "".join(s["text"] for s in bold)) == f"{match[1]}.{match[2]}":
                    break
            if spans and bold and len(bold) < len(spans):
                first = label_baseline(bold)
                box = fitz.Rect(first.x0, first.y0, max(fitz.Rect(s["bbox"]).x1 for s in bold if s["text"].strip()), first.y1)
                yield layout.Line(row.page, box, f"{match[1]} . {match[2]}", bold[0]["font"], bold[0]["size"])
                rest = spans[len(bold):]
                text = " ".join("".join(s["text"] for s in rest).split())
                yield layout.Line(row.page, fitz.Rect(rest[0]["bbox"]) | fitz.Rect(row.box.x1 - 1, first.y0, row.box.x1, first.y1),
                                  text, rest[0]["font"], rest[0]["size"])
                continue
        yield row


layout.lines = split_label_lines
REF = re.compile(r"(?<![\d.])(\d\.\d{1,2}(?:\.\d{1,2}){0,3})(?![\d.])")
VERSION = "aqa-gcse-stem-archive-v1"


def leaf_codes(spec):
    codes = {}
    for section in spec["sections"]:
        for topic in section["topics"]:
            for point in topic["points"]:
                codes[point.get("code") or point["id"].rsplit("_", 1)[-1]] = point
    return codes


def resolve(code, leaves):
    """Map a printed reference to the deepest leaf it names (or its unique parent leaf)."""
    probe = code
    while probe:
        if probe in leaves:
            return probe
        probe = probe.rpartition(".")[0]
    under = [key for key in leaves if key.startswith(code + ".")]
    return under[0] if len(under) == 1 else None


def printed_refs(doc, regions, leaves):
    found = []
    for region in regions:
        page = doc[region["page"] - 1]
        _, top, _, bottom = region["bbox"]
        box = fitz.Rect(page.rect.width * .70, top * page.rect.height, page.rect.width * .97,
                        bottom * page.rect.height)
        for code in REF.findall(page.get_text(clip=box)):
            if (leaf := resolve(code, leaves)):
                found.append(leaf)
    return list(dict.fromkeys(found))


def question_refs(pid, label, prompt, scheme, regions, leaves):
    refs = printed_refs(scheme, regions, leaves)
    if pid == 'AQA_8463_SAMPLE_1F' and label == '01.3':
        # The specimen prints the old, broad 4.2.3. The current specification
        # gives this exact definition its own leaf in 4.2.4.3.
        if 'What is the National Grid?' not in prompt or '4.2.4.3' not in leaves:
            raise ValueError('National Grid specimen or specification changed')
        return ['4.2.4.3']
    return refs


def fetch(url, path):
    if not path.is_file():
        raw = urllib.request.urlopen(url, timeout=60).read()
        if not raw.startswith(b"%PDF-"):
            raise ValueError(f"not a PDF: {url}")
        path.write_bytes(raw)
    return path


def part_id(pid, label):
    return f"{pid}_Q{label.replace('.', '_')}" + ("" if "." in label else "_W")


def ink_bottom(page, top, bottom):
    """Lowest printed text or drawing between two heights (PDF points)."""
    lows = [b[3] for b in page.get_text("blocks") if b[1] >= top - 1 and b[3] <= bottom
            and not re.match(r"^\s*(?:Turn over|Question \d+ continues|\*\d+\*|IB/)", b[4])]
    lows += [d["rect"].y1 for d in page.get_drawings() if d["rect"].y0 >= top - 1 and d["rect"].y1 <= bottom
             and d["rect"].width < page.rect.width * .8]
    return max(lows, default=None)


def extend_regions(doc, units, floor=.905):
    """Grow each part's last crop over printed content up to the next part on its page.

    The layout reader can stop after the first options of a tick-box list and pass the
    rest to the next part as its lead-in. For a choice question that lead-in is folded
    back into the part and dropped from the next part's context."""
    for index, unit in enumerate(units):
        if not unit["regions"]:
            continue
        last = unit["regions"][-1]
        number, (x0, y0, x1, y1) = last["page"], last["bbox"]
        later = units[index + 1:]
        if later and unit["multiple_choice"]:
            nxt = later[0]
            own = [r for r in nxt["lead_in_regions"] if r["page"] == number and r["bbox"][1] >= y1 - .002]
            if own and nxt["parent"] == unit["parent"]:
                y1 = max(y1, max(r["bbox"][3] for r in own))
                keep = [r for r in nxt["context_regions"] if not (r["page"] == number and r["bbox"][1] >= last["bbox"][3] - .002
                                                                 and r["bbox"][3] <= y1 + .002)]
                nxt["context_regions"] = keep
                nxt["lead_in_regions"] = [r for r in nxt["lead_in_regions"] if r not in own]
        tops = [r["bbox"][1] for item in later
                for r in item["regions"] + item["lead_in_regions"] + item["stem_regions"]
                if r["page"] == number and r["bbox"][1] > y1 - .002]
        limit = min(tops, default=floor) - .004
        page = doc[number - 1]
        height = page.rect.height
        ink = ink_bottom(page, y1 * height, limit * height)
        bottom = max(y1, min(limit, (ink + 6) / height)) if ink else y1
        if bottom > last["bbox"][3]:
            unit["regions"] = unit["regions"][:-1] + [{**last, "bbox": [x0, y0, x1, round(bottom, 6)]}]


# Reviewed against the official PDF covering this exact component and series.
BIOLOGY_2023_1F = 'AQA_8461_2023_JUNE_1F'
BIOLOGY_2023_1F_SHA = 'f19cdeec78a6ccfc126ae8d0ddb29ee812a9ba91debd3cd7c0c5770b1aafe356'
SYNERGY_2024_3F = 'AQA_8465_2024_JUNE_3F'
SYNERGY_2024_3F_SHA = '07a4e544185cd9eac5163200f46224c74fafbfb5b199bbe1619ae38d47fa497a'
SYNERGY_COLLISION_STEM = [
    {'page': 10, 'bbox': [0.058802, 0.080966, 0.907597, 0.194]},
    {'page': 10, 'bbox': [0.058802, 0.6176, 0.907597, 0.648801]},
    {'page': 11, 'bbox': [0.058802, 0.073654, 0.907597, 0.116665]},
]
SYNERGY_HILL_STEM = [{'page': 14, 'bbox': [0.058802, 0.073445, 0.907597, 0.108076]}]
SYNERGY_2024_1F = 'AQA_8465_2024_JUNE_1F'
SYNERGY_2024_1F_SHA = '4d92d721695ea66900a48127f25c069ae28ca6321af5f6a5c9af5508046fd7e2'
SYNERGY_NERVOUS_SYSTEM_STEM = [{'page': 17, 'bbox': [0.07, 0.086917, 0.87, 0.120]}]
SYNERGY_BACTERIAL_CELL_STEM = [{'page': 32, 'bbox': [0.07, 0.086917, 0.87, 0.145]}]
SYNERGY_REVIEWED_STEMS = {
    (SYNERGY_2024_3F, SYNERGY_2024_3F_SHA): {
        **dict.fromkeys(('03.1', '03.2', '03.3', '03.4'), SYNERGY_COLLISION_STEM),
        **dict.fromkeys(('03.5', '03.6'), SYNERGY_HILL_STEM),
    },
    (SYNERGY_2024_1F, SYNERGY_2024_1F_SHA): {
        **dict.fromkeys(('05.2', '05.6', '05.7'), SYNERGY_NERVOUS_SYSTEM_STEM),
        **dict.fromkeys(('08.1', '08.2'), SYNERGY_BACTERIAL_CELL_STEM),
    },
}
REVIEWED_CHOICE_ENDS = {
    SYNERGY_2024_1F + '_Q05_2': 725.0,  # Before the printed continuation notice on page 17.
    SYNERGY_2024_3F + '_Q03_2': 620.0,  # Before the printed continuation notice on page 11.
    BIOLOGY_2023_1F + '_Q01_1': 351.0,  # Before the new investigation stem on page 2.
    BIOLOGY_2023_1F + '_Q01_9': 525.0,  # Before the printed end-of-question notice on page 5.
}


def restore_reviewed_biology_regions(paper_id, question_sha, units):
    if paper_id != BIOLOGY_2023_1F or question_sha != BIOLOGY_2023_1F_SHA:
        return
    by_label = {unit['label']: unit for unit in units}
    by_label['01.1']['regions'] = [{'page': 2, 'bbox': [0.07008, 0.167975, 0.902977, 0.370724]}]
    by_label['01.9']['regions'] = [{'page': 5, 'bbox': [0.07008, 0.384338, 0.902977, 0.591363]}]
    by_label['01.9']['context_regions'].append({'page': 2, 'bbox': [0.07008, 0.416904, 0.902977, 0.680587]})

    # The printed Q02 stem starts on page 6. The inherited page 5 crop contained Q01.9's options.
    for unit in units:
        if unit['parent'] == '02':
            unit['context_regions'] = [region for region in unit['context_regions'] if region['page'] >= 6]
    vaccine_stem, = [region for region in by_label['02.7']['context_regions'] if region['page'] == 9]
    by_label['02.8']['context_regions'].append(vaccine_stem)


def synergy_reviewed_stem(paper_id, question_sha, label):
    return SYNERGY_REVIEWED_STEMS.get((paper_id, question_sha), {}).get(label)


# The archive layout had carried an answer field from the previous parent
# into these exact 2022 Trilogy stems. The official heading starts on the
# following page. Keep all other verified context regions in printed order.
TRILOGY_2022_LEAD_INS = {
    ('AQA_8464_2022_JUNE_B1H', '4a3046f1ec3462d05337c447ccad8cf7519641a47622a01dec4a411cbccf2b66'):
        ('06', {'page': 25, 'bbox': [0.07008, 0.380631, 0.903079, 0.407935]}),
    ('AQA_8464_2022_JUNE_C1F', '67a5242dcc30e5bc00f319fcdbe70f1d0bc873b77f6ff7b795d7a31d2edf3ce9'):
        ('02', {'page': 6, 'bbox': [0.07008, 0.495868, 0.903079, 0.553459]}),
    ('AQA_8464_2022_JUNE_C2H', 'd5a140e44204441b12b3ab1af9940e7b693bae1074418a44e86eaeb8ce3a06c9'):
        ('03', {'page': 6, 'bbox': [0.07008, 0.728978, 0.903079, 0.756281]}),
}
TRILOGY_C1F_WORD_EQUATION = {'page': 7, 'bbox': [0.07008, 0.735534, 0.903079, 0.762838]}


def restore_trilogy_2022_context(paper_id, question_sha, units):
    review = TRILOGY_2022_LEAD_INS.get((paper_id, question_sha))
    if not review:
        return
    parent, discarded = review
    for unit in units:
        if unit['parent'] == parent:
            unit['context_regions'] = [r for r in unit['context_regions'] if r != discarded]
    if paper_id == 'AQA_8464_2022_JUNE_C1F':
        by_label = {u['label']: u for u in units}
        word_equation = by_label['02.2']
        calculation = by_label['02.3']
        last = word_equation['regions'][-1]
        if (last == {'page': 7, 'bbox': [0.07008, 0.597136, 0.903079, 0.718036]}
                and TRILOGY_C1F_WORD_EQUATION in calculation['context_regions']):
            word_equation['regions'][-1] = {'page': 7, 'bbox': [0.07008, 0.597136, 0.903079, 0.762838]}
            calculation['context_regions'].remove(TRILOGY_C1F_WORD_EQUATION)
    elif paper_id == 'AQA_8464_2022_JUNE_C2H':
        # Keep the prompt and response rules, stopping above the printed
        # continuation notice, which is outside this scoring unit.
        part = next(u for u in units if u['label'] == '03.1')
        if part['regions'] == [{'page': 7, 'bbox': [0.07008, 0.196195, 0.903079, 0.471742]}]:
            part['regions'] = [{'page': 7, 'bbox': [0.07008, 0.196195, 0.903079, 0.458476]}]


# Exact earlier stimuli omitted or attributed to the wrong part by the
# archive extractor. These regions contain no scored response from another part.
TRILOGY_2022_BEAN_METHOD = {'page': 10, 'bbox': [0.07008, 0.073903, 0.903079, 0.327405]}
TRILOGY_2022_BEAN_RESULTS = {'page': 11, 'bbox': [0.07008, 0.073618, 0.903079, 0.416]}
TRILOGY_2022_ILLUSTRATED_CONTEXT = {
    ('AQA_8464_2022_JUNE_B1F', 'ac28d2ebee3b0fca06175b003f4b9faf562e7824cdc1b2ef16a78cc7b6a38a79'): {
        '02.7': [{'page': 9, 'bbox': [0.07008, 0.073618, 0.903079, 0.568425]}],
    },
    ('AQA_8464_2022_JUNE_B2F', 'eee13c6ce15e96ad0719ebfada4e340869952075596be8ea9114eb08353f2222'): {
        '02.7': [TRILOGY_2022_BEAN_METHOD],
        '02.8': [TRILOGY_2022_BEAN_RESULTS],
        '02.9': [TRILOGY_2022_BEAN_METHOD, TRILOGY_2022_BEAN_RESULTS],
    },
    ('AQA_8464_2022_JUNE_C1F', '67a5242dcc30e5bc00f319fcdbe70f1d0bc873b77f6ff7b795d7a31d2edf3ce9'): {
        '03.8': [{'page': 13, 'bbox': [0.07008, 0.073267, 0.903079, 0.319065]}],
    },
}


def restore_trilogy_2022_illustrated_context(paper_id, question_sha, units):
    review = TRILOGY_2022_ILLUSTRATED_CONTEXT.get((paper_id, question_sha), {})
    for part in units:
        label = part['label']
        if label not in review:
            continue
        part['context_regions'] = list(review[label])
        # Complete the copper count, total, and percentage response fields.
        # End above the 03.9 heading on the same official page.
        if paper_id == 'AQA_8464_2022_JUNE_C1F' and label == '03.8' and part['regions'] == [
            {'page': 13, 'bbox': [0.07008, 0.339511, 0.903079, 0.412567]},
        ]:
            part['regions'] = [{'page': 13, 'bbox': [0.07008, 0.339511, 0.903079, 0.620]}]


# The printed allele key and complete reaction-time table belong to these
# specific parts. The bounding boxes stop before the next scored label.
TRILOGY_2021_CONTEXT = {
    ('AQA_8464_2021_NOVEMBER_B2F', '57edbc18e5d524895a1260aedb45494533162dd08296d5dcee2616ef4b33dc49'): (
        ('01.5',), {'page': 4, 'bbox': [0.07008, 0.337324, 0.903077, 0.394337]},
    ),
    ('AQA_8464_2021_NOVEMBER_B2H', '69334cf184a6b56f901370d4caca63a2e4ef03053f9cec6dc77e6e12d027b07d'): (
        ('05.3', '05.4'), {'page': 18, 'bbox': [0.07008, 0.073047, 0.903077, 0.437096]},
    ),
}


def restore_trilogy_2021_context(paper_id, question_sha, units):
    repair = TRILOGY_2021_CONTEXT.get((paper_id, question_sha))
    if not repair:
        return
    labels, region = repair
    for unit in units:
        if unit['label'] in labels:
            unit['context_regions'] = [
                original for original in unit['context_regions'] if original['page'] != region['page']
            ] + [region]


# Exact November 2020 Trilogy regions restored from the published booklets.
# The printed tables and statements explain the selected parts without
# bringing adjacent questions, answer spaces or raster illustrations along.
TRILOGY_2020_LEAF_TABLE = {'page': 14, 'bbox': [0.07008, 0.604571, 0.903212, 0.856376]}
TRILOGY_2020_TENNIS_FOUNDATION = [
    {'page': 26, 'bbox': [0.07008, 0.073641, 0.903212, 0.495296]},
    {'page': 27, 'bbox': [0.07008, 0.073641, 0.903212, 0.133029]},
]
TRILOGY_2020_CONTEXT = {
    ('AQA_8464_2020_NOVEMBER_B1F', '01e99bb1e5f83783e663f57b6bd561929a683556b0da71125bff89da1bb39387'): {
        '01.6': [
            {'page': 4, 'bbox': [0.07008, 0.073641, 0.903212, 0.548746]},
            {'page': 4, 'bbox': [0.189814, 0.61526, 0.903212, 0.64733]},
        ],
        '03.4': [TRILOGY_2020_LEAF_TABLE],
        '03.7': [
            {'page': 14, 'bbox': [0.07008, 0.073641, 0.903212, 0.313569]},
            TRILOGY_2020_LEAF_TABLE,
        ],
    },
    ('AQA_8464_2020_NOVEMBER_B2F', '11d70df62ac24a42320250c10d2f1a5a7e8befe959bdca6f30f80d77c65edb80'): {
        '05.2': [{'page': 17, 'bbox': [0.07008, 0.073641, 0.903716, 0.282687]}],
        '06.4': [{'page': 20, 'bbox': [0.07008, 0.073641, 0.903212, 0.10096]}],
        '07.4': [{'page': 26, 'bbox': [0.07008, 0.073641, 0.903212, 0.147282]}],
        '07.5': TRILOGY_2020_TENNIS_FOUNDATION,
        '07.6': TRILOGY_2020_TENNIS_FOUNDATION,
    },
    ('AQA_8464_2020_NOVEMBER_B2H', '1a6b67f6718bbdc3c05a1f19437b2a56be914ea48516d0489ae8c50798118980'): {
        '01.4': [{'page': 2, 'bbox': [0.07008, 0.072453, 0.903212, 0.10096]}],
        '02.4': [{'page': 8, 'bbox': [0.07008, 0.073641, 0.903212, 0.147282]}],
        '02.5': [
            {'page': 8, 'bbox': [0.07008, 0.073641, 0.903212, 0.495296]},
            {'page': 9, 'bbox': [0.07008, 0.073641, 0.903212, 0.133029]},
        ],
    },
}
TRILOGY_2020_B2H_PROMPT = {'page': 20, 'bbox': [0.07008, 0.123527, 0.903665, 0.244679]}


def restore_trilogy_2020_context(paper_id, question_sha, units):
    regions_by_part = TRILOGY_2020_CONTEXT.get((paper_id, question_sha))
    if not regions_by_part:
        return
    for unit in units:
        label = unit['label']
        if label in regions_by_part:
            unit['context_regions'] = regions_by_part[label]
        if paper_id == 'AQA_8464_2020_NOVEMBER_B2H' and label == '06.1':
            unit['regions'] = [TRILOGY_2020_B2H_PROMPT]
            unit['versioned_prompt_suffix'] = '_official_prompt'


# Exact November 2021 Chemistry source regions. Reuse the full printed
# ammonia equation and isolate the two Foundation comparison tables.
TRILOGY_2021_CHEMISTRY = {
    'AQA_8464_2021_NOVEMBER_C2F': '75933f01cfa16895a7beb3336b5267622676158441f689e4486784023e704647',
    'AQA_8464_2021_NOVEMBER_C2H': '342319a96da74b0d640d1fe33e569c14b9c63cca31560e6282a03a96b8c290be',
}
TRILOGY_2021_CHEMISTRY_PROMPTS = {
    ('C2F', '03.1'): {'page': 13, 'bbox': [0.07008, 0.134836, 0.903079, 0.373]},
    ('C2H', '02.5'): {'page': 9, 'bbox': [0.07008, 0.31186, 0.903079, 0.578]},
    ('C2H', '06.2'): {'page': 21, 'bbox': [0.07008, 0.53991, 0.903079, 0.779]},
}
TRILOGY_2021_CHEMISTRY_AIR = {'page': 8, 'bbox': [0.07008, 0.07312, 0.903079, 0.481]}
TRILOGY_2021_CHEMISTRY_MARS = {'page': 18, 'bbox': [0.07008, 0.072911, 0.903079, 0.344]}
TRILOGY_2021_CHEMISTRY_AMMONIA = {'page': 21, 'bbox': [0.07008, 0.07312, 0.903079, 0.194311]}
TRILOGY_2021_CHEMISTRY_AMMONIA_EXACT = {'page': 21, 'bbox': [0.07008, 0.07312, 0.903079, 0.174]}
TRILOGY_2021_CHEMISTRY_EMISSIONS = {'page': 7, 'bbox': [0.07008, 0.074, 0.903079, 0.102728]}
TRILOGY_2021_CHEMISTRY_RESOURCES = {'page': 20, 'bbox': [0.07008, 0.074, 0.903079, 0.102728]}


def restore_trilogy_2021_chemistry(paper_id, question_sha, units):
    component = paper_id.removeprefix('AQA_8464_2021_NOVEMBER_')
    if question_sha != TRILOGY_2021_CHEMISTRY.get(paper_id):
        return
    for unit in units:
        label = unit['label']
        if prompt := TRILOGY_2021_CHEMISTRY_PROMPTS.get((component, label)):
            unit['regions'] = [prompt]
            unit['versioned_prompt_suffix'] = '_official_prompt'
        if component == 'C2H' and unit['parent'] == '06':
            unit['context_regions'] = [TRILOGY_2021_CHEMISTRY_AMMONIA]
            if label == '06.3':
                unit['context_regions'] = [TRILOGY_2021_CHEMISTRY_AMMONIA_EXACT]
        if component != 'C2F':
            continue
        if unit['parent'] == '02':
            first = [TRILOGY_2021_CHEMISTRY_EMISSIONS]
            if label in {'02.2', '02.3', '02.4'}:
                first.append(TRILOGY_2021_CHEMISTRY_AIR)
            if label == '02.5':
                first.extend(region for region in unit['context_regions'] if region['page'] == 10)
            unit['context_regions'] = first
        if label == '04.5':
            unit['context_regions'] = [*unit['context_regions'], TRILOGY_2021_CHEMISTRY_MARS]
        if unit['parent'] == '05':
            unit['context_regions'] = [
                TRILOGY_2021_CHEMISTRY_RESOURCES,
                *(region for region in unit['context_regions'] if region['page'] > 20),
            ]


def restore_reviewed_source_regions(paper_id, question_sha, units):
    restore_trilogy_2020_context(paper_id, question_sha, units)
    restore_trilogy_2021_context(paper_id, question_sha, units)
    restore_trilogy_2021_chemistry(paper_id, question_sha, units)
    restore_trilogy_2022_context(paper_id, question_sha, units)
    restore_trilogy_2022_illustrated_context(paper_id, question_sha, units)
    restore_reviewed_biology_regions(paper_id, question_sha, units)
    for unit in units:
        regions = synergy_reviewed_stem(paper_id, question_sha, unit['label'])
        if regions:
            unit['context_regions'] = regions


def build_paper(paper, files, sid, slug, leaves, subject):
    qpath, mpath = files
    extracted = layout.extract(qpath)
    units = extracted["units"]
    pid = paper["paper_id"]
    sha_q, sha_m = sha256(qpath.read_bytes()).hexdigest(), sha256(mpath.read_bytes()).hexdigest()
    with fitz.open(qpath) as doc:
        extend_regions(doc, units)
    restore_reviewed_source_regions(pid, sha_q, units)
    answer_format.apply(pid, sha_q, sha_m, units)
    rows, errors = schemes.extract(mpath, units)
    tier = paper.get("tier")
    records, assets, holds = [], {}, {}
    bad_parents = {u["parent"] for u in units if u["removed"]}
    recovery = gcse_recovery.REVIEW.get(pid, {})
    reviewed = recovery.get("parts", {})
    if reviewed and pid.startswith("AQA_8461_2025_"):
        raise ValueError("Use the June 2025 Biology builder with its figure restrictions")
    if any(label.split(".")[0] in bad_parents for label in reviewed):
        raise ValueError(f"{pid}: a reviewed question is now redacted")
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as sdoc:
        for unit in units:
            label = unit["label"]
            if label not in rows and any(e.startswith(label + ": scheme marks [0] ") for e in errors):
                try:
                    rows[label] = extended_row(sdoc, label, unit["marks"], None)
                except Exception as error:  # levelled layout differs: keep on the PDF
                    holds[label] = f"extended scheme: {error}"
        scored = set(reviewed)
        for unit in units:
            label, parent, marks = unit["label"], unit["parent"], unit["marks"]
            if label in reviewed:
                holds.pop(label, None)
                continue
            if label in holds:
                continue
            if parent in bad_parents:
                holds[label] = "copyright material removed from this edition"
                continue
            row = rows.get(label)
            if not row or row["marks"] != marks:
                holds[label] = "official scheme row did not reconcile"
                continue
            refs = question_refs(pid, label, unit["text"], sdoc, row["regions"], leaves)
            if not refs:
                holds[label] = "no printed specification reference"
                continue
            if tier == "Foundation":
                refs = [c for c in refs if leaves[c].get("tier") != "Higher"] or refs
            deps = [d for d in unit["dependencies"] if d in scored]
            if len(deps) != len(unit["dependencies"]):
                holds[label] = "depends on a part that is not available"
                continue

            def asset(doc, regions, name):
                if name not in assets:
                    assets[name] = render(doc, regions)
                return f"assets/{slug}/{pid}/{name}"

            try:
                ctx = {"full_question_pdf_url": f"{paper['full_paper_pdf_url']}#page={unit['page']}",
                       "full_scheme_pdf_url": paper["full_mark_scheme_pdf_url"], "official_scheme_required": True}
                if unit["context_regions"]:
                    key = sha256(json.dumps(unit["context_regions"]).encode()).hexdigest()[:16]
                    ctx["stem_image_url"] = asset(qdoc, unit["context_regions"], f"CTX_{key}.webp")
                name = "Q" + label.replace(".", "_")
                prompt_name = name + unit.get("versioned_prompt_suffix", "")
                content = {"question_html": "", "mark_scheme_html": "",
                           "question_image_url": asset(qdoc, unit["regions"], f"{prompt_name}.webp"),
                           "mark_scheme_image_url": asset(sdoc, row["regions"], f"{name}_scheme.webp")}
            except Exception as error:
                holds[label] = f"render: {error}"
                continue
            scored.add(label)
            common = {k: paper[k] for k in ("subject_id", "subject", "level", "board", "qualification_code",
                                            "spec_code", "year", "series") if k in paper}
            if tier:
                common["tier"] = tier
            records.append({
                **common, "paper_id": pid, "question_id": part_id(pid, label),
                "parent_question_id": f"{pid}_Q{parent}", "question_number": str(int(parent)),
                "part_label": label, "component": paper["paper_code"], "marks": marks,
                "estimated_minutes": max(1, round(marks * 1.05)),
                "difficulty": "easy" if marks < 3 else "medium" if marks < 5 else "hard",
                "extended_response": marks >= 6, "include_in_custom_pool": True,
                "source_type": paper.get("paper_type", "real_past_paper"), "subject_category": "STEM",
                "primary_spec_points": [leaves[c]["id"] for c in refs], "crossover_spec_points": [],
                "preview_text": leaves[refs[0]]["title"], "scheme_scope": "part", "scheme_question_number": label,
                "depends_on_question_ids": [part_id(pid, d) for d in deps], "context": ctx, "content": content,
                "provenance": {"review_status": "auto_reconciled", "reviewer_type": "script",
                               "qualification_code": paper["qualification_code"], "original_parts": [label],
                               "printed_tariffs": [marks], "question_source_url": ctx["full_question_pdf_url"],
                               "scheme_source_url": f"{paper['full_mark_scheme_pdf_url']}#page={row['regions'][0]['page']}",
                               "question_source_sha256": sha_q, "scheme_source_sha256": sha_m,
                               "source_regions": unit["regions"], "scheme_regions": row["regions"],
                               "context_regions": unit["context_regions"], "official_codes": refs,
                               "part_scheme_check": "printed_label_and_tariff_reconciled",
                               "extraction_version": VERSION},
            })
        response_areas.apply(pid, records, assets, qdoc, sdoc)
        if reviewed:
            extra, images = gcse_recovery.build(paper, slug, leaves, qdoc, sdoc)
            records = gcse_recovery.merge(paper.copy(), records, extra)
            assets.update(images)
    total = paper.get("total_marks") or extracted["expected_marks"]
    available = sum(r["marks"] for r in records)
    coverage = {"paper": pid, "officialTotalMarks": total, "scoredMarks": available,
                "parts": len(reviewed.keys() | {unit["label"] for unit in units}),
                "scoredParts": len(records), "extractionIssues": extracted["issues"],
                "holds": holds}
    return records, assets, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", choices=sorted(SUBJECTS))
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--paper", action="append", default=[])
    parser.add_argument("--min-share", type=float, default=.5,
                        help="publish a paper only when this share of its marks reconciled")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    sid, slug = SUBJECTS[args.code]
    data = ROOT / "data"
    leaves = leaf_codes(json.loads((data / "specs" / f"{sid}.json").read_text()))
    subject = next(s for s in json.loads((data / "subjects.json").read_text()) if s["subject_id"] == sid)
    by_url = {r["url"]: r for q in json.loads(INDEX.read_text())["qualifications"].values() for r in q["resources"]}
    papers_path = data / "papers" / f"{sid}.json"
    papers = json.loads(papers_path.read_text())
    index_path = data / "packs" / "index.json"
    index = json.loads(index_path.read_text())
    listed = {entry["file"] for entry in index["packs"]}
    coverage_path = data / "imports" / slug / "coverage-archive.json"
    coverage = json.loads(coverage_path.read_text()) if coverage_path.exists() else {"papers": {}}
    for paper in papers:
        pid = paper["paper_id"]
        if args.paper and pid not in args.paper:
            continue
        if not paper.get("resources_only") or (data / "packs" / slug / f"{pid}.json").exists():
            continue
        try:
            files = [fetch(url, args.cache / by_url[url]["filename"]) for url in
                     (paper["full_paper_pdf_url"], paper["full_mark_scheme_pdf_url"])]
            records, assets, cov = build_paper(paper, files, sid, slug, leaves, subject)
        except Exception as error:
            coverage["papers"][pid] = {"paper": pid, "error": str(error)[:300]}
            print(pid, "ERROR", str(error)[:160])
            continue
        coverage["papers"][pid] = cov
        share = cov["scoredMarks"] / (cov["officialTotalMarks"] or 1)
        print(pid, f"{len(records)}/{cov['parts']} parts", f"{cov['scoredMarks']}/{cov['officialTotalMarks']} marks")
        if args.dry_run or not records or share < args.min_share:
            continue
        pack_paper = {k: v for k, v in paper.items() if k != "resources_only"}
        pack_paper.update(question_ids=[r["question_id"] for r in records], available_marks=cov["scoredMarks"],
                          coverage_status="complete" if cov["scoredMarks"] == cov["officialTotalMarks"] else "partial")
        note = gcse_recovery.REVIEW.get(pid, {}).get("coverage_note")
        if note and pack_paper["coverage_status"] == "partial":
            pack_paper["practice_coverage_note"] = note
        entry = write_pack(slug, pack_paper, records, assets)
        if entry["file"] not in listed:
            index["packs"].append(entry)
            listed.add(entry["file"])
        paper.pop("resources_only", None)
        paper["question_ids"] = []
    if not args.dry_run:
        write_json(papers_path, papers)
        write_json(index_path, index)
        write_json(coverage_path, coverage)


if __name__ == "__main__":
    main()
