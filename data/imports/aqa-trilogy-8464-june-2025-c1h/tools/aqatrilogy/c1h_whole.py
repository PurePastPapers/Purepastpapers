"""Stage the exact standard June 2025 Trilogy Chemistry Higher form."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from shutil import copyfile

import fitz

from tools.boards.aqa.science_layout import source_region
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import write_json, write_pack
from .build import IMPORTS, SLUG, SUBJECT, check_rights_register, load_json, paper_records, reconcile, source_file
from .c1f_whole import MARKS, confirm_review
from .layout import rectangle, report_links, text_in
from .sources import CACHE, INVENTORY
from .spec import SPEC_FILE, SUBJECT_ID

FORM = "C1H"
PAPER = "AQA_8464_2025_JUNE_C1H"
REFERENCE = "8464/C/1H"
RESULT = CACHE / "whole-c1h-reviewed"
PAIR = CACHE / "whole-c1h-tier-qa"
REVIEW = IMPORTS / "june-2025-c1h-review.json"

PARENT_PAGES = {
    "1": (3, 4, 5, 6), "2": (7, 8), "3": (9, 10, 11, 12),
    "4": (14, 15, 16, 17), "5": (18, 19, 20), "6": (21, 22, 23, 24, 25), "7": (26, 27),
}
BOTTOM = {"01.5": 300, "03.1": 699, "05.3": 354}
TABLE_1 = (4, (42, 60, 538, 364))
PARTICLE_X = (10, (42, 60, 538, 145))
ALUMINIUM = (14, (42, 311, 538, 569))
IRON = (14, (112, 121, 538, 144))
CHROMIUM = (16, (42, 60, 538, 138))
TABLE_3 = (16, (42, 323, 538, 524))
MASS_PREDICTION = (22, (42, 60, 538, 677))

# These were clipped, omitted or inferred from the wrong adjacent question by the
# general extraction. The replacements preserve the original figures and tables.
CONTEXT = {
    "01.2": (TABLE_1,), "01.3": (TABLE_1,),
    "03.2": (PARTICLE_X,), "03.3": (PARTICLE_X,),
    "04.2": (ALUMINIUM,), "04.3": (ALUMINIUM,),
    "04.4": (CHROMIUM,), "04.5": (IRON, ALUMINIUM, TABLE_3), "04.6": (CHROMIUM, TABLE_3),
    "06.2": (MASS_PREDICTION,), "06.3": (MASS_PREDICTION,),
}


def region(doc, page_number, bounds):
    return source_region(doc, page_number - 1, fitz.Rect(bounds))


def question_regions(doc, label, original):
    result = list(original)
    if label in BOTTOM:
        page_number = result[-1]["page"]
        box = rectangle(doc[page_number - 1], result[-1])
        box.y1 = max(box.y1, BOTTOM[label])
        result[-1] = region(doc, page_number, box)
    return result


def context_regions(doc, label, parent, original):
    pages = PARENT_PAGES[parent]
    if label in CONTEXT:
        lead_in = [r for r in original if r["page"] == pages[0]][:1]
        extras = [region(doc, pg, box) for pg, box in CONTEXT[label]]
        return sorted(lead_in + extras, key=lambda r: (r["page"], r["bbox"][1]))
    return [r for r in original if r["page"] in pages]


def spec_points(spec):
    return {
        point["code"]: point
        for section in spec["sections"] for topic in section["topics"] for point in topic["points"]
    }


def generate():
    inventory = load_json(INVENTORY)
    check_rights_register(inventory)
    docs = inventory["papers"][FORM]
    sources = {kind: source_file(meta) for kind, meta in docs.items()}
    spec = load_json(SPEC_FILE)
    points = spec_points(spec)
    leaves = {**points, **{
        "RPA" + code.rsplit(".", 1)[1]: point
        for code, point in points.items() if code.startswith("10.2.")
    }}
    units, schemes, tagged, holds = reconcile(FORM, docs, leaves)
    assert not holds and len(units) == len(schemes) == len(tagged) == 36
    assert sum(unit["marks"] for unit in units) == 70
    paper, questions, original_assets = paper_records(FORM, docs, units, schemes, tagged, holds, leaves)
    ledger = load_json(REVIEW) if REVIEW.exists() else None
    if ledger:
        assert ledger["form"] == REFERENCE and ledger["series"] == "June 2025" and ledger["variant"] == "standard"
        assert set(ledger["parts"]) == {question["part_label"] for question in questions}
    assert paper["official_paper_code"] == REFERENCE and paper["tier"] == "Higher"
    assets = {}

    def path(name):
        return f"assets/{SLUG}/{PAPER}/{name}"

    def crop(pdf, regions, name):
        if name not in assets:
            assets[name] = render(pdf, regions)
        return path(name)

    with fitz.open(sources["question_paper"]) as qp:
        for question in questions:
            label, parent = question["part_label"], question["question_number"]
            proof, context, content = question["provenance"], question["context"], question["content"]
            prompt = question_regions(qp, label, proof["source_regions"])
            stem = context_regions(qp, label, parent, proof["context_regions"])
            assert MARKS.findall(text_in(qp, prompt)) == [str(question["marks"])]
            assert schemes[label]["marks"] == question["marks"]
            assert all(REFERENCE in leaves[code]["official_reference"]["component_codes"]
                       for code in proof["official_codes"])
            assert context["official_resources"][0]["url"] == docs["insert"]["url"]
            assert not question["depends_on_question_ids"], label
            whole = [region(qp, pg, (41.1, 59, 538.7, 765)) for pg in PARENT_PAGES[parent]]
            proof.update(source_regions=prompt, context_regions=stem, full_question_regions=whole)
            qname = f"Q{label.replace('.', '_')}"
            content["question_image_url"] = crop(qp, prompt, qname + ".webp")
            scheme_asset = content["mark_scheme_image_url"].rsplit("/", 1)[1]
            assets[scheme_asset] = original_assets[scheme_asset]
            context["stem_image_url"] = crop(qp, stem, "CTX_" + sha256(json.dumps(stem).encode()).hexdigest()[:16] + ".webp")
            context["full_question_image_url"] = crop(qp, whole, f"Q{int(parent):02}_full.webp")
            question["include_in_custom_pool"] = False
            if ledger:
                confirm_review(ledger, label, question, docs)

    paper.update(coverage_status="complete" if ledger else "partial", available_marks=70 if ledger else 0)
    pack = write_pack(SLUG, paper, questions, assets, repo=RESULT)
    data = RESULT / "data"
    fragment = data / "imports" / SLUG
    write_json(fragment / "catalogue-fragment.json", [SUBJECT])
    write_json(fragment / "pack-index-fragment.json", {"packs": [pack]})
    report = report_links(sources["examiner_report"], docs["examiner_report"], paper, units)
    assert len(report["sections"]) == 36
    report_path = f"{SLUG}/{PAPER}.json"
    write_json(data / "reports" / report_path, report)
    write_json(fragment / "report-index-fragment.json", {"papers": {
        PAPER: {"file": report_path, "sections": len(report["sections"]), "source_url": report["source_url"]}}})
    write_json(data / "specs" / f"{SUBJECT_ID}.json", spec)
    paths = sorted(data.rglob("*.json"))
    if ledger:
        (IMPORTS / "c1h-whole-artifact-sha256.txt").write_text("".join(
            f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(RESULT)}\n" for p in paths))
    print(f"{PAPER}: 36 parts, 70 marks, {len(assets)} crops and 36 report links"
          f" ({'reviewed' if ledger else 'awaiting review'}): {RESULT}")


def pair_control(foundation):
    fragment_root = Path("data/imports") / SLUG
    f_index = load_json(foundation / fragment_root / "pack-index-fragment.json")
    h_index = load_json(RESULT / fragment_root / "pack-index-fragment.json")
    assert len(f_index["packs"]) == len(h_index["packs"]) == 1
    for overlay, code in [(foundation, "C1F"), (RESULT, "C1H")]:
        assert load_json(overlay / fragment_root / "catalogue-fragment.json") == [SUBJECT]
        for rel in (Path("data") / f"{SLUG}-assets",
                    Path("data/packs") / SLUG, Path("data/reports") / SLUG):
            filename = f"AQA_8464_2025_JUNE_{code}.json"
            dest = PAIR / rel / filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(overlay / rel / filename, dest)
    write_json(PAIR / fragment_root / "catalogue-fragment.json", [SUBJECT])
    write_json(PAIR / fragment_root / "pack-index-fragment.json", {"packs": f_index["packs"] + h_index["packs"]})
    report_name = "report-index-fragment.json"
    f_reports = load_json(foundation / fragment_root / report_name)["papers"]
    h_reports = load_json(RESULT / fragment_root / report_name)["papers"]
    assert not f_reports.keys() & h_reports.keys()
    write_json(PAIR / fragment_root / report_name, {"papers": {**f_reports, **h_reports}})
    spec_path = Path("data/specs") / (SUBJECT_ID + ".json")
    assert (foundation / spec_path).read_bytes() == (RESULT / spec_path).read_bytes()
    (PAIR / spec_path).parent.mkdir(parents=True, exist_ok=True)
    copyfile(RESULT / spec_path, PAIR / spec_path)
    print(f"Foundation and Higher preview only: {PAIR}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--foundation-control", type=Path, help="Build a disposable two-tier browser-QA overlay")
    args = parser.parse_args()
    generate()
    if args.foundation_control:
        pair_control(args.foundation_control)
