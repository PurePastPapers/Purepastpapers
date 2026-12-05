"""June 2025 Trilogy geometry and source-only provenance checks."""
from collections import defaultdict
import re

import fitz

from tools.boards.aqa import science_layout as source
from tools.boards.aqa import science_schemes as scheme

LABEL = re.compile(r"\d{2}\.\d{1,2}")
RANGE = re.compile(r"\d+[–-](\d+)")
SPEC = re.compile(r"(?:[456]\.\d+(?:\.\d+)*|RPA\s*\d+)", re.I)
SCHEME_BREAK = re.compile(r"(?:Total Question \d+|Question(?: \d+)?)")
OUTCOME_REF = re.compile(r"\b(?:your|you (?:drew|plotted|calculated|gave|worked out|wrote))"
                         r"\s+(?:answer|result|line|graph|value|prediction|diagram|calculation)?", re.I)
REFERENCED_PART = re.compile(r"\b(?:Question|part)\s*(\d{2}\.\d{1,2})\b", re.I)
CHOICE_SCAFFOLD = re.compile(r"\b(?:draw|plot|sketch|tick|shade|match|label)\b", re.I)
REPORT_PART = re.compile(r"^(?:Question )?(\d{2}\.\d{1,2})(?:\s|$)", re.I)


def rectangle(page, region):
    width, height = page.rect.width, page.rect.height
    return fitz.Rect([value * (width if idx % 2 == 0 else height)
                      for idx, value in enumerate(region["bbox"])])


def text_in(doc, regions):
    return " ".join(" ".join(doc[reg["page"] - 1].get_text(
        clip=rectangle(doc[reg["page"] - 1], reg)).split()) for reg in regions)


def visible_lines(page):
    return sorted((r for r in source.lines(page, split_marking_labels=True)
                   if 67 < r.box.y0 < page.rect.height - 51),
                  key=lambda row: (row.box.y0, row.box.x0))


def assessment_rows(ms, units):
    path = ms.name
    found, problems = scheme.extract(path, units)
    if not problems:
        return found, []
    units_by_label = {unit["label"]: unit for unit in units}
    unmatched = []
    for failure in problems:
        label = failure.partition(":")[0]
        result = levels_row(ms, label, units_by_label[label]["marks"])
        if result:
            found[label] = result
        else:
            unmatched.append(failure)
    return found, unmatched


def levels_row(doc, label, cap):
    for page in doc:
        rows = visible_lines(page)
        match = next((r for r in rows if r.text == label and 40 < r.box.x0 < 89), None)
        if not match:
            continue
        header = next((r for r in reversed(rows) if r.text == "Question" and
                       r.box.y0 < match.box.y0 and 35 < r.box.x0 < 95), None)
        end = next((r.box.y0 - 8 for r in rows if r.box.y0 > match.box.y0 + 10 and
                    35 < r.box.x0 < 95 and (SCHEME_BREAK.fullmatch(r.text) or
                                            LABEL.fullmatch(r.text))), page.rect.height - 52)
        body = [r for r in rows if match.box.y0 - 1 <= r.box.y0 < end]
        caps = [int(m[1]) for r in body if 430 < r.box.x0 < 475 and
                (m := RANGE.fullmatch(r.text))]
        if not header or not caps or max(caps) != cap:
            return None
        indicative = any(r.text.casefold() == "indicative content" for r in body)
        rule = next(((left, right) for y, left, right in reversed(scheme.horizontal_rules(page))
                     if header.box.y0 - 25 <= y <= header.box.y0), None)
        if not rule:
            return None
        left, right = rule
        if right > page.rect.width - 15:
            return None
        rect = fitz.Rect(left - 2, header.box.y0 - 14, right + 2,
                          max(r.box.y1 for r in body) + 4)
        regions = [source.source_region(doc, page.number, rect)]
        if not indicative:
            if page.number + 1 >= len(doc):
                return None
            next_page = doc[page.number + 1]
            continuation = visible_lines(next_page)
            if continuation[0].text.casefold() != "indicative content":
                return None
            selected = []
            for row in continuation:
                if 35 < row.box.x0 < 95 and (SCHEME_BREAK.fullmatch(row.text) or LABEL.fullmatch(row.text)):
                    break
                selected.append(row)
            extra = fitz.Rect(left - 2, min(row.box.y0 for row in selected) - 4,
                              right + 2, max(row.box.y1 for row in selected) + 4)
            regions.append(source.source_region(doc, next_page.number, extra))
        return {"regions": regions, "marks": cap, "tariff_basis": "printed_level_band_maximum"}
    return None


def printed_scheme_label(doc, regions, label):
    for reg in regions:
        page = doc[reg["page"] - 1]
        bounds = rectangle(page, reg)
        for row in visible_lines(page):
            if (row.box.x0 < 94 and not (row.box & bounds).is_empty
                    and (match := scheme.REF.fullmatch(row.text))
                    and source.canonical_label(match[1]) == label):
                return match[1].replace(" ", "")
    raise ValueError(f"{label}: exact marking label is outside the scheme crop")


def printed_spec_references(doc, regions):
    result = {}
    for reg in regions:
        page = doc[reg["page"] - 1]
        bounds = rectangle(page, reg)
        for row in visible_lines(page):
            if row.box.x0 < page.rect.width * .79 or (row.box & bounds).is_empty:
                continue
            for raw in SPEC.findall(row.text):
                result.setdefault(raw.replace(" ", "").upper(), None)
    return list(result)


def refine_questions(doc, units):
    """Preserve post-tariff visual grids and immediate context across AQA's page gutter."""
    for index, unit in enumerate(units):
        if CHOICE_SCAFFOLD.search(unit["text"]):
            last = unit["regions"][-1]
            page = doc[last["page"] - 1]
            bounds = rectangle(page, last)
            stop = page.rect.height - 78
            if index + 1 < len(units):
                following = units[index + 1]
                starts = [rectangle(page, r).y0 for r in following["regions"][:1] +
                          following["lead_in_regions"] + following["stem_regions"]
                          if r["page"] == last["page"] and rectangle(page, r).y0 > bounds.y1 + 1]
                if starts:
                    stop = min(stop, min(starts) - 1)
            shapes = source.table_rectangles(page)
            clipped = [rect.y1 for rect in shapes if bounds.x0 - 1 <= rect.x0 < rect.x1 <= bounds.x1 + 1
                       and max(rect.width, rect.height) >= 5 and min(rect.width, rect.height) >= .2
                       and rect.y0 >= bounds.y0 and bounds.y1 - 10 <= rect.y1 <= stop]
            if clipped:
                bounds.y1 = max(bounds.y1, min(max(clipped) + 3, stop))
                unit["regions"][-1] = source.source_region(doc, page.number, bounds)
        # Preserve explicit answer references even when AQA places the part on a later page.
        if OUTCOME_REF.search(unit["text"]):
            stated = {source.canonical_label(ref) for ref in REFERENCED_PART.findall(unit["text"])}
            earlier = [prior["label"] for prior in units[:index] if prior["parent"] == unit["parent"]]
            unit["dependencies"] = [label for label in earlier if label in stated or label in unit["dependencies"]]
    return units


def report_links(report_path, record, paper, units, *, label_x=(49, 82)):
    targets = {u["label"] for u in units}
    pages = defaultdict(set)
    with fitz.open(report_path) as pdf:
        for page in list(pdf)[3:]:
            for row in source.lines(page):
                if not label_x[0] <= row.box.x0 <= label_x[1] or not 51 < row.box.y0 < page.rect.height - 47:
                    continue
                if match := REPORT_PART.match(row.text):
                    label = source.canonical_label(match[1])
                    if label in targets:
                        pages[label].add(page.number + 1)
        count = len(pdf)
    sections = [{"id": f"q-{label}", "heading": f"Question {label}", "pages": sorted(positions),
                 "targets": [{"q": str(int(label.partition(".")[0])), "part": label}], "paras": []}
                for label, positions in sorted(pages.items())]
    return {
        "format": "examiner-report-text-v1", "extractor_version": "trilogy-2025-report-pages-v1",
        "paper_id": paper["paper_id"], "subject_id": paper["subject_id"],
        "source_url": record["url"], "source_sha256": record["sha256"], "source_pages": count,
        "coverage_status": "page_only" if sections else "pdf_only",
        "general": {"pages": [], "paras": []}, "sections": sections,
    }
