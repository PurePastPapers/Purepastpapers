"""Build AQA A-level History packs from the downloaded, publisher-verified catalogue.

Run using python -m tools.aqa_history.build SOURCE_ROOT/7042 SPEC.pdf.
Use --inspect to reconcile the full source archive before generating crops.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
import hashlib
import json
import math
from pathlib import Path
import re

import fitz

from tools.aqa_history.layout import question_regions, report_sections, scheme_regions
from tools.aqa_history.spec import OPTIONS, SUBJECT, catalogue, read_spec
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack

SLUG = "aqahist"
IMPORTS = Path("data/imports") / SLUG
SPEC_HASH = "5fb0075457e59d982a39cc82a1ce957454831cb4e7bf22e30a8556ad081032b0"
FILE = re.compile(r"^AQA-7042([12][A-T])-(?:W-)?(QP|MS|WRE|SQP|SMS)(?:-(JUN|NOV)(\d\d))?(?:[-.])", re.I)
SEASONS = {"JUN": "June", "NOV": "November"}
FORMAT = "aqa-7042-history-v1"
DATE = re.compile(r"(?<!\d)c?(\d{3,4})(?!\d)")
WORD = re.compile(r"[^\W\d_]{3,}", re.UNICODE)
STOP = frozenset(("using your understanding historical context assess how convincing arguments these three "
                  "extracts sources relation with reference value historian studying question extent what view "
                  "validity which there were was main reason reasons years period most this that than through "
                  "importance important significant during across from into their would have about before after").split())


def normalise(text):
    return "".join(char for char in text.casefold() if char.isalnum())


def open_source(root, resource):
    digest = resource["publisher_sha1"]
    name = resource["file_name"]
    variants = (root / digest / name, root / name)
    path = next((path for path in variants if path.is_file()), None)
    if path is None:
        raise ValueError(f"{name}: listed PDF missing from verified cache")
    raw = path.read_bytes()
    if len(raw) != resource["bytes"] or hashlib.sha1(raw).hexdigest() != digest:
        raise ValueError(f"{name}: publisher checksum or size mismatch")
    return fitz.open(stream=raw, filetype="pdf"), json_safe(resource, raw)


def json_safe(resource, raw):
    keep = ("file_name", "publisher_sha1", "bytes", "url", "title", "kind", "publication_date")
    return {**{key: resource.get(key) for key in keep}, "sha256": hashlib.sha256(raw).hexdigest()}


def source_groups(manifest):
    groups = defaultdict(lambda: defaultdict(list))
    for doc in manifest["records"]:
        match = FILE.match(doc["file_name"])
        if not match and re.match(r"^AQA-7042C-WRE-", doc["file_name"], re.I):
            continue
        if not match:
            raise ValueError(f'Unclassified AQA 7042 source {doc["file_name"]}')
        option, form, season, year = match.groups()
        option, form = option.upper(), form.upper()
        if option not in OPTIONS:
            raise ValueError(f"Unknown option {option}")
        if form in ("SQP", "SMS"):
            label = re.search(r"Sample set ([12])", doc["title"], re.I)
            if not label:
                raise ValueError(f'{doc["file_name"]}: no publisher specimen set label')
            key = (0, f"Sample set {label[1]}", option)
        else:
            key = (2000 + int(year), SEASONS[season.upper()], option)
        groups[key][doc["kind"]].append(doc)
    return groups


def words(text):
    return {word for word in WORD.findall(text.casefold()) if word not in STOP}


def years(text):
    return [int(value) for value in DATE.findall(text)]


def spec_scope(section, prompt):
    topics = section["topics"]
    prompt_years = years(prompt)
    route_dates = years(section["title"])
    dated = []
    if prompt_years and len(route_dates) > 1:
        ranges = [(topic, years(topic["title"])) for topic in topics]
        lower = max(min(route_dates), min(prompt_years))
        upper = min(max(route_dates), max(prompt_years))
        dated = [topic for topic, limits in ranges if limits and min(limits) <= upper and max(limits) >= lower]
    selected = dated or topics
    vocabulary = words(prompt)
    points = [(point, words(point["title"])) for topic in selected for point in topic["points"]]
    counts = Counter(token for _, tokens in points for token in tokens)
    scored = sorted(
        ((sum(math.log2(1 + len(points) / counts[token]) for token in vocabulary & tokens),
          len(vocabulary & tokens), point["id"]) for point, tokens in points),
        reverse=True,
    )
    best, hits, point_id = scored[0]
    if hits >= 3 and best > scored[1][0] * 1.45 and (not dated or len(dated) == 1):
        return [point_id], "provisional_bullet"
    if dated:
        return [topic["id"] for topic in dated], "chronological_topic"
    return [section["id"]], "option"


def printed_option(key):
    year, series, option = key
    return "1LR" if (year, series, option) == (2025, "June", "1L") else option


def identity(key):
    year, series, option = key
    return f"AQA_7042_{year}_{series.upper()}_{printed_option(key)}" if year else f"AQA_7042_SAMPLE_{series[-1]}_{option}"


def check_identity(doc, key, kind):
    year, series, option = key
    header = " ".join(page.get_text() for page in list(doc)[:3])
    option_pattern = re.escape(printed_option(key))
    if kind == "examiner_report" and option.startswith("1"):
        # AQA's report typesetting sometimes uses capital I for Component 1.
        option_pattern = "[1I]" + option[1]
    if not year:
        if not re.search(rf"(?:paper|component)\s*{option_pattern}", header, re.I):
            raise ValueError(f"Specimen front pages do not identify option {option}")
        return
    if not re.search(rf"7042\s*/\s*{option_pattern}\b", header, re.I):
        raise ValueError(f"PDF front pages do not identify 7042/{option}")
    # Autumn 2020 and 2021 sat the papers prepared for the cancelled June exams.
    session = r"(?:Nov(?:ember)?|Jun(?:e)?|Oct(?:ober)?)" if series == "November" else r"Jun(?:e)?"
    signed = re.search(rf"{session}\s*(?:{year}|{year % 100})(?!\d)", header, re.I)
    question_date = kind == "question_paper" and re.search(rf"\b(?:May|June|September|October|November)\s+{year}\b", header, re.I)
    report_date = kind == "examiner_report" and re.search(rf"Published:\s*(?:Summer|August)\s+{year}\b", header, re.I)
    if not (signed or question_date or report_date):
        raise ValueError(f"PDF front pages do not identify {series} {year}")


def build_job(job):
    key, documents, sources, repo, section, inspect, feedback_only = job
    year, series, option = key
    pid = identity(key)
    base = {"paper_id": pid, "year": year or None, "series": series, "option": option,
            "publisher_documents": dict(documents)}
    try:
        qps, mss = documents.get("question_paper", []), documents.get("mark_scheme", [])
        if len(qps) != 1 or len(mss) != 1:
            raise ValueError("Expected one publisher-listed paper and one paired scheme")
        question_doc, qpr = open_source(sources, qps[0])
        scheme_doc, msr = open_source(sources, mss[0])
        with question_doc as qp, scheme_doc as ms:
            check_identity(qp, key, "question_paper")
            check_identity(ms, key, "mark_scheme")
            units = question_regions(qp, missing_printed_tariff=key == (0, "Sample set 2", "2P"))
            ao = "AO3" if option in OPTIONS[:11] else "AO2"
            schemes = scheme_regions(ms, ao)
            records, assets, excluded = [], {}, []
            for unit, scheme in zip(units, schemes):
                number, marks = unit["number"], unit["marks"]
                if not scheme["prompt"] or SequenceMatcher(None, normalise(unit["prompt"]), normalise(scheme["prompt"]), autojunk=False).ratio() < .71:
                    raise ValueError(f"Question {number:02} paper and scheme prompts do not match")
                if not unit["tariff_printed"] and marks not in scheme["tariffs"]:
                    raise ValueError(f"Question {number:02} tariff is absent from both paper and scheme")
                if unit["withheld"]:
                    excluded.append({"question_number": f"{number:02}", "marks": marks,
                                     "missing_stimulus": unit["withheld"],
                                     "reason": "AQA identifies third-party material withheld in the published edition."})
                    continue
                label = f"Q{number:02}"
                parent = f"{pid}_{label}"
                tags, tag_scope = spec_scope(section, unit["prompt"])
                context = {"full_question_pdf_url": f'{qpr["url"]}#page={unit["regions"][0]["page"]}'}
                prefix = f"assets/{SLUG}/{pid}/"
                if unit["stimulus"]:
                    context["stem_image_url"] = prefix + f"{label}_stimulus.webp"
                regions = scheme["levels"] + scheme["indicative"]
                records.append({
                    "question_id": f"{parent}_U01", "parent_question_id": parent, "paper_id": pid,
                    "subject_id": SUBJECT, "source_type": "real_past_paper", "is_sample": False,
                    "is_official_sample": not year, "board": "AQA", "level": "A-Level", "is_as": False,
                    "subject": "History", "subject_category": "Humanities (Essay)", "spec_code": "7042",
                    "qualification_code": "7042", "component": option, "module_id": option, "option": option,
                    "year": year or None, "series": series, "question_number": f"{number:02}", "marks": marks,
                    "section": "Section A" if number == 1 else "Section B", "assessment_objective": ao if number == 1 else "AO1",
                    "estimated_minutes": 60 if number == 1 else 45, "difficulty": "hard" if number == 1 else "medium",
                    "primary_spec_points": tags, "crossover_spec_points": [], "include_in_custom_pool": True,
                    "preview_text": unit["prompt"], "context": context,
                    "content": {"question_image_url": prefix + f"{label}_prompt.webp",
                                "mark_scheme_image_url": prefix + f"{label}_scheme.webp"},
                    "scheme_scope": "full_question", "scheme_question_number": f"{number:02}",
                    "scheme_pdf_pages": {"grid": scheme["levels"][0]["page"], "indicative": scheme["indicative"][0]["page"],
                                         "end": scheme["indicative"][-1]["page"]},
                    "provenance": {
                        "question_source_url": qpr["url"], "scheme_source_url": msr["url"],
                        "question_source_sha256": qpr["sha256"], "scheme_source_sha256": msr["sha256"],
                        "original_tariff_indices": [0] if unit["tariff_printed"] else [],
                        "tariff_source": "question_paper" if unit["tariff_printed"] else "mark_scheme",
                        "source_regions": unit["regions"],
                        "stimulus_regions": unit["stimulus"], "scheme_regions": regions,
                        "scheme_levels_regions": scheme["levels"], "scheme_indicative_regions": scheme["indicative"],
                        "assessment_identity_status": "publisher_verified",
                        "tag_scope": tag_scope, "review_status": "automated_source_checks",
                        "difficulty_basis": "Comparison and evaluation of three historical stimuli" if number == 1
                        else "Extended historical argument and judgement requiring specific supporting evidence",
                    },
                })
                if not (inspect or feedback_only):
                    assets[f"{label}_prompt.webp"] = render(qp, unit["regions"], scale=1.5)
                    assets[f"{label}_scheme.webp"] = render(ms, regions, scale=1.35)
                    if unit["stimulus"]:
                        assets[f"{label}_stimulus.webp"] = render(qp, unit["stimulus"], scale=1.5)
        reports = documents.get("examiner_report", [])
        report, report_doc, report_error = None, None, None
        if len(reports) == 1:
            try:
                document, report_doc = open_source(sources, reports[0])
                with document:
                    check_identity(document, key, "examiner_report")
                    headings = report_sections(document, {int(record["question_number"]) for record in records})
                    report = {
                        "format": "examiner-report-text-v1", "extractor_version": FORMAT,
                        "paper_id": pid, "subject_id": SUBJECT, "source_url": report_doc["url"],
                        "source_sha256": report_doc["sha256"], "source_pages": len(document),
                        "review_status": "unreviewed", "coverage_status": "page_only" if headings else "pdf_only",
                        "general": {"pages": [], "paras": []}, "sections": headings,
                    }
            except ValueError as exc:
                report_error = str(exc)
        elif reports:
            report_error = "Multiple publisher reports require edition matching"
        if len(records) + len(excluded) != 4:
            raise ValueError("Expected four original units, including any withheld materials")
        ids = [record["question_id"] for record in records]
        essays = [record["question_id"] for record in records if record["section"] == "Section B"]
        removed = sum(unit["marks"] for unit in excluded)
        paper = {
            "paper_id": pid, "subject_id": SUBJECT, "board": "AQA", "level": "A-Level", "subject": "History",
            "spec_code": "7042", "qualification_code": "7042", "is_as": False, "paper_type": "real_past_paper",
            "paper_code": printed_option(key), "official_paper_code": f"7042/{printed_option(key)}", "module_ids": [option],
            "year": year or None, "series": series, "is_official_sample": not year,
            "title": f"{f'{series} {year}' if year else f'Official {series.lower()}'} · {option} {section['title']}",
            "total_marks": 80, "duration_minutes": 150, "full_paper_pdf_url": qpr["url"],
            "full_mark_scheme_pdf_url": msr["url"], "official_source_url": qpr["url"],
            "choice_groups": [essays], "choice_choose": [2],
            "choice_note": "Answer Question 01 in Section A (30 marks) and two of Questions 02–04 in Section B (25 marks each).",
            "question_ids": ids,
        }
        if report_doc:
            paper["examiner_report_url"] = report_doc["url"]
        if excluded:
            paper.update(coverage_status="partial", available_marks=80 - removed, excluded_questions=excluded,
                         practice_coverage_note="The public AQA edition omits required stimulus for Question 01. The three Section B essays are available.")
        if not inspect:
            if not feedback_only:
                write_pack(SLUG, paper, records, assets, repo=repo)
            elif not (repo / "data/packs" / SLUG / f"{pid}.json").is_file():
                raise ValueError("Feedback build requires an existing paper pack")
            if report:
                write_json(repo / "data/reports" / SLUG / f"{pid}.json", report)
        return {**base, "status": "verified", "question_paper": qpr, "mark_scheme": msr, "examiner_report": report_doc,
                "report_error": report_error, "question_count": len(records), "original_question_count": 4,
                "available_marks": 80 - removed, "excluded_questions": excluded,
                "mapped_feedback": [s["targets"][0]["q"] for s in report["sections"]] if report else [],
                "tag_counts": dict(Counter(record["provenance"]["tag_scope"] for record in records))}
    except (ValueError, RuntimeError, IndexError) as exc:
        return {**base, "status": "needs_review", "reason": str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--feedback-only", action="store_true")
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    spec = read_spec(args.spec)
    if spec["source_sha256"] != SPEC_HASH:
        raise ValueError("Specification revision changed; check official heading and route structure")
    manifest = json.loads((args.sources / "manifest.json").read_text())
    if manifest["spec_code"] != "7042":
        raise ValueError("Expected the official AQA 7042 assessment catalogue")
    sections = {sec["code"]: sec for sec in spec["sections"]}
    groups = source_groups(manifest)
    jobs = [(key, dict(docs), args.sources, args.repo, sections[key[2]], args.inspect, args.feedback_only)
            for key, docs in sorted(groups.items()) if not args.only or identity(key) in args.only]
    if not jobs:
        raise ValueError("No assessment records selected")
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(build_job, jobs))
    accepted = [item for item in results if item["status"] == "verified"]
    print(f"{len(accepted)}/{len(results)} booklets checked; "
          f"{sum(item['question_count'] for item in accepted)} units; "
          f"{sum(len(item['mapped_feedback']) for item in accepted)} scoped feedback links")
    for item in (item for item in results if item["status"] != "verified"):
        print(item["paper_id"], item["reason"])
    if args.inspect or args.only:
        return
    root = args.repo
    write_json(root / "data/specs" / f"{SUBJECT}.json", spec)
    for dir_name in ("papers", "questions"):
        write_json(root / "data" / dir_name / f"{SUBJECT}.json", [])
    write_json(root / IMPORTS / "subject-registry-fragment.json", catalogue(spec))
    write_json(root / IMPORTS / "pack-index-fragment.json", {"packs": [
        {"file": f'{SLUG}/{item["paper_id"]}.json', "subject_id": SUBJECT} for item in accepted
    ]})
    write_json(root / IMPORTS / "report-index-fragment.json", {"papers": {
        item["paper_id"]: {"file": f'{SLUG}/{item["paper_id"]}.json', "source_url": item["examiner_report"]["url"]}
        for item in accepted if item["examiner_report"] and not item["report_error"]
    }})
    write_json(root / IMPORTS / "assessment-inventory.json", {
        "spec_code": "7042", "source_years": sorted({item["year"] for item in results if item["year"]}),
        "assessment_urls": manifest["pages"], "papers": results,
        "non_exam_assessment": {"code": "7042/C", "title": "Historical Investigation", "marks": 40,
                                "qualification_weight_percent": 20, "written_exam": False,
                                "publisher_resources": [doc for doc in manifest["records"]
                                                        if doc["file_name"].upper().startswith("AQA-7042C-")]},
    })


if __name__ == "__main__":
    main()
