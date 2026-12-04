#!/usr/bin/env python3
"""Build a reviewed and reconciled June 2025 AQA GCSE Computing Paper 2 pack."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import fitz

from review import ITEMS, PREREQUISITES, SCHEME_CONTINUATIONS, STEMS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "physics"))
from render import SourceRenderer

SUBJECT = "AQA_GCSE_CS_8525"
PAPER = "AQA_8525_2025_JUNE_02"
SLUG = "aqagcsecs"
IMPORT = "aqagcsecs-paper2"
VERSION = "aqa-8525-through-2026"
QP_NAME = "AQA-85252-QP-JUN25.pdf"
MS_NAME = "AQA-85252-MS-JUN25.PDF"
QP_SHA = "8cfe29cad50dff289f66c54a3902c7bb61306d7926603a6c331c1ba72a547b42"
MS_SHA = "f26d85cecf85035cf551478090e9b8b4e04b5c7961bf1666e991e506e2cead45"
REPORT_SHA = "eda51cbcf483e74d5b9db2690a3652106200b822cb2b3cbee42cbe1170d798f9"
QP = "https://www.aqa.org.uk/files/daa321b9-5341-4451-bf85-45daa3246979/19cf14ec3ae2a621a92bc60083d50c28d8f70a95.pdf"
MS = "https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ2KT0/d1d1873b506156a3c8c9d8e3690de08a27c1d812.pdf"
REPORT = "https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ2KzE/d23f43d69122a6dda6d88e39ff54cf6685608234.pdf"
ASSESSMENT = "https://www.aqa.org.uk/subjects/computer-science/gcse/computer-science-8525/assessment-resources"
SPEC = "https://www.aqa.org.uk/files/6189ed54-1e03-48a0-8c41-0f590610864d/15f5a15d9ab5ac838e929ca0d4eb5c8b15382b99.pdf"
ACKS = "https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF"
TARIFF = re.compile(r"\[(\d+)\s+marks?\]")
ROW_NUMBER = re.compile(r"(?m)^\s*([0-9]{1,2})[ \t]*$")

# Preserve the existing Paper 1 leaf IDs and titles when this spec overlays the
# previously reviewed Python form. Paper 2 topics with no subdivisions are leaves.
TOPICS = (
    ("3.1", "Algorithms", (
        ("3.1.1", "Understanding algorithms"), ("3.1.2", "Algorithm efficiency"),
        ("3.1.3", "Searching algorithms"), ("3.1.4", "Sorting algorithms"),
    )),
    ("3.2", "Programming", (
        ("3.2.1", "Data types"), ("3.2.2", "Programming constructs"),
        ("3.2.3", "Arithmetic operations"), ("3.2.4", "Relational operations"),
        ("3.2.5", "Boolean operations"), ("3.2.6", "Data structures"),
        ("3.2.7", "Input and output"), ("3.2.8", "String handling"),
        ("3.2.9", "Random number generation"), ("3.2.10", "Subroutines and structured programming"),
        ("3.2.11", "Robust and secure programming"),
    )),
    ("3.3", "Data representation", (
        ("3.3.1", "Number bases"), ("3.3.2", "Converting between number bases"),
        ("3.3.3", "Units of information"), ("3.3.4", "Binary arithmetic"),
        ("3.3.5", "Character encoding"), ("3.3.6", "Representing images"),
        ("3.3.7", "Representing sound"), ("3.3.8", "Data compression"),
    )),
    ("3.4", "Computer systems", (
        ("3.4.1", "Hardware and software"), ("3.4.2", "Boolean logic"),
        ("3.4.3", "Software classification"), ("3.4.4", "Programming languages and translators"),
        ("3.4.5", "Systems architecture"),
    )),
    ("3.5", "Computer networks", ()),
    ("3.6", "Cyber security", (
        ("3.6.1", "Cyber security fundamentals"), ("3.6.2", "Threats and penetration testing"),
        ("3.6.2.1", "Social engineering"), ("3.6.2.2", "Malware"),
        ("3.6.3", "Detecting and preventing cyber security threats"),
    )),
    ("3.7", "Relational databases and SQL", (
        ("3.7.1", "Relational databases"), ("3.7.2", "Structured query language"),
    )),
    ("3.8", "Ethical, legal and environmental impacts", ()),
)


def write(path, value, *, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    options = {"separators": (",", ":")} if compact else {"indent": 2, "ensure_ascii": False}
    path.write_text(json.dumps(value, **options) + "\n", encoding="utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def spec_point(code):
    return f"AQA_GCSE_CS_{code}"


def specification():
    sections = []
    order = []
    for number, topic_set in ((1, TOPICS[:2]), (2, TOPICS[2:])):
        topics = []
        for code, title, leaves in topic_set:
            reference = {"section": code, "topic": code, "component": f"8525/{number}"}
            points = [
                {"id": spec_point(leaf), "code": leaf, "title": label,
                 "official_reference": {**reference, "section": leaf}}
                for leaf, label in leaves
            ]
            topics.append({"id": spec_point(code), "code": code, "title": title,
                           "kind": "topic", "points": points, "official_reference": reference})
            order.extend([point["id"] for point in points] if points else [spec_point(code)])
        sections.append({"id": f"AQA_GCSE_CS_P{number}", "code": str(number), "title": f"Paper {number}",
                         "kind": "section", "topics": topics})
    return {"subject_id": SUBJECT, "specification_version": VERSION, "official_source_url": SPEC,
            "order_status": "verified", "scope": "2022–2026 topic tree", "point_order": order, "sections": sections}


def report_bundle():
    sections = []
    for label, *_, page in ITEMS:
        number, _, part = label.partition(".")
        target = {"q": str(int(number)), **({"part": label} if part else {})}
        # AQA discusses 18.1 and 18.2 in a shared section spanning pages 8 and 9.
        # The specific feedback on the second part starts on page 9.
        sections.append({"id": f"q-{label}", "heading": f"Question {label}", "targets": [target],
                         "pages": [page], "paras": []})
    return {"format": "examiner-report-text-v1", "extractor_version": "aqa-85252-page-links-v1",
            "paper_id": PAPER, "subject_id": SUBJECT, "source_url": REPORT, "source_sha256": REPORT_SHA,
            "source_pages": 11, "review_status": "model_reviewed", "coverage_status": "page_only",
            "general": {"pages": [3], "paras": []}, "sections": sections}


def crop(document, bounds, left, right):
    number, top, bottom = bounds
    page = document[number - 1]
    rectangle = fitz.Rect(left, top, right, bottom)
    if not page.rect.contains(rectangle) or rectangle.is_empty:
        raise ValueError(f"Invalid crop on page {number}: {rectangle}")
    size = (page.rect.width, page.rect.height) * 2
    return {"page": number, "bbox": [value / length for value, length in zip(rectangle, size)]}, page.get_text(clip=rectangle)


def verify_sources(qp_path, ms_path):
    if [digest(path.read_bytes()) for path in (qp_path, ms_path)] != [QP_SHA, MS_SHA]:
        raise ValueError("Expected exact June 2025 Paper 2 question paper and scheme")
    qp, ms = fitz.open(qp_path), fitz.open(ms_path)
    qp_cover, ms_cover = qp[0].get_text(), ms[0].get_text()
    if "8525/2" not in qp_cover or "Jun25" not in qp_cover or "90" not in qp_cover:
        raise ValueError("Unexpected question paper cover")
    if "8525/2" not in ms_cover or "June 2025" not in ms_cover:
        raise ValueError("Unexpected mark scheme cover")
    original_tariffs = [int(mark) for page in qp for mark in TARIFF.findall(page.get_text(sort=True))]
    if len(original_tariffs) != 45 or sum(original_tariffs) != 90:
        raise ValueError("The official paper does not reconcile to 45 scored parts and 90 marks")
    return qp, ms


def unit_name(label):
    number, _, part = label.partition(".")
    return f"Q{number}_P{part}" if part else f"Q{number}_W"


def build(source_dir, output):
    qp_path, ms_path = source_dir / QP_NAME, source_dir / MS_NAME
    qp, ms = verify_sources(qp_path, ms_path)
    question_renderer, scheme_renderer = SourceRenderer(qp_path, scale=2), SourceRenderer(ms_path, scale=2)
    assets = {}
    records = []

    with TemporaryDirectory() as temp:
        def render(renderer, name, regions):
            filename = f"{name}.webp"
            output_path = Path(temp) / filename
            renderer.render(regions, output_path)
            data = output_path.read_bytes()
            assets[filename] = {"sha256": digest(data), "base64": base64.b64encode(data).decode()}
            return f"assets/{SLUG}/{PAPER}/{filename}"

        shared = {}
        for key, bounds in STEMS.items():
            region, text = crop(qp, bounds, 46, 540)
            if TARIFF.search(text):
                raise ValueError(f"Scored content in shared stem {key}")
            shared[key] = (region, render(question_renderer, f"Q{key}_stem", [region]))

        for label, marks, question_bounds, scheme_bounds, stem, codes, difficulty, preview, _ in ITEMS:
            number, _, part = label.partition(".")
            name = unit_name(label)
            prompt, prompt_text = crop(qp, question_bounds, 46, 540)
            _, prompt_label = crop(qp, question_bounds, 46, 106)
            labels = [re.sub(r"\s+", "", line) for line in prompt_label.splitlines()]
            if label not in labels or TARIFF.findall(prompt_text) != [str(marks)]:
                raise ValueError(f"{label}: question label or tariff differs from the source")
            _, scheme_label = crop(ms, scheme_bounds, 46, 138)
            _, scheme_marks = crop(ms, scheme_bounds, 530, 579)
            if ROW_NUMBER.findall(scheme_label) != ([number, part] if part else [number]):
                raise ValueError(f"{label}: wrong mark scheme row")
            if ROW_NUMBER.findall(scheme_marks) != [str(marks)]:
                raise ValueError(f"{label}: wrong mark scheme tariff")
            scheme_regions = [crop(ms, scheme_bounds, 41, 583)[0]]
            if label in SCHEME_CONTINUATIONS:
                scheme_regions.append(crop(ms, SCHEME_CONTINUATIONS[label], 41, 583)[0])

            context = {"full_question_pdf_url": f"{QP}#page={shared[stem][0]['page'] if stem else prompt['page']}",
                       "full_scheme_pdf_url": MS}
            if stem:
                context["stem_image_url"] = shared[stem][1]
            dependencies = [f"{PAPER}_{unit_name(PREREQUISITES[label])}"] if label in PREREQUISITES else []
            records.append({
                "question_id": f"{PAPER}_{name}", "parent_question_id": f"{PAPER}_Q{number}",
                "source_type": "real_past_paper", "is_sample": False, "paper_id": PAPER, "subject_id": SUBJECT,
                "board": "AQA", "level": "GCSE", "subject": "Computer Science", "spec_code": "8525",
                "qualification_code": "8525", "specification_version": VERSION, "subject_category": "STEM",
                "year": 2025, "series": "June", "component": "2", "question_number": str(int(number)),
                **({"part_label": label} if part else {}), "marks": marks,
                "estimated_minutes": max(1, round(marks * 105 / 90)), "difficulty": difficulty, "introduced_year": 10,
                "primary_spec_points": [spec_point(codes[0])], "crossover_spec_points": [spec_point(code) for code in codes[1:]],
                "preview_text": preview, "include_in_custom_pool": True, "context": context,
                **({"depends_on_question_ids": dependencies} if dependencies else {}),
                **({"extended_response": True} if label == "14" else {}),
                "content": {
                    "question_html": "", "question_image_url": render(question_renderer, name, [prompt]),
                    "mark_scheme_html": "", "mark_scheme_image_url": render(scheme_renderer, f"{name}_scheme", scheme_regions),
                },
                "scheme_scope": "part" if part else "full_question", "scheme_question_number": label,
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "question_source_sha256": QP_SHA, "question_source_url": f"{QP}#page={prompt['page']}",
                    "scheme_source_sha256": MS_SHA, "scheme_source_url": f"{MS}#page={scheme_regions[0]['page']}",
                    "source_regions": [prompt], "context_regions": [shared[stem][0]] if stem else [],
                    "scheme_regions": scheme_regions, "original_parts": [label], "original_tariff_indices": [0],
                },
            })

    ids = [record["question_id"] for record in records]
    if len(ids) != 45 or len(set(ids)) != 45 or sum(record["marks"] for record in records) != 90:
        raise ValueError("Reviewed form does not reconcile to the 90-mark source")
    paper = {
        "paper_id": PAPER, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA", "level": "GCSE",
        "subject": "Computer Science", "spec_code": "8525", "qualification_code": "8525", "specification_version": VERSION,
        "year": 2025, "series": "June", "paper_code": "2", "official_paper_code": "8525/2",
        "title": "June 2025 · Paper 2: Computing concepts", "total_marks": 90, "duration_minutes": 105,
        "available_marks": 90, "coverage_status": "complete", "question_ids": ids, "full_paper_pdf_url": QP,
        "full_mark_scheme_pdf_url": MS, "official_source_url": QP, "examiner_report_url": REPORT,
    }
    subject = {
        "subject_id": SUBJECT, "level": "GCSE", "subject": "Computer Science", "board": "AQA", "spec_code": "8525",
        "spec_notes": "Paper 1 variants by programming language and common Paper 2",
        "subject_category": "STEM", "sp_prefix": "AQA_GCSE_CS", "id_stem": "AQA_8525", "official_url": ASSESSMENT,
        "category_group": "stem", "practice_modes": ["timed_test", "individual"], "grade_scheme": "gcse",
        "has_written_exam": True, "extra_hard": False, "has_catalogue": True,
    }
    pack = {"file": f"{SLUG}/{PAPER}.json", "subject_id": SUBJECT}
    report_file = f"{SLUG}/{PAPER}.json"
    write(output / "data" / "specs" / f"{SUBJECT}.json", specification())
    for category in ("papers", "questions"):
        base = output / "data" / category / f"{SUBJECT}.json"
        if not base.exists():
            write(base, [])
    write(output / "data" / "packs" / pack["file"], {"pack_id": PAPER.lower(), "papers": [paper], "questions": records})
    write(output / "data" / f"{SLUG}-assets" / f"{PAPER}.json", {
        "format": "lossless-webp-catalogue-v1", "paper_id": PAPER, "assets": assets,
    }, compact=True)
    write(output / "data" / "reports" / report_file, report_bundle())
    write(output / "data" / "imports" / IMPORT / "registration.json", {
        "subject": subject, "pack": pack, "report": {PAPER: {"file": report_file, "source_url": REPORT}},
    })
    write(output / "data" / "imports" / IMPORT / "coverage.json", {
        "date": "2026-12-04", "course_id": SUBJECT, "component": "8525/2", "status": "complete_form_held_for_integration",
        "paper_2_entry_options": ["8525A", "8525B", "8525C"], "copyright_acknowledgement_booklet": ACKS,
        "source_urls": {"question": QP, "mark_scheme": MS, "examiner_report": REPORT},
        "source_sha256": {"question": QP_SHA, "mark_scheme": MS_SHA, "examiner_report": REPORT_SHA},
        "official_marks": 90, "verified_marks": 90, "official_scored_parts": 45,
        "verified_parts": [record["scheme_question_number"] for record in records],
        "retained_linked_parts": PREREQUISITES, "language_variant_scope": "common Paper 2 only",
    })
    print(f"{PAPER}: {len(records)} parts, 90/90 marks, {len(assets)} lossless images")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.sources, args.output)


if __name__ == "__main__":
    main()
