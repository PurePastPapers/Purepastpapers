"""Materialise the independently scoped, four-part visual review overlay locally."""
from base64 import b64decode
from hashlib import sha256
from pathlib import Path

import fitz

from tools.boards.aqa.science_layout import merge_regions, source_region
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack
from .build import IMPORTS, SLUG, SUBJECT, load_json, source_file
from .layout import printed_scheme_label, rectangle, text_in
from .sources import CACHE, INVENTORY
from .spec import SPEC_FILE, SUBJECT_ID

OUT = CACHE / "reviewed-qa"
REVIEWED = {
    "C1F": {
        "01.1": (1, 2, 7, "5.1.1.3", "Development of the atomic model"),
        "01.4": (1, 3, 7, "5.1.1.4", "Atomic number and subatomic particles"),
        "01.5": (3, 4, 8, "5.1.1.6", "Calculating relative atomic mass from isotope abundance"),
    },
    "P1H": {
        "01.1": (2, 3, 7, "6.1.2.1", "Changes in energy stores in a moving system"),
    },
}


def fix_chemistry_crops(doc, by_part, assets):
    own, following = by_part["01.4"], by_part["01.5"]
    reg, = own["provenance"]["source_regions"]
    page = doc[reg["page"] - 1]
    clip = rectangle(page, reg)
    # The option text and its lowest checkbox are on page 3 before the page-turn note.
    clip.y1 = 680
    corrected = source_region(doc, page.number, clip)
    own["provenance"]["source_regions"] = [corrected]
    assert "The number of neutrons + the number of protons" in text_in(doc, [corrected])
    assets["Q01_4.webp"] = render(doc, [corrected])

    context = [region for region in following["provenance"]["context_regions"] if region["page"] != 3]
    assert context
    following["provenance"]["context_regions"] = context
    following["depends_on_question_ids"] = []
    prefix = f"assets/{SLUG}/{own['paper_id']}"
    following["context"]["stem_image_url"] = f"{prefix}/CTX_01_5_reviewed.webp"
    assets["CTX_01_5_reviewed.webp"] = render(doc, context)
    group = [unit for unit in by_part.values() if unit["question_number"] == "1"]
    regions = merge_regions([region for unit in group for region in
                             unit["provenance"]["context_regions"] + unit["provenance"]["source_regions"]])
    assets["Q01_full.webp"] = render(doc, regions)


def main():
    source = load_json(INVENTORY)["papers"]
    spec = load_json(SPEC_FILE)
    headings = {p["code"]: p for sec in spec["sections"] for t in sec["topics"] for p in t["points"]}
    packs, reports = [], {}
    reviewed_notes = {}
    for form, verdicts in REVIEWED.items():
        pid = f"AQA_8464_2025_JUNE_{form}"
        pack = load_json(ROOT / "data" / "packs" / SLUG / f"{pid}.json")
        paper, = pack["papers"]
        paper["subject"] = SUBJECT["subject"]
        if "Trilogy" not in paper["title"]:
            paper["title"] = paper["title"].replace(" · ", " · Trilogy ", 1)
        by_part = {q["part_label"]: q for q in pack["questions"]}
        catalogue = load_json(ROOT / "data" / f"{SLUG}-assets" / f"{pid}.json")
        assets = {name: b64decode(record["base64"]) for name, record in catalogue["assets"].items()}
        question_source = source[form]["question_paper"]
        scheme_source = source[form]["mark_scheme"]
        selected = []
        with fitz.open(source_file(question_source)) as qp, fitz.open(source_file(scheme_source)) as ms:
            if form == "C1F":
                fix_chemistry_crops(qp, by_part, assets)
            for label, (marks, qp_page, ms_page, code, rationale) in verdicts.items():
                unit = by_part[label]
                unit["subject"] = SUBJECT["subject"]
                proof = unit["provenance"]
                assert unit["marks"] == marks and proof["official_codes"] == [code]
                assert unit["primary_spec_points"] == [headings[code]["id"]]
                assert f"8464/{form[0]}/{form[1:]}" in headings[code]["official_reference"]["component_codes"]
                if form[-1] == "F":
                    assert "HT only" not in headings[code]["title"]
                assert proof["question_source_sha256"] == question_source["sha256"]
                assert proof["scheme_source_sha256"] == scheme_source["sha256"]
                assert proof["source_regions"][0]["page"] == qp_page
                assert proof["scheme_regions"][0]["page"] == ms_page
                assert printed_scheme_label(ms, proof["scheme_regions"], label) == label
                proof.update(review_status="model_reviewed", reviewer_type="model",
                             source_review="Visual review of the exact June 2025 question, required shared stem, mark scheme and AO/specification column",
                             topic_review=rationale)
                unit["include_in_custom_pool"] = True
                reviewed_notes[unit["question_id"]] = {"marks": marks, "question_page": qp_page,
                    "scheme_page": ms_page, "official_codes": [code], "review": rationale,
                    "question_sha256": question_source["sha256"], "scheme_sha256": scheme_source["sha256"]}
                selected.append(unit)
        paper["question_ids"] = [unit["question_id"] for unit in selected]
        paper["available_marks"] = sum(unit["marks"] for unit in selected)
        paper["coverage_status"] = "partial"
        packs.append(write_pack(SLUG, paper, selected, assets, repo=OUT))

        report = load_json(ROOT / "data" / "reports" / SLUG / f"{pid}.json")
        report["sections"] = [row for row in report["sections"]
                              if any(t.get("part") in verdicts for t in row["targets"])]
        write_json(OUT / "data" / "reports" / SLUG / f"{pid}.json", report)
        reports[pid] = {"file": f"{SLUG}/{pid}.json", "sections": len(report["sections"]),
                        "source_url": report["source_url"]}

    registry = OUT / "data" / "imports" / SLUG
    write_json(OUT / "data" / "specs" / f"{SUBJECT_ID}.json", spec)
    write_json(registry / "catalogue-fragment.json", [SUBJECT])
    write_json(registry / "pack-index-fragment.json", {"packs": packs})
    write_json(registry / "report-index-fragment.json", {"papers": reports})
    write_json(IMPORTS / "reviewed-subset.json", {"scored_units": reviewed_notes,
                "scope": "Two partial standard forms and four reviewed parts",
                "remaining_source_aligned": "Held outside the reviewed overlay"})
    paths = sorted((OUT / "data").rglob("*.json"))
    manifest = "".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(OUT)}\n" for path in paths)
    (IMPORTS / "reviewed-artifact-sha256.txt").write_text(manifest)
    print(f"{len(reviewed_notes)} reviewed units in {OUT}")


if __name__ == "__main__":
    main()
