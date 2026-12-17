"""Build the isolated June 2025 AQA Biology 8461 pilot from pinned public sources.

Run python -m tools.aqagcsebio.build from the repository root. Only visually
reviewed question groups become practice records. All other groups remain in
the coverage record and the direct publisher paper links stay available.
"""
import argparse
from collections import defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.request import HTTPRedirectHandler, build_opener

import fitz

from tools.boards.aqa import science_layout as layout
from tools.boards.aqa import science_schemes as schemes
from tools.boards.aqa.science_build import check_identity
from tools.boards.aqa import response_areas
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack

from .foundation import ASSET_PATH, verify_foundation_asset

SLUG = "aqagcsebio"
STAGING = ROOT / "data/imports/aqa-biology-8461-june-2025-series-review"
SID = "AQA_GCSE_BIOL_8461"
COMPONENTS = ("1F", "1H", "2F", "2H")
OFFICIAL = "https://www.aqa.org.uk/subjects/biology/gcse/biology-8461"
SPEC_PDF = "https://cdn.sanity.io/files/p28bar15/green/510eb7c76df13be23292df4392de95eb32b0d30f.pdf"
HEADING = re.compile(r"^(4\.[1-8](?:\.\d+){0,2})\s+(.+)$")
TOPIC = re.compile(r"(?<![\d.])4\.[1-8](?:\.\d+){1,2}(?![\d.])")
REPORT_PART = re.compile(r"^(\d{2}\.\d+)(?:\s|$)")
REPORT_QUESTION = re.compile(r"^Question\s+(\d+)\s+\(", re.I)
RANGE = re.compile(r"(\d+)[–-](\d+)")
LEVEL = re.compile(r"^Level\s+(\d+)\s*:")
ACKNOWLEDGEMENTS = "https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_args):
        return None


def source_bytes(url, digest, *, cached=None, expected_size=None):
    raw = cached.read_bytes() if cached is not None and cached.is_file() else build_opener(
        NoRedirect
    ).open(url, timeout=35).read()
    if (not raw.startswith(b"%PDF-") or sha1(raw).hexdigest() != digest
            or expected_size is not None and len(raw) != expected_size):
        raise ValueError("Publisher PDF failed byte verification")
    return raw


def specification():
    raw = source_bytes(SPEC_PDF, Path(SPEC_PDF).stem)
    headings = {}
    with fitz.open(stream=raw, filetype="pdf") as spec:
        for page in list(spec)[14:75]:
            for row in layout.lines(page):
                if 41 < row.box.x0 < 45 and row.size >= 13 and (match := HEADING.fullmatch(row.text)):
                    headings[match[1]] = match[2], page.number + 1
    if {f"4.{i}" for i in range(1, 9)} - headings.keys():
        raise ValueError("Official specification topic outline is incomplete")
    leaves, topics = {}, []
    for code, (name, page) in headings.items():
        if code.count(".") == 1:
            topics.append({"id": f"{SID}_{code}", "code": code, "title": name, "kind": "topic", "points": []})
            continue
        if any(other.startswith(code + ".") for other in headings):
            continue
        section = int(code.split(".")[1])
        tiers = ("H",) if any("(HT only)" in title for prefix, (title, _) in headings.items()
                              if prefix == code or code.startswith(prefix + ".")) else ("F", "H")
        components = [f"8461/{1 if section < 5 else 2}{tier}" for tier in tiers]
        title = name.removesuffix(" (HT only)").removesuffix(" (biology only)")
        item = {
            "id": f"{SID}_{code}", "code": code, "title": title,
            "official_reference": {"code": code, "source_pages": [page], "component_codes": components},
        }
        if tiers == ("H",):
            item["tier"] = "Higher"
        leaves[code] = item
        topics[-1]["points"].append(item)
    return {
        "subject_id": SID, "specification_version": "AQA 8461 v1.0",
        "official_source_url": OFFICIAL + "/specification", "source_document_sha256": sha256(raw).hexdigest(),
        "order_status": "verified", "point_order": [item["id"] for item in leaves.values()],
        "sections": [{"id": SID + "_CONTENT", "title": "AQA GCSE Biology specification",
                      "topics": [topic for topic in topics if topic["points"]]}],
    }, leaves


def extended_row(doc, label, marks, continuation):
    """Keep a printed mark range, its descriptors and the complete indicative content."""
    matches = []
    for page in doc:
        rows = list(layout.lines(page, split_marking_labels=True))
        references = [row for row in rows if row.text == label and 55 < row.box.x0 < 80]
        if len(references) == 1:
            matches.append((page, rows, references[0]))
    if len(matches) != 1:
        raise ValueError(f"{label}: extended-response scheme label did not resolve uniquely")
    page, rows, ref = matches[0]
    table = schemes.horizontal_rules(page)
    y = schemes.center(ref)
    top, x0, x1 = next(rule for rule in reversed(table) if rule[0] < y)
    end = next(rule[0] for rule in table if rule[0] > y)
    body = [row for row in rows if top < schemes.center(row) < end]
    awards = [
        tuple(map(int, match.groups())) for row in body
        if 450 < row.box.x0 < 480 and (match := RANGE.fullmatch(row.text))
    ]
    levels = [int(match[1]) for row in body if 100 < row.box.x0 < 130 and (match := LEVEL.match(row.text))]
    bands = [(low, low + 1) for low in range(marks - 1, 0, -2)]
    if awards != bands or levels != list(range(len(bands), 0, -1)) or not any(
        row.text == "0" and 450 < row.box.x0 < 480 for row in body
    ):
        raise ValueError(f"{label}: extended-response level and tariff do not match")
    regions = [layout.source_region(doc, page.number, fitz.Rect(x0 - 1, top - 1, x1 + 1, end + 1))]
    guidance = any(row.text.casefold().startswith("indicative content") for row in body)
    if continuation:
        if guidance or continuation[0] != page.number + 2:
            raise ValueError(f"{label}: unexpected extended-response continuation")
        next_page, bounds = continuation
        area = fitz.Rect(bounds)
        if "indicative content" not in doc[next_page - 1].get_text(clip=area).casefold():
            raise ValueError(f"{label}: indicative-content continuation did not resolve")
        regions.append(layout.source_region(doc, next_page - 1, area))
    elif not guidance:
        raise ValueError(f"{label}: indicative content not found")
    return {"regions": regions, "marks": marks}


def printed_topics(doc, regions):
    codes = []
    for region in regions:
        page = doc[region["page"] - 1]
        _, top, _, bottom = region["bbox"]
        box = fitz.Rect(page.rect.width * .81, top * page.rect.height,
                        page.rect.width * .937, bottom * page.rect.height)
        codes.extend(TOPIC.findall(page.get_text(clip=box)))
    return list(dict.fromkeys(codes))


def report_links(raw, supplied, paper, units):
    known = {unit["label"] for unit in units}
    parents = {unit["parent"] for unit in units}
    matches = defaultdict(set)
    general = []
    with fitz.open(stream=raw, filetype="pdf") as doc:
        header = " ".join(" ".join(page.get_text().split()) for page in list(doc)[:3])
        if ("Report on the examination" not in header
                or paper["official_paper_code"] not in header or "June 2025" not in header):
            raise ValueError("Examiner report cover does not match this paper")
        for page in list(doc)[2:]:
            for row in layout.lines(page):
                if not (35 < row.box.x0 < 105 and 52 < row.box.y0 < page.rect.height - 47):
                    continue
                if row.text in {"General", "Overall Comment", "Overall comment"}:
                    general.append(page.number + 1)
                part = REPORT_PART.match(row.text)
                question = REPORT_QUESTION.match(row.text)
                if part and part[1] in known:
                    matches[part[1]].add(page.number + 1)
                elif question and question[1].zfill(2) in parents:
                    matches[question[1].zfill(2)].add(page.number + 1)
        sections = []
        for label, pages in sorted(matches.items(), key=lambda item: (int(item[0].partition(".")[0]), int(item[0].partition(".")[2] or "0"))):
            parent, _, part = label.partition(".")
            target = {"q": str(int(parent)), **({"part": label} if part else {})}
            sections.append({"id": f"q-{label}", "heading": f"Question {label}", "targets": [target],
                             "pages": sorted(pages), "paras": []})
        return {
            "format": "examiner-report-text-v1", "extractor_version": "aqa-8461-public-report-pages-v1",
            "paper_id": paper["paper_id"], "subject_id": SID, "source_url": supplied["url"],
            "source_sha256": supplied["sha256"], "source_pages": len(doc), "coverage_status": "page_only",
            "general": {"pages": sorted(set(general)), "paras": []}, "sections": sections,
        }


def part_id(pid, label):
    return f"{pid}_Q{label.replace('.', '_')}"


def source_regions(page_doc, unit, review):
    regions = unit["regions"]
    if bounds := review.get("question_bounds", {}).get(unit["label"]):
        regions = [layout.source_region(page_doc, page - 1, fitz.Rect(rect)) for page, rect in bounds]
    return regions


def qualification():
    return {
        "subject_id": SID, "level": "GCSE", "subject": "Biology (Triple / Separate Science)",
        "board": "AQA", "spec_code": "8461", "subject_category": "STEM", "category_group": "stem",
        "subject_family": "Biology (Triple / Separate Science)",
        "sp_prefix": SID, "id_stem": "AQA_8461", "official_url": OFFICIAL,
        "spec_notes": "Paper 1 covers specification topics 4.1–4.4. Paper 2 covers topics 4.5–4.7.",
        "practice_modes": ["timed_test", "individual"], "grade_scheme": "gcse", "has_written_exam": True,
        "tiers": ["Foundation", "Higher"], "tier_required": True, "has_catalogue": True,
    }


def build_component(component, source, review, subject, leaves, cache):
    pid = f"AQA_8461_2025_JUNE_{component}"
    qpaper, scheme, report = (source[k] for k in ("question_paper", "mark_scheme", "examiner_report"))
    paths = {}
    raw_report = source_bytes(report["url"], report["sha1"], expected_size=report["bytes"])
    for kind, document in (("question_paper", qpaper), ("mark_scheme", scheme)):
        path = cache / document["filename"]
        raw = source_bytes(document["url"], document["sha1"], cached=path, expected_size=document["bytes"])
        if sha256(raw).hexdigest() != document["sha256"]:
            raise ValueError(f"{component}: {kind} SHA-256 does not match reviewed revision")
        if not path.is_file():
            path.write_bytes(raw)
        paths[kind] = {"local_path": path}
    if sha256(raw_report).hexdigest() != report["sha256"]:
        raise ValueError(f"{component}: examiner report revision changed")
    check_identity({"component": component, "series": "June", "year": 2025}, paths,
                   {"spec_code": "8461", "subject": "Biology"})
    extracted = layout.extract(paths["question_paper"]["local_path"])
    units = extracted["units"]
    if (extracted["expected_marks"], extracted["duration_minutes"], sum(u["marks"] for u in units)) != (100, 105, 100):
        raise ValueError(f"{component}: paper caps or timing do not reconcile")
    if extracted["issues"] or any(unit["removed"] for unit in units):
        raise ValueError(f"{component}: this exact edition has unreviewed extraction errors or redactions")
    rows, errors = schemes.extract(paths["mark_scheme"]["local_path"], units)
    by_label = {unit["label"]: unit for unit in units}
    context_holds = review["third_party_questions"]
    staged_parents = set(review["reviewed_questions"])
    staged_parts = set(review.get("reviewed_parts", []))
    deferred = review.get("deferred_parts", {})
    if (staged_parts | deferred.keys()) - by_label.keys() or staged_parts & deferred.keys():
        raise ValueError(f"{component}: unrecognised or conflicting reviewed/deferred parts")
    if any(label.partition(".")[0] in context_holds for label in staged_parts):
        raise ValueError(f"{component}: reviewed part is in a credited group")
    scored_labels = {unit["label"] for unit in units
                     if unit["parent"] in staged_parents or unit["label"] in staged_parts}
    if scored_labels & deferred.keys():
        raise ValueError(f"{component}: deferred part cannot be scored")
    if staged_parents & context_holds.keys() or (staged_parents | context_holds.keys()) - {u["parent"] for u in units}:
        raise ValueError(f"{component}: question review has incorrect or restricted targets")
    tier = "Foundation" if component.endswith("F") else "Higher"
    common = {
        "subject_id": SID, "subject": subject["subject"], "level": "GCSE", "board": "AQA",
        "tier": tier, "qualification_code": "8461", "spec_code": "8461", "year": 2025, "series": "June",
    }
    paper = {**common, "paper_id": pid, "paper_code": component, "official_paper_code": f"8461/{component}",
             "paper_type": "real_past_paper", "title": f"June 2025 · AQA Biology Paper {component[0]} {tier}",
             "total_marks": 100, "duration_minutes": 105, "catalogue_verified": True,
             "official_source_url": qpaper["url"], "full_paper_pdf_url": qpaper["url"],
             "full_mark_scheme_pdf_url": scheme["url"], "examiner_report_url": report["url"],
             "question_source_sha256": qpaper["sha256"], "scheme_source_sha256": scheme["sha256"]}
    metadata, records, assets = [], [], {}

    def asset(doc, coords, name):
        if name not in assets:
            assets[name] = render(doc, coords)
        return f"assets/{SLUG}/{pid}/{name}"

    with fitz.open(paths["question_paper"]["local_path"]) as qdoc, fitz.open(paths["mark_scheme"]["local_path"]) as sdoc:
        for label in review.get("extended_responses", {}):
            unit = by_label[label]
            if label in rows or not any(error.startswith(label + ": scheme marks [0] ") for error in errors):
                raise ValueError(f"{component} {label}: range layout fallback no longer matches")
            rows[label] = extended_row(sdoc, label, unit["marks"], review["extended_responses"][label])
        for unit in units:
            label, parent, marks = unit["label"], unit["parent"], unit["marks"]
            refs = printed_topics(sdoc, rows[label]["regions"]) if label in rows else []
            dependencies = review.get("dependencies", {}).get(label, unit["dependencies"])
            metadata.append({
                "part": label, "marks": marks, "paperPage": unit["page"],
                "schemePages": sorted({r["page"] for r in rows[label]["regions"]}) if label in rows else [],
                "schemeVerified": label in rows and rows[label]["marks"] == marks,
                "specificationReferences": refs, "requiredPreviousParts": dependencies,
                "status": ("third_party_figure" if parent in context_holds
                           else "reviewed" if label in scored_labels else "content_review_hold" if label in deferred else "visual_review_pending"),
                **({"holdReason": deferred[label]} if label in deferred else {}),
            })
            if label not in scored_labels:
                continue
            if label not in rows or not refs or set(refs) - leaves.keys():
                raise ValueError(f"{component} {label}: official scheme or specification tags missing")
            if tier == "Foundation" and any(leaves[code].get("tier") == "Higher" for code in refs):
                raise ValueError(f"{component} {label}: Higher-only tag in a Foundation part")
            if not set(dependencies) <= {r["part_label"] for r in records if r["question_number"] == str(int(parent))}:
                raise ValueError(f"{component} {label}: required part is not a preceding eligible part")
            own = source_regions(qdoc, unit, review)
            context_review = review.get("context_bounds", {})
            shared = unit["context_regions"]
            if label in context_review:
                shared = [layout.source_region(qdoc, page - 1, fitz.Rect(box)) for page, box in context_review[label]]
            if {item["page"] for item in own + shared} & set(review.get("third_party_pages", [])):
                raise ValueError(f"{component} {label}: a crop includes a held copyright page")
            for page, lo, hi in review.get("restricted_question_regions", []):
                height = qdoc[page - 1].rect.height
                if any(region["page"] == page and region["bbox"][1] * height < hi
                       and region["bbox"][3] * height > lo for region in own + shared):
                    raise ValueError(f"{component} {label}: a crop overlaps a held content region")
            filename = "Q" + label.replace(".", "_")
            ctx = {"full_question_pdf_url": f"{qpaper['url']}#page={unit['page']}",
                   "full_scheme_pdf_url": scheme["url"], "official_scheme_required": True}
            if label in review.get("paper_measurement", []):
                ctx["official_resources"] = [{"kind": "question_pdf", "url": ctx["full_question_pdf_url"],
                    "label": "Open the original diagram and print at actual size before measuring (PDF)"}]
            if label in review.get("paper_plotting", []):
                ctx["official_resources"] = [{"kind": "question_pdf", "url": ctx["full_question_pdf_url"],
                    "label": "Open the original graph grid for plotting (PDF)"}]
            if shared:
                key = sha256(json.dumps(shared).encode()).hexdigest()[:16]
                ctx["stem_image_url"] = asset(qdoc, shared, f"CTX_{key}.webp")
            source_scheme = rows[label]["regions"]
            records.append({
                **common, "paper_id": pid, "question_id": part_id(pid, label),
                "parent_question_id": part_id(pid, parent), "question_number": str(int(parent)), "part_label": label,
                "component": component, "marks": marks, "estimated_minutes": max(1, round(marks * 1.05)),
                "difficulty": "easy" if marks < 3 else "medium" if marks < 5 else "hard",
                "extended_response": marks >= 6, "include_in_custom_pool": True, "source_type": "real_past_paper",
                "subject_category": "STEM", "primary_spec_points": [leaves[code]["id"] for code in refs],
                "crossover_spec_points": [], "preview_text": leaves[refs[0]]["title"], "scheme_scope": "part",
                "scheme_question_number": label, "depends_on_question_ids": [part_id(pid, dep) for dep in dependencies],
                "context": ctx, "content": {"question_html": "", "mark_scheme_html": "",
                    "question_image_url": asset(qdoc, own, f"{filename}.webp"),
                    "mark_scheme_image_url": asset(sdoc, source_scheme, f"{filename}_scheme.webp")},
                "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                    "qualification_code": "8461", "original_parts": [label], "printed_tariffs": [marks],
                    "question_source_url": ctx["full_question_pdf_url"],
                    "scheme_source_url": f"{scheme['url']}#page={source_scheme[0]['page']}",
                    "question_source_sha256": qpaper["sha256"], "scheme_source_sha256": scheme["sha256"],
                    "source_regions": own, "scheme_regions": source_scheme, "context_regions": shared,
                    "official_codes": refs, "part_scheme_check": "printed_label_and_tariff_reconciled",
                    "extraction_version": "aqa-8461-jun25-review-v1"},
            })
        response_areas.apply(pid, records, assets, qdoc)
    available = sum(r["marks"] for r in records)
    paper.update(question_ids=[r["question_id"] for r in records], available_marks=available,
                 resources_only=not records, coverage_status="complete" if available == 100 else "partial")
    coverage = {"paper": pid, "officialTotalMarks": 100, "scoredMarks": available, "parts": metadata,
                "thirdPartyQuestions": context_holds, "acknowledgementsUrl": ACKNOWLEDGEMENTS + "#page=33",
                "remainingSchemeIssues": [error for error in errors if error.split(":")[0] not in rows]}
    scored_units = [unit for unit in units if unit["label"] in scored_labels]
    report_metadata = report_links(raw_report, report, paper, scored_units)
    report_pages = {section["id"].removeprefix("q-"): section["pages"]
                    for section in report_metadata["sections"]}
    for item in metadata:
        if item["status"] != "reviewed":
            continue
        label = item["part"]
        parent = label.partition(".")[0]
        if label in report_pages:
            anchor = {"scope": "part", "label": label, "pages": report_pages[label]}
        elif parent in report_pages:
            anchor = {"scope": "whole_question", "label": parent, "pages": report_pages[parent]}
        else:
            anchor = {"scope": "paper", "pages": []}
        item["reportAnchor"] = anchor
    return paper, records, assets, coverage, report_metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="Official question and scheme PDF scratch cache")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    config_path = ROOT / "tools/aqagcsebiojune25/pilot.json"
    config = json.loads(config_path.read_text())
    subject = qualification()
    spec, leaves = specification()
    directory = STAGING / "data" / "imports" / SLUG
    packs, reports, resource_only_papers, coverages = [], {}, [], []
    for component in COMPONENTS:
        source = {row["kind"]: row for row in config["sources"] if row["component"] == component}
        paper, records, assets, coverage, report = build_component(
            component, source, config["forms"][component], subject, leaves, args.cache,
        )
        coverages.append(coverage)
        if records:
            if component == "1F":
                with TemporaryDirectory(prefix="aqa-8461-foundation-control-") as directory_name:
                    verified_root = Path(directory_name)
                    entry = write_pack(SLUG, paper, records, assets, repo=verified_root)
                    verify_foundation_asset(verified_root / ASSET_PATH)
                    relative_pack = Path("data/packs") / entry["file"]
                    write_json(STAGING / relative_pack, json.loads((verified_root / relative_pack).read_text()))
            else:
                entry = write_pack(SLUG, paper, records, assets, repo=STAGING)
            packs.append(entry)
            pid = paper["paper_id"]
            fragment = f"{SLUG}/{pid}.json"
            write_json(STAGING / "data" / "reports" / fragment, report)
            reports[pid] = {"file": fragment, "sections": len(report["sections"]), "source_url": report["source_url"]}
        else:
            resource_only_papers.append(paper)
        print(component, len(records), paper["available_marks"], "marks", len(coverage["remainingSchemeIssues"]), "unmatched schemes")
    write_json(STAGING / "data" / "specs" / f"{SID}.json", spec)
    write_json(STAGING / "data" / "papers" / f"{SID}.json", resource_only_papers)
    write_json(STAGING / "data" / "questions" / f"{SID}.json", [])
    write_json(directory / "catalogue-fragment.json", [subject])
    write_json(directory / "pack-index-fragment.json", {"packs": packs})
    write_json(directory / "report-index-fragment.json", {"papers": reports})
    write_json(directory / "coverage.json", {"sourceSeries": "2025-06", "papers": coverages})


if __name__ == "__main__":
    main()
