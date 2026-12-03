"""Stage OCR H567 Practice packs from the checksum-bound question review packets."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import re

import pypdfium2 as pdfium

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr.science import asset_name, render
from tools.ocrhum.layout import choice_count, marks_for_sitting
from tools.ocrhum.sources import CONFIG, read_json, sha256

SLUG = "ocrpsychology"
CODE = "H567"
HERE = Path(__file__).parent
TOPICS = read_json(HERE / "h567-topics.json")
REVIEWS = read_json(HERE / "h567-context.json")
REVIEW_SCOPE = read_json(HERE / "h567-reviewed-papers.json")
FOLLOW_ON_SCOPE = read_json(HERE / "h567-follow-on-papers.json")
SPECIMEN_SCOPE = read_json(HERE / "h567-specimen-papers.json")
REVIEWED_POINTS = {
    "OCR_H567_2021_NOVEMBER_01": {
        label: [("RESEARCH", point)] for label, point in (
            ("7", "1.4"), ("9", "1.3"), ("10", "1.3"), ("18", "1.3"),
            ("21(a)", "1.2"), ("27(a)", "1.3"),
        )
    },
    "OCR_H567_2022_JUNE_01": {
        label: [("RESEARCH", point)] for label, point in (
            ("2", "1.3"), ("3", "1.3"), ("4", "1.4"), ("13", "1.2"),
            ("14", "1.3"), ("15", "1.3"), ("16", "1.2"), ("18", "1.3"),
            ("22", "1.2"), ("23(b)", "1.2"), ("25", "1.3"),
            ("33(a)", "1.4"), ("33(b)", "1.4"),
        )
    },
    "OCR_H567_2023_JUNE_01": {
        label: [("RESEARCH", point)] for label, point in (
            ("2", "1.3"), ("3", "1.3"), ("7", "1.3"), ("8", "1.1"),
            ("11", "1.2"), ("15", "1.3"), ("16", "1.3"), ("22", "1.2"),
            ("23(a)", "1.2"), ("23(b)", "1.2"), ("24(b)", "1.2"),
            ("26(b)", "1.3"), ("28(b)", "1.3"),
        )
    },
    "OCR_H567_2024_JUNE_01": {
        label: [("RESEARCH", point)] for label, point in (
            ("2", "1.1"), ("3", "1.3"), ("9", "1.2"), ("10", "1.2"),
            ("15", "1.4"), ("17", "1.2"), ("20", "1.2"), ("21(b)", "1.2"),
            ("32(a)", "1.2"), ("33(a)", "1.4"), ("33(b)", "1.4"),
        )
    },
    "OCR_H567_2024_JUNE_03": {
        "3(a)": [("MENTAL", "ALTERNATIVES")],
        "4": [("MENTAL", "MODEL"), ("MENTAL", "ALTERNATIVES")],
    },
    "OCR_H567_2025_JUNE_01": {
        "1": [("RESEARCH", "1.1")],
        "3": [("RESEARCH", "1.3")],
        "10": [("RESEARCH", "1.3")],
        "21": [("RESEARCH", "1.2")],
    },
}
RESEARCH = (
    ("1.4", r"section of the write.up|report writing|practical report|Harvard|referencing|references section|published research reference|purpose of the abstract"),
    ("1.5", r"your own practical|practical activity you|when you carried out|you conducted|one of your practical"),
    ("1.6", r"peer review|induction|deduction|logical reasoning|pseudoscience|psychology is a science|falsifi|verification"),
    ("1.3", r"calculat|data|graph|diagram|table|percentage|proportion|percent|variance|distribution|median|mode|mean|significan|critical|ordinal|categorical|reliability|generalisab|representativeness|validity|test statistic|degrees of freedom|mann.whitney|wilcoxon|chi.square|binomial|spearman|ratio|range|fraction|level of measurement"),
    ("1.2", r"sample|sampling|participants|dependent variable|hypothesis|investigation|research design|experimental design|control|demand characteristics|research aim|operationalis|questions? you could use"),
    ("1.1", r"."),
)


def build_spec(config, source):
    sections, points = {}, {}
    plans = [
        ("01", "RESEARCH", "Research methods", TOPICS["research"]),
        ("02", "CORE", "Core studies", {k: row[0] for k, row in TOPICS["core"].items()} |
             {"INDIVIDUAL_STUDIES": "Individual studies"}),
        ("02", "PERSPECTIVES", "Areas, perspectives and debates",
         {k: row[0] for k, row in TOPICS["perspectives"].items()}),
        ("02", "APPLICATIONS", TOPICS["applications"][0], {"SOURCE": TOPICS["applications"][1]}),
        ("03", "MENTAL", "Issues in mental health", {k: row[0] for k, row in TOPICS["mental"].items()}),
        *[("03", f"OPTION_{i}", title, {k: row[0] for k, row in options.items()})
          for i, (title, options) in enumerate(TOPICS["options"], 1)],
    ]
    for component, group, title, entries in plans:
        section = sections.setdefault(component, {
            "id": f"OCR_{CODE}_{component}", "code": component,
            "title": config["components"][int(component) - 1][0], "topics": [],
        })
        topic = {"id": f"OCR_{CODE}_{group}", "code": group, "title": title, "points": []}
        if group.startswith("OPTION_"):
            topic["kind"] = "option"
        for key, name in entries.items():
            pid = f"OCR_{CODE}_{group}_{key}"
            points[(group, key)] = pid
            topic["points"].append({"id": pid, "code": key if component == "01" else "", "title": name})
        section["topics"].append(topic)
    return {
        "subject_id": config["id"], "title": "OCR A level Psychology (H567)",
        "source_url": source["url"], "source_sha256": source["sha256"],
        "specification_version": source["version"], "sections": list(sections.values()),
        "point_order": list(points.values()),
    }, points


def matching(rows, text):
    return [key for key, (_, pattern) in rows.items() if re.search(pattern, text, re.I)]


def point_keys(unit, component, stems, option_topics, previous_topic):
    prompt = re.split(r"\s(?:A\s+[^\s]|\.{6,}|Your answer\s+\[)", unit["text"], maxsplit=1)[0]
    if component == "01":
        return [("RESEARCH", next(code for code, expression in RESEARCH if re.search(expression, prompt, re.I)))]
    if component == "02":
        explicit = matching(TOPICS["core"], prompt)
        inherited = matching(TOPICS["core"], stems)
        core = explicit or inherited or previous_topic.get(unit["question"], [])
        if explicit:
            previous_topic[unit["question"]] = explicit
        perspective = matching(TOPICS["perspectives"], prompt)
        if len(perspective) > 1 and "DEBATES" in perspective:
            perspective.remove("DEBATES")
        if unit["section"] == "C":
            return [("APPLICATIONS", "SOURCE"), *[("PERSPECTIVES", key) for key in perspective],
                    *[("CORE", key) for key in explicit]]
        return [*[("CORE", key) for key in core], *[("PERSPECTIVES", key) for key in perspective]] or [
            ("CORE", "INDIVIDUAL_STUDIES")]
    if option := unit["option"]:
        return [(f"OPTION_{option}", key) for key in option_topics[option]]
    mental = matching(TOPICS["mental"], prompt)
    if "ALTERNATIVES" in mental and "MODEL" in mental:
        mental.remove("MODEL")
    return [("MENTAL", key) for key in mental or ["HISTORY"]]


def context_keys(unit, review):
    number = int(unit["question"])
    values = [key for key, (low, high) in review.get("ranges", {}).items() if low <= number <= high]
    return list(dict.fromkeys([*values, *[key for key, labels in review.get("gaps", {}).items() if unit["label"] in labels]]))


def make_pack(source, audit, review_packet, paper, cache, points, output, reviewed=False):
    pid, component = source["paper_id"], source["component"]
    layout = review_packet["layout"]
    scheme = review_packet["scheme_candidates"]
    review = REVIEWS.get(pid.removeprefix("OCR_H567_"), {})
    blocked = {record["label"] for record in audit["units_with_unavailable_stimulus"]}
    units = [u for u in layout["units"] if u["label"] not in blocked]
    choose = choice_count(CODE, component)
    if reviewed:
        paper_units = REVIEW_SCOPE | FOLLOW_ON_SCOPE | SPECIMEN_SCOPE
        report = review_packet["report"]
        expected_report = bool(source["documents"].get("examiner_report", {}).get("sha256"))
        if (len(units) != paper_units[pid] or bool(report) != expected_report
                or (report and report["review_status"] != "model_reviewed")):
            raise ValueError(f"{pid}: review manifest differs from the verified paper and report")
    ids = {u["label"]: f'{pid}_{asset_name(u["label"])}_U01' for u in units}
    option_by_id = {u["label"]: u["option"] for u in units}
    if not set(ids) <= scheme.keys():
        raise ValueError(f"{pid}: exact part scheme is unresolved")
    option_topics = {}
    for unit in units:
        if option := unit["option"]:
            if option not in option_topics:
                candidates = matching(TOPICS["options"][option - 1][1], unit["text"])
                if not candidates:
                    raise ValueError(f"{pid} {unit['label']}: official option topic unresolved")
                option_topics[option] = candidates
    documents = source["documents"]
    paths = {kind: cache / doc["file_name"] for kind, doc in documents.items() if doc.get("sha256")
             and kind in ("question_paper", "mark_scheme", "erratum")}
    for kind, path in paths.items():
        if sha256(path) != documents[kind]["sha256"]:
            raise ValueError(f"{pid}: unexpected {kind} revision")
    if audit["question_source_sha256"] != documents["question_paper"]["sha256"] or audit["scheme_source_sha256"] != documents["mark_scheme"]["sha256"]:
        raise ValueError(f"{pid}: stale review packet")
    assets, rows, last_topic, options = {}, [], {}, defaultdict(list)
    prefix = f"assets/{SLUG}/{pid}/"
    by_question = defaultdict(list)
    for unit in units:
        by_question[unit["question"]].append(unit)
    ordered = list(ids)
    with ExitStack() as stack:
        pdfs = {kind: stack.enter_context(pdfium.PdfDocument(path)) for kind, path in paths.items()}

        def image(name, kind, areas):
            name += ".webp"
            if name not in assets:
                assets[name] = render(pdfs[kind], areas)
            return prefix + name

        def context(unit):
            sources = [("GAP_" + asset_name(key), "Shared printed source", layout["gaps"][key]["regions"])
                       for key in context_keys(unit, review)]
            for key in unit["stems"]:
                stem = layout["stems"][key]
                if len(re.findall(r"\w+", stem["text"])) > 3:
                    sources.append(("STEM_" + asset_name(key), "Printed question introduction", stem["regions"]))
            if pid == "OCR_H567_2021_NOVEMBER_01" and unit["label"] == "3(b)":
                sources.append(("SCATTER_03", "Scatter diagram originally printed with Question 3(a)",
                                [{"page": 2, "bbox": [.12, .552, .85, .781]}]))
            return sources

        for unit in units:
            label, number = unit["label"], unit["question"]
            name, marks = asset_name(label), unit["marks"]
            source_figures, evidence = [], []
            for key, description, areas in context(unit):
                source_figures.append({
                    "label": description, "source": "question_paper",
                    "image_url": image(key, "question_paper", areas),
                })
                evidence.extend(areas)
            ctx = {"figures": source_figures} if source_figures else {}
            if label in review.get("erratum", []):
                note = {"page": 1, "bbox": [.07, .12, .94, .73]}
                url = image("CORRECTION", "erratum", [note])
                ctx.setdefault("figures", []).append({
                    "label": "Official OCR correction to this question", "source": "erratum", "image_url": url,
                })
                ctx["official_resources"] = [{"kind": "erratum", "label": "Official correction (PDF)",
                                              "url": documents["erratum"]["url"]}]
            if len(by_question[number]) > 1:
                combined = {}
                for part in by_question[number]:
                    areas = [area for _, _, regions in context(part) for area in regions] + part["regions"]
                    combined.update({(area["page"], *area["bbox"]): area for area in areas})
                ctx["full_question_image_url"] = image(
                    f"FULL_{asset_name(number)}", "question_paper", [combined[key] for key in sorted(combined)],
                )
            deps = review.get("depends", {}).get(label, [])
            if any(dep not in ids or ordered.index(dep) >= ordered.index(label) or option_by_id[dep] != unit["option"] for dep in deps):
                raise ValueError(f"{pid} {label}: incompatible answer dependency")
            if deps:
                ctx["shared_stem_html"] = f'<p>Use your answer to Question {", ".join(deps)}.</p>'
            if note := review.get("notes", {}).get(label):
                ctx["shared_stem_html"] = ctx.get("shared_stem_html", "") + f"<p>{note}</p>"
            stem_text = " ".join(layout["stems"][key]["text"] for key in unit["stems"])
            inferred = point_keys(unit, component, stem_text, option_topics, last_topic)
            primary = [points[key] for key in REVIEWED_POINTS.get(pid, {}).get(label, inferred)]
            scope = scheme[label]
            if not scope["regions"]:
                raise ValueError(f"{pid} {label}: empty scheme region")
            qid = ids[label]
            record = {
                "question_id": qid, "source_type": "real_past_paper", "paper_id": pid,
                "subject_id": paper["subject_id"], "board": "OCR", "subject": "Psychology", "level": "A-Level",
                "qualification_code": CODE, "spec_code": CODE, "is_as": False, "is_sample": False,
                "is_official_sample": source["is_sample"], "year": source["year"], "series": source["series"],
                "component": paper["official_paper_code"], "question_number": number, "marks": marks,
                "section": unit["section"], "subject_category": "Humanities / Mixed",
                "estimated_minutes": max(1, round(marks * paper["duration_minutes"] / paper["total_marks"])),
                "difficulty": "easy" if marks <= 2 else "medium" if marks <= 5 else "hard",
                "primary_spec_points": list(dict.fromkeys(primary)), "crossover_spec_points": [],
                "include_in_custom_pool": True, "extended_response": unit["extended_response"],
                "preview_text": re.sub(r"[ .…]{5,}", " ", unit["text"])[:150],
                "scheme_scope": "part", "scheme_question_number": label, "context": ctx,
                "content": {
                    "question_image_url": image(name, "question_paper", unit["regions"]),
                    "mark_scheme_image_url": image(f"{name}_scheme", "mark_scheme", scope["regions"]),
                },
                "provenance": {
                    "review_status": "model_reviewed" if reviewed else "needs_review",
                    "reviewer_type": "model",
                    "qualification_code": CODE, "specification_version": "1.5 (April 2026)",
                    "question_source_url": documents["question_paper"]["url"],
                    "question_source_sha256": documents["question_paper"]["sha256"],
                    "scheme_source_url": documents["mark_scheme"]["url"],
                    "scheme_source_sha256": documents["mark_scheme"]["sha256"],
                    "source_regions": unit["regions"], "scheme_regions": scope["regions"],
                    "shared_rubric_regions": scope.get("shared_rubric", []),
                    "context_source_regions": evidence, "original_parts": [label], "original_tariff_indices": [0],
                    "difficulty_basis": "Official mark tariff and extended-response demand",
                    "printed_mark": unit["tariff"],
                },
            }
            if label in review.get("erratum", []):
                record["content"]["question_html"] = (
                    "<p>Official OCR correction. Read ‘issues’ in place of ‘themes’ in this question.</p>")
            if pid == "OCR_H567_SAMPLE_01" and label == "28(b)":
                record["scheme_source_note"] = (
                    "The official scheme repeats ‘monkey’ for the second condition. "
                    "The question paper specifies ‘teapot’ for both conditions. The published answer is 5:6.")
            if label != number:
                record["parent_question_id"] = f"{pid}_{asset_name(number)}"
                record["part_label"] = label.removeprefix(number)
            if deps:
                record["depends_on_question_ids"] = [ids[dep] for dep in deps]
            if component == "01" and unit["section"] == "A":
                record["multiple_choice"] = True
            if option := unit["option"]:
                options[option].append(qid)
                record.update(route=f'B{option}', route_title=TOPICS["options"][option - 1][0])
            rows.append(record)
    runtime = {**paper, "resources_only": False, "coverage_status": "partial" if blocked else "complete",
               "question_ids": [u["question_id"] for u in rows]}
    if pid.startswith("OCR_H567_2021_NOVEMBER_"):
        runtime["duration_note"] = "OCR dates the original papers October 2021 in this autumn examination series."
    if blocked:
        runtime["available_marks"] = sum(u["marks"] for u in rows)
        runtime["practice_coverage_note"] = "The publisher's public PDF removes the Section C source. Section C is unavailable for scored practice."
    if choose:
        runtime["choice_groups"] = [[options[key] for key in sorted(options)]]
        runtime["choice_choose"] = [choose]
        runtime["choice_note"] = "Answer all questions in Section A and all parts of two options in Section B."
    if marks_for_sitting(units, choose) != runtime.get("available_marks", paper["total_marks"]):
        raise ValueError(f"{pid}: the accepted questions do not reconcile to the documented total")
    return write_pack(SLUG, runtime, rows, assets, repo=output), len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("reviews", type=Path)
    parser.add_argument("--output", type=Path, required=True,
                        help="Use a private staging directory for unreviewed packs.")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--reviewed", action="store_true", help="Build the reviewed PR #204 fragment.")
    selection.add_argument("--follow-on", action="store_true", help="Build the subsequent reviewed Practice fragment.")
    selection.add_argument("--specimens", action="store_true", help="Build the separate reviewed specimen fragment.")
    args = parser.parse_args()
    if args.output.resolve() == ROOT:
        parser.error("H567 source-review candidates must be built outside the release checkout")
    directory = ROOT / "data/imports" / SLUG
    register = read_json(directory / "inventory.json")
    audit = {row["paper_id"]: row for row in read_json(directory / "practice-preflight.json")["papers"]}
    catalogue = {row["paper_id"]: row for row in read_json(directory / "archive-fragment.json")}
    cfg = read_json(CONFIG)[CODE]
    spec, points = build_spec(cfg, register["specification"])
    scope = None
    if args.reviewed:
        scope = REVIEW_SCOPE
    elif args.follow_on:
        scope = FOLLOW_ON_SCOPE
    elif args.specimens:
        scope = SPECIMEN_SCOPE
    index, unit_count, report_entries = [], 0, {}
    for source in register["papers"]:
        pid = source["paper_id"]
        if scope is not None and pid not in scope:
            continue
        packet = read_json(args.reviews / f"{pid}.json")
        entry, count = make_pack(source, audit[pid], packet, catalogue[pid], args.cache, points,
                                 args.output, reviewed=scope is not None)
        index.append(entry)
        unit_count += count
        if report := packet["report"]:
            excluded = {item["label"] for item in audit[pid]["units_with_unavailable_stimulus"]}
            numbers = {label.split("(")[0] for label in excluded}
            sections = []
            for section in report["sections"]:
                targets = [{**target, "questions": [q for q in target["questions"] if q not in numbers]}
                           if "questions" in target else target
                           for target in section["targets"] if target.get("q") not in numbers]
                targets = [target for target in targets if "questions" not in target or target["questions"]]
                if targets:
                    sections.append({**section, "targets": targets})
            report["sections"] = sections
            file = f"{SLUG}/{pid}.json"
            write_json(args.output / "data/reports" / file, report)
            report_entries[pid] = {"file": file, "sections": len(sections), "source_url": report["source_url"]}
        print(f"{pid}: {count} scored candidates", flush=True)
    write_json(args.output / "data/specs" / f'{cfg["id"]}.json', spec)
    fragment_dir = args.output / "data/imports" / SLUG
    if scope is not None:
        name = {
            "reviewed": "reviewed-practice-fragment.json",
            "follow_on": "reviewed-practice-follow-on-fragment.json",
            "specimens": "reviewed-practice-specimen-fragment.json",
        }[next(flag for flag in ("reviewed", "follow_on", "specimens") if getattr(args, flag))]
        write_json(fragment_dir / name, {
            "subject_id": cfg["id"], "practice_modes": ["picker", "timed_test"],
            "packs": index, "reports": report_entries,
            "paper_units": scope, "units": unit_count,
        })
    else:
        write_json(args.output / "h567-candidate-index.json", {"packs": index, "units": unit_count,
                                                              "requires_source_review": True})
        write_json(fragment_dir / "report-index-fragment.json", {"papers": report_entries})


if __name__ == "__main__":
    main()
