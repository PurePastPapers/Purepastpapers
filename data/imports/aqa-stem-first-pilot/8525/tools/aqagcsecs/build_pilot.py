#!/usr/bin/env python3
"""Build the reviewed June 2025 AQA Computer Science Paper 1B pilot from local PDFs."""

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "physics"))
from render import SourceRenderer

SUBJECT = "AQA_GCSE_CS_8525"
PAPER = "AQA_8525_2025_JUNE_1B"
SLUG = "aqagcsecs"
VERSION = "aqa-8525-through-2026"
QP_NAME = "AQA-85251B-QP-JUN25.PDF"
MS_NAME = "AQA-85251-MS-JUN25.PDF"
QP_SHA = "8dda7b2bff0fee7e3ca1840bcda2dbaf95147c59b3820a54db64fc1d9eac41cb"
MS_SHA = "b23e9ab84263c50f5142c5e76feb25c0d8c6cd9df911178fed0195e41425c3db"
QP = "https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9J6SDB/d5a1bd4a1e4a206710d017ef563cfecba3038d22.pdf"
MS = "https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ256Y/8423d8fb627ea22a22cf6ee62644bd633375472f.pdf"
REPORT = "https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9aLZ/11c00c5c58807aae8845810449a3acc9f2e380ba.pdf"
REPORT_SHA = "0ba4c9f5e6c2b5b34e7d4b4465b5493b56974fe245bb682567ec69b3256cc845"
ASSESSMENT = "https://www.aqa.org.uk/subjects/computer-science/gcse/computer-science-8525/assessment-resources"
SPEC_LINK = "https://www.aqa.org.uk/gcse-computer-science-specification-changes-for-summer-2027"
ACKS = "https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF"
GUIDE = "https://filestore.aqa.org.uk/resources/computing/AQA-8525-NG-PC.PDF"
TARIFF = re.compile(r"\[(\d+)\s+marks?\]")

# Coordinates are reviewed PDF points: one-indexed page, top, bottom.
# Section 02.01 and 02.02 scheme clips retain common rubric and Python guidance.
STEMS = {"01": (2, 97, 327), "02": (4, 62, 507)}
UNITS = (
    ("01.1", 1, (2, 339, 506), [(5, 83, 181)], "01", ("3.2.3",), "easy", "Identify an arithmetic operation in a Python listing"),
    ("01.2", 1, (2, 540, 725), [(5, 189, 288)], "01", ("3.2.2",), "easy", "Recognise programming constructs in the listing"),
    ("01.3", 1, (3, 63, 124), [(5, 296, 446)], "01", ("3.2.4",), "easy", "Identify a relational operator in the listing"),
    ("01.4", 4, (3, 141, 545), [(6, 83, 540)], "01", ("3.1.1", "3.2.2"), "medium", "Trace variable values and output through a loop"),
    ("02.1", 3, (4, 509, 637), [(7, 83, 130), (7, 278, 372), (7, 532, 604)], "02", ("3.2.2", "3.2.3"), "medium", "Complete the conditions and output in a Python program"),
    ("02.2", 4, (5, 62, 735), [(8, 83, 373), (8, 611, 726)], None, ("3.2.7", "3.2.3"), "medium", "Read values, calculate a total and display it in Python"),
)

TOPICS = {
    "3.1": ("Algorithms", {
        "3.1.1": "Understanding algorithms",
        "3.1.2": "Algorithm efficiency",
        "3.1.3": "Searching algorithms",
        "3.1.4": "Sorting algorithms",
    }),
    "3.2": ("Programming", {
        "3.2.1": "Data types",
        "3.2.2": "Programming constructs",
        "3.2.3": "Arithmetic operations",
        "3.2.4": "Relational operations",
        "3.2.5": "Boolean operations",
        "3.2.6": "Data structures",
        "3.2.7": "Input and output",
        "3.2.8": "String handling",
        "3.2.9": "Random number generation",
        "3.2.10": "Subroutines and structured programming",
        "3.2.11": "Robust and secure programming",
    }),
}


def report_bundle():
    # Question 1 continues on page 4, where its trace-table discussion concerns 01.4.
    entries = (("1", None, 3), ("1", "01.4", 4), ("2", None, 4), ("2", "02.2", 4))
    sections = []
    for question, part, page in entries:
        target = {"q": question}
        if part:
            target["part"] = part
        label = part or question
        sections.append({"id": f"q-{label}", "heading": f"Question {label}",
                         "targets": [target], "pages": [page], "paras": []})
    return {
        "format": "examiner-report-text-v1", "extractor_version": "aqa-8525-page-links-v1",
        "paper_id": PAPER, "subject_id": SUBJECT, "source_url": REPORT, "source_sha256": REPORT_SHA,
        "source_pages": 8, "review_status": "model_reviewed", "coverage_status": "page_only",
        "general": {"pages": [3], "paras": []}, "sections": sections,
    }


def digest(body):
    return hashlib.sha256(body).hexdigest()


def write(path, value, *, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(value, separators=(",", ":")) if compact else json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(encoded + "\n", encoding="utf-8")


def spec_point(code):
    return f"AQA_GCSE_CS_{code}"


def specification():
    topics = []
    for code, (title, leaves) in TOPICS.items():
        topics.append({
            "id": spec_point(code), "code": code, "title": title, "kind": "topic",
            "points": [{
                "id": spec_point(leaf), "code": leaf, "title": label,
                "official_reference": {"section": leaf, "topic": code, "component": "8525/1"},
            } for leaf, label in leaves.items()],
        })
    return {
        "subject_id": SUBJECT, "specification_version": VERSION, "official_source_url": SPEC_LINK,
        "order_status": "verified", "scope": "Paper 1 pilot",
        "point_order": [spec_point(leaf) for _, leaves in TOPICS.values() for leaf in leaves],
        "sections": [{"id": "AQA_GCSE_CS_P1", "code": "1", "title": "Paper 1", "kind": "section", "topics": topics}],
    }


def crop(document, reviewed, x_min, x_max):
    number, top, bottom = reviewed
    p = document[number - 1]
    bounds = fitz.Rect(x_min, top, x_max, bottom)
    if not p.rect.contains(bounds) or bounds.is_empty:
        raise ValueError(f"Invalid crop on page {number}: {bounds}")
    coords = (bounds.x0 / p.rect.width, bounds.y0 / p.rect.height, bounds.x1 / p.rect.width, bounds.y1 / p.rect.height)
    return {"page": number, "bbox": coords}, p.get_text(clip=bounds)


def verify_sources(qp, ms):
    if [digest(path.read_bytes()) for path in (qp, ms)] != [QP_SHA, MS_SHA]:
        raise ValueError("Source PDFs do not match the reviewed June 2025 files")
    question_source = fitz.open(qp)
    scheme_source = fitz.open(ms)
    qp_cover, ms_cover = question_source[0].get_text(), scheme_source[0].get_text()
    if ("8525/1B" not in qp_cover or "90" not in qp_cover or "Jun25" not in qp_cover
        or "8525/1A, 8525/1B, 8525/1C" not in ms_cover or "June 2025" not in ms_cover):
        raise ValueError("Unexpected qualification, component or series on the covers")
    paper_tariffs = [int(mark) for page in question_source for mark in TARIFF.findall(page.get_text(sort=True))]
    if sum(paper_tariffs) != 90:
        raise ValueError(f"Printed tariffs do not reconcile to 90: {paper_tariffs}")
    return question_source, scheme_source, len(paper_tariffs)


def build(source_dir, output):
    qp_path, ms_path = source_dir / QP_NAME, source_dir / MS_NAME
    question_source, scheme_source, printed_units = verify_sources(qp_path, ms_path)
    qp_renderer, ms_renderer = SourceRenderer(qp_path, scale=2), SourceRenderer(ms_path, scale=2)
    assets = {}

    def render_image(temp, renderer, name, regions):
        path = Path(temp) / name
        renderer.render(regions, path)
        body = path.read_bytes()
        assets[name] = {"sha256": digest(body), "base64": base64.b64encode(body).decode()}
        return f"assets/{SLUG}/{PAPER}/{name}"

    source_url = {"question": QP, "mark_scheme": MS, "examiner_report": REPORT}
    records = []
    with TemporaryDirectory() as temp:
        shared = {}
        for key, bounds in STEMS.items():
            region, contents = crop(question_source, bounds, 46, 540)
            if TARIFF.search(contents):
                raise ValueError(f"Scored content in shared stem {key}")
            shared[key] = (render_image(temp, qp_renderer, f"Q{key}_stem.webp", [region]), region)

        for label, marks, question_bounds, scheme_bounds, stem, codes, difficulty, preview in UNITS:
            number, part = label.split(".")
            name = f"Q{number}_P{part}"
            question_region, question_text = crop(question_source, question_bounds, 46, 540)
            if TARIFF.findall(question_text) != [str(marks)]:
                raise ValueError(f"{label}: question crop has a missing or mixed printed tariff")
            if not re.match(rf"\s*{number[0]}\s*{number[1]}\s*\.\s*{part}\b", question_text):
                if not re.search(rf"(?m)^\s*{number[0]}\s*{number[1]}\s*\.\s*{part}\s*$", question_text):
                    raise ValueError(f"{label}: printed question identity missing from crop")
            scheme_chunks = [crop(scheme_source, bounds, 41, 583) for bounds in scheme_bounds]
            scheme_regions = [region for region, _ in scheme_chunks]
            scheme_text = "\n".join(text for _, text in scheme_chunks)
            if not re.search(rf"(?m)^\s*{number}\s*\n\s*{part}\s*$", scheme_text):
                raise ValueError(f"{label}: printed scheme identity missing from crop")
            if not re.search(rf"\b{marks}\s+marks?\s+for\b|\bMark is for\b", scheme_text, re.I):
                raise ValueError(f"{label}: scheme guidance cannot establish the tariff")
            if label in {"02.1", "02.2"} and ("Python" not in scheme_text or re.search(r"C#|VB\.NET", scheme_text)):
                raise ValueError(f"{label}: Python guidance is missing or mixed with another option")
            context = {"full_question_pdf_url": f"{QP}#page={(shared[stem][1] if stem else question_region)['page']}",
                       "full_scheme_pdf_url": MS}
            if stem:
                context["stem_image_url"] = shared[stem][0]
            records.append({
                "question_id": f"{PAPER}_{name}", "parent_question_id": f"{PAPER}_Q{number}",
                "source_type": "real_past_paper", "is_sample": False, "paper_id": PAPER, "subject_id": SUBJECT,
                "board": "AQA", "level": "GCSE", "subject": "Computer Science", "spec_code": "8525",
                "qualification_code": "8525", "specification_version": VERSION, "subject_category": "STEM",
                "year": 2025, "series": "June", "component": "1B", "programming_language": "Python",
                "question_number": str(int(number)), "part_label": label, "marks": marks,
                "estimated_minutes": max(1, round(marks * 120 / 90)), "difficulty": difficulty, "introduced_year": 10,
                "primary_spec_points": [spec_point(codes[0])], "crossover_spec_points": [spec_point(code) for code in codes[1:]],
                "preview_text": preview, "include_in_custom_pool": True, "context": context,
                "content": {
                    "question_html": "", "question_image_url": render_image(temp, qp_renderer, f"{name}.webp", [question_region]),
                    "mark_scheme_html": "", "mark_scheme_image_url": render_image(temp, ms_renderer, f"{name}_scheme.webp", scheme_regions),
                },
                "scheme_scope": "part", "scheme_question_number": label,
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "question_source_sha256": QP_SHA, "question_source_url": f"{QP}#page={question_region['page']}",
                    "scheme_source_sha256": MS_SHA, "source_regions": [question_region],
                    "context_regions": [shared[stem][1]] if stem else [], "scheme_regions": scheme_regions,
                    "original_parts": [label], "original_tariff_indices": [0],
                    "scheme_source_url": f"{MS}#page={scheme_regions[0]['page']}",
                },
            })

    marks = sum(record["marks"] for record in records)
    paper = {
        "paper_id": PAPER, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA", "level": "GCSE",
        "subject": "Computer Science", "spec_code": "8525", "qualification_code": "8525", "specification_version": VERSION,
        "year": 2025, "series": "June", "paper_code": "1B", "official_paper_code": "8525/1B",
        "title": "June 2025 · Paper 1B: Computational thinking and programming skills (Python)",
        "programming_language": "Python", "total_marks": 90, "duration_minutes": 120,
        "available_marks": marks, "coverage_status": "partial", "question_ids": [record["question_id"] for record in records],
        "full_paper_pdf_url": QP, "full_mark_scheme_pdf_url": MS, "official_source_url": QP,
        "examiner_report_url": REPORT,
    }
    subject = {
        "subject_id": SUBJECT, "level": "GCSE", "subject": "Computer Science", "board": "AQA", "spec_code": "8525",
        "spec_notes": "Paper 1 variants by programming language and common Paper 2",
        "subject_category": "STEM", "sp_prefix": "AQA_GCSE_CS", "id_stem": "AQA_8525", "official_url": ASSESSMENT,
        "category_group": "stem", "practice_modes": ["timed_test", "individual"], "grade_scheme": "gcse",
        "has_written_exam": True, "extra_hard": False, "has_catalogue": True,
    }
    pack = {"file": f"{SLUG}/{PAPER}.json", "subject_id": SUBJECT}
    write(output / "data" / "specs" / f"{SUBJECT}.json", specification())
    for category in ("papers", "questions"):
        base_catalogue = output / "data" / category / f"{SUBJECT}.json"
        if not base_catalogue.exists():
            write(base_catalogue, [])
    write(output / "data" / "packs" / pack["file"], {"pack_id": PAPER.lower(), "papers": [paper], "questions": records})
    write(output / "data" / f"{SLUG}-assets" / f"{PAPER}.json", {
        "format": "lossless-webp-catalogue-v1", "paper_id": PAPER, "assets": assets,
    }, compact=True)
    report_file = f"{SLUG}/{PAPER}.json"
    write(output / "data" / "reports" / report_file, report_bundle())
    report_entry = {"file": report_file, "source_url": REPORT}
    write(output / "data" / "imports" / SLUG / "pilot-registration.json",
          {"subject": subject, "pack": pack, "report": {PAPER: report_entry}})
    write(output / "data" / "imports" / SLUG / "pilot-coverage.json", {
        "date": "2026-12-04", "course_id": SUBJECT, "component": "8525/1B", "status": "local_partial_pilot",
        "source_urls": source_url, "copyright_acknowledgement_booklet": ACKS,
        "public_pseudocode_reference": GUIDE, "official_marks": 90, "official_scored_parts": printed_units,
        "pilot_marks": marks, "pilot_parts": [record["scheme_question_number"] for record in records],
        "remaining_forms": ["8525/1A", "8525/1C", "8525/2"],
        "outside_pilot": {"remaining_1B_marks": 90 - marks,
                          "same_question_across_languages": "pending source verification"},
    })
    print(f"{PAPER}: {len(records)} of {printed_units} parts, {marks}/90 marks, {len(assets)} image assets")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.sources, args.output)


if __name__ == "__main__":
    main()
