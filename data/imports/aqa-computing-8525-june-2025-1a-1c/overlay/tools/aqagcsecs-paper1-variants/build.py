#!/usr/bin/env python3
"""Build the two reviewed June 2025 Paper 1 variants from exact local sources."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import fitz

from review import COMMON_STEMS, LANGUAGE_SCHEMES, PROMPT_OVERRIDES, REPORT_PARTS, REPORT_QUESTION_PAGES, STEM_OVERRIDES, UNITS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "physics"))
from render import SourceRenderer

SUBJECT = "AQA_GCSE_CS_8525"
SLUG = "aqagcsecs"
IMPORT_DIR = Path("data/imports/aqagcsecs-paper1-variants")
VERSION = "aqa-8525-through-2026"
PAPER_PREFIX = "AQA_8525_2025_JUNE_"
ASSESSMENT = "https://www.aqa.org.uk/subjects/computer-science/gcse/computer-science-8525/assessment-resources"
GUIDE = "https://filestore.aqa.org.uk/resources/computing/AQA-8525-NG-PC.PDF"
MS = "https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ256Y/8423d8fb627ea22a22cf6ee62644bd633375472f.pdf"
MS_SHA = "b23e9ab84263c50f5142c5e76feb25c0d8c6cd9df911178fed0195e41425c3db"
REPORT = "https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9aLZ/11c00c5c58807aae8845810449a3acc9f2e380ba.pdf"
REPORT_SHA = "0ba4c9f5e6c2b5b34e7d4b4465b5493b56974fe245bb682567ec69b3256cc845"
ACKS = "https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF"
VARIANTS = {
    "1A": ("C#", "8525A", "https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9J6LRf/589b490e7e84867913b1173e30d6cf9431a6cb92.pdf",
           "73bf65e045a737ff600a5bf2434716a30a27cd11d84ce7adf11eece38bccada3"),
    "1C": ("VB.NET", "8525C", "https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9fyv/6e38a52f8c26d17d26169527ceff671d9ebc5619.pdf",
           "df586b66c6aef9baf7761768a0981f95a1347a4ac80997315bda8012447cd82e"),
}
TARIFF = re.compile(r"\[(\d+)\s+marks?\]")
ROW_NUMBER = re.compile(r"(?m)^\s*([0-9]{1,2})[ \t]*$")
LANGUAGE = re.compile(r"C#|Python|VB\.NET", re.IGNORECASE)
COMMON_LANGUAGE_NOTE = re.compile(r"In C#/VB\.NET examples", re.IGNORECASE)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def write(path, value, *, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    options = {"separators": (",", ":")} if compact else {"indent": 2, "ensure_ascii": False}
    path.write_text(json.dumps(value, **options) + "\n", encoding="utf-8")


def source(path, expected, pages, required):
    if digest(path.read_bytes()) != expected:
        raise ValueError(f"Source has unexpected bytes: {path.name}")
    doc = fitz.open(path)
    cover = " ".join(doc[0].get_text().split()).lower()
    if len(doc) != pages or any(item.lower() not in cover for item in required):
        raise ValueError(f"Source cover or page count differs: {path.name}")
    return doc


def crop(doc, bounds, left, right):
    number, top, bottom, *x = bounds
    page = doc[number - 1]
    if x:
        left, right = x
    rect = fitz.Rect(left, top, right, bottom)
    if not page.rect.contains(rect) or rect.is_empty:
        raise ValueError(f"Invalid source region on page {number}: {rect}")
    dimensions = (page.rect.width, page.rect.height) * 2
    return {"page": number, "bbox": [value / length for value, length in zip(rect, dimensions)]}, page.get_text(clip=rect)


def unit_suffix(label):
    number, _, part = label.partition(".")
    return f"Q{number}_P{part}" if part else f"Q{number}_W"


def report_sections(cached_report):
    with source(cached_report, REPORT_SHA, 8, ("8525/1 (1A/B/C)", "June 2025")) as doc:
        text = {n + 1: page.get_text(sort=True) for n, page in enumerate(doc)}
    if "Introduction" not in text[3].splitlines():
        raise ValueError("Wrong report introduction page")
    sections = []
    for number, page in enumerate(REPORT_QUESTION_PAGES, 1):
        heading = f"Question {number}"
        if not re.search(rf"(?m)^\s*{heading}$", text[page]):
            raise ValueError(f"Wrong report page for {heading}")
        sections.append({"id": f"q-{number}", "heading": heading,
                         "targets": [{"q": str(number)}], "pages": [page], "paras": []})
    for label, (page, first, stop, expected) in REPORT_PARTS.items():
        if digest(" ".join(text[page].split()[first:stop]).encode()) != expected:
            raise ValueError(f"Wrong report scope for {label} on page {page}")
        heading = f"Question {label}"
        sections.append({"id": f"q-{label}", "heading": heading,
                         "targets": [{"q": str(int(label.partition('.')[0])), "part": label}],
                         "pages": [page], "paras": []})
    return sections


def render_form(tag, qp_path, ms_path, scheme_doc, report, output):
    language, entry, qp_url, qp_hash = VARIANTS[tag]
    paper_id = PAPER_PREFIX + tag
    cover = (f"8525/{tag}", "Jun25", language, "90", "There are no additional materials required")
    with source(qp_path, qp_hash, 40, cover) as question_doc, TemporaryDirectory() as temp:
        printed_tariffs = [int(mark) for page in question_doc for mark in TARIFF.findall(page.get_text(sort=True))]
        if printed_tariffs != [unit[1] for unit in UNITS] or sum(printed_tariffs) != 90:
            raise ValueError(f"{tag}: printed marks do not match reviewed order and caps")
        question_renderer = SourceRenderer(qp_path, scale=2)
        scheme_renderer = SourceRenderer(ms_path, scale=2)
        assets = {}
        records = []

        def render(renderer, filename, regions):
            path = Path(temp) / filename
            renderer.render(regions, path)
            image = path.read_bytes()
            assets[filename] = {"sha256": digest(image), "base64": base64.b64encode(image).decode()}
            return f"assets/{SLUG}/{paper_id}/{filename}"

        stems = {}
        for key, bounds in {**COMMON_STEMS, **STEM_OVERRIDES[tag]}.items():
            chunks = [crop(question_doc, band, 46, 540) for band in bounds]
            if any(TARIFF.search(text) for _, text in chunks):
                raise ValueError(f"{tag}/{key}: assessed content in a shared stem")
            regions = [region for region, _ in chunks]
            link = render(question_renderer, f"Q{key}_stem.webp", regions)
            stems[key] = (link, regions)

        for label, marks, default_prompt, common_scheme, stem, topic, difficulty, preview in UNITS:
            number, _, part = label.partition(".")
            unit = unit_suffix(label)
            prompt = PROMPT_OVERRIDES[tag].get(label, default_prompt)
            scheme = common_scheme or LANGUAGE_SCHEMES[tag][label]
            prompt_chunks = [crop(question_doc, band, 46, 540) for band in prompt]
            scheme_chunks = [crop(scheme_doc, band, 41, 583) for band in scheme]
            label_text = crop(question_doc, prompt[0], 46, 106)[1]
            label_match = re.match(r"^\s*(\d\s*\d(?:\s*\.\s*\d+)?)\b", label_text)
            printed = re.sub(r"\s+", "", label_match[1]) if label_match else None
            if printed != label or TARIFF.findall("\n".join(text for _, text in prompt_chunks)) != [str(marks)]:
                raise ValueError(f"{tag}/{label}: incorrect prompt identity or printed tariff: {label_text!r}")
            scheme_label = crop(scheme_doc, scheme[0], 44, 138)[1]
            scheme_mark = crop(scheme_doc, scheme[0], 530, 579)[1]
            if ROW_NUMBER.findall(scheme_label) != ([number, part] if part else [number]) or ROW_NUMBER.findall(scheme_mark) != [str(marks)]:
                raise ValueError(f"{tag}/{label}: incorrect scheme row identity or mark cap")
            scheme_text = "\n".join(text for _, text in scheme_chunks)
            language_labels = {mark.lower() for mark in LANGUAGE.findall(COMMON_LANGUAGE_NOTE.sub("", scheme_text))}
            expected_languages = set() if common_scheme else {language.lower()}
            if language_labels != expected_languages:
                raise ValueError(f"{tag}/{label}: unexpected language guidance: {language_labels}")

            prompt_regions = [region for region, _ in prompt_chunks]
            scheme_regions = [region for region, _ in scheme_chunks]
            stem_link, stem_regions = stems[stem] if stem else (None, [])
            starter_page = (stem_regions or prompt_regions)[0]["page"]
            context = {"full_question_pdf_url": f"{qp_url}#page={starter_page}", "full_scheme_pdf_url": MS}
            if stem_link:
                context["stem_image_url"] = stem_link
            records.append({
                "question_id": f"{paper_id}_{unit}", "parent_question_id": f"{paper_id}_Q{number}",
                "paper_id": paper_id, "subject_id": SUBJECT, "board": "AQA", "level": "GCSE",
                "source_type": "real_past_paper", "is_sample": False, "subject": "Computer Science",
                "spec_code": "8525", "qualification_code": "8525", "specification_version": VERSION,
                "subject_category": "STEM", "year": 2025, "series": "June", "component": tag,
                "programming_language": language, "question_number": str(int(number)),
                **({"part_label": label} if part else {}), "marks": marks, "introduced_year": 10,
                "estimated_minutes": max(1, round(marks * 120 / 90)), "difficulty": difficulty,
                "primary_spec_points": [f"AQA_GCSE_CS_{topic[0]}"],
                "crossover_spec_points": [f"AQA_GCSE_CS_{code}" for code in topic[1:]],
                "preview_text": preview.format(language=language), "include_in_custom_pool": True,
                "context": context, "scheme_scope": "part" if part else "full_question", "scheme_question_number": label,
                "content": {"question_html": "", "mark_scheme_html": "",
                            "question_image_url": render(question_renderer, f"{unit}.webp", prompt_regions),
                            "mark_scheme_image_url": render(scheme_renderer, f"{unit}_scheme.webp", scheme_regions)},
                "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                               "question_source_sha256": qp_hash, "question_source_url": f"{qp_url}#page={prompt_regions[0]['page']}",
                               "scheme_source_sha256": MS_SHA, "scheme_source_url": f"{MS}#page={scheme_regions[0]['page']}",
                               "source_regions": prompt_regions, "scheme_regions": scheme_regions,
                               "context_regions": stem_regions, "original_parts": [label], "original_tariff_indices": [0]},
            })

    paper = {
        "paper_id": paper_id, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA", "level": "GCSE",
        "subject": "Computer Science", "spec_code": "8525", "qualification_code": "8525", "specification_version": VERSION,
        "year": 2025, "series": "June", "paper_code": tag, "official_paper_code": f"8525/{tag}",
        "entry_code": entry, "programming_language": language,
        "title": f"June 2025 · Paper {tag}: Computational thinking and programming skills ({language})",
        "total_marks": 90, "duration_minutes": 120, "available_marks": 90, "coverage_status": "complete",
        "question_ids": [unit["question_id"] for unit in records], "full_paper_pdf_url": qp_url,
        "full_mark_scheme_pdf_url": MS, "official_source_url": qp_url, "examiner_report_url": REPORT,
        "assessment_resources": [{"kind": "reference", "label": "AQA pseudocode guide", "url": GUIDE}],
    }
    report_bundle = {"format": "examiner-report-text-v1", "extractor_version": "aqa-8525-june-2025-page-links-v2",
                     "paper_id": paper_id, "subject_id": SUBJECT, "source_url": REPORT, "source_sha256": REPORT_SHA,
                     "source_pages": 8, "review_status": "model_reviewed", "coverage_status": "page_only",
                     "general": {"pages": [3], "paras": []}, "sections": report}
    path = f"{SLUG}/{paper_id}.json"
    write(output / f"data/packs/{path}", {"pack_id": paper_id.lower(), "papers": [paper], "questions": records})
    write(output / f"data/reports/{path}", report_bundle)
    write(output / f"data/{SLUG}-assets/{paper_id}.json", {
        "format": "lossless-webp-catalogue-v1", "paper_id": paper_id, "assets": assets,
    }, compact=True)
    print(f"{paper_id}: {len(records)} parts, 90/90 marks, {len(assets)} lossless images")
    return {"pack": {"file": path, "subject_id": SUBJECT}, "report": {paper_id: {"file": path, "source_url": REPORT}}}


def build(qp_dir, ms_path, report_path, output):
    report = report_sections(report_path)
    with source(ms_path, MS_SHA, 35, ("8525/1A, 8525/1B, 8525/1C", "June 2025")) as scheme:
        registration = [render_form(tag, qp_dir / f"AQA-8525{tag}-QP-JUN25.PDF", ms_path, scheme, report, output)
                        for tag in VARIANTS]
    write(output / IMPORT_DIR / "registration.json", {
        "subject_id": SUBJECT, "packs": [row["pack"] for row in registration],
        "reports": {paper: link for row in registration for paper, link in row["report"].items()},
        "release_status": "exact_paper_filter_verified_any_paper_held",
    })
    write(output / IMPORT_DIR / "coverage.json", {
        "subject_id": SUBJECT, "series": "June 2025", "standard_forms_only": True,
        "specification_version": VERSION, "official_assessment_index": ASSESSMENT,
        "copyright_acknowledgements": {"url": ACKS,
            "sha256": "69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1",
            "component_entries_found": 0},
        "common_mark_scheme": {"url": MS, "sha256": MS_SHA, "pages": 35,
                               "component_scope": ["8525/1A", "8525/1B", "8525/1C"]},
        "shared_examiner_report": {"url": REPORT, "sha256": REPORT_SHA, "pages": 8,
                                   "component_scope": ["8525/1A", "8525/1B", "8525/1C"], "format": "page_links_only"},
        "variants": [{"paper_id": PAPER_PREFIX + tag, "entry_code": entry, "language": language,
                      "question_paper": {"url": url, "sha256": sha, "pages": 40}, "official_marks": 90,
                      "verified_marks": 90, "scored_units": len(UNITS), "unique_crops": 85,
                      "exact_part_report_links": len(REPORT_PARTS), "question_heading_links": len(REPORT_QUESTION_PAGES),
                      "retained_scored_dependencies": []}
                     for tag, (language, entry, url, sha) in VARIANTS.items()],
        "release_hold": "Any paper permits all three paper 1 languages in one pool. Exact paper selection passed.",
        "pinned_control_paper_ids": [PAPER_PREFIX + "1B", PAPER_PREFIX + "02"],
    })
    write(output / IMPORT_DIR / "variant-alignment.json", {
        "purpose": "Review-only correspondence by numbered source part. This file is not a runtime deduplication rule.",
        "common_paper_2_id": PAPER_PREFIX + "02",
        "paper_1": [{"printed_unit": label, "marks": marks,
                     "variants": {tag: f"{PAPER_PREFIX}{tag}_{unit_suffix(label)}" for tag in ("1A", "1B", "1C")},
                     "scheme_scope": "common" if common else "designated_language"}
                    for label, marks, _, common, *_ in UNITS],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", type=Path, help="Directory containing both exact official standard QPs")
    parser.add_argument("mark_scheme", type=Path, help="Existing exact June 2025 shared Paper 1 MS")
    parser.add_argument("cached_report", type=Path, help="Already-authorized exact June 2025 examiner-report cache")
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.questions, args.mark_scheme, args.cached_report, args.output)


if __name__ == "__main__":
    main()
