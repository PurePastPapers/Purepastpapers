"""Locate OCR Psychology and Sociology question units in publisher PDFs."""
from collections import defaultdict
import re

import fitz

from tools.boards.ocr.science_layout import markers, printed_label, region, rows_for
from tools.ocrhum.sources import compact

SOURCE = re.compile(r"^Source ([A-C])(?:\s|$|[–—-])", re.I)

NUMBER = re.compile(r"^\*?(\d{1,2})[.*#]*$")
COMPACT = re.compile(r"^\*?(\d{1,2})\(([a-z])\)\*?$")
PART = re.compile(r"^\*?\([a-z]+\)\*?$")
TARIFF = re.compile(r"\[\s*([1-9]\d?)\s*\]\s*$")
SECTION = re.compile(r"^Section ([A-C])\b", re.I)
OPTION = re.compile(r"^Option ([1-4])\b", re.I)
STOP = re.compile(r"^END OF QUESTION PAPER|^Copyright Information", re.I)
FURNITURE = re.compile(
    r"^©|^Turn over|^Blank page|^(?:Do not|Please do not) write|^Extra answer space|"
    r"^Additional answer space|^Continue your answer|^Question \d+ continued|"
    r"^You (?:should|are advised to) spend|^Answer all (?:the )?questions|"
    r"^Choose (?:one|two) option|^Write your answer|^\d+\s*(?:©|H\d+[/])|^Version \d", re.I,
)
DOTS = re.compile(r"^\.{3,}$|^…+$")


def rows(document, cover, end):
    for page in document:
        if not cover < page.number + 1 <= end or page.rect.width > page.rect.height:
            continue
        for row in rows_for(page):
            text = compact(" ".join(word[4] for word in row))
            if text and not FURNITURE.match(text):
                yield (page.number, min(w[1] for w in row), max(w[3] for w in row), text, row)


def render_regions(document, source_rows):
    page_ranges = defaultdict(list)
    for page, top, bottom, _, _ in source_rows:
        page_ranges[page].append((top, bottom))
    return [
        region(document[page], min(a for a, _ in bounds) - 2, max(b for _, b in bounds) + 3)
        for page, bounds in page_ranges.items()
    ]


def locate(path, source):
    """Return candidate units and unscored material; fail on a missing printed tariff."""
    cover = source["documents"]["question_paper"]["cover_page"]
    end = source["documents"]["question_paper"].get("last_page", 10_000)
    units, stems, gaps, nodes = [], {}, {}, {}
    key, section, option, active, pending = (), "A", None, None, []
    with fitz.open(path) as document:
        for line in rows(document, cover, end):
            p, top, bottom, text, words = line
            if STOP.match(text):
                # Some templates put END OF QUESTION PAPER in a bottom footer while
                # the actual question is printed above it.
                break
            if match := SECTION.match(text):
                section, option, active = match[1].upper(), None, None
                pending.clear()
                continue
            if match := OPTION.match(text):
                option, active = int(match[1]), None
                pending.clear()
                continue
            x = words[0][0]
            start = []
            symbol = words[0][4]
            if x <= 65 and (match := COMPACT.fullmatch(symbol)):
                number = int(match[1])
                if number == (key[0] if key else 0) + 1 and match[2] == "a":
                    start = [((number,), top, False), ((number, "a"), top, "*" in symbol)]
            elif x <= 65 and (match := NUMBER.fullmatch(symbol)):
                number = int(match[1])
                if (number == (key[0] if key else 0) + 1 and x < 62
                        and (len(words) == 1 or not words[1][4].isdigit())):
                    first = (*words[0][:4], symbol.replace("#", ""), *words[0][5:])
                    start = markers([first, *words[1:]], key, 52, 0, False, False)
            elif x <= 125 and key and PART.fullmatch(symbol):
                # A labelled contingency-table cell in the 2021 Research methods
                # multiple-choice section is part of the prompt to question 13.
                cell_label = (source["paper_id"] == "OCR_H567_2021_NOVEMBER_01"
                              and key == (13,) and section == "A" and x > 65)
                if not cell_label:
                    start = markers(words, key, 52, 0, False, False)
            if start:
                if pending:
                    kept = [line for line in pending
                            if re.search(r"[A-Za-z]", line[3]) and not line[3].startswith("Your answer")]
                    if kept:
                        gaps[printed_label(start[0][0])] = {"section": section, "rows": kept}
                pending.clear()
                for i, (key, _, extended) in enumerate(start):
                    active = {"key": key, "section": section, "option": option, "rows": [],
                              "extended": extended or "*" in words[0][4]}
                    nodes[key] = active
                    if i < len(start) - 1:
                        # Inline label pairs have no separate stem.
                        active = None
            if active is None or active.get("marks"):
                if not all(DOTS.fullmatch(w[4]) or w[4].isdigit() for w in words):
                    pending.append(line)
                continue
            active["rows"].append(line)
            right = "".join(w[4] for w in words if w[2] > document[p].rect.width * .86)
            if mark := TARIFF.search(right):
                active["marks"] = int(mark[1])
                active["tariff"] = {"page": p + 1, "y": round(top, 2)}
                units.append(active)

        for key, node in nodes.items():
            if node.get("marks") or not node["rows"]:
                continue
            text = " ".join(line[3] for line in node["rows"])
            if re.fullmatch(r"\d{1,2}\*?", text):
                continue
            if any(u["key"][:len(key)] == key for u in units):
                stems[printed_label(key)] = {"regions": render_regions(document, node["rows"]), "text": text}
        for gap in gaps.values():
            content = gap.pop("rows")
            gap["regions"] = render_regions(document, content)
            gap["text"] = " ".join(line[3] for line in content)
            starts = [(index, match[1].upper()) for index, line in enumerate(content)
                      if (match := SOURCE.match(line[3])) and line[4][0][0] < 100]
            if starts:
                gap["sources"] = {}
                for i, (start, label) in enumerate(starts):
                    end = starts[i + 1][0] if i + 1 < len(starts) else len(content)
                    regions = render_regions(document, content[start:end])
                    if end < len(content) and content[end][0] == content[end - 1][0]:
                        # The bottom of a first source can contain an unlabelled image.
                        regions[-1]["bbox"][3] = round((content[end][1] - 3) / document[content[end][0]].rect.height, 7)
                    gap["sources"][label] = regions

        records = []
        for unit in units:
            key = unit["key"]
            label = printed_label(key)
            content = unit["rows"]
            prompt = " ".join(line[3] for line in content if not re.match(r"^(?:\d\s+)?\.{4,}", line[3]))
            records.append({
                "label": label, "question": str(key[0]), "section": unit["section"], "option": unit["option"],
                "marks": unit["marks"], "extended_response": unit["extended"],
                "regions": render_regions(document, content), "tariff": unit["tariff"], "text": prompt,
                "stems": [printed_label(key[:i]) for i in range(1, len(key)) if printed_label(key[:i]) in stems],
            })
        unresolved = [printed_label(key) for key, node in nodes.items()
                      if not node.get("marks") and not any(u["key"][:len(key)] == key for u in units)]
    return {"units": records, "stems": stems, "gaps": gaps, "unresolved": unresolved}


def choice_count(qualification, component):
    if qualification == "H567" and component == "03":
        return 2
    if qualification == "H569" and component == "03":
        return 1
    if qualification in ("H580", "H583") and component in ("01", "03"):
        return 1
    return 0


def marks_for_sitting(units, choose):
    counts = defaultdict(int)
    for unit in units:
        counts[unit["option"]] += unit["marks"]
    compulsory = counts.pop(None, 0)
    if counts and (not choose or len(counts) < choose or len(set(counts.values())) != 1):
        raise ValueError(f"Unbalanced options {dict(counts)}")
    if choose and not counts:
        raise ValueError("No printed options found")
    return compulsory + sum(sorted(counts.values())[:choose])
