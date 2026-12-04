"""Rebuild only the exact standard 8464/C/1F June 2025 form for whole-paper QA."""
from hashlib import sha256
import json
import re

import fitz

from tools.boards.aqa import science_layout
from tools.boards.aqa.science_layout import source_region
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack
from .build import IMPORTS, SLUG, SUBJECT, check_rights_register, load_json, source_file
from .layout import assessment_rows, printed_scheme_label, printed_spec_references, rectangle, report_links, text_in
from .sources import CACHE, INVENTORY
from .spec import SPEC_FILE, SUBJECT_ID

PAPER = "AQA_8464_2025_JUNE_C1F"
RESULT = CACHE / "whole-c1f-reviewed"
REVIEW = IMPORTS / "june-2025-c1f-review.json"
REFERENCE = "8464/C/1F"

# End coordinates measured on AQA's exact A4 question paper. Lower boxes, sentence
# completions and the standalone electron-shell diagram are integral to the prompts.
BOTTOM = {
    "01.4": 680, "01.6": 360, "01.7": 585,
    "02.2": 534, "02.8": 618, "02.9": 273,
    "03.2": 744, "03.4": 636, "03.7": 665,
    "04.1": 293, "04.2": 560, "04.3": 620, "04.4": 312, "04.5": 301,
    "06.5": 301,
}
PARENT_PAGES = {
    "1": (2, 3, 4, 5, 6), "2": (7, 8, 9, 10, 11, 12), "3": (14, 15, 16, 17, 18),
    "4": (19, 20, 21, 22, 23), "5": (24, 25, 26, 27), "6": (29, 30, 31, 32),
    "7": (33, 34),
}
# Some next-part lead-ins were actually the last option(s) of the previous part.
SPILLOVER = {
    "01.5": ((3, 570),), "02.3": ((7, 280),), "02.9": ((11, 420),),
    "03.3": ((14, 580),), "03.5": ((15, 445),), "03.8": ((17, 450),),
    "04.2": ((19, 130),), "04.3": ((19, 345),), "04.4": ((20, 390),),
    "04.5": ((21, 56),), "04.6": ((22, 110),),
}
SOURCE_FIGURES = {"04.4": [(20, (41.7, 62, 537.6, 338))]}
MARKS = re.compile(r"\[(\d+)\s+marks?\]", re.I)


def checked_region(doc, page_number, value):
    return source_region(doc, page_number - 1, fitz.Rect(value))


def corrected_context(doc, label, parent, provenance):
    regions = []
    for region in provenance["context_regions"]:
        page_number = region["page"]
        if page_number not in PARENT_PAGES[parent]:
            continue
        height = doc[page_number - 1].rect.height
        if any(which_page == page_number and region["bbox"][1] * height >= start
               for which_page, start in SPILLOVER.get(label, [])):
            continue
        regions.append(region)
    regions.extend(checked_region(doc, pg, coords) for pg, coords in SOURCE_FIGURES.get(label, []))
    return sorted(regions, key=lambda r: (r["page"], r["bbox"][1]))


def exact_prompt_regions(doc, label, saved):
    regions = list(saved)
    if label not in BOTTOM:
        return regions
    last = regions[-1]
    page_number = last["page"]
    box = rectangle(doc[page_number - 1], last)
    box.y1 = max(box.y1, BOTTOM[label])
    regions[-1] = checked_region(doc, page_number, box)
    return regions


def full_question_regions(doc, parent):
    return [checked_region(doc, pg, (41.1, 59, 538.7, doc[pg - 1].rect.height - 76))
            for pg in PARENT_PAGES[parent]]


def confirm_review(ledger, label, record, docs):
    proof = record["provenance"]
    first = proof["source_regions"][0]["page"]
    scheme_first = proof["scheme_regions"][0]["page"]
    actual = [record["marks"], first, scheme_first, proof["official_codes"]]
    if ledger["source_sha256"] != docs["question_paper"]["sha256"] or ledger["scheme_sha256"] != docs["mark_scheme"]["sha256"]:
        raise ValueError("Visual review applies to a different AQA edition")
    entry = ledger["parts"][label]
    if actual != [entry["marks"], entry["question_page"], entry["scheme_page"], entry["official_codes"]]:
        raise ValueError(f"{label}: visual evidence does not match this caption/scheme review")
    proof.update(review_status="model_reviewed", reviewer_type="model",
                 source_review="Compared the exact printed question, necessary visible context, and AQA marking row",
                 topic_review=entry["topic_review"])
    record["include_in_custom_pool"] = True


def main():
    inventory = load_json(INVENTORY)
    check_rights_register(inventory)
    docs = inventory["papers"]["C1F"]
    sources = {kind: source_file(doc) for kind, doc in docs.items()}
    raw = load_json(ROOT / "data" / "packs" / SLUG / f"{PAPER}.json")
    paper, = raw["papers"]
    questions = raw["questions"]
    expected = load_json(IMPORTS / "june-2025-coverage.json")["coverage"]["C1F"]
    spec = load_json(SPEC_FILE)
    points = {s["id"]: s for sec in spec["sections"] for t in sec["topics"] for s in t["points"]}
    assert not expected["held_parts"] and expected["printed_parts"] == len(questions) == 46
    assert sum(q["marks"] for q in questions) == expected["official_cap"] == 70
    printed = science_layout.extract(sources["question_paper"])
    assert not printed["issues"] and printed["expected_marks"] == 70 and printed["duration_minutes"] == 75
    assert [(u["label"], u["marks"]) for u in printed["units"]] == [
        (record["part_label"], record["marks"]) for record in questions]
    ledger = load_json(REVIEW) if REVIEW.exists() else None
    if ledger:
        assert set(ledger["parts"]) == {q["part_label"] for q in questions}

    assets = {}

    def crop(pdf, regions, name):
        if name not in assets:
            assets[name] = render(pdf, regions)
        return f"assets/{SLUG}/{PAPER}/{name}"

    with fitz.open(sources["question_paper"]) as qp, fitz.open(sources["mark_scheme"]) as ms:
        schemes, issues = assessment_rows(ms, printed["units"])
        assert not issues
        for record in questions:
            label, parent = record["part_label"], record["question_number"]
            proof, context = record["provenance"], record["context"]
            src = exact_prompt_regions(qp, label, proof["source_regions"])
            ctx = corrected_context(qp, label, parent, proof)
            marks = MARKS.findall(text_in(qp, src))
            assert marks == [str(record["marks"])], (label, marks)
            assert schemes[label]["marks"] == record["marks"] and schemes[label]["regions"] == proof["scheme_regions"]
            assert printed_scheme_label(ms, proof["scheme_regions"], label) == record["scheme_question_number"]
            assert printed_spec_references(ms, proof["scheme_regions"]) == proof["official_codes"]
            point_codes = [f"10.2.{code[3:]}" if code.startswith("RPA") else code for code in proof["official_codes"]]
            assert point_codes and record["primary_spec_points"] == [f"{SUBJECT_ID}_{code}" for code in point_codes]
            assert all(REFERENCE in points[p]["official_reference"]["component_codes"] and
                       points[p].get("tier") != "Higher" and "HT only" not in points[p]["title"]
                       for p in record["primary_spec_points"])
            assert [r["url"] for r in context["official_resources"]] == [docs["insert"]["url"]]
            assert proof["question_source_sha256"] == docs["question_paper"]["sha256"]
            assert proof["scheme_source_sha256"] == docs["mark_scheme"]["sha256"]

            proof.update(source_regions=src, context_regions=ctx)
            record["subject"] = SUBJECT["subject"]
            # The 01.5 task supplies its own isotope data and formula. Its printed
            # rounding instruction is independent from the 01.4 atomic-number item.
            if label == "01.5":
                record["depends_on_question_ids"] = []
            assert not record["depends_on_question_ids"], label
            record["include_in_custom_pool"] = False
            key = "Q" + label.replace(".", "_")
            record["content"]["question_image_url"] = crop(qp, src, f"{key}.webp")
            record["content"]["mark_scheme_image_url"] = crop(ms, proof["scheme_regions"], f"{key}_scheme.webp")
            context["stem_image_url"] = crop(qp, ctx, f"CTX_{sha256(json.dumps(ctx).encode()).hexdigest()[:16]}.webp")
            full = full_question_regions(qp, parent)
            context["full_question_image_url"] = crop(qp, full, f"Q{int(parent):02}_full.webp")
            proof["full_question_regions"] = full
            if ledger:
                confirm_review(ledger, label, record, docs)

    paper.update(subject=SUBJECT["subject"], title="June 2025 · Trilogy Chemistry Paper 1 (Foundation)",
                 coverage_status="complete" if ledger else "partial",
                 available_marks=70 if ledger else 0)
    pack = write_pack(SLUG, paper, questions, assets, repo=RESULT)
    data = RESULT / "data"
    fragment = data / "imports" / SLUG
    write_json(fragment / "catalogue-fragment.json", [SUBJECT])
    write_json(fragment / "pack-index-fragment.json", {"packs": [pack]})
    report_path = f"{SLUG}/{PAPER}.json"
    report = report_links(sources["examiner_report"], docs["examiner_report"], paper, printed["units"])
    assert len(report["sections"]) == len(questions)
    write_json(data / "reports" / report_path, report)
    write_json(fragment / "report-index-fragment.json", {"papers": {
        PAPER: {"file": report_path, "sections": len(report["sections"]), "source_url": report["source_url"]}}})
    write_json(data / "specs" / f"{SUBJECT_ID}.json", spec)

    paths = sorted(RESULT.joinpath("data").rglob("*.json"))
    sheet = "".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(RESULT)}\n" for path in paths)
    if ledger:
        (IMPORTS / "c1f-whole-artifact-sha256.txt").write_text(sheet)
    print(f"{PAPER}: {len(questions)} parts and {sum(q['marks'] for q in questions)} marks; "
          f"{len(assets)} crops; {len(report['sections'])} report links; "
          f"{'reviewed' if ledger else 'unreviewed overlay'} at {RESULT}")


if __name__ == "__main__":
    main()
