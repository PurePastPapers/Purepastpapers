"""Stage only the two standard June 2025 Trilogy Physics Paper 1 forms."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import json

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common.packs import write_json, write_pack
from .build import IMPORTS, SLUG, SUBJECT, check_rights_register, load_json, paper_records, reconcile, source_file, uid
from .c1f_whole import MARKS, confirm_review
from .c1h_whole import region
from .c2_whole import FRAGMENT, paper_id, source_leaves
from .layout import rectangle, report_links, text_in
from .sources import CACHE, INVENTORY
from .spec import SPEC_FILE, SUBJECT_ID

RESULT = CACHE / "whole-p1-reviewed"
CONTROLS = CACHE / "whole-p1-tier-qa"
REVIEW = IMPORTS / "june-2025-p1-review.json"
DIGEST = IMPORTS / "p1-whole-artifact-sha256.txt"
FORMS = ("P1F", "P1H")
EXPECTED = {"P1F": 37, "P1H": 28}

PARENT_PAGES = {
    "P1F": [(2, 6), (7, 11), (12, 14), (15, 18), (19, 21), (22, 24)],
    "P1H": [(3, 5), (6, 8), (9, 12), (13, 15), (16, 19), (20, 22)],
}
PROMPT_BOTTOM = {
    "P1F": {"01.2": 543, "01.3": 258, "01.7": 698, "03.3": 663, "04.2": 311,
            "04.4": 399, "04.5": 749, "05.4": 660},
    "P1H": {"01.4": 660, "02.3": 360, "04.2": 582, "04.4": 334},
}
LEAD_GRAPH = (4, 60, 595)
GOLD_GRAPH = (14, 60, 553)
EQUATIONS_PROMPT = (16, 365, 391)
F_ADDITIONAL_CONTEXT = {
    "01.3": (), "01.4": (LEAD_GRAPH,), "01.5": (LEAD_GRAPH,), "01.6": (LEAD_GRAPH,),
    "01.7": (LEAD_GRAPH, (5, 371, 396)), "01.8": ((6, 60, 89),), "03.4": (),
    "04.3": (EQUATIONS_PROMPT,), "04.4": (EQUATIONS_PROMPT,), "04.5": (), "04.6": (), "05.5": (),
}
H_ADDITIONAL_CONTEXT = {
    "01.5": (), "04.4": (GOLD_GRAPH,), "04.5": ((14, 60, 123),), "04.6": (GOLD_GRAPH,),
    "05.5": ((18, 60, 137),),
}


def reference(form):
    return f"8464/P/{form[1:]}"


def prompt_regions(doc, form, label, saved):
    result = list(saved)
    if label in PROMPT_BOTTOM[form]:
        pg = result[-1]["page"]
        box = rectangle(doc[pg - 1], result[-1])
        box.y1 = PROMPT_BOTTOM[form][label]
        result[-1] = region(doc, pg, box)
    return result


def context_regions(doc, form, label, first, last, saved):
    kept = [item for item in saved if first <= item["page"] <= last]
    overrides = F_ADDITIONAL_CONTEXT if form == "P1F" else H_ADDITIONAL_CONTEXT
    if label not in overrides:
        return kept
    lead = [item for item in kept if item["page"] == first][:1]
    extra = [region(doc, pg, (41.7, y0, 537.6, y1)) for pg, y0, y1 in overrides[label]]
    return lead + extra


def scored_dependencies(form, record):
    # Only Foundation 01.5 uses an earlier scored result (initial activity).
    # The scheme explicitly permits error carried forward from 01.4.
    label = record["part_label"]
    if (form, label) == ("P1F", "01.5"):
        return [uid(paper_id(form), "01.4")]
    inferred = {"P1F": {"04.4"}, "P1H": {"04.4", "05.5"}}
    if label not in inferred[form]:
        assert not record["depends_on_question_ids"], (form, label)
    return []


def stage_form(form, docs, spec, ledger):
    sources = {kind: source_file(source) for kind, source in docs.items()}
    leaves = source_leaves(spec)
    units, schemes, tagged, holds = reconcile(form, docs, leaves)
    assert not holds and len(units) == len(schemes) == len(tagged) == EXPECTED[form]
    assert sum(unit["marks"] for unit in units) == 70
    exam, questions, original = paper_records(form, docs, units, schemes, tagged, holds, leaves)
    assert exam["official_paper_code"] == reference(form)
    if ledger:
        assert (ledger["form"], ledger["series"], ledger["variant"]) == (reference(form), "June 2025", "standard")
        assert set(ledger["parts"]) == {item["part_label"] for item in questions}
    assets = {}

    def crop(pdf, regions, name):
        if name not in assets:
            assets[name] = render(pdf, regions)
        return f"assets/{SLUG}/{paper_id(form)}/{name}"

    with fitz.open(sources["question_paper"]) as qp, fitz.open(sources["mark_scheme"]) as ms:
        for record in questions:
            label, parent = record["part_label"], int(record["question_number"])
            proof, content, context = record["provenance"], record["content"], record["context"]
            first, last = PARENT_PAGES[form][parent - 1]
            prompt = prompt_regions(qp, form, label, proof["source_regions"])
            stem = context_regions(qp, form, label, first, last, proof["context_regions"])
            full = [region(qp, pg, (41.1, 59, 538.7, 765)) for pg in range(first, last + 1)]
            assert MARKS.findall(text_in(qp, prompt)) == [str(record["marks"])]
            assert schemes[label]["marks"] == record["marks"]
            assert record["primary_spec_points"] == [leaves[code]["id"] for code in proof["official_codes"]]
            assert all(reference(form) in leaves[code]["official_reference"]["component_codes"] and
                       (form.endswith("H") or "HT only" not in leaves[code]["title"])
                       for code in proof["official_codes"])
            assert context["official_resources"][0]["url"] == docs["insert"]["url"]
            record["depends_on_question_ids"] = scored_dependencies(form, record)
            if record["depends_on_question_ids"]:
                assert "allow ecf from question 01.4" in text_in(ms, proof["scheme_regions"]).lower()
            proof.update(source_regions=prompt, context_regions=stem, full_question_regions=full)
            qname = "Q" + label.replace(".", "_")
            content["question_image_url"] = crop(qp, prompt, qname + ".webp")
            scheme = content["mark_scheme_image_url"].rsplit("/", 1)[1]
            assets[scheme] = original[scheme]
            context["stem_image_url"] = crop(qp, stem, "CTX_" + sha256(json.dumps(stem).encode()).hexdigest()[:16] + ".webp")
            context["full_question_image_url"] = crop(qp, full, f"Q{parent:02}_full.webp")
            record["include_in_custom_pool"] = False
            if ledger:
                confirm_review(ledger, label, record, docs)

    exam.update(coverage_status="complete" if ledger else "partial", available_marks=70 if ledger else 0)
    pack_ref = write_pack(SLUG, exam, questions, assets, repo=RESULT)
    report = report_links(sources["examiner_report"], docs["examiner_report"], exam, units)
    assert len(report["sections"]) == EXPECTED[form]
    report_path = f"{SLUG}/{paper_id(form)}.json"
    write_json(RESULT / "data/reports" / report_path, report)
    caps = Counter()
    for item in questions:
        caps[item["question_number"]] += item["marks"]
    print(f"{form}: {len(questions)} parts; 70 marks; {len(assets)} crops; "
          f"{len(report['sections'])} official report page links; parent caps {list(caps.values())}")
    return pack_ref, {"file": report_path, "sections": len(report["sections"]), "source_url": report["source_url"]}


def assert_pilot_compatibility(control):
    path = Path("data/packs") / SLUG / (paper_id("P1H") + ".json")
    pilot = load_json(control / path)
    complete = load_json(RESULT / path)
    old, = pilot["questions"]
    new = next(q for q in complete["questions"] if q["question_id"] == old["question_id"])
    assert new["part_label"] == old["part_label"] == "01.1"
    for key in ("subject_id", "paper_id", "parent_question_id", "tier", "marks", "scheme_question_number", "primary_spec_points"):
        assert new[key] == old[key], key
    for key in ("question_source_url", "scheme_source_url", "question_source_sha256", "scheme_source_sha256",
                "source_regions", "scheme_regions"):
        assert new["provenance"][key] == old["provenance"][key], key
    for key in ("official_resources", "full_question_pdf_url", "full_scheme_pdf_url"):
        assert new["context"][key] == old["context"][key], key
    assets = Path("data") / f"{SLUG}-assets" / (paper_id("P1H") + ".json")
    old_assets, new_assets = (load_json(root / assets)["assets"] for root in (control, RESULT))
    for key in ("question_image_url", "mark_scheme_image_url"):
        assert new["content"][key] == old["content"][key]
        name = new["content"][key].rsplit("/", 1)[1]
        assert old_assets[name]["sha256"] == new_assets[name]["sha256"]
    rp = Path("data/reports") / SLUG / (paper_id("P1H") + ".json")
    old_report = load_json(control / rp)
    new_report = load_json(RESULT / rp)
    assert old_report["source_url"] == new_report["source_url"]
    assert old_report["sections"][0] == new_report["sections"][0]
    print(f"Pilot {old['question_id']}: identity, tariff, original source, marking crops and report anchor preserved")


def build(control):
    inv = load_json(INVENTORY)
    check_rights_register(inv)
    spec = load_json(SPEC_FILE)
    ledger = load_json(REVIEW) if REVIEW.exists() else {}
    packs, reports = [], {}
    for form in FORMS:
        entry, report = stage_form(form, inv["papers"][form], spec, ledger.get(form))
        packs.append(entry)
        reports[paper_id(form)] = report
    write_json(RESULT / FRAGMENT / "catalogue-fragment.json", [SUBJECT])
    write_json(RESULT / FRAGMENT / "pack-index-fragment.json", {"packs": packs})
    write_json(RESULT / FRAGMENT / "report-index-fragment.json", {"papers": reports})
    write_json(RESULT / "data/specs" / f"{SUBJECT_ID}.json", spec)
    if control:
        assert_pilot_compatibility(control)
    if set(ledger) == set(FORMS):
        DIGEST.write_text("".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(RESULT)}\n"
                                 for p in sorted((RESULT / "data").rglob("*.json"))))
    print(f"Trilogy Physics Paper 1 candidate at {RESULT}")


def chemistry_controls(roots):
    packs, reports = [], {}
    spec_path = Path("data/specs") / f"{SUBJECT_ID}.json"
    for root in (*roots, RESULT):
        assert load_json(root / FRAGMENT / "catalogue-fragment.json") == [SUBJECT]
        assert (root / spec_path).read_bytes() == (RESULT / spec_path).read_bytes()
        entries = load_json(root / FRAGMENT / "pack-index-fragment.json")["packs"]
        details = load_json(root / FRAGMENT / "report-index-fragment.json")["papers"]
        assert not details.keys() & reports.keys()
        reports.update(details)
        for entry in entries:
            filename = Path(entry["file"]).name
            for bucket in (Path("data/packs") / SLUG, Path("data/reports") / SLUG, Path("data") / f"{SLUG}-assets"):
                dest = CONTROLS / bucket / filename
                dest.parent.mkdir(parents=True, exist_ok=True)
                copyfile(root / bucket / filename, dest)
        packs.extend(entries)
    assert len(packs) == len(reports) == 6
    write_json(CONTROLS / FRAGMENT / "catalogue-fragment.json", [SUBJECT])
    write_json(CONTROLS / FRAGMENT / "pack-index-fragment.json", {"packs": packs})
    write_json(CONTROLS / FRAGMENT / "report-index-fragment.json", {"papers": reports})
    (CONTROLS / spec_path).parent.mkdir(parents=True, exist_ok=True)
    copyfile(RESULT / spec_path, CONTROLS / spec_path)
    print(f"Trilogy Physics and Chemistry browser controls at {CONTROLS}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, help="Exact earlier P1H partial-form overlay")
    parser.add_argument("--chemistry-controls", type=Path, nargs=3, metavar=("C1F", "C1H", "C2"))
    args = parser.parse_args()
    build(args.pilot)
    if args.chemistry_controls:
        chemistry_controls(args.chemistry_controls)
