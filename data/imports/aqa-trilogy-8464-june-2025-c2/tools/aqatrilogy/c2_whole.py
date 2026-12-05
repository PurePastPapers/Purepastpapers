"""Stage the complete standard June 2025 Trilogy Chemistry Paper 2 pair."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import json

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common.packs import write_json, write_pack
from .build import IMPORTS, SLUG, SUBJECT, check_rights_register, load_json, paper_records, reconcile, source_file
from .c1f_whole import MARKS, confirm_review
from .c1h_whole import region, spec_points
from .layout import rectangle, report_links, text_in
from .sources import CACHE, INVENTORY
from .spec import SPEC_FILE, SUBJECT_ID

RESULT = CACHE / "whole-c2-reviewed"
CONTROLS = CACHE / "whole-c2-tier-qa"
REVIEW = IMPORTS / "june-2025-c2-review.json"
DIGEST = IMPORTS / "c2-whole-artifact-sha256.txt"
FORMS = ("C2F", "C2H")
EXPECTED_PARTS = {"C2F": 39, "C2H": 36}
FRAGMENT = Path("data/imports") / SLUG

PARENT_PAGES = {
    "C2F": [(2, 5), (6, 10), (11, 14), (15, 19), (20, 23), (24, 26)],
    "C2H": [(2, 5), (6, 8), (10, 12), (13, 16), (18, 22), (24, 26)],
}
BOTTOM = {
    "C2F": {"02.3": 525, "02.6": 747, "02.8": 744, "03.3": 300, "04.5": 395},
    "C2H": {"04.4": 249, "04.5": 482},
}
INDEPENDENT_ROUNDING = {"C2F": "01.4", "C2H": "03.3"}
F_VISCO = [(20, 347, 721), (21, 60, 230)]
F_GRAPH = [(22, 60, 531)]
H_VISCO = [(2, 345, 718), (3, 60, 226)]
H_GRAPH = [(4, 60, 531)]
EQUILIBRIUM = [(14, 60, 278)]
C2F_CONTEXT = {
    "01.4": [(4, 60, 307)], "01.5": [(4, 60, 307)], "02.4": [], "03.4": [],
    "03.8": [(14, 60, 150)], "04.6": [(19, 60, 111)], "04.7": [(19, 60, 111)],
    "05.2": F_VISCO, "05.3": F_VISCO, "05.4": F_GRAPH, "05.5": F_GRAPH,
}
C2H_CONTEXT = {
    "01.2": H_VISCO, "01.3": H_VISCO, "01.4": H_GRAPH, "01.5": H_GRAPH,
    "04.4": EQUILIBRIUM, "04.5": EQUILIBRIUM, "04.6": EQUILIBRIUM,
    "05.4": [(20, 60, 564)], "05.5": [(20, 60, 564)], "05.6": [(20, 60, 564)],
}


def paper_id(form):
    return f"AQA_8464_2025_JUNE_{form}"


def reference(form):
    return f"8464/C/{form[1:]}"


def q_regions(doc, form, label, prior):
    regions = list(prior)
    if label in BOTTOM[form]:
        page = regions[-1]["page"]
        bounds = rectangle(doc[page - 1], regions[-1])
        bounds.y1 = max(bounds.y1, BOTTOM[form][label])
        regions[-1] = region(doc, page, bounds)
    return regions


def stem_regions(doc, form, label, first, last, prior):
    overrides = C2F_CONTEXT if form == "C2F" else C2H_CONTEXT
    kept = [item for item in prior if first <= item["page"] <= last]
    if label not in overrides:
        return kept
    lead = [item for item in kept if item["page"] == first][:1]
    if form == "C2H" and label in {"05.4", "05.5", "05.6"}:
        # The shared introduction precedes two separate experiments on pages 18 and 20.
        lead = [region(doc, 18, (41.7, 62, 537.6, 99))]
    return lead + [region(doc, pg, (41.7, y0, 537.6, y1)) for pg, y0, y1 in overrides[label]]


def source_leaves(spec):
    points = spec_points(spec)
    return {**points, **{
        "RPA" + code.rsplit(".", 1)[1]: point
        for code, point in points.items() if code.startswith("10.2.")
    }}


def stage_form(form, docs, spec, ledger):
    sources = {kind: source_file(record) for kind, record in docs.items()}
    leaves = source_leaves(spec)
    units, schemes, tagged, holds = reconcile(form, docs, leaves)
    assert not holds and len(units) == len(schemes) == len(tagged) == EXPECTED_PARTS[form]
    assert sum(unit["marks"] for unit in units) == 70
    paper, questions, original_assets = paper_records(form, docs, units, schemes, tagged, holds, leaves)
    if ledger:
        assert ledger["form"] == reference(form) and ledger["series"] == "June 2025" and ledger["variant"] == "standard"
        assert set(ledger["parts"]) == {part["part_label"] for part in questions}

    assets = {}

    def crop(pdf, regions, name):
        if name not in assets:
            assets[name] = render(pdf, regions)
        return f"assets/{SLUG}/{paper_id(form)}/{name}"

    with fitz.open(sources["question_paper"]) as qp:
        for record in questions:
            label, parent = record["part_label"], int(record["question_number"])
            proof, content, context = record["provenance"], record["content"], record["context"]
            first, last = PARENT_PAGES[form][parent - 1]
            prompt = q_regions(qp, form, label, proof["source_regions"])
            stem = stem_regions(qp, form, label, first, last, proof["context_regions"])
            full = [region(qp, pg, (41.1, 59, 538.7, 765)) for pg in range(first, last + 1)]
            assert MARKS.findall(text_in(qp, prompt)) == [str(record["marks"])]
            assert schemes[label]["marks"] == record["marks"]
            assert record["primary_spec_points"] == [leaves[code]["id"] for code in proof["official_codes"]]
            assert all(reference(form) in leaves[code]["official_reference"]["component_codes"] and
                       (form.endswith("H") or "HT only" not in leaves[code]["title"])
                       for code in proof["official_codes"])
            assert context["official_resources"][0]["url"] == docs["insert"]["url"]
            if label == INDEPENDENT_ROUNDING[form]:
                record["depends_on_question_ids"] = []
            assert not record["depends_on_question_ids"], (form, label)
            proof.update(source_regions=prompt, context_regions=stem, full_question_regions=full)
            name = "Q" + label.replace(".", "_")
            content["question_image_url"] = crop(qp, prompt, name + ".webp")
            scheme = content["mark_scheme_image_url"].rsplit("/", 1)[1]
            assets[scheme] = original_assets[scheme]
            context["stem_image_url"] = crop(qp, stem, "CTX_" + sha256(json.dumps(stem).encode()).hexdigest()[:16] + ".webp")
            context["full_question_image_url"] = crop(qp, full, f"Q{parent:02}_full.webp")
            record["include_in_custom_pool"] = False
            if ledger:
                confirm_review(ledger, label, record, docs)

    paper.update(coverage_status="complete" if ledger else "partial", available_marks=70 if ledger else 0)
    entry = write_pack(SLUG, paper, questions, assets, repo=RESULT)
    report = report_links(sources["examiner_report"], docs["examiner_report"], paper, units, label_x=(40, 44))
    assert len(report["sections"]) == EXPECTED_PARTS[form]
    report_path = f"{SLUG}/{paper_id(form)}.json"
    write_json(RESULT / "data/reports" / report_path, report)
    caps = Counter()
    for part in questions:
        caps[part["question_number"]] += part["marks"]
    print(f"{form}: {len(questions)} parts; {sum(caps.values())} marks; {len(assets)} crops; "
          f"{len(report['sections'])} official report page links; parent caps {list(caps.values())}")
    return entry, {"file": report_path, "sections": len(report["sections"]), "source_url": report["source_url"]}


def build():
    inventory = load_json(INVENTORY)
    check_rights_register(inventory)
    spec = load_json(SPEC_FILE)
    ledger = load_json(REVIEW) if REVIEW.exists() else {}
    packs, reports = [], {}
    for form in FORMS:
        pack, report = stage_form(form, inventory["papers"][form], spec, ledger.get(form))
        packs.append(pack)
        reports[paper_id(form)] = report
    write_json(RESULT / FRAGMENT / "catalogue-fragment.json", [SUBJECT])
    write_json(RESULT / FRAGMENT / "pack-index-fragment.json", {"packs": packs})
    write_json(RESULT / FRAGMENT / "report-index-fragment.json", {"papers": reports})
    write_json(RESULT / "data/specs" / f"{SUBJECT_ID}.json", spec)
    if set(ledger) == set(FORMS):
        DIGEST.write_text("".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(RESULT)}\n"
                                 for p in sorted((RESULT / "data").rglob("*.json"))))
    print(f"Chemistry Paper 2 pair at {RESULT}")


def pair_controls(c1f, c1h):
    packs, reports = [], {}
    spec_path = Path("data/specs") / f"{SUBJECT_ID}.json"
    for root in (c1f, c1h, RESULT):
        assert load_json(root / FRAGMENT / "catalogue-fragment.json") == [SUBJECT]
        assert (root / spec_path).read_bytes() == (RESULT / spec_path).read_bytes()
        entries = load_json(root / FRAGMENT / "pack-index-fragment.json")["packs"]
        pack_reports = load_json(root / FRAGMENT / "report-index-fragment.json")["papers"]
        assert not pack_reports.keys() & reports.keys()
        reports.update(pack_reports)
        for entry in entries:
            name = Path(entry["file"]).name
            for parent in (Path("data/packs") / SLUG, Path("data/reports") / SLUG, Path("data") / f"{SLUG}-assets"):
                dest = CONTROLS / parent / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                copyfile(root / parent / name, dest)
        packs.extend(entries)
    assert len(packs) == 4 and len(reports) == 4
    write_json(CONTROLS / FRAGMENT / "catalogue-fragment.json", [SUBJECT])
    write_json(CONTROLS / FRAGMENT / "pack-index-fragment.json", {"packs": packs})
    write_json(CONTROLS / FRAGMENT / "report-index-fragment.json", {"papers": reports})
    (CONTROLS / spec_path).parent.mkdir(parents=True, exist_ok=True)
    copyfile(RESULT / spec_path, CONTROLS / spec_path)
    print(f"Paired C1 and C2 browser control at {CONTROLS}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--paper-one-controls", nargs=2, metavar=("FOUNDATION", "HIGHER"), type=Path)
    args = parser.parse_args()
    build()
    if args.paper_one_controls:
        pair_controls(*args.paper_one_controls)
