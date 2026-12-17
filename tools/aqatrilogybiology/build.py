"""Build the isolated June 2025 Trilogy Biology review from pinned standard PDFs."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha1, sha256
from pathlib import Path
import json
import re

import fitz

from tools.boards.aqa import science_layout as science
from tools.boards.aqa import response_areas
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack

from . import layout

SLUG = "aqatrilogy"
SUBJECT_ID = "AQA_GCSE_COMBSCI_8464"
STAGING = ROOT / "data/imports/aqa-trilogy-8464-june-2025-biology"
CONFIG = Path(__file__).with_name("sources.json")
COMPONENTS = ("B1F", "B1H", "B2F", "B2H")
REPORT_PART = re.compile(r"^(\d{2}\.\d{1,2})(?:\s|$)")
REPORT_GROUP = re.compile(r"^Question\s+(\d+)\s*\(", re.I)


def read(path):
    return json.loads(path.read_bytes())


def source(cache, record, component, kind):
    path = cache / record["file_name"]
    blob = path.read_bytes()
    suffix = {"question_paper": "QP", "mark_scheme": "MS", "examiner_report": "WRE"}[kind]
    if (path.name != f"AQA-8464{component}-{suffix}-JUN25.PDF"
            or len(blob) != record["bytes"] or sha256(blob).hexdigest() != record["sha256"]
            or sha1(blob).hexdigest() != record["publisher_sha1"]
            or Path(record["url"]).stem != record["publisher_sha1"]):
        raise ValueError(f"{component} {kind}: source edition failed verification")
    with fitz.open(path) as pdf:
        cover = " ".join(pdf[0].get_text().split())
    if (f"8464/B/{component[1:]}" not in cover or "TRILOGY" not in cover.upper()
            or (kind != "examiner_report" and not re.search(r"June 2025|Jun25", cover, re.I))
            or (kind == "examiner_report" and not re.search(r"report on the exam", cover, re.I))):
        raise ValueError(f"{component} {kind}: unexpected official cover")
    return path


def check_credits(cache, config):
    book = cache / "acknowledgements.pdf"
    credit = config["copyright_acknowledgements"]
    if sha256(book.read_bytes()).hexdigest() != credit["sha256"]:
        raise ValueError("Official June 2025 copyright register digest changed")
    with fitz.open(book) as doc:
        text = doc[credit["page"] - 1].get_text(sort=True)
    section = text.partition("GCSE 8464")[2].partition("8464/P/")[0]
    actual = {}
    for line in section.splitlines():
        if header := re.search(r"8464/B/([12][FH])", line):
            current = actual.setdefault("B" + header[1], [])
        if figure := re.search(r"\bFig\s+(\d+)\b", line):
            current.append(int(figure[1]))
    expected = {k: [fig for fig, _ in form["credits"].values()] for k, form in config["forms"].items()}
    if actual != expected:
        raise ValueError(f"AQA credits changed: {actual}")


def crop_regions(doc, ranges):
    return [science.source_region(doc, page - 1, fitz.Rect(41.72, lo, 537.56, hi))
            for page, lo, hi in ranges]


def report_metadata(path, record, paper_id, units):
    active = {unit["label"] for unit in units}
    parents = {unit["parent"] for unit in units}
    sections, general = defaultdict(set), []
    with fitz.open(path) as doc:
        for p in list(doc)[3:]:
            for line in science.lines(p):
                if not (54 < line.box.x0 < 60 and 50 < line.box.y0 < p.rect.height - 45):
                    continue
                if line.text in {"General", "General comments"}:
                    general.append(p.number + 1)
                if (match := REPORT_PART.match(line.text)) and match[1] in active:
                    sections[match[1]].add(p.number + 1)
                elif (match := REPORT_GROUP.match(line.text)) and match[1].zfill(2) in parents:
                    sections[match[1].zfill(2)].add(p.number + 1)
        count = len(doc)
    targets = []
    for label, pages in sorted(sections.items()):
        parent, _, part = label.partition(".")
        targets.append({"id": f"q-{label}", "heading": f"Question {label}", "pages": sorted(pages),
                        "targets": [{"q": str(int(parent)), **({"part": label} if part else {})}], "paras": []})
    return {"format": "examiner-report-text-v1", "extractor_version": "aqa-8464-biology-report-pages-v1",
            "paper_id": paper_id, "subject_id": SUBJECT_ID, "source_url": record["url"],
            "source_sha256": record["sha256"], "source_pages": count, "coverage_status": "page_only",
            "general": {"pages": sorted(set(general)), "paras": []}, "sections": targets}, sections


def build_form(component, manifest, review, points, cache):
    sources = {kind: source(cache, value, component, kind) for kind, value in manifest.items()}
    qsrc, msrc, rsrc = (manifest[k] for k in ("question_paper", "mark_scheme", "examiner_report"))
    pid = f"AQA_8464_2025_JUNE_{component}"
    tier = "Foundation" if component.endswith("F") else "Higher"
    reference = f"8464/B/{component[1:]}"
    common = {"paper_id": pid, "subject_id": SUBJECT_ID, "subject": "Combined Science (Double Award)",
              "board": "AQA", "level": "GCSE", "spec_code": "8464", "qualification_code": "8464",
              "year": 2025, "series": "June", "tier": tier, "science": "Biology", "calculator": True}
    pdoc, mdoc = (sources[k] for k in ("question_paper", "mark_scheme"))
    parsed = science.extract(pdoc)
    units = parsed["units"]
    if (parsed["expected_marks"], parsed["duration_minutes"], sum(u["marks"] for u in units)) != (70, 75, 70) or parsed["issues"]:
        raise ValueError(f"{component}: source paper cap and units do not reconcile")
    questions, assets, parts = [], {}, []
    held = review["credits"]
    content_holds = review.get("content_holds", {})
    selected = set(review["groups"])
    if selected & held.keys() or selected - {u["parent"] for u in units}:
        raise ValueError(f"{component}: unknown or credited group selected")
    scored = [u for u in units if u["parent"] in selected and u["label"] not in content_holds and not u["removed"]]
    report, report_anchors = report_metadata(sources["examiner_report"], rsrc, pid, scored)

    def add_crop(doc, ranges, name):
        if name not in assets:
            assets[name] = render(doc, ranges)
        return f"assets/{SLUG}/{pid}/{name}"

    with fitz.open(pdoc) as qp, fitz.open(mdoc) as ms:
        units = layout.refine_questions(qp, units)
        scheme, issues = layout.assessment_rows(ms, units)
        if issues or len(scheme) != len(units):
            raise ValueError(f"{component}: scheme mismatches {issues}")
        for parent, (figure, page) in held.items():
            if not re.search(rf"^Figure {figure}\s*$", qp[page - 1].get_text(), re.M):
                raise ValueError(f"{component} {parent}: credited caption did not resolve")
        for u in units:
            label, parent, marks = u["label"], u["parent"], u["marks"]
            row = scheme[label]
            refs = layout.printed_spec_references(ms, row["regions"])
            dependencies = review.get("dependency_overrides", {}).get(label, u["dependencies"])
            status = ("copyright_hold" if parent in held else "content_hold" if label in content_holds
                      else "publisher_omission" if u["removed"] else "reviewed" if parent in selected else "visual_review_pending")
            metadata = {"part": label, "marks": marks, "paperPage": u["page"], "schemePages": [r["page"] for r in row["regions"]],
                        "specificationReferences": refs, "dependsOn": dependencies, "status": status}
            parts.append(metadata)
            if status != "reviewed":
                if label in content_holds:
                    metadata["holdReason"] = content_holds[label]
                continue
            if marks != row["marks"] or not refs or set(refs) - points.keys():
                raise ValueError(f"{component} {label}: scheme cap or tags are unchecked")
            if not set(dependencies) <= {q["part_label"] for q in questions}:
                raise ValueError(f"{component} {label}: linked scored part is unavailable")
            own = u["regions"]
            shared = u["context_regions"]
            if label in review.get("question_bounds", {}):
                own = crop_regions(qp, review["question_bounds"][label])
            if label in review.get("context_bounds", {}):
                shared = crop_regions(qp, review["context_bounds"][label])
            if {r["page"] for r in own + shared} & set(review["blocked_pages"]):
                raise ValueError(f"{component} {label}: source crop overlaps a credited group")
            for page, lower, upper in review.get("restricted_question_regions", []):
                if any(r["page"] == page and layout.rectangle(qp[page - 1], r).y0 < upper
                       and layout.rectangle(qp[page - 1], r).y1 > lower for r in own + shared):
                    raise ValueError(f"{component} {label}: source crop overlaps held content")
            qurl = f"{qsrc['url']}#page={u['page']}"
            murl = f"{msrc['url']}#page={row['regions'][0]['page']}"
            context = {"full_question_pdf_url": qurl, "full_scheme_pdf_url": msrc["url"], "official_scheme_required": True}
            if label in review.get("plot_on_paper", []):
                context["official_resources"] = [{"kind": "question_pdf", "url": qurl,
                                                   "label": "Open the original graph grid for plotting (PDF)"}]
            if shared:
                key = sha256(json.dumps(shared).encode()).hexdigest()[:16]
                context["stem_image_url"] = add_crop(qp, shared, f"CTX_{key}.webp")
            prefix = "Q" + label.replace(".", "_")
            questions.append({**common, "question_id": f"{pid}_{prefix}", "parent_question_id": f"{pid}_Q{parent}",
                              "question_number": str(int(parent)), "part_label": label,
                              "scheme_question_number": layout.printed_scheme_label(ms, row["regions"], label), "scheme_scope": "part",
                              "component": component, "marks": marks, "source_type": "real_past_paper", "subject_category": "STEM",
                              "estimated_minutes": max(1, round(marks * 75 / 70)), "difficulty": "easy" if marks <= 2 else "medium" if marks <= 4 else "hard",
                              "extended_response": marks >= 6, "preview_text": points[refs[0]]["title"], "include_in_custom_pool": True,
                              "primary_spec_points": list(dict.fromkeys(points[ref]["id"] for ref in refs)), "crossover_spec_points": [],
                              "depends_on_question_ids": [f"{pid}_Q{earlier.replace('.', '_')}" for earlier in dependencies],
                              "context": context, "content": {"question_html": "", "mark_scheme_html": "",
                                  "question_image_url": add_crop(qp, own, f"{prefix}.webp"),
                                  "mark_scheme_image_url": add_crop(ms, row["regions"], f"{prefix}_scheme.webp")},
                              "provenance": {"review_status": "model_reviewed", "reviewer_type": "model", "qualification_code": "8464",
                                  "original_parts": [label], "printed_tariffs": [marks], "official_codes": refs,
                                  "question_source_url": qurl, "scheme_source_url": murl, "question_source_sha256": qsrc["sha256"],
                                  "scheme_source_sha256": msrc["sha256"], "extraction_version": "aqa-trilogy-jun25-biology-review-v1",
                                  "part_scheme_check": "printed_label_and_tariff_reconciled",
                                  "source_regions": own, "scheme_regions": row["regions"], "context_regions": shared,
                                  "scheme_tariff_basis": row.get("tariff_basis", "printed_award_column")}})
            scope, heading = ("part", label) if label in report_anchors else (("whole_question", parent) if parent in report_anchors else ("paper", None))
            metadata["reportAnchor"] = {"scope": scope, "heading": heading, "pages": sorted(report_anchors.get(heading, []))}
        response_areas.apply(pid, questions, assets, qp)
    available = sum(q["marks"] for q in questions)
    paper = {**common, "paper_type": "real_past_paper", "paper_code": component, "official_paper_code": reference,
             "title": f"June 2025 · Trilogy Biology Paper {component[1]} ({tier})", "total_marks": 70, "duration_minutes": 75,
             "available_marks": available, "coverage_status": "complete" if available == 70 else "partial", "catalogue_verified": True,
             "official_source_url": qsrc["url"], "full_paper_pdf_url": qsrc["url"], "full_mark_scheme_pdf_url": msrc["url"],
             "examiner_report_url": rsrc["url"], "question_source_sha256": qsrc["sha256"], "scheme_source_sha256": msrc["sha256"],
             "question_ids": [q["question_id"] for q in questions]}
    summary = {"paper": pid, "officialMarks": 70, "availableMarks": available,
               "creditedGroups": held, "parts": parts}
    return paper, questions, assets, report, summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    args = parser.parse_args()
    config = read(CONFIG)
    check_credits(args.cache, config)
    spec_path = STAGING / "data/specs" / f"{SUBJECT_ID}.json"
    if sha256(spec_path.read_bytes()).hexdigest() != config["specification_sha256"]:
        raise ValueError("Shared Trilogy specification changed from the reviewed control")
    points = {point["code"]: point for section in read(spec_path)["sections"] for topic in section["topics"]
              for point in topic["points"]}
    points.update({f"RPA{code.rsplit('.', 1)[-1]}": value for code, value in points.items() if code.startswith("10.2.")})
    packs, reports, coverages = [], {}, []
    for component in COMPONENTS:
        paper, questions, assets, report, coverage = build_form(component, config["papers"][component],
                                                                config["forms"][component], points, args.cache)
        pack = write_pack(SLUG, paper, questions, assets, repo=STAGING)
        write_json(STAGING / "data/reports" / pack["file"], report)
        packs.append(pack)
        reports[paper["paper_id"]] = {"file": pack["file"], "sections": len(report["sections"]), "source_url": report["source_url"]}
        coverages.append(coverage)
        print(component, len(questions), paper["available_marks"], "marks", len(assets), "crops")
    fragment = STAGING / "data/imports" / SLUG
    write_json(fragment / "pack-index-fragment.json", {"packs": packs})
    write_json(fragment / "report-index-fragment.json", {"papers": reports})
    write_json(fragment / "biology-coverage.json", {"series": "June 2025", "copyrightAcknowledgements": config["copyright_acknowledgements"], "papers": coverages})


if __name__ == "__main__":
    main()
