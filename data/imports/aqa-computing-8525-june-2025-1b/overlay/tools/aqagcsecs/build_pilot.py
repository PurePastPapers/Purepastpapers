#!/usr/bin/env python3
"""Build the reviewed June 2025 AQA Computer Science Paper 1B from local PDFs."""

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
from paper_1b_review import PYTHON_SCHEMES, REPORT_TARGETS, STEMS, UNITS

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
    sections = []
    for question, part, pages in REPORT_TARGETS:
        target = {"q": question}
        if part:
            target["part"] = part
        label = part or question
        sections.append({"id": f"q-{label}", "heading": f"Question {label}",
                         "targets": [target], "pages": pages, "paras": []})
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
        "order_status": "verified", "scope": "Paper 1 topic tree",
        "point_order": [spec_point(leaf) for _, leaves in TOPICS.values() for leaf in leaves],
        "sections": [{"id": "AQA_GCSE_CS_P1", "code": "1", "title": "Paper 1", "kind": "section", "topics": topics}],
    }


def crop(document, reviewed, x_min, x_max):
    number, top, bottom, *horizontal = reviewed
    if horizontal:
        x_min, x_max = horizontal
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
            chunks = [crop(question_source, band, 46, 540) for band in bounds]
            if any(TARIFF.search(text) for _, text in chunks):
                raise ValueError(f"Scored content in shared stem {key}")
            regions = [region for region, _ in chunks]
            url = render_image(temp, qp_renderer, f"Q{key}_stem.webp", regions)
            shared[key] = (url, regions)

        for label, marks, question_bounds, scheme_bounds, stem, codes, difficulty, preview in UNITS:
            number, _, part = label.partition(".")
            name = f"Q{number}_P{part}" if part else f"Q{number}_W"
            question_chunks = [crop(question_source, band, 46, 540) for band in question_bounds]
            question_regions = [region for region, _ in question_chunks]
            question_text = "\n".join(text for _, text in question_chunks)
            if TARIFF.findall(question_text) != [str(marks)]:
                raise ValueError(f"{label}: question crop has a missing or mixed printed tariff")
            question_lead = crop(question_source, question_bounds[0], 46, 106)[1]
            expected_label = number + (f".{part}" if part else "")
            printed_labels = [re.sub(r"\s+", "", line) for line in question_lead.splitlines()]
            if expected_label not in printed_labels:
                raise ValueError(f"{label}: printed question identity missing from crop")

            scheme_chunks = [crop(scheme_source, band, 41, 583) for band in scheme_bounds]
            scheme_regions = [region for region, _ in scheme_chunks]
            scheme_text = "\n".join(text for _, text in scheme_chunks)
            first_row = crop(scheme_source, scheme_bounds[0], 44, 138)[1]
            row_numbers = re.findall(r"(?m)^\s*([0-9]{1,2})[ \t]*$", first_row)
            if row_numbers != ([number, part] if part else [number]):
                raise ValueError(f"{label}: printed scheme identity differs: {row_numbers}")
            mark_column = crop(scheme_source, scheme_bounds[0], 530, 579)[1]
            if re.findall(r"(?m)^\s*([0-9]{1,2})[ \t]*$", mark_column) != [str(marks)]:
                raise ValueError(f"{label}: scheme maximum differs from the question tariff")
            if label in PYTHON_SCHEMES and ("Python" not in scheme_text or re.search(r"C#|VB\.NET", scheme_text)):
                raise ValueError(f"{label}: Python guidance is missing or mixed with another option")

            full_question_regions = shared[stem][1] if stem else question_regions
            context = {"full_question_pdf_url": f"{QP}#page={full_question_regions[0]['page']}",
                       "full_scheme_pdf_url": MS}
            if stem:
                context["stem_image_url"] = shared[stem][0]
            records.append({
                "question_id": f"{PAPER}_{name}", "parent_question_id": f"{PAPER}_Q{number}",
                "source_type": "real_past_paper", "is_sample": False, "paper_id": PAPER, "subject_id": SUBJECT,
                "board": "AQA", "level": "GCSE", "subject": "Computer Science", "spec_code": "8525",
                "qualification_code": "8525", "specification_version": VERSION, "subject_category": "STEM",
                "year": 2025, "series": "June", "component": "1B", "programming_language": "Python",
                "question_number": str(int(number)), **({"part_label": label} if part else {}), "marks": marks,
                "estimated_minutes": max(1, round(marks * 120 / 90)), "difficulty": difficulty, "introduced_year": 10,
                "primary_spec_points": [spec_point(codes[0])], "crossover_spec_points": [spec_point(code) for code in codes[1:]],
                "preview_text": preview, "include_in_custom_pool": True, "context": context,
                "content": {
                    "question_html": "", "question_image_url": render_image(temp, qp_renderer, f"{name}.webp", question_regions),
                    "mark_scheme_html": "", "mark_scheme_image_url": render_image(temp, ms_renderer, f"{name}_scheme.webp", scheme_regions),
                },
                "scheme_scope": "part" if part else "full_question", "scheme_question_number": label,
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "question_source_sha256": QP_SHA, "question_source_url": f"{QP}#page={question_regions[0]['page']}",
                    "scheme_source_sha256": MS_SHA, "source_regions": question_regions,
                    "context_regions": shared[stem][1] if stem else [], "scheme_regions": scheme_regions,
                    "original_parts": [label], "original_tariff_indices": [0],
                    "scheme_source_url": f"{MS}#page={scheme_regions[0]['page']}",
                },
            })

    marks = sum(record["marks"] for record in records)
    if marks != 90 or len(records) != printed_units or len(set(record["question_id"] for record in records)) != printed_units:
        raise ValueError(f"The reviewed form does not reconcile: {len(records)} units and {marks} marks")
    paper = {
        "paper_id": PAPER, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA", "level": "GCSE",
        "subject": "Computer Science", "spec_code": "8525", "qualification_code": "8525", "specification_version": VERSION,
        "year": 2025, "series": "June", "paper_code": "1B", "official_paper_code": "8525/1B",
        "title": "June 2025 · Paper 1B: Computational thinking and programming skills (Python)",
        "programming_language": "Python", "total_marks": 90, "duration_minutes": 120,
        "available_marks": marks, "coverage_status": "complete", "question_ids": [record["question_id"] for record in records],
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
        "date": "2026-12-04", "course_id": SUBJECT, "component": "8525/1B", "status": "complete_form_held_for_integration",
        "source_urls": source_url, "copyright_acknowledgement_booklet": ACKS,
        "public_pseudocode_reference": GUIDE, "official_marks": 90, "official_scored_parts": printed_units,
        "verified_marks": marks, "verified_parts": [record["scheme_question_number"] for record in records],
        "remaining_forms": ["8525/1A", "8525/1C", "8525/2"],
        "same_question_across_languages": "separate published variant; equivalence not reviewed",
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
