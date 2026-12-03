"""Build OCR Sociology packs, choice groups and official feedback page references."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import re
from pathlib import Path

import pypdfium2 as pdfium

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr.science import render
from tools.boards.ocr.science_reports import report_data
from tools.ocrhum.layout import choice_count, locate, marks_for_sitting
from tools.ocrhum.schemes import locate_schemes
from tools.ocrhum.sources import CHECKED_AT, CONFIG, read_json, sha256

TOPICS = Path(__file__).with_name("sociology-topics.json")


def spec_for(code, cfg, source, topics):
    point_ids, sections, options = {}, {}, {}
    for component, scope, topic_title, entries in topics:
        if code == "H583":
            if scope == "B3" and component == "03":
                entries = [entry for entry in entries if entry[0] != "religion_secularisation"]
            if scope == "B1" and component == "03":
                entries = [entry for entry in entries if entry[0] != "crime_policy"]
            if component == "01" and scope == "B1":
                entries = [(key, "How are family life and relationships changing?" if key == "family_diversity" else title)
                           for key, title in entries]
        sid = cfg["id"]
        prefix = f"OCR_{code}_{component}_{scope}"
        section = sections.setdefault(component, {"id": f"OCR_{code}_{component}", "code": component,
                                                   "title": cfg["components"][int(component) - 1][0], "topics": []})
        points = []
        for number, (key, title) in enumerate(entries, 1):
            reference = f'{component} {scope} · {number}'
            pid = f'{prefix}_{key.upper()}'
            point_ids[key] = pid
            points.append({"id": pid, "code": reference, "title": title, "kind": "specification"})
        topic = {"id": prefix, "code": scope, "title": topic_title, "points": points}
        if len(scope) == 2:
            topic["kind"] = "option"
            options[(component, int(scope[-1]))] = topic_title
        section["topics"].append(topic)
    spec = {"subject_id": sid, "title": f'OCR A level Sociology ({code})',
            "source_url": source["url"], "source_sha256": source["sha256"],
            "specification_version": source["version"], "sections": list(sections.values()),
            "point_order": [point["id"] for section in sections.values() for topic in section["topics"]
                            for point in topic["points"]]}
    return spec, point_ids, options


def source_letters(prompt, available):
    if re.search(r"\bsources?\(s\)|\bsources?\s+A\s+and\s+B\b|\bSource A, Source B or both\b", prompt, re.I):
        return sorted(available)
    return sorted({name.upper() for name in re.findall(r"\bSource ([A-C])\b", prompt, re.I)})


def make_paper(source, paper, cfg, cache, tags, points, option_titles, output):
    pid = source["paper_id"]
    code, component = paper["qualification_code"], paper["paper_code"]
    docs = source["documents"]
    paths = {kind: cache / doc["file_name"] for kind, doc in docs.items() if doc.get("sha256")}
    for kind, path in paths.items():
        if sha256(path) != docs[kind]["sha256"]:
            raise ValueError(f'{pid}: {kind} differs from the source ledger')
    qp, ms = paths["question_paper"], paths["mark_scheme"]
    layout = locate(qp, source)
    units = layout["units"]
    choose = choice_count(code, component)
    if layout["unresolved"] or len(tags) != len(units) or marks_for_sitting(units, choose) != paper["total_marks"]:
        raise ValueError(f"{pid}: printed questions, tags and option totals disagree")
    scheme = locate_schemes(ms, source, units)
    assets, records = {}, []
    option_ids = defaultdict(list)
    prefix = f'assets/{cfg["slug"]}/{pid}/'
    with ExitStack() as stack:
        prompt_pdf = stack.enter_context(pdfium.PdfDocument(qp))
        scheme_pdf = stack.enter_context(pdfium.PdfDocument(ms))

        def image(name, pdf, regions):
            name += ".webp"
            if name not in assets:
                assets[name] = render(pdf, regions)
            return prefix + name

        context_sources = layout["gaps"].get("1", {}).get("sources", {})
        for unit, tag in zip(units, tags, strict=True):
            q = unit["label"]
            if not q.isdecimal():
                raise ValueError(f"{pid}: unexpected multipart Sociology question {q}")
            qid = f'{pid}_Q{int(q):02}'
            evidence = scheme[q]
            option = unit["option"]
            if option:
                option_ids[option].append(qid)
            context, context_regions = {}, {}
            if code == "H580":
                for letter in source_letters(unit["text"], context_sources):
                    if letter not in context_sources:
                        raise ValueError(f'{pid} {q}: needed source {letter} was not located')
                    if unit["section"] != "A":
                        raise ValueError(f'{pid} {q}: source is scoped to Section A')
                    regions = context_sources[letter]
                    context_regions[letter] = regions
                    url = image(f"SOURCE_{letter}", prompt_pdf, regions)
                    context.setdefault("figures", []).append(
                        {"label": f"Official Source {letter}", "source": "question_paper", "image_url": url})
            preview = re.sub(r"^\d+[*#]*\s+|\s*\[\d+\]$", "", unit["text"])
            marks = unit["marks"]
            record = {
                "question_id": qid, "source_type": "real_past_paper", "paper_id": pid,
                "subject_id": cfg["id"], "board": "OCR", "subject": cfg["subject"], "level": "A-Level",
                "qualification_code": code, "spec_code": code, "is_as": False, "is_sample": False,
                "is_official_sample": paper["is_official_sample"], "year": paper["year"], "series": paper["series"],
                "component": f'{code}/{component}', "question_number": q, "marks": marks,
                "section": unit["section"], "subject_category": cfg["category"],
                "difficulty": "easy" if marks <= 6 else "medium" if marks <= 16 else "hard",
                "estimated_minutes": max(1, round(marks * paper["duration_minutes"] / paper["total_marks"])),
                "primary_spec_points": [points[tag]], "crossover_spec_points": [],
                "preview_text": preview[:180], "include_in_custom_pool": True,
                "extended_response": unit["extended_response"], "scheme_scope": "part",
                "scheme_question_number": q, "context": context,
                "content": {
                    "question_image_url": image(f"Q{int(q):02}", prompt_pdf, unit["regions"]),
                    "mark_scheme_image_url": image(f"Q{int(q):02}_scheme", scheme_pdf, evidence["regions"]),
                },
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "qualification_code": code, "specification_version": cfg["version"],
                    "question_source_url": docs["question_paper"]["url"],
                    "question_source_sha256": docs["question_paper"]["sha256"],
                    "scheme_source_url": docs["mark_scheme"]["url"],
                    "scheme_source_sha256": docs["mark_scheme"]["sha256"],
                    "source_regions": unit["regions"], "scheme_regions": evidence["regions"],
                    "shared_rubric_regions": evidence["shared_rubric"], "printed_mark": unit["tariff"],
                    "context_source_regions": context_regions,
                    "original_parts": [q], "original_tariff_indices": [0],
                    "difficulty_basis": "Official mark tariff and extended-response demand",
                },
            }
            if option:
                record.update(route=f'{component}_B{option}', route_title=option_titles[(component, option)])
            records.append(record)

    finished = {**paper, "resources_only": False, "coverage_status": "complete",
                "question_ids": [q["question_id"] for q in records]}
    if choose:
        finished["choice_groups"] = [[option_ids[option] for option in sorted(option_ids)]]
        finished["choice_choose"] = [choose]
        names = ", ".join(option_titles[(component, option)] for option in sorted(option_ids))
        finished["choice_note"] = f"Answer Section A and one Section B option ({names})."
    entry = write_pack(cfg["slug"], finished, records, assets, repo=output)
    return entry, finished, records


def build(code, cache, output, only):
    cfg = read_json(CONFIG)[code]
    directory = ROOT / "data/imports" / cfg["slug"]
    inventory = read_json(directory / "inventory.json")
    archive = {r["paper_id"]: r for r in read_json(directory / "archive-fragment.json")}
    taxonomy = read_json(TOPICS)
    spec, points, option_titles = spec_for(code, cfg, inventory["specification"], taxonomy["topics"])
    subject_dir = output / "data/imports" / cfg["slug"]
    write_json(output / "data/specs" / f'{cfg["id"]}.json', spec)
    packs, reports, failures = [], {}, {}
    unit_total = 0
    for paper in inventory["papers"]:
        pid = paper["paper_id"]
        if only and pid not in only:
            continue
        try:
            tags = taxonomy[code][pid.removeprefix(f"OCR_{code}_")].split()
            entry, runtime, units = make_paper(paper, archive[pid], cfg, cache, tags, points, option_titles, output)
        except (KeyError, ValueError) as error:
            failures[pid] = str(error)
            continue
        packs.append(entry)
        unit_total += len(units)
        report = paper["documents"].get("examiner_report")
        if report and report.get("sha256"):
            try:
                section_a = max((int(q["question_number"]) for q in units if q["section"] == "A"), default=0)
                details, rejected = report_data(cache / report["file_name"], report, runtime, units, CHECKED_AT, section_a)
                if rejected:
                    print(f'{pid}: {len(rejected)} report heading(s) have no exact question match', flush=True)
                write_json(output / "data/reports" / cfg["slug"] / f"{pid}.json", details)
                reports[pid] = {"file": f'{cfg["slug"]}/{pid}.json', "sections": len(details["sections"]),
                                "source_url": details["source_url"]}
            except ValueError as error:
                print(f"{pid}: report link remains document-only ({error})", flush=True)
        print(f'{pid}: {len(units)} scored questions', flush=True)

    subject = read_json(directory / "subject.json")
    complete = len(packs) == len(inventory["papers"]) and not failures
    subject["practice_modes"] = ["picker", "timed_test"] if complete else []
    write_json(subject_dir / "subject.json", subject)
    write_json(subject_dir / "pack-index-fragment.json", {"packs": packs})
    write_json(subject_dir / "report-index-fragment.json", {"papers": reports})
    write_json(subject_dir / "practice-coverage.json",
               {"papers_built": len(packs), "units_built": unit_total, "reports_indexed": len(reports),
                "failures": failures})
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="The sources directory containing the verified OCR PDFs")
    parser.add_argument("--code", choices=("H580", "H583"), required=True)
    parser.add_argument("--output", type=Path, default=ROOT)
    parser.add_argument("--paper", action="append")
    args = parser.parse_args()
    if failures := build(args.code, args.cache, args.output, args.paper):
        for pid, reason in failures.items():
            print(f"{pid}: {reason}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
