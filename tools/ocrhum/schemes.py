"""Find the exact official scheme rows, including shared essay-level appendices."""
from collections import defaultdict
from difflib import SequenceMatcher
import re

import fitz

from tools.boards.ocr.science_schemes import rules, words_for
from tools.ocrhum.sources import compact

NEW_LABEL = re.compile(r"^Q(\d{1,2})\b", re.I)
OLD_LABEL = re.compile(r"^(\d{1,2})(?:\(?([a-z])\)?)?(?:\(?([ivx]+)\)?)?[#*]*$")
PART = re.compile(r"^\(?([a-z]+)\)?[#*]*$")
APPENDIX = re.compile(r"^(?:GENERIC MARK\s*SCHEME FOR OPTIONS?|GENERIC MARKING GRID FOR OPTIONS?)\s+QUESTIONS?\b(.*)", re.I)
END = re.compile(r"Need to get in touch|Supporting you|Tell us what you think|Assessment objectives? grid", re.I)


def lines_of(page):
    lines = []
    for word in sorted(words_for(page), key=lambda w: (w[1], w[0])):
        if not lines or abs(lines[-1][0][1] - word[1]) > 3:
            lines.append([])
        lines[-1].append(word)
    return [sorted(line, key=lambda w: w[0]) for line in lines]


def normalized(text):
    return re.findall(r"[a-z]+|\d+", text.lower())


def ratio(prompt, following):
    original = normalized(prompt.lstrip("0123456789*#() "))
    candidate = normalized(following)
    if not original or not candidate:
        return 0
    if candidate[0] in ("a", "b", "c", "d", "e") and len(candidate) == 1:
        return 1
    return SequenceMatcher(None, original[:13], candidate[:13], autojunk=False).ratio()


def old_matches(line):
    if not line:
        return None
    first = line[0]
    if first[0] >= 112 or not (45 <= first[1] <= 545):
        return None
    symbol = first[4]
    leading = 1
    if symbol.casefold() == "question" and len(line) > 1:
        symbol, leading = line[1][4], 2
    if not (match := OLD_LABEL.fullmatch(symbol)):
        return None
    number, *sub = match.groups()
    subs = [item for item in sub if item]
    for word in line[leading:]:
        if len(subs) >= 2 or not word[4].startswith("(") or not (part := PART.fullmatch(word[4])):
            break
        subs.append(part[1])
        leading += 1
    return number + "".join(f"({part})" for part in subs), leading


def new_match(line):
    first = line[0]
    if first[0] > 100 or not (47 <= first[1] < 545):
        return None
    if not (match := NEW_LABEL.match(first[4])):
        return None
    number = match[1]
    subs = re.findall(r"\(([a-z]+)\)", first[4])
    for word in line[1:4]:
        if not word[4].startswith("(") or not (part := PART.fullmatch(word[4])):
            break
        subs.append(part[1])
    return number + "".join(f"({part})" for part in subs)


def crop(page, top, bottom):
    width, height = page.rect.width, page.rect.height
    if bottom <= top + 3:
        return None
    return {"page": page.number + 1,
            "bbox": [round(28 / width, 7), round(top / height, 7),
                     round((width - 27) / width, 7), round(bottom / height, 7)]}


def appendices(page_lines, document):
    """Associate a shared AO rubric only with its explicitly named question numbers."""
    starts = []
    for page, lines in page_lines.items():
        for line in lines:
            text = compact(" ".join(w[4] for w in line))
            if match := APPENDIX.match(text):
                labels = [x for x in re.findall(r"\d+", match[1])]
                if labels:
                    starts.append((page, labels))
                    break
    result = defaultdict(list)
    for i, (start, labels) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else max(page_lines) + 1
        for n in range(start, end):
            page = document[n]
            lines = page_lines[n]
            if not any("Generic Mark Scheme" in " ".join(w[4] for w in line)
                       or re.search(r"AO[123]:", " ".join(w[4] for w in line)) for line in lines):
                continue
            body = [line for line in lines if not is_page_number(page, line)]
            bottom = min(page.rect.height - 25, max(w[3] for line in body for w in line) + 6)
            if area := crop(page, 46, bottom):
                for label in labels:
                    result[label].append(area)
    return result, starts[0][0] if starts else max(page_lines) + 1


def is_page_number(page, line):
    return len(line) == 1 and line[0][4].isdigit() and line[0][1] > page.rect.height - 55 and (
        abs(line[0][0] - page.rect.width / 2) < 45 or line[0][0] > page.rect.width - 85)


def next_boundary(page, lines, y, revised):
    relevant = [(line[0][1], " ".join(w[4] for w in line)) for line in lines
                if y - 60 < line[0][1] < y - 2]
    headers = [top for top, text in relevant
               if re.search(r"^SECTION [ABC]\b|^Question\s+Answer\s+Marks\s+Guidance", text, re.I)]
    if headers:
        return min(headers) - 3
    if revised:
        return y - 2
    preceding = [pos for pos, _ in rules(page) if y - 11 <= pos <= y + 1]
    return max(preceding, default=y - 2)


def locate_schemes(path, source, units):
    code = source["qualification_code"]
    revised = code in ("H569", "H583")
    by_label = {u["label"]: u for u in units}
    with fitz.open(path) as doc:
        cover = source["documents"]["mark_scheme"]["cover_page"]
        pages = {}
        for page in doc:
            if page.number + 1 <= cover:
                continue
            all_lines = lines_of(page)
            stops = [line[0][1] for line in all_lines
                     if line[0][1] < 135 and END.search(compact(" ".join(w[4] for w in line)))]
            if stops:
                break
            pages[page.number] = [line for line in all_lines
                                  if 46 <= line[0][1] < page.rect.height - 27]
        rubrics, end = appendices(pages, doc)
        candidates = defaultdict(list)
        for n, lines in pages.items():
            if n >= end:
                break
            for line in lines:
                y = min(w[1] for w in line)
                if revised:
                    label = new_match(line)
                    if label in by_label:
                        candidates[label].append((n, y, 1.0, False))
                    continue
                match = old_matches(line)
                if not match:
                    continue
                label, leading = match
                unit = by_label.get(label)
                if not unit:
                    continue
                answer = [w[4] for w in line[leading:] if w[4] != "*"]
                mcq = (unit["marks"] == 1 and unit["section"] == "A" and code == "H567"
                       and source["component"] == "01" and answer and re.fullmatch(r"[A-D]", answer[0]))
                confidence = 1.0 if mcq else ratio(unit["text"], " ".join(answer))
                candidates[label].append((n, y, confidence, mcq))

        starts, last = [], (-1, 0)
        for unit in units:
            label = unit["label"]
            options = [r for r in candidates[label] if r[:2] > last]
            if not options:
                raise ValueError(f"No scheme locator for {label}")
            # Strong wording and MCQ selectors override incidental numbers in diagrams and grids.
            exact = [r for r in options if r[2] >= .6]
            chosen = exact[0] if exact else options[0]
            starts.append((label, *chosen))
            last = chosen[:2]

        output = {}
        for index, (label, first, y, confidence, mcq) in enumerate(starts):
            _, stop_page, next_y, *_ = starts[index + 1] if index + 1 < len(starts) else (None, end, 46)
            if revised:
                # The next question can start on the same page with a new heading.
                top = y - 2
            else:
                # Prefer the nearest published horizontal table border above the label.
                above = [pos for pos, _ in rules(doc[first]) if y - 10 <= pos <= y + 1]
                top = max(above, default=y - 2)
            regions = []
            final = first if mcq else min(stop_page, end - 1)
            for n in range(first, final + 1):
                page = doc[n]
                lines = pages[n]
                if not lines:
                    continue
                body = [line for line in lines if not is_page_number(page, line)]
                if not body:
                    continue
                bottom = max(w[3] for line in body for w in line) + 3
                upper = top if n == first else 46
                if mcq:
                    row = min(lines, key=lambda line: abs(line[0][1] - y))
                    bottom = max(w[3] for w in row) + 2
                elif n == stop_page:
                    bottom = next_boundary(page, lines, next_y, revised)
                    if n > first and not any(line[0][1] < bottom - 2 for line in body):
                        continue
                if area := crop(page, upper, min(page.rect.height - 25, bottom)):
                    regions.append(area)
            if not regions:
                raise ValueError(f"No scheme crop for {label}")
            output[label] = {"regions": regions + rubrics[label], "locator": [first + 1, round(y, 2)],
                             "wording_similarity": round(confidence, 2), "shared_rubric": rubrics[label]}
    return output
