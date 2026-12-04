"""Reconcile the June 2025 Trilogy source pilot and stage worker-owned fragments."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import re

import fitz

from tools.boards.aqa import science_layout
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack
from .layout import assessment_rows, printed_scheme_label, printed_spec_references, refine_questions, report_links, text_in
from .sources import CACHE, CATALOGUE, CODE, DISCIPLINES, FORMS, INVENTORY
from .spec import SUBJECT_ID, build_spec

SLUG = "aqatrilogy"
IMPORTS = INVENTORY.parent
TITLE = "Combined Science (Double Award)"
TIERS = {"F": "Foundation", "H": "Higher"}
# (figure in acknowledgements, figure in exact released paper, printed parent).
# AQA's P2H entry retained the Foundation figure number for the same credited photograph.
CREDITED = {
    "B1F": [(6, 6, "02")],
    "B1H": [(6, 6, "05"), (7, 7, "06")],
    "B2F": [(2, 2, "02"), (5, 5, "04")],
    "B2H": [(5, 5, "05")],
    "P2F": [(12, 12, "06")],
    "P2H": [(12, 1, "01")],
}
SUBJECT = {
    "subject_id": SUBJECT_ID, "level": "GCSE", "subject": TITLE, "board": "AQA",
    "spec_code": CODE, "sp_prefix": SUBJECT_ID, "id_stem": "AQA_8464",
    "spec_notes": "8464 Trilogy double award · Biology, Chemistry and Physics",
    "subject_family": "Combined Science", "subject_category": "STEM",
    "category_group": "stem", "sciences": list(DISCIPLINES.values()),
    "official_url": CATALOGUE, "practice_modes": ["timed_test", "individual"],
    "grade_scheme": "gcse_combined", "has_written_exam": True, "tiers": list(TIERS.values()),
    "tier_required": True, "extra_hard": False, "has_catalogue": True,
}


def load_json(path):
    return json.loads(path.read_text())


def uid(paper_id, label):
    return f"{paper_id}_Q{label.replace('.', '_')}"


def source_file(record):
    path = CACHE / record["file_name"]
    if sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(f"{path.name}: cached bytes differ from the verified official download")
    return path


def check_rights_register(inventory):
    path = CACHE / "acknowledgements.pdf"
    if sha256(path.read_bytes()).hexdigest() != inventory["copyright_acknowledgements"]["sha256"]:
        raise ValueError("Copyright acknowledgements differ from the verified booklet")
    with fitz.open(path) as pdf:
        text = "\n".join(page.get_text(sort=True) for page in pdf)
    section = re.search(r"\bGCSE\s+8464\b(.*?)(?=\bGCSE\s+\d{4}\b|\Z)", text, re.S)
    if not section:
        raise ValueError("AQA acknowledgement register does not identify Trilogy")
    found = re.findall(r"8464/([BCP])/([12][FH])\s+Fig\s+(\d+).*?(?=\n|$)"
                       r"((?:\n[ \t]+Fig[^\n]*)*)", section[1], re.I)
    known = defaultdict(list)
    for discipline, form, first, following in found:
        known[discipline + form].append(int(first))
        known[discipline + form].extend(int(num) for num in re.findall(r"Fig\s+(\d+)", following))
    expected = {form: [row[0] for row in entries] for form, entries in CREDITED.items()}
    if dict(known) != expected:
        raise ValueError(f"Recheck the official Trilogy copyright acknowledgements: {dict(known)}")


def reduce_holds(holds, units):
    for unit in units:
        unavailable = [label for label in unit["dependencies"] if label in holds]
        if unavailable:
            holds.setdefault(unit["label"], f"Requires held part(s) {', '.join(unavailable)}")
    return holds


def verify_regions(doc, units, form):
    holds = {}
    for _, actual, parent in CREDITED.get(form, []):
        group = [u for u in units if u["parent"] == parent]
        regions = [r for unit in group for r in unit["context_regions"] + unit["regions"]]
        if not re.search(rf"\bFigure\s+{actual}\b", text_in(doc, regions), re.I):
            raise ValueError(f"{form}/{parent}: credited figure {actual} did not match source regions")
        for unit in group:
            holds[unit["label"]] = f"Q{parent} context includes third-party Figure {actual}"
    for unit in units:
        if unit["removed"]:
            holds.setdefault(unit["label"], "AQA public question paper omits required stimulus")
    return holds


def reconcile(form, docs, leaves):
    question_path, scheme_path = (source_file(docs[kind]) for kind in ("question_paper", "mark_scheme"))
    parsed = science_layout.extract(question_path)
    units = parsed["units"]
    if parsed["issues"] or parsed["expected_marks"] != 70 or parsed["duration_minutes"] != 75 or sum(
            u["marks"] for u in units) != 70:
        raise ValueError(f"{form}: question tariffs do not match the official cap: {parsed['issues']}")
    with fitz.open(question_path) as qpdf, fitz.open(scheme_path) as mpdf:
        units = refine_questions(qpdf, units)
        holds = verify_regions(qpdf, units, form)
        schemes, issues = assessment_rows(mpdf, units)
        for issue in issues:
            holds.setdefault(issue.partition(":")[0], issue.partition(":")[2].strip())
        tagged = {}
        for item in units:
            label = item["label"]
            if label not in schemes:
                continue
            tags = printed_spec_references(mpdf, schemes[label]["regions"])
            unknown = [tag for tag in tags if tag not in leaves]
            if unknown or not tags:
                cause = f"Unmapped published specification reference(s): {', '.join(unknown)}" if unknown else "No printed specification reference detected"
                holds.setdefault(label, cause)
            else:
                tagged[label] = tags
    return units, schemes, tagged, reduce_holds(holds, units)


def paper_records(form, docs, units, schemes, tagged, holds, leaves):
    science, paper_number, tier_key = form
    science_name, tier = DISCIPLINES[science], TIERS[tier_key]
    official_code = f"{CODE}/{science}/{paper_number}{tier_key}"
    reference = {"subject_id": SUBJECT_ID, "board": "AQA", "level": "GCSE", "subject": TITLE,
                 "spec_code": CODE, "qualification_code": CODE, "year": 2025, "series": "June",
                 "science": science_name, "tier": tier, "calculator": True}
    qsrc, msrc = (docs[key] for key in ("question_paper", "mark_scheme"))
    paper_id = f"AQA_{CODE}_2025_JUNE_{form}"
    max_available = sum(u["marks"] for u in units if u["label"] not in holds)
    paper = {**reference, "paper_id": paper_id, "paper_type": "real_past_paper",
             "paper_code": form, "official_paper_code": official_code,
             "title": f"June 2025 · Trilogy {science_name} Paper {paper_number} ({tier})",
             "total_marks": 70, "duration_minutes": 75, "available_marks": max_available,
             "coverage_status": "complete" if max_available == 70 else "partial",
             "catalogue_verified": True, "official_source_url": qsrc["url"],
             "full_paper_pdf_url": qsrc["url"], "full_mark_scheme_pdf_url": msrc["url"],
             "question_source_sha256": qsrc["sha256"], "scheme_source_sha256": msrc["sha256"],
             "examiner_report_url": docs["examiner_report"]["url"]}
    insert = docs.get("insert")
    if insert:
        paper["data_sheet_url"] = insert["url"]
    source_group = defaultdict(list)
    all_units = {unit["label"]: unit for unit in units}
    held_parents = {unit["parent"] for unit in units if unit["label"] in holds}
    for unit in units:
        source_group[unit["parent"]].append(unit)

    assets = {}

    def crop(pdf, regions, name):
        if name not in assets:
            assets[name] = render(pdf, regions)
        return f"assets/{SLUG}/{paper_id}/{name}"

    prepared = []
    with fitz.open(source_file(qsrc)) as qpdf, fitz.open(source_file(msrc)) as mpdf:
        for unit in units:
            label, parent = unit["label"], unit["parent"]
            if label in holds:
                continue
            mark = schemes[label]
            question_url = f"{qsrc['url']}#page={unit['page']}"
            scheme_url = f"{msrc['url']}#page={mark['regions'][0]['page']}"
            context = {"full_question_pdf_url": question_url, "full_scheme_pdf_url": msrc["url"],
                       "official_scheme_required": True}
            name = f"Q{label.replace('.', '_')}"
            if insert:
                title = "Periodic table" if science == "C" else "Physics equations sheet"
                context["official_resources"] = [
                    {"kind": "data_sheet", "label": f"Open the AQA {title.lower()} for this paper (PDF)",
                     "url": insert["url"]}
                ]
            if unit["context_regions"]:
                key = sha256(json.dumps(unit["context_regions"]).encode()).hexdigest()[:16]
                context["stem_image_url"] = crop(qpdf, unit["context_regions"], f"CTX_{key}.webp")
            if parent not in held_parents:
                whole = science_layout.merge_regions([region for other in source_group[parent]
                                for region in other["context_regions"] + other["regions"]])
                context["full_question_image_url"] = crop(qpdf, whole, f"Q{parent}_full.webp")
            # Earlier assessed answers remain listed as dependencies. Shared text and figures
            # stay in the unscored context. The existing linked-parts engine scores each ID once.
            tags = tagged[label]
            primary = list(dict.fromkeys(leaves[tag]["id"] for tag in tags))
            first_title = leaves[tags[0]]["title"]
            prepared.append({**reference, "question_id": uid(paper_id, label), "paper_id": paper_id,
                "parent_question_id": uid(paper_id, parent), "question_number": str(int(parent)),
                "part_label": label, "scheme_question_number": printed_scheme_label(mpdf, mark["regions"], label),
                "scheme_scope": "part",
                "marks": unit["marks"], "source_type": "real_past_paper", "subject_category": "STEM",
                "component": form, "estimated_minutes": max(1, round(unit["marks"] * 75 / 70)),
                "difficulty": "easy" if unit["marks"] <= 2 else "medium" if unit["marks"] <= 4 else "hard",
                "extended_response": unit["marks"] >= 6, "preview_text": first_title,
                "primary_spec_points": primary, "crossover_spec_points": [], "include_in_custom_pool": True,
                "depends_on_question_ids": [uid(paper_id, linked) for linked in unit["dependencies"]
                                            if linked in all_units],
                "content": {"question_html": "", "mark_scheme_html": "",
                            "question_image_url": crop(qpdf, unit["regions"], f"{name}.webp"),
                            "mark_scheme_image_url": crop(mpdf, mark["regions"], f"{name}_scheme.webp")},
                "context": context,
                "provenance": {"review_status": "source_aligned", "qualification_code": CODE,
                    "original_parts": [label], "printed_tariffs": [unit["marks"]], "official_codes": tags,
                    "question_source_url": question_url, "scheme_source_url": scheme_url,
                    "question_source_sha256": qsrc["sha256"], "scheme_source_sha256": msrc["sha256"],
                    "extraction_version": "aqa-trilogy-june-2025-v1",
                    "part_scheme_check": "printed_label_and_tariff_reconciled",
                    "source_regions": unit["regions"], "scheme_regions": mark["regions"],
                    "context_regions": unit["context_regions"],
                    "difficulty_basis": "Printed tariff estimate",
                    "scheme_tariff_basis": mark.get("tariff_basis", "printed_award_column")}})
    paper["question_ids"] = [question["question_id"] for question in prepared]
    return paper, prepared, assets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--forms", nargs="+", choices=FORMS, default=FORMS)
    args = parser.parse_args()
    inventory = load_json(INVENTORY)
    check_rights_register(inventory)
    leaves = build_spec()
    packs, reports, coverage = [], {}, {}
    for form in args.forms:
        docs = inventory["papers"][form]
        units, schemes, tagged, holds = reconcile(form, docs, leaves)
        row = {"printed_parts": len(units), "official_cap": 70, "matched_scheme_parts": len(schemes),
               "candidate_parts": len(units) - len(holds), "held_parts": holds,
               "candidate_marks": sum(unit["marks"] for unit in units if unit["label"] not in holds)}
        coverage[form] = row
        print(form, row["candidate_parts"], "candidate parts,", row["candidate_marks"], "marks,",
              len(holds), "held", flush=True)
        if args.audit_only:
            print({key: val for key, val in holds.items() if "third-party" not in val})
            continue
        paper, questions, assets = paper_records(form, docs, units, schemes, tagged, holds, leaves)
        packs.append(write_pack(SLUG, paper, questions, assets))
        f = docs["examiner_report"]
        report = report_links(source_file(f), f, paper, [u for u in units if u["label"] not in holds])
        report_file = f"{SLUG}/{paper['paper_id']}.json"
        write_json(ROOT / "data" / "reports" / report_file, report)
        reports[paper["paper_id"]] = {"file": report_file, "sections": len(report["sections"]),
                                       "source_url": f["url"]}
        row["reported_candidate_parts"] = len(report["sections"])
    if not args.audit_only:
        write_json(IMPORTS / "catalogue-fragment.json", [SUBJECT])
        write_json(IMPORTS / "pack-index-fragment.json", {"packs": packs})
        write_json(IMPORTS / "report-index-fragment.json", {"papers": reports})
        write_json(IMPORTS / "june-2025-coverage.json", {"coverage": coverage,
                   "status": "local_source_aligned_pilot", "pending": "Independent crop and browser QA"})


if __name__ == "__main__":
    main()
