"""Extract the official H567 commentary between verified printed headings."""
from collections import defaultdict
import re

import fitz

from tools.boards.ocr.science_reports import ENTRY, HEADING, targets_for
from tools.reports.computing import page_lines, reflow

SECTION = re.compile(r"Section ([ABC]) overview", re.I)
OPTION = re.compile(r"Option ([1-4]) overview", re.I)
SERIES = re.compile(r"Paper (?:H567/)?0[1-3] series overview", re.I)
EXEMPLAR = re.compile(r"Exemplar \d+", re.I)
END = {"Supporting you", "Need to get in touch?"}


def revised_report(path, report, units):
    """Preserve headings, exact part targets and publisher pages for any exemplars."""
    scopes, sections, routes = defaultdict(set), defaultdict(set), defaultdict(set)
    for unit in units:
        label = unit["label"]
        number = unit["question"]
        scopes[number].add(label.removeprefix(number))
        sections[unit["section"]].add(number)
        if unit["option"]:
            routes[unit["option"]].add(number)

    def targets(title):
        if match := SECTION.fullmatch(title):
            section = match[1].upper()
            numbers = sorted(sections[section], key=int)
            return [{"section": section, "questions": numbers}] if numbers else []
        if match := OPTION.fullmatch(title):
            option = int(match[1])
            numbers = sorted(routes[option], key=int)
            return [{"section": "B", "route": f"B{option}", "questions": numbers}] if numbers else []
        return targets_for(title, scopes)

    def is_heading(title):
        return (HEADING.match(title) or SECTION.fullmatch(title) or OPTION.fullmatch(title)
                or SERIES.fullmatch(title))

    body, markers, entries, image_pages = {}, [], set(), set()
    end = None
    with fitz.open(path) as doc:
        for page in doc:
            number = page.number + 1
            lines = page_lines(page)
            if number <= 3:
                for line in lines:
                    match = ENTRY.fullmatch(" ".join(line.text.split()))
                    if match and is_heading(match[1]):
                        entries.add((int(match[2]), match[1]))
                continue
            body[number] = lines
            if any(fitz.Rect(image["bbox"]).width > 150 and fitz.Rect(image["bbox"]).height > 65
                   for image in page.get_image_info()):
                image_pages.add(number)
            for line in lines:
                title = " ".join(line.text.split())
                if (title in END and line.size > 20
                        or title == "Copyright information" and line.y < 85 and line.size >= 13):
                    end = (number, line.y, title)
                    break
                if line.x < 100 and (line.size >= 12.4 or (number, title) in entries) and is_heading(title):
                    markers.append((number, line.y, title))
            if end:
                break
    if not end:
        raise ValueError(f"{path.name}: missing boundary before publisher support pages")

    found = {(number, title) for number, _, title in markers}
    # Some OCR contents pages use a page count one ahead of the PDF.
    offset = next((offset for offset in (0, 1, -1)
                   if all((number - offset, title) in found for number, title in entries)), None)
    if offset is None:
        raise ValueError(f"{path.name}: report contents and body do not match at a constant page offset")

    result = []
    for start, stop in zip(markers, [*markers[1:], end]):
        number, top, title = start
        if SERIES.fullmatch(title):
            continue
        selection = targets(title)
        if not selection:
            raise ValueError(f"{path.name}: unrecognized printed scope {title!r}")
        commentary, pages, exemplars = [], [number], []
        for page in range(number, stop[0] + 1):
            lines = [line for line in body[page]
                     if (page != number or line.y > top + 3)
                     and (page != stop[0] or line.y < stop[1] - 3)
                     and not re.match(r"^© OCR\b", line.text)]
            contains_continuation_image = bool(exemplars) and page in image_pages and page < stop[0]
            if (lines or contains_continuation_image) and page not in pages:
                pages.append(page)
            for line in lines:
                if EXEMPLAR.fullmatch(line.text):
                    exemplars.append(page)
            # The examiner prose before the first exemplar is directly attributable
            # to this heading. Candidate scripts stay in the original report.
            if not exemplars:
                commentary.extend(reflow(lines))
            elif exemplars[0] == page:
                initial = []
                for line in lines:
                    if EXEMPLAR.fullmatch(line.text):
                        break
                    initial.append(line)
                commentary.extend(reflow(initial))
            if contains_continuation_image:
                exemplars.append(page)
        block = {"id": f"s{len(result) + 1}", "heading": title, "targets": selection,
                 "pages": pages, "paras": commentary}
        if exemplars:
            block["figures"] = [{"kind": "candidate_response", "page": page}
                                for page in sorted(set(exemplars))]
        result.append(block)
    if report["paper_id"] == "OCR_H567_2025_JUNE_01":
        # OCR prints two question images, followed by one explicitly shared comment.
        question_a = next(block for block in result if block["heading"] == "Question 19 (a)")
        question_b = next(block for block in result if block["heading"] == "Question 19 (b)")
        if question_a["paras"] or not question_b["paras"][0]["t"].startswith("Questions 19 (a) and (b)"):
            raise ValueError(f"{path.name}: shared feedback on Question 19 needs review")
        question_b["heading"] = "Questions 19 (a) and (b)"
        question_b["targets"] = question_a["targets"] + question_b["targets"]
        result.remove(question_a)
    if report["paper_id"] == "OCR_H567_2022_JUNE_02":
        section = next(block for block in result if block["heading"] == "Question 6 (e)*")
        continuation = {18, 19}
        if continuation - image_pages or max(continuation) >= next(
                block["pages"][0] for block in result if block["heading"] == "Section C overview"):
            raise ValueError(f"{path.name}: Q6(e) exemplar scope needs review")
        section["pages"] = sorted(set(section["pages"]) | continuation)
        figures = {figure["page"] for figure in section.get("figures", [])}
        section["figures"] = [{"kind": "candidate_response", "page": page}
                              for page in sorted(figures | continuation)]
    if report["paper_id"] == "OCR_H567_2024_JUNE_01":
        question = next(block for block in result if block["heading"] == "Question 20*")
        if 10 not in image_pages:
            raise ValueError(f"{path.name}: Q20 exemplar page needs review")
        question["pages"] = sorted({*question["pages"], 10})
        figures = {figure["page"] for figure in question.get("figures", [])}
        question["figures"] = [{"kind": "candidate_response", "page": page}
                               for page in sorted({*figures, 10})]
    if report["paper_id"] == "OCR_H567_2024_JUNE_03":
        question = next(block for block in result if block["heading"] == "Question 5 (a)*")
        if 9 not in image_pages or 9 not in question["pages"]:
            raise ValueError(f"{path.name}: Q5(a) exemplar page needs review")
        question["figures"] = [{"kind": "candidate_response", "page": 9}]
    return {**report, "coverage_status": "integrated", "review_status": "model_reviewed",
            "sections": result}
