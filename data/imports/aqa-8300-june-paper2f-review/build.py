"""Rebuild the complete 8300/2F staging overlay from exact official source files."""
import argparse
from contextlib import ExitStack
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parent
PAPER_ID = "AQA_8300_2025_JUNE_2F"
PAPER1_CODE = {
    "june_complete.py": "173d751aeac3e8ac12f36876ad9c9c776c228701",
    "pilot.py": "4e610fea3551b7bbcdad853519c445b57046ee20",
}
SCHEME_CONTINUATIONS = {
    ("9(b)", 12): "guidance",
    ("13(b)", 17): "marks",
    ("17", 21): "marks",
    ("17", 22): "guidance",
}
EXPECTED_METHODS = {"9(b)": 5, "11": 2, "13(b)": 5, "17": 2, "26": 2}


def add_replay_imports(app, paper1):
    for name, expected in PAPER1_CODE.items():
        raw = (paper1 / "tools/aqagcsemaths" / name).read_bytes()
        oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if oid != expected:
            raise ValueError(f"Unexpected prerequisite builder {name}: {oid}")
    sys.path[:0] = [str(paper1), str(app)]


def check_publication(docs, inventory, cache, require_cover):
    import fitz
    for kind, doc in docs.items():
        require_cover(doc, "2F", "June", kind)
        cover = " ".join(doc[0].get_text().upper().split())
        expected = "FOR EXAMS IN 2025 ONLY" if kind == "INS" else "PAPER 2 (CALCULATOR)" if kind == "WRE" else "PAPER 2 CALCULATOR"
        if expected not in cover or (kind == "WRE" and ("JUNE 2025" not in cover or "FOUNDATION" not in cover)):
            raise ValueError(f"Unexpected Foundation Paper 2 cover for {kind}")
    acknowledgement = inventory["copyright_acknowledgements"]
    raw = (cache / acknowledgement["file_name"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != acknowledgement["sha256"]:
        raise ValueError("The official June copyright acknowledgement edition differs")
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if any(re.search(r"\b8300\b", page.get_text()) for page in doc):
            raise ValueError("Review the Foundation Paper 2 third-party copyright records")


def scheme_regions(doc, scored, code_totals, region):
    bands, caps = defaultdict(list), defaultdict(list)
    continuations = set()
    for page in list(doc)[4:]:
        for table in page.find_tables().tables:
            header, *rows = table.extract()
            if not header or len(header) < 3:
                continue
            first = " ".join((header[0] or "").split())
            continuation = re.fullmatch(r"(\d+)([a-z]?)\s+cont\.?", first, re.I)
            if first == "Q" and header[2] == "Mark":
                labels = [row[0] for row in rows if row[0]]
                if len(labels) != 1 or labels[0] not in scored or labels[0] in bands:
                    raise ValueError(f"Unexpected scheme label on page {page.number + 1}: {labels}")
                label = labels[0]
                mode = "marks"
            elif continuation:
                number, part = continuation.groups()
                label = number + (f"({part})" if part else "")
                key = label, page.number + 1
                mode = SCHEME_CONTINUATIONS.get(key)
                if not mode or key in continuations or label not in bands:
                    raise ValueError(f"Unexpected scheme continuation {key}")
                continuations.add(key)
                rows.insert(0, header)
            else:
                raise ValueError(f"Unreviewed scheme table headed {first!r} on page {page.number + 1}")
            if mode == "marks":
                caps[label].extend(code_totals(rows, scored[label]["marks"], label))
            elif (header[1] or "").strip() != "Additional Guidance":
                raise ValueError(f"Expected guidance-only continuation for {label}")
            x0, y0, x1, y1 = table.bbox
            bands[label].append(region(page, (x0 - 1, y0 - 1, x1 + 1, y1 + 1)))
    if set(bands) != set(scored) or set(SCHEME_CONTINUATIONS) != continuations:
        raise ValueError("Incomplete scheme labels or continuations")
    if any(len(caps[label]) != EXPECTED_METHODS.get(label, 1) for label in scored):
        raise ValueError("Scheme methods differ from the reviewed method inventory")
    return bands, caps


def read_review(scored, points):
    table = {}
    for line in (PACKAGE / "parts.tsv").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        label, marks, tags, difficulty, dependencies, preview = line.split("|")
        tags = tags.split(",")
        dependencies = dependencies.split(",") if dependencies else []
        if label in table or int(marks) != scored[label]["marks"] or set(tags) - points:
            raise ValueError(f"Invalid reviewed marks or specification points for {label}")
        if any(parent not in table or parent.split("(")[0] != label.split("(")[0] for parent in dependencies):
            raise ValueError(f"Invalid ordered dependency for {label}")
        table[label] = (tags, difficulty, dependencies, preview)
    if list(table) != list(scored):
        raise ValueError("Reviewed question labels differ from the printed labels")
    return table


def build(app, paper1, cache, output):
    add_replay_imports(app, paper1)
    from tools.aqagcsemaths.june_complete import code_totals, linked_report, printed_regions
    from tools.aqagcsemaths.pilot import PREFIX, SLUG, SUBJECT, load_pdf, require_cover
    from tools.boards.aqa.maths import region, render
    from tools.boards.common.packs import write_json, write_pack

    inventory = json.loads((PACKAGE / "official-sources.json").read_text())
    sources = {row["file_name"].split("-")[2]: row for row in inventory["records"]}
    if set(sources) != {"QP", "MS", "WRE", "INS"}:
        raise ValueError("Exact Foundation Paper 2 source set required")
    spec_path = Path("data/specs") / f"{SUBJECT}.json"
    spec = json.loads((paper1 / spec_path).read_text())
    additions = json.loads((PACKAGE / "spec-points.json").read_text())
    for section in spec["sections"]:
        domain = section["id"].split("_")[-1]
        found = section["topics"][0]["points"]
        existing = {point["code"] for point in found}
        found.extend({"id": f"{PREFIX}_{code}", "title": title, "code": code}
                     for code, title in additions.items() if code.startswith(domain) and code not in existing)
        found.sort(key=lambda point: int(point["code"][1:]))
    points = {point["code"] for section in spec["sections"] for topic in section["topics"]
              for point in topic["points"] if point.get("tier") != "Higher"}

    with ExitStack() as stack:
        docs = {kind: stack.enter_context(load_pdf(entry, cache)) for kind, entry in sources.items()}
        check_publication(docs, inventory, cache, require_cover)
        groups, scored = printed_regions(docs["QP"])
        if (len(groups), len(scored), sum(row["marks"] for row in scored.values())) != (26, 44, 80):
            raise ValueError("Question count or 80-mark cap differs from the exact Foundation form")
        reviews = read_review(scored, points)
        schemes, method_caps = scheme_regions(docs["MS"], scored, code_totals, region)
        report = linked_report(docs["WRE"], PAPER_ID, sources["WRE"], scored)
        if len(report["sections"]) != 26:
            raise ValueError("Unexpected Foundation report question coverage")
        paper = {
            "paper_id": PAPER_ID, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA",
            "level": "GCSE", "subject": "Mathematics", "spec_code": "8300", "qualification_code": "8300",
            "year": 2025, "series": "June", "paper_code": "2F", "official_paper_code": "8300/2F",
            "title": "June 2025 · Paper 2 Calculator (Foundation)", "tier": "Foundation", "calculator": True,
            "total_marks": 80, "available_marks": 80, "coverage_status": "complete",
            "duration_minutes": 90, "catalogue_verified": True,
            "full_paper_pdf_url": sources["QP"]["url"], "full_mark_scheme_pdf_url": sources["MS"]["url"],
            "examiner_report_url": sources["WRE"]["url"], "official_source_url": sources["QP"]["url"],
            "assessment_resources": [{"kind": "formula_sheet", "label": "AQA June 2025 Paper 2 Foundation formulae sheet",
                                      "url": sources["INS"]["url"]}],
        }
        assets, ids, questions, units = {}, {}, [], []

        def crop(name, kind, bands):
            filename = f"{name}.webp"
            assets[filename] = render(docs[kind], bands)[0]
            return f"assets/{SLUG}/{PAPER_ID}/{filename}"

        for number, group in groups.items():
            qkey = f"Q{int(number):02}"
            parts = [row for row in group if row["marks"] is not None]
            context_bands = [row["region"] for row in group if row["marks"] is None]
            whole = len(parts) == 1 and not parts[0]["part"]
            shared = {"official_resources": paper["assessment_resources"]}
            if not whole:
                full = [row["region"] for row in group]
                shared.update(full_question_image_url=crop(f"{qkey}_full", "QP", full),
                              full_scheme_pdf_url=sources["MS"]["url"])
            if context_bands:
                shared["stem_image_url"] = crop(f"{qkey}_stem", "QP", context_bands)
            for index, part_record in enumerate(parts, 1):
                label, part, marks = (part_record[key] for key in ("label", "part", "marks"))
                tags, difficulty, dependencies, preview = reviews[label]
                key = f"{qkey}_U{index:02}"
                qid = f"{PAPER_ID}_{key}"
                ids[label] = qid
                question = {
                    **{key: paper[key] for key in ("paper_id", "subject_id", "board", "level", "subject", "spec_code",
                                                   "qualification_code", "year", "series", "tier", "paper_code", "calculator")},
                    "question_id": qid, "parent_question_id": f"{PAPER_ID}_{qkey}", "question_number": number,
                    "subject_category": "STEM", "component": "2", "source_type": "real_past_paper",
                    "is_official_sample": False, "marks": marks, "estimated_minutes": max(1, round(marks * 90 / 80)),
                    "difficulty": difficulty, "primary_spec_points": [f"{PREFIX}_{tags[0]}"],
                    "crossover_spec_points": [f"{PREFIX}_{tag}" for tag in tags[1:]],
                    "preview_text": preview, "include_in_custom_pool": True, "context": shared,
                    "scheme_scope": "whole_question" if whole else "part", "scheme_question_number": number,
                    "content": {"question_image_url": crop(key, "QP", [part_record["region"]]),
                                "mark_scheme_image_url": crop(f"{key}_scheme", "MS", schemes[label])},
                    "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                                   "question_source_sha256": sources["QP"]["sha256"], "scheme_source_sha256": sources["MS"]["sha256"],
                                   "question_source_url": sources["QP"]["url"], "scheme_source_url": sources["MS"]["url"],
                                   "source_regions": [part_record["region"]], "scheme_regions": schemes[label],
                                   "context_regions": context_bands, "original_parts": [part],
                                   "original_tariff_indices": [index - 1], "part_scheme_check": "verified"},
                }
                if part:
                    question.update(part_label=part, scheme_part=part)
                if dependencies:
                    question["depends_on_question_ids"] = [ids[earlier] for earlier in dependencies]
                questions.append(question)
                units.append({"question_part": label, "question_id": qid, "printed_marks": marks,
                              "question_page": part_record["region"]["page"],
                              "scheme_pages": [row["page"] for row in schemes[label]], "scheme_method_caps": method_caps[label],
                              "report_pages": [section["pages"][0] for section in report["sections"] if section["targets"][0]["q"] == number],
                              "ordered_dependencies": dependencies})
        pack_entry = write_pack(SLUG, paper, questions, assets, repo=output)

    write_json(output / spec_path, spec)
    report_path = f"{SLUG}/{PAPER_ID}.json"
    write_json(output / "data/reports" / report_path, report)
    write_json(output / "review-evidence.json", {"paper_id": PAPER_ID, "status": "complete", "printed_questions": 26,
                                              "printed_marks": 80, "scored_units": 44, "report_linked_headings": 26, "units": units})
    write_json(output / "index-fragment.json", {"packs": [pack_entry],
               "reports": {PAPER_ID: {"file": report_path, "sections": 26}}})
    payload = []
    for path in sorted([*output.glob("data/**/*.json"), output / "review-evidence.json", output / "index-fragment.json"]):
        raw = path.read_bytes()
        payload.append({"path": path.relative_to(output).as_posix(), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    write_json(output / "generated-digests.json", {"paper_id": PAPER_ID, "files": payload})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--app", "--paper1", "--cache", "--output"):
        parser.add_argument(option, type=Path, required=True)
    options = parser.parse_args()
    output = options.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("--output must be new or empty")
    build(options.app.resolve(), options.paper1.resolve(), options.cache.resolve(), output)
