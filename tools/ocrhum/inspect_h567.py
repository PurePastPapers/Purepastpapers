"""Generate checksum-bound H567 prompt, rubric and access review packets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re

import fitz

from tools.boards.common.packs import ROOT, write_json
from tools.boards.ocr.science_reports import report_data
from tools.boards.ocr.science_schemes import align_rows, scheme_rows
from tools.ocrhum.h567_reports import revised_report
from tools.ocrhum.layout import choice_count, locate, marks_for_sitting
from tools.ocrhum.psychology_schemes import choice_key
from tools.ocrhum.schemes import END, crop, is_page_number, lines_of, locate_schemes
from tools.ocrhum.sources import CHECKED_AT, read_json, sha256

REVIEW_SCOPE = (read_json(Path(__file__).with_name("h567-reviewed-papers.json"))
                | read_json(Path(__file__).with_name("h567-follow-on-papers.json")))


SLUG = "ocrpsychology"
CODE = "H567"
REDACTION = re.compile(r"removed due to third.party copyright restrictions", re.I)
RESTRICTED_QUESTIONS = {
    "OCR_H567_2024_JUNE_02": "11",
    "OCR_H567_2025_JUNE_02": "10",
}


def applied_rubrics(path):
    """Read the exact three published Appendix grids for applied-option parts."""
    positions, pages = [], {}
    with fitz.open(path) as doc:
        for page in doc:
            if len(positions) == 3 and "OCR Customer Contact Centre" in page.get_text():
                break
            lines = lines_of(page)
            if any((END.search(text) or re.search(r"assessment objectives?\s*\(ao\)\s+grid", text, re.I))
                   and line[0][1] < 135
                   for line in lines if (text := " ".join(w[4] for w in line))):
                break
            pages[page.number] = [line for line in lines if not is_page_number(page, line)]
            for index, line in enumerate(lines):
                if match := re.fullmatch(r"APPENDIX ([123])", " ".join(word[4] for word in line), re.I):
                    next_lines = " ".join(word[4] for row in lines[index + 1:index + 4] for word in row)
                    if re.search(r"generic mark\s*scheme for section b part", next_lines, re.I):
                        positions.append((page.number, min(w[1] for w in line), match[1]))
        if [item[2] for item in positions] != ["1", "2", "3"]:
            raise ValueError(f"{path.name}: missing or duplicated applied option rubrics")
        result = {}
        for index, (start, top, identifier) in enumerate(positions):
            stop, bottom, _ = positions[index + 1] if index + 1 < len(positions) else (max(pages) + 1, 45, "")
            regions = []
            for n in range(start, min(stop, max(pages)) + 1):
                page = doc[n]
                first = top - 2 if n == start else 46
                candidates = [w[3] for line in pages[n] for w in line
                              if first <= w[1] and (n != stop or w[1] < bottom - 2)]
                if not candidates:
                    continue
                last = min(page.rect.height - 25, max(candidates) + 4, bottom - 2 if n == stop else page.rect.height)
                if area := crop(page, first, last):
                    regions.append(area)
            result[chr(96 + int(identifier))] = regions
    return result


def preflight(cache, paper, catalogue):
    pid = paper["paper_id"]
    documents = paper["documents"]
    paths = {kind: cache / document["file_name"] for kind, document in documents.items()
             if document.get("sha256") and kind in ("question_paper", "mark_scheme", "examiner_report", "erratum")}
    for kind, path in paths.items():
        if sha256(path) != documents[kind]["sha256"]:
            raise ValueError(f"{pid}: the {kind} differs from the source inventory")
    layout = locate(paths["question_paper"], paper)
    units = layout["units"]
    choose = choice_count(CODE, paper["component"])
    if layout["unresolved"] or marks_for_sitting(units, choose) != paper["max_marks"]:
        raise ValueError(f"{pid}: question set does not match the official mark total")

    blocked = []
    with fitz.open(paths["question_paper"]) as doc:
        question_pages = documents["question_paper"].get("last_page", len(doc))
        removed = [page.number + 1 for page in doc if page.number < question_pages
                   and REDACTION.search(" ".join(page.get_text().split()))]
    if removed:
        if pid not in RESTRICTED_QUESTIONS:
            raise ValueError(f"{pid}: separate review required for removed material")
        root = RESTRICTED_QUESTIONS[pid]
        blocked = [{"label": u["label"], "marks": u["marks"], "source_pages": removed}
                   for u in units if u["question"] == root]
        if not blocked:
            raise ValueError(f"{pid}: no parts found for the unavailable stimulus")

    multiple = [u for u in units if u["section"] == "A" and paper["component"] == "01"]
    ruled_units = [u for u in units if u not in multiple] if not paper["is_sample"] else units
    schemes, _ = align_rows(scheme_rows(paths["mark_scheme"]), ruled_units)
    if multiple and not paper["is_sample"]:
        try:
            schemes.update(choice_key(paths["mark_scheme"], paper, multiple))
        except ValueError:
            pass
    # Some legacy schemes print the task before its response grid. The prose
    # locator is used solely for these reviewed alternatives, keeping the
    # neighboring question markers available when setting the bottom edge.
    alternatives = {
        "OCR_H567_2021_NOVEMBER_01": ({"20", "21(a)", "21(b)", "21(c)", "23"}, set()),
        "OCR_H567_2022_JUNE_01": ({"22"}, {"33(b)"}),
        "OCR_H567_2024_JUNE_03": ({"1"}, set()),
    }
    if pid in alternatives:
        needed, dropped = alternatives[pid]
        fallback = locate_schemes(paths["mark_scheme"], paper,
                                  [unit for unit in ruled_units if unit["label"] not in dropped])
        schemes.update({label: fallback[label] for label in needed})
    if pid in ("OCR_H567_2023_JUNE_01", "OCR_H567_2025_JUNE_01"):
        # These papers repeat the complete question before each marking table.
        # The prose locator keeps the multipart starts and the design requirements
        # pages together even when the structure of successive tables changes.
        schemes.update(locate_schemes(paths["mark_scheme"], paper, ruled_units))
    design_pages = {
        "OCR_H567_2021_NOVEMBER_01": ("22", [8]),
        "OCR_H567_2022_JUNE_01": ("22", [11, 12]),
        "OCR_H567_2023_JUNE_01": ("22", [9, 10, 11]),
        "OCR_H567_2024_JUNE_01": ("20", [9, 10]),
        "OCR_H567_2025_JUNE_01": ("21", [9, 10]),
        "OCR_H567_SAMPLE_01": ("25", [35, 36, 37]),
    }
    if pid in design_pages:
        label, pages = design_pages[pid]
        with fitz.open(paths["mark_scheme"]) as doc:
            regions = [crop(doc[n - 1], 51, doc[n - 1].rect.height - 26) for n in pages]
        schemes[label] = {"regions": regions, "scope": "unit"}

    if pid == "OCR_H567_2024_JUNE_01":
        # Q26's original blank plotting grid sits between its prompt and Q27.
        graph = next(unit for unit in units if unit["label"] == "26")["regions"][-1]
        if graph["page"] != 15:
            raise ValueError(f"{pid}: bar chart source page changed")
        graph["bbox"][3] = .679
        # The publisher repeats each task immediately before its marking table.
        # The exact table borders preserve guidance presented across multiple
        # rows while leaving the next task outside the scheme.
        tables = (
            ("21(a)", 11, 63, 299.5), ("22", 12, 72, 262),
            ("24", 13, 99, 339.5), ("25", 14, 100, 364.5),
            ("26", 15, 99, 554), ("29(a)", 18, 228, 552.5),
            ("29(b)", 19, 63, 147.5), ("30", 19, 196.5, 519),
            ("31(a)", 20, 46, 287.5), ("32(a)", 21, 48, 314),
            ("32(b)", 22, 72, 377),
        )
        with fitz.open(paths["mark_scheme"]) as doc:
            for label, page, top, bottom in tables:
                schemes[label] = {"regions": [crop(doc[page - 1], top, bottom)], "scope": "unit"}
        # OCR prints a joint Q33 heading and separate answer rows without the
        # parent number. The separate guidance cell belongs only to Q33(a).
        with fitz.open(paths["mark_scheme"]) as doc:
            page = doc[21]
            text = " ".join(page.get_text().split())
            if not all(token in text for token in ("Accept methodology.", "Discussion", "Details of sample obtained.")):
                raise ValueError(f"{pid}: Q33 source review needs updating")
            answer_a = crop(page, 492, 514.7)
            answer_b = crop(page, 515, 538.5)
            guidance = crop(page, 475.5, 491.7)
            guidance["bbox"][0] = .65
            schemes["33(a)"] = {"regions": [answer_a, guidance], "scope": "unit"}
            schemes["33(b)"] = {"regions": [answer_b], "scope": "unit"}
    if pid == "OCR_H567_2021_NOVEMBER_01":
        shared = layout["gaps"]["25"]["regions"][-1]
        if shared["page"] != 12:
            raise ValueError(f"{pid}: shared results table moved")
        shared["bbox"][3] = .718
        schemes["24(a)"]["regions"] = [area for area in schemes["24(a)"]["regions"]
                                         if area["page"] == 9]
        for label, bottom in (("20", .6502), ("21(b)", .6905), ("23", .4822), ("26", .5528)):
            schemes[label]["regions"][-1]["bbox"][3] = bottom

    if pid == "OCR_H567_2021_NOVEMBER_02":
        for label in ("5", "6(a)(i)", "6(a)(ii)", "6(b)"):
            schemes[label]["regions"][0]["bbox"][2] = .966
        with fitz.open(paths["mark_scheme"]) as doc:
            for label, page, left, bottom in (("6(b)", 13, .151, 320),
                                               ("7(d)", 20, .557, 250),
                                               ("7(e)", 21, .557, 225)):
                area = crop(doc[page-1], 54, bottom)
                area["bbox"][0] = left
                schemes[label]["regions"].append(area)

    if pid == "OCR_H567_2022_JUNE_01":
        # Keep the numerical rows and complete bottom borders of three source tables.
        for source, label, page, bottom in ((layout["gaps"], "27", 12, .479),
                                            (layout["stems"], "30", 14, .282),
                                            (layout["gaps"], "30(e)", 15, .511)):
            region = source[label]["regions"][-1]
            if region["page"] != page:
                raise ValueError(f"{pid} {label}: official table page changed")
            region["bbox"][3] = bottom

        # The source prints guidance across merged table cells. Use full
        # contiguous table areas, with OCR's genuine continuations only.
        tables = {
            "21": [(9, 110, 488)], "23(a)": [(13, 85, 495)],
            "23(b)": [(14, 88, 236.5)], "25": [(15, 85, 280)],
            "26": [(16, 90, 382)], "27": [(18, 109, 374)],
            "28": [(19, 85, 554), (20, 58, 246), (21, 57, 390)],
            "29": [(21, 429, 559), (22, 58, 362)],
            "30(b)": [(24, 85, 428)], "31(a)": [(27, 88, 276)],
            "32": [(28, 100, 379)],
            "33(b)": [(29, 195, 231)],
        }
        with fitz.open(paths["mark_scheme"]) as doc:
            for label, areas in tables.items():
                schemes[label] = {"regions": [crop(doc[page - 1], top, bottom)
                                               for page, top, bottom in areas], "scope": "unit"}
            schemes["22"]["regions"].insert(0, crop(doc[9], 205, 313))

    if pid == "OCR_H567_2022_JUNE_02":
        with fitz.open(paths["mark_scheme"]) as doc:
            continuation = crop(doc[20], 59, 424)
            schemes["6(e)"]["regions"].append(continuation)
            application = crop(doc[22], 59, 223)
            application["bbox"][0] = .565
            schemes["7(b)"]["regions"].append(application)
            # The publisher places the separate scores and common notes
            # in one guidance column beside the first subpart.
            schemes["7(c)(i)"]["regions"][0]["bbox"][2] = .564
            common = crop(doc[22], 389, 524)
            common["bbox"][0] = .565
            for label, top, bottom in (("7(c)(i)", 237, 309), ("7(c)(ii)", 312, 385)):
                guidance = crop(doc[22], top, bottom)
                guidance["bbox"][0] = .565
                schemes[label]["regions"].extend([guidance, common])

    if pid == "OCR_H567_2023_JUNE_01":
        # The table's numerical rows follow the column headings in the shared source.
        shared = layout["gaps"]["26"]["regions"][-1]
        if shared["page"] != 12:
            raise ValueError(f"{pid}: rating and rank table source has changed")
        shared["bbox"][3] = .675
        # Next-page regions here consist of repeated prompts. The primary
        # regions contain the complete mark scheme rows for these labels.
        for label in ("21", "23(b)", "24(a)", "24(b)", "25", "27", "28(a)",
                      "28(b)", "29", "30(b)", "30(c)", "31"):
            schemes[label]["regions"] = schemes[label]["regions"][:1]
        for label, bottom in {"23(a)": .49, "26(a)": .347, "26(b)": .555, "30(a)": .646}.items():
            schemes[label]["regions"][0]["bbox"][3] = bottom

    if pid == "OCR_H567_2025_JUNE_01":
        # The next page starts by repeating the next task. Such a prompt is
        # not a continuation of the preceding marking table.
        prompt_bleed = ("20", "22", "23", "24", "26(a)", "26(b)",
                        "28(a)", "28(b)", "28(c)", "29(a)", "29(b)")
        for label in prompt_bleed:
            regions = schemes[label]["regions"]
            if len(regions) != 2:
                raise ValueError(f"{pid} {label}: reviewed scheme boundary changed")
            schemes[label]["regions"] = regions[:1]
        schemes["27"]["regions"][0]["bbox"][3] = .535

    if pid == "OCR_H567_2023_JUNE_02":
        with fitz.open(paths["mark_scheme"]) as doc:
            for label, page, bottom in (("4(b)(i)", 12, 238), ("6(b)", 15, 134)):
                area = crop(doc[page - 1], 49, bottom)
                area["bbox"][0] = .565
                schemes[label]["regions"].append(area)

    if pid == "OCR_H567_2025_JUNE_03":
        # Include the bottom rule of the shared Rosenhan data table.
        region = layout["stems"]["3"]["regions"][-1]
        if region["page"] != 2:
            raise ValueError(f"{pid}: Rosenhan table source page changed")
        region["bbox"][3] = .583

    if pid == "OCR_H567_SAMPLE_01":
        required = next(unit for unit in units if unit["label"] == "25")["regions"][-1]
        if required["page"] != 12:
            raise ValueError(f"{pid}: research design instructions moved")
        required["bbox"][3] = .285
        schemes["32(b)"]["regions"] = schemes["32(b)"]["regions"][:1]

    if pid == "OCR_H567_SAMPLE_02":
        schemes["11"]["regions"] = schemes["11"]["regions"][:1]
        schemes["11"]["regions"][0]["bbox"][3] = .616
        with fitz.open(paths["mark_scheme"]) as doc:
            def continuation(page, top, bottom, left=None):
                area = crop(doc[page - 1], top, bottom)
                if left is not None:
                    area["bbox"][0] = left
                return area

            schemes["12(d)"]["regions"] = schemes["12(d)"]["regions"][:2] + [continuation(40, 98, 132)]
            schemes["13(b)"]["regions"].extend([continuation(43, 85, 531), continuation(44, 98, 198, .565)])
            schemes["13(c)"]["regions"].append(continuation(46, 98, 251.5, .565))
            schemes["13(d)"]["regions"] = schemes["13(d)"]["regions"][:2] + [continuation(48, 98, 294, .565)]

        # The source puts these printed tariffs at the end of large answer boxes.
        # Retain the prompt and its tariff while removing unused writing lines.
        prompt_ends = {"1": 166, "2": 516, "12(b)": 459, "12(c)": 117, "13(b)": 117}
        with fitz.open(paths["question_paper"]) as doc:
            for unit in units:
                if unit["label"] not in prompt_ends:
                    continue
                region = unit["regions"][0]
                page = doc[region["page"] - 1]
                left, top, right, bottom = region["bbox"]
                marks = [word for word in page.get_text("words")
                         if word[2] > page.rect.width * .75
                         and top * page.rect.height <= word[1] < bottom * page.rect.height
                         and re.search(r"\[\d+\]$", word[4])]
                if len(marks) != 1:
                    raise ValueError(f"{pid} {unit['label']}: printed tariff needs review")
                mark = marks[0]
                region["bbox"][3] = prompt_ends[unit["label"]] / page.rect.height
                unit["regions"].append({"page": region["page"],
                                        "bbox": [left, (mark[1] - 2) / page.rect.height,
                                                 right, (mark[3] + 2) / page.rect.height]})

    if pid == "OCR_H567_SAMPLE_03":
        schemes["5"]["regions"] = schemes["5"]["regions"][:2]
        schemes["5"]["regions"][-1]["bbox"][3] = .49
        for label in ("6(c)", "7(c)", "8(c)"):
            schemes[label]["regions"] = schemes[label]["regions"][:1]
        schemes["8(c)"]["regions"][0]["bbox"][3] = .544

    if paper["component"] == "03":
        rubrics = applied_rubrics(paths["mark_scheme"])
        for unit in units:
            if unit["option"]:
                label = unit["label"]
                part = re.search(r"\(([abc])\)$", label)[1]
                scope = schemes[label]
                scope["shared_rubric"] = rubrics[part]
                appendix_start = rubrics["a"][0]["page"]
                question_regions = [area for area in scope["regions"] if area["page"] < appendix_start]
                scope["regions"] = question_regions + rubrics[part]
    unresolved = [u["label"] for u in units if u["label"] not in schemes]
    part_lookup = [{"question_number": u["question"], "part_label": u["label"].removeprefix(u["question"])}
                   for u in units]
    report, rejected = None, []
    if "examiner_report" in paths:
        section_a = max((int(u["question"]) for u in units if u["section"] == "A"), default=0)
        report, rejected = report_data(paths["examiner_report"], documents["examiner_report"],
                                       catalogue, part_lookup, CHECKED_AT, section_a)
        if pid in REVIEW_SCOPE:
            report = revised_report(paths["examiner_report"], report, units)
    return {
        "paper_id": pid,
        "question_source_sha256": documents["question_paper"]["sha256"],
        "scheme_source_sha256": documents["mark_scheme"]["sha256"],
        "public_scope": "official_specimen" if paper["is_sample"] else "live_exam",
        "marks": paper["max_marks"],
        "scored_prompt_candidates": len(units), "unresolved_scheme_units": unresolved,
        "units_with_unavailable_stimulus": blocked,
        "report_sections_located": len(report["sections"]) if report else 0,
        "unresolved_report_headings": rejected,
    }, {
        "layout": layout, "scheme_candidates": schemes, "report": report,
        "requires_source_review": True,
    }


def run(cache, private_output=None):
    folder = ROOT / "data/imports" / SLUG
    source = read_json(folder / "inventory.json")
    catalogue = {paper["paper_id"]: paper for paper in read_json(folder / "archive-fragment.json")}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(preflight, cache, paper, catalogue[paper["paper_id"]])
                for paper in source["papers"]]
    evidence = []
    for job in jobs:
        audit, private = job.result()
        evidence.append(audit)
        if private_output:
            write_json(private_output / f'{audit["paper_id"]}.json', private)
    return {
        "qualification_code": CODE, "papers": evidence, "practice_status": "under_review",
        "live_papers": sum(p["public_scope"] == "live_exam" for p in evidence),
        "specimens": sum(p["public_scope"] == "official_specimen" for p in evidence),
        "scored_prompt_candidates": sum(p["scored_prompt_candidates"] for p in evidence),
        "stimulus_blocked_units": sum(len(p["units_with_unavailable_stimulus"]) for p in evidence),
        "units_needing_scheme_geometry": sum(len(p["unresolved_scheme_units"]) for p in evidence),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--private-review-packets", type=Path)
    args = parser.parse_args()
    write_json(args.output, run(args.cache, args.private_review_packets))


if __name__ == "__main__":
    main()
