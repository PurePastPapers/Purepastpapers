"""Replay the reviewed 8300 Paper 1 Question 1 pilot from pinned public PDFs."""

import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import re

import fitz

from tools.boards.aqa.discover import fetch_bytes
from tools.boards.aqa.maths import LOST, MAX_MARKS, TARIFF, pdf_lines, region, render
from tools.boards.common.packs import ROOT, write_json, write_pack

SLUG = "aqagcsemaths"
SUBJECT = "AQA_GCSE_MATH_8300"
PREFIX = "AQA_GCSE_MATH"
SPEC = "https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/specification"
CATALOGUE = "https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/assessment-resources"
ROWS = {
    ("JUN25", "1F"): [
        ("1(a)", 1, "A23", "Continue an increasing arithmetic sequence", 2, 98, 284),
        ("1(b)", 1, "A24", "Continue a simple geometric sequence", 2, 335, 521),
        ("1(c)", 1, "A23", "Continue a decreasing arithmetic sequence", 3, 60, 247),
        ("1(d)", 1, "N2", "Multiply signed integers", 3, 283, 448),
    ],
    ("JUN25", "1H"): [
        ("1", 3, "A19", "Solve linear simultaneous equations", 2, 97, 470),
    ],
    ("NOV25", "1F"): [
        ("1(a)", 1, "N12", "Find a percentage of a quantity", 2, 98, 210),
        ("1(b)", 1, "R9", "Convert a decimal to a percentage", 2, 246, 360),
        ("1(c)", 1, "N4", "Identify a factor in a specified range", 2, 393, 483),
    ],
    ("NOV25", "1H"): [
        ("1(a)", 1, "N9", "Convert an ordinary number to standard form", 2, 97, 235),
        ("1(b)", 1, "N9", "Convert standard form to an ordinary number", 2, 271, 416),
    ],
}

TOPICS = {
    "N": ("Number", {"N2": "Arithmetic and place value", "N4": "Factors, multiples and primes",
                     "N9": "Standard form", "N12": "Fractions and percentages as operators"}),
    "A": ("Algebra", {"A19": "Simultaneous equations", "A23": "Sequence rules", "A24": "Recognising common sequences"}),
    "R": ("Ratio, proportion and rates of change", {"R9": "Percentages"}),
    "G": ("Geometry and measures", {}),
    "P": ("Probability", {}),
    "S": ("Statistics", {}),
}
LABEL = re.compile(r"^(1)(?:\s*\(([a-d])\))?$", re.I)
SIDE_PART = re.compile(r"^\(([a-d])\)$", re.I)
CODE = re.compile(r"(?:B|M|A)([1-9])(?:dep|ft)?", re.I)


def load_pdf(entry, cache):
    raw = fetch_bytes(entry["url"]) if cache is None else (cache / entry["file_name"]).read_bytes()
    if not raw.startswith(b"%PDF-") or len(raw) != entry["bytes"] or (
            hashlib.sha1(raw).hexdigest() != entry["publisher_sha1"] or
            hashlib.sha256(raw).hexdigest() != entry["sha256"]):
        raise ValueError(f"{entry['file_name']}: source revision changed")
    return fitz.open(stream=raw, filetype="pdf")


def require_cover(pdf, component, series, kind):
    cover = " ".join(pdf[0].get_text().upper().split())
    tag = f"8300/{component}"
    tier = "FOUNDATION" if component.endswith("F") else "HIGHER"
    if kind == "INS":
        if not ("8300" in cover and "FORMULAE SHEET" in cover and tier in cover):
            raise ValueError(f"{component}: insert cover mismatch")
    elif tag not in cover:
        raise ValueError(f"{component}: {kind} cover mismatch")
    elif kind == "QP" and not (tier in cover and MAX_MARKS.search(cover) and MAX_MARKS.search(cover)[1] == "80"
                               and "1 HOUR 30 MINUTES" in cover
                               and re.search(r"MAY 2025|JUNE 2025" if series == "June" else "NOVEMBER 2025", cover)):
        raise ValueError(f"{component}: question-paper tier, series, marks or duration differs")
    elif kind == "MS" and not (f"{series.upper()} 2025" in cover and tier in cover and "FINAL" in cover):
        raise ValueError(f"{component}: scheme tier, series or revision differs")


def question_crop(doc, label, marks, page_num, top, bottom):
    page = doc[page_num - 1]
    projected = region(page, (42, top, 539, bottom))
    body = [line for line in pdf_lines(page) if 42 <= line.box[0] < 539 and
            top <= line.box[1] and line.box[3] <= bottom]
    anchors = [line for line in body if 42 <= line.box[0] <= 60 and line.bold and LABEL.fullmatch(line.text)]
    observed = []
    for line in anchors:
        number, part = LABEL.fullmatch(line.text).groups()
        if not part:
            adjacent = [other for other in body if 60 <= other.box[0] < 82 and other.bold and
                        abs(other.box[1] - line.box[1]) < 2 and SIDE_PART.fullmatch(other.text)]
            if len(adjacent) > 1:
                raise ValueError(f"Ambiguous part glyph in question crop for {label}")
            part = SIDE_PART.fullmatch(adjacent[0].text)[1] if adjacent else None
        observed.append(number + (f"({part})" if part else ""))
    tariffs = [int(n) for line in body for n in TARIFF.findall(line.text)]
    if observed != [label] or tariffs != [marks] or any(LOST.search(line.text) for line in body):
        raise ValueError(f"Question crop {label}: found identities {observed}, tariff {tariffs}")
    return [projected]


def scheme_crops(doc, reviewed):
    page = doc[4]
    if any("copyright" in line.text.lower() for line in pdf_lines(page) if LOST.search(line.text)):
        raise ValueError("A matching mark scheme page contains a copyright removal")
    schemes = {}
    for table in page.find_tables().tables:
        header, *rows = table.extract()
        if not header or header[0] != "Q" or "Mark" not in header:
            continue
        labels = [cells[0] for cells in rows if cells[0]]
        if not any(label in reviewed for label in labels):
            continue
        if len(labels) != 1 or labels[0] in schemes:
            raise ValueError(f"Scheme table scope is ambiguous for {labels}")
        label = labels[0]
        mark_col = header.index("Mark")
        tokens = [cells[mark_col] for cells in rows if cells[mark_col]]
        codes = [CODE.fullmatch(token.strip()) for token in tokens]
        if any(match is None for match in codes) or sum(int(match[1]) for match in codes) != reviewed[label]:
            raise ValueError(f"Scheme mark codes differ from the expected QP tariff for {label}")
        x0, y0, x1, y1 = table.bbox
        schemes[label] = [region(page, (x0 - 1, y0 - 1, x1 + 1, y1 + 1))]
    if schemes.keys() != reviewed.keys():
        raise ValueError("Scheme question-part set differs from the pilot review")
    return schemes


def report_link(doc, series, component, paper_id, entry):
    labels = ["1(a)", "1(b)"] if (series, component) == ("November", "1H") else ["1"]
    sections = []
    for label in labels:
        part = label[1:]
        match = f"1{part[1:-1]}" if part else "1"
        pattern = re.compile(rf"^Question\s+{re.escape(match)}$", re.I)
        pages = [page.number + 1 for page in doc if any(pattern.fullmatch(line.text) for line in pdf_lines(page))]
        if pages != [4]:
            raise ValueError(f"{paper_id}: report page for {label} differs")
        target = {"q": "1", **({"part": part} if part else {})}
        sections.append({"id": f"s{len(sections) + 1}", "heading": f"Question {label}",
                         "targets": [target], "pages": pages, "paras": []})
    return {
        "format": "examiner-report-text-v1", "paper_id": paper_id, "subject_id": SUBJECT,
        "source_kind": "examiner_report", "coverage_status": "page_only",
        "source_url": entry["url"], "source_sha256": entry["sha256"], "source_pages": len(doc),
        "sections": sections, "general": {"pages": [], "paras": []},
    }


def build_paper(repo, cache, month, component, entries):
    series = "June" if month == "JUN25" else "November"
    tier = "Foundation" if component.endswith("F") else "Higher"
    paper_id = f"AQA_8300_2025_{series.upper()}_{component}"
    reviewed = ROWS[(month, component)]
    with ExitStack() as stack:
        docs = {kind: stack.enter_context(load_pdf(entry, cache)) for kind, entry in entries.items()}
        for kind in docs:
            require_cover(docs[kind], component, series, kind)
        scheme_regions = scheme_crops(docs["MS"], {row[0]: row[1] for row in reviewed})
        question_regions = {label: question_crop(docs["QP"], label, marks, page, top, bottom)
                            for label, marks, _, _, page, top, bottom in reviewed}
        report = report_link(docs["WRE"], series, component, paper_id, entries["WRE"])
        full = [band for bands in question_regions.values() for band in bands]
        assets = {}
        def image(name, doc, bands):
            filename = f"{name}.webp"
            assets[filename] = render(doc, bands)[0]
            return f"assets/{SLUG}/{paper_id}/{filename}"

        whole = len(reviewed) == 1
        full_url = None if whole else image("Q01_full", docs["QP"], full)
        paper = {
            "paper_id": paper_id, "paper_type": "real_past_paper", "subject_id": SUBJECT,
            "board": "AQA", "level": "GCSE", "subject": "Mathematics", "spec_code": "8300",
            "qualification_code": "8300", "year": 2025, "series": series,
            "paper_code": component, "official_paper_code": f"8300/{component}",
            "title": f"{series} 2025 · Paper 1 Non-calculator ({tier})", "tier": tier,
            "calculator": False, "total_marks": 80, "available_marks": sum(r[1] for r in reviewed),
            "coverage_status": "partial", "duration_minutes": 90, "catalogue_verified": True,
            "full_paper_pdf_url": entries["QP"]["url"], "full_mark_scheme_pdf_url": entries["MS"]["url"],
            "examiner_report_url": entries["WRE"]["url"], "official_source_url": entries["QP"]["url"],
        }
        resources = [{"kind": "formula_sheet", "label": f"AQA {series} 2025 {tier} formulae sheet",
                      "url": entries["INS"]["url"]}]
        paper["assessment_resources"] = resources
        questions = []
        for index, (label, marks, tag, preview, _, _, _) in enumerate(reviewed, 1):
            unit = f"Q01_U{index:02}"
            part = label[1:]
            context = {"official_resources": resources}
            if full_url:
                context.update(full_question_image_url=full_url, full_scheme_pdf_url=entries["MS"]["url"])
            q = {
                **{key: paper[key] for key in ("paper_id", "subject_id", "board", "level", "subject",
                                               "spec_code", "qualification_code", "year", "series", "tier",
                                               "paper_code", "calculator")},
                "question_id": f"{paper_id}_{unit}", "parent_question_id": f"{paper_id}_Q01",
                "subject_category": "STEM", "component": "1", "question_number": "1",
                "source_type": "real_past_paper", "is_official_sample": False, "marks": marks,
                "estimated_minutes": max(1, round(marks * 90 / 80)), "difficulty": "easy",
                "primary_spec_points": [f"{PREFIX}_{tag}"], "crossover_spec_points": [],
                "preview_text": preview, "include_in_custom_pool": True,
                "scheme_scope": "whole_question" if whole else "part", "scheme_question_number": "1",
                "content": {"question_image_url": image(unit, docs["QP"], question_regions[label]),
                            "mark_scheme_image_url": image(f"{unit}_scheme", docs["MS"], scheme_regions[label])},
                "context": context,
                "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                               "question_source_sha256": entries["QP"]["sha256"],
                               "scheme_source_sha256": entries["MS"]["sha256"],
                               "question_source_url": entries["QP"]["url"],
                               "scheme_source_url": entries["MS"]["url"],
                               "source_regions": question_regions[label], "scheme_regions": scheme_regions[label],
                               "original_parts": [part], "original_tariff_indices": [index - 1],
                               "part_scheme_check": "verified"},
            }
            if part:
                q.update(part_label=part, scheme_part=part)
            questions.append(q)
        pack = write_pack(SLUG, paper, questions, assets, repo=repo)
        write_json(repo / "data/reports" / SLUG / f"{paper_id}.json", report)
    report_index = {"file": f"{SLUG}/{paper_id}.json", "source_url": entries["WRE"]["url"],
                    "subject_id": SUBJECT, "sections": len(report["sections"])}
    return pack, (paper_id, report_index), {
        "paper_id": paper_id, "components_reviewed": ["Q1"], "available_marks": paper["available_marks"],
        "printed_marks": 80, "scored_units": len(questions), "status": "partial",
    }


def build(repo, cache):
    imports = repo / "data/imports" / SLUG
    records = json.loads((imports / "source-manifest.json").read_text())["records"]
    documents = {}
    for entry in records:
        component, kind, month = re.fullmatch(r"AQA-8300(1[FH])-(QP|MS|WRE|INS)-(JUN25|NOV25)\.PDF",
                                             entry["file_name"].upper()).groups()
        documents.setdefault((month, component), {})[kind] = entry
    if documents.keys() != ROWS.keys() or any(set(docs) != {"QP", "MS", "WRE", "INS"} for docs in documents.values()):
        raise ValueError("Pilot document identities differ from the four reviewed papers")
    packs, report_entries, coverage = zip(*(build_paper(repo, cache, month, component, documents[(month, component)])
                                            for month, component in ROWS))
    subject = {"subject_id": SUBJECT, "level": "GCSE", "subject": "Mathematics", "board": "AQA",
               "spec_code": "8300", "id_stem": "AQA_8300", "sp_prefix": PREFIX,
               "subject_category": "STEM", "category_group": "stem", "official_url": CATALOGUE,
               "practice_modes": ["timed_test", "individual"], "grade_scheme": "gcse",
               "has_written_exam": True, "tiers": ["Foundation", "Higher"], "has_catalogue": True}
    spec = {"subject_id": SUBJECT, "specification_version": "aqa-8300-pilot",
            "official_source_url": SPEC, "order_status": "partial",
            "sections": [
                {"id": f"{PREFIX}_{domain}", "code": str(index), "title": title,
                 "topics": [{"id": f"{PREFIX}_{domain}_TOPICS", "code": domain, "title": title,
                             "points": [{"id": f"{PREFIX}_{key}", "code": key, "title": name}
                                        for key, name in points.items()]}] if points else []}
                for index, (domain, (title, points)) in enumerate(TOPICS.items(), 1)
            ]}
    write_json(repo / "data/specs" / f"{SUBJECT}.json", spec)
    for folder in ("papers", "questions"):
        write_json(repo / "data" / folder / f"{SUBJECT}.json", [])
    write_json(imports / "catalogue-fragment.json", subject)
    write_json(imports / "pack-index-fragment.json", list(packs))
    write_json(imports / "report-index-fragment.json", dict(report_entries))
    write_json(imports / "coverage.json", {
        "subject_id": SUBJECT, "status": "pilot", "papers": list(coverage),
        "held": ["Remaining question parts on the four pilot papers", "All other 8300 papers and variants",
                 "AI marking activation pending part evidence review"],
    })
    print(f"Verified {len(coverage)} partial 8300 papers, {sum(row['scored_units'] for row in coverage)} scored units, "
          f"{sum(row['available_marks'] for row in coverage)} marks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Local folder with the exact official PDFs, otherwise fetch pinned URLs")
    parser.add_argument("--repo", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.repo, args.cache)
