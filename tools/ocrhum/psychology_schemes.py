"""Exact answer-key row extraction for the OCR research-methods documents."""
import re

import fitz

from tools.ocrhum.schemes import crop, lines_of, locate_schemes, old_matches


def choice_key(path, source, units):
    expected = {item["label"] for item in units}
    result = {}
    with fitz.open(path) as pdf:
        for page in pdf:
            if page.number + 1 <= source["documents"]["mark_scheme"]["cover_page"]:
                continue
            lines = lines_of(page)
            if not any(re.search(r"^Section A: Multiple choice", " ".join(word[4] for word in line), re.I)
                       for line in lines):
                continue
            found = []
            for line in lines:
                match = old_matches(line)
                if not match:
                    continue
                label, leading = match
                if label in expected and len(line) > leading and re.fullmatch(r"[A-D]", line[leading][4]):
                    found.append((label, min(word[1] for word in line), max(word[3] for word in line)))
            for index, (label, top, bottom) in enumerate(found):
                # Fraction notation in the answer can extend onto adjoining baselines.
                previous = found[index - 1][2] if index else top - 5
                following = found[index + 1][1] if index + 1 < len(found) else bottom + 8
                a, b = (previous + top) / 2, (following + bottom) / 2
                area = crop(page, a, b)
                if not area or label in result:
                    raise ValueError(f"Ambiguous printed answer for {label}")
                result[label] = {"regions": [area], "locator": [page.number + 1, round(top, 2)],
                                 "wording_similarity": 1, "shared_rubric": []}
    if expected != result.keys():
        raise ValueError(f"Missing printed multiple-choice key for {sorted(expected - result.keys())}")
    return result


def syllabus_schemes(path, source, units):
    if source["component"] != "01":
        return locate_schemes(path, source, units)
    multiple = [unit for unit in units if unit["section"] == "A"]
    written = [unit for unit in units if unit["section"] != "A"]
    return {**choice_key(path, source, multiple), **locate_schemes(path, source, written)}
