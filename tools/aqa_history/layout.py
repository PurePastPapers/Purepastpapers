"""Identify AQA 7042 prompts, grouped stimulus, and exact question-level schemes."""
import re

import fitz

from tools.boards.aqa.science_layout import lines

TARIFF = re.compile(r"\[\s*(25|30)\s+marks?\s*\]\s*$", re.I)
QUESTION_LABEL = re.compile(r"^0\s*([1-4])(?:\s+|$)")
STIMULUS = re.compile(r"^(?:Extract|Source)\s+([ABC])(?:\s*$|\s+not reproduced\b)", re.I)
REMOVED = re.compile(
    r"not reproduced here|copyright restrictions|copyright reasons|"
    r"cannot be reproduced|unavailable due to copyright|has been removed", re.I,
)
FURNITURE = re.compile(
    r"^(?:IB[/\\]|\*\d|MARK SCHEME\s*[–-]|\d+\s*$|\(?turn over\b|"
    r"blank page|do not write|end\s+of\s+questions|copyright information|"
    r"there are no questions|section [AB]$|answer question 0?1\.?$|answer (?:either )?two questions\.?$)",
    re.I,
)
BOUNDARY = re.compile(r"^(?:copyright information|end\s+of\s+questions)$", re.I)
REPORT_HEAD = re.compile(r"^(?:Question\s+0?([1-4])|Q\s*0?([1-4]))\s*[.:–—-]?\s*$", re.I)
REPORT_END = re.compile(r"^(?:mark ranges and award of grades|grade boundaries|further copies)", re.I)


def rows(doc):
    for page in list(doc)[1:]:
        for row in sorted(lines(page), key=lambda line: (round(line.box.y0, 1), line.box.x0)):
            if row.text and 53 < row.box.y0 < page.rect.height - 47:
                yield row


def labels(body, doc):
    found = []
    for row in body:
        limit = doc[row.page].rect.width * .17
        compact = "".join(row.text.split())
        if row.box.x0 >= limit:
            continue
        if compact == "0":
            adjacent = next((other for other in body
                             if other.page == row.page and other.text in ("1", "2", "3", "4")
                             and row.box.x1 - 2 <= other.box.x0 < limit
                             and abs(other.box.y0 - row.box.y0) < 2), None)
            if adjacent:
                found.append((int(adjacent.text), row))
        elif match := QUESTION_LABEL.match(row.text):
            found.append((int(match[1]), row))
    if [number for number, _ in found] != [1, 2, 3, 4]:
        raise ValueError(f"Expected exactly printed Q01–Q04, found {[number for number, _ in found]}")
    return [row for _, row in found]


def lower(row):
    return row.page, row.box.y0 - 4


def upper(row):
    return row.page, row.box.y1 + 1


def region_records(doc, body, start, end):
    result = []
    for index in range(start[0], end[0] + 1):
        page = doc[index]
        top = start[1] if index == start[0] else 53
        bottom = end[1] if index == end[0] else page.rect.height - 49
        visible = [row for row in body if row.page == index and top <= row.box.y0 < bottom
                   and not FURNITURE.search(row.text)]
        graphics = [fitz.Rect(drawing["rect"]) for drawing in page.get_drawings()
                    if top < drawing["rect"].y0 and drawing["rect"].y1 < bottom
                    and drawing["rect"].width > 23 and drawing["rect"].height > 10]
        graphics += [fitz.Rect(image["bbox"]) for image in page.get_image_info()
                     if top <= image["bbox"][1] and image["bbox"][3] <= bottom]
        edges = [row.box for row in visible] + graphics
        if edges:
            # Retain the full typeset line width, including the original source line numbers.
            result.append({"page": index + 1, "bbox": [0.064,
                           max(top, min(edge.y0 for edge in edges) - 3) / page.rect.height, 0.938,
                           min(bottom, max(edge.y1 for edge in edges) + 3) / page.rect.height]})
    return result


def prompt_text(body, start, end, *, scheme=False):
    sequence = []
    for row in body:
        if not lower(start) <= row.position < end:
            continue
        text = QUESTION_LABEL.sub("", row.text) if row is start else row.text
        if scheme and re.match(r"^(?:Target\s*:|AO[123]\s*:|Generic Mark Scheme)", text, re.I):
            break
        text = TARIFF.sub("", text).strip()
        if text and not FURNITURE.match(text):
            sequence.append(text)
    return " ".join(sequence)


def question_regions(doc):
    body = list(rows(doc))
    starts = labels(body, doc)
    tariffs = [row for row in body if TARIFF.search(row.text)]
    if [int(TARIFF.search(row.text)[1]) for row in tariffs] != [30, 25, 25, 25]:
        raise ValueError("Original question-paper tariffs are not exactly 30, 25, 25, 25")
    if not all(start.position < mark.position and (i == 3 or mark.position < starts[i + 1].position)
               for i, (start, mark) in enumerate(zip(starts, tariffs))):
        raise ValueError("Question labels and printed tariffs are out of sequence")
    source_by_letter = {}
    for row in body:
        if row.position >= starts[1].position:
            break
        if match := STIMULUS.match(row.text):
            source_by_letter.setdefault(match[1].upper(), row)
    sources = list(source_by_letter.values())
    if [STIMULUS.match(row.text)[1].upper() for row in sources] != ["A", "B", "C"]:
        raise ValueError("Question 01 stimulus labels A, B and C could not be verified")
    if sources[-1].position >= starts[0].position:
        raise ValueError("Question 01 stimulus follows its prompt and needs a layout review")
    context_body = [row for row in body if lower(sources[0]) <= row.position < lower(starts[0])]
    withheld = []
    for i, source in enumerate(sources):
        end = lower(sources[i + 1]) if i + 1 < len(sources) else lower(starts[0])
        source_rows = (row.text for row in context_body if lower(source) <= row.position < end)
        if REMOVED.search(" ".join(source_rows)):
            withheld.append(f"{source.text.split()[0]} {STIMULUS.match(source.text)[1].upper()}")
    context = region_records(doc, body, lower(sources[0]), lower(starts[0]))
    questions = []
    for i, (start, mark) in enumerate(zip(starts, tariffs)):
        marks = int(TARIFF.search(mark.text)[1])
        prompt = prompt_text(body, start, upper(mark))
        if len(prompt) < 18:
            raise ValueError(f"Question {i+1:02} has no usable prompt")
        questions.append({"number": i + 1, "marks": marks, "prompt": prompt,
                          "regions": region_records(doc, body, lower(start), upper(mark)),
                          "stimulus": context if i == 0 else [], "withheld": withheld if i == 0 else []})
    return questions


def scheme_regions(doc, expected_ao):
    body = list(rows(doc))
    starts = labels(body, doc)
    result = []
    for i, head in enumerate(starts):
        end = lower(starts[i + 1]) if i < 3 else (len(doc) - 1, doc[-1].rect.height - 49)
        scoped = [row for row in body if lower(head) <= row.position < end]
        if stop := next((row for row in scoped if BOUNDARY.fullmatch(row.text)), None):
            end = lower(stop)
            scoped = [row for row in scoped if row.position < end]
        required_ao = expected_ao if i == 0 else "AO1"
        text = " ".join(row.text for row in scoped)
        if not re.search(rf"\b(?:Target\s*:\s*|Assessment objective\s*:?\s*)?{required_ao}\b", text, re.I):
            raise ValueError(f"Scheme Q{i+1:02} lacks expected objective {required_ao}")
        level_labels = all(re.search(rf"\b(?:L|Level\s*){level}\b", text, re.I) for level in range(1, 6))
        ranges = [(1, 6), (7, 12), (13, 18), (19, 24), (25, 30)] if i == 0 else [(1, 5), (6, 10), (11, 15), (16, 20), (21, 25)]
        level_bands = all(re.search(rf"(?<!\d){lo}\s*[-–—]\s*{hi}(?!\d)", text) for lo, hi in ranges)
        if not (level_labels or level_bands):
            raise ValueError(f"Scheme Q{i+1:02} does not contain all five levels")
        indic = next((row for row in scoped if re.match(
            r"^(?:Indicative content|Arguments (?:supporting|suggesting)|Note: This content|Extract A\s*$|Source A\s*$)",
            row.text, re.I)), None)
        if not indic:
            raise ValueError(f"Scheme Q{i+1:02} lacks its indicative content")
        result.append({"levels": region_records(doc, body, lower(head), lower(indic)),
                       "indicative": region_records(doc, body, lower(indic), end),
                       "prompt": prompt_text(body, head, next((upper(row) for row in scoped if TARIFF.search(row.text)), end), scheme=True)})
    return result


def report_sections(doc, eligible):
    body = list(rows(doc))
    sections = []
    current = None
    seen = set()
    for row in body:
        if REPORT_END.match(row.text):
            if seen:
                break
            continue
        if match := REPORT_HEAD.fullmatch(row.text):
            number = int(match[1] or match[2])
            if number in seen:
                return []
            seen.add(number)
            current = {"id": f"q-{number:02}", "heading": f"Question {number:02}",
                       "targets": [{"q": str(number)}], "pages": [], "paras": []}
            if number in eligible:
                sections.append(current)
            continue
        if current and not FURNITURE.match(row.text) and not re.match(r"^(?:©|Report on the exam)", row.text, re.I):
            if row.page + 1 not in current["pages"]:
                current["pages"].append(row.page + 1)
    return [section for section in sections if section["pages"]]
