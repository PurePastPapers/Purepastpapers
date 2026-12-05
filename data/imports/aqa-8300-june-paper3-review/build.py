"""Build both standard AQA June 2025 Mathematics Paper 3 forms in an isolated output."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parent
FORMS = {"3F": ("Foundation", 37), "3H": ("Higher", 32)}
PAPER1_CODE = {
    "june_complete.py": "173d751aeac3e8ac12f36876ad9c9c776c228701",
    "pilot.py": "4e610fea3551b7bbcdad853519c445b57046ee20",
}
PAPER2_SPEC_DIGEST = "a10fa964660e0ad90100e3e974ae5513539d63f78d3e038afa5f9f26682d338f"
SCHEME_CONTINUATIONS = {"3F": {("18", 21)}, "3H": {("5", 8), ("21", 23)}}
EXPECTED_METHODS = {"3F": {"7(b)": 2, "18": 3, "21": 2}, "3H": {"5": 3, "9": 2, "14(a)": 2, "21": 2}}


def add_replay_imports(app, paper1):
    for name, expected in PAPER1_CODE.items():
        raw = (paper1 / "tools/aqagcsemaths" / name).read_bytes()
        oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if oid != expected:
            raise ValueError(f"Unexpected prerequisite builder {name}: {oid}")
    sys.path[:0] = [str(paper1), str(app)]


def check_copyright(inventory, cache):
    import fitz
    entry = inventory["copyright_acknowledgements"]
    raw = (cache / entry["file_name"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError("The official June copyright acknowledgement edition differs")
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if any(re.search(r"\b8300\b", page.get_text()) for page in doc):
            raise ValueError("Review Paper 3 for third-party material before materializing crops")


def check_covers(component, docs, require_cover):
    tier, _ = FORMS[component]
    for kind, doc in docs.items():
        require_cover(doc, component, "June", kind)
        cover = " ".join(doc[0].get_text().upper().split())
        expected = {
            "INS": "FOR EXAMS IN 2025 ONLY", "WRE": "PAPER 3 (CALCULATOR)",
            "QP": "PAPER 3 CALCULATOR", "MS": "PAPER 3 CALCULATOR",
        }
        if expected[kind] not in cover or (kind == "WRE" and ("JUNE 2025" not in cover or tier.upper() not in cover)):
            raise ValueError(f"Unexpected {component} cover for {kind}")


def report_links(doc, paper_id, subject, source, scored, pdf_lines):
    sections, observed = [], set()
    pattern = re.compile(r"Question\s+(\d+)(\([a-z]+\)|[a-z](?:\+[a-z])?)?", re.I)
    for page in doc:
        for line in pdf_lines(page):
            match = pattern.fullmatch(line.text)
            if line.box[0] > 73 or not match:
                continue
            number, suffix = match.groups()
            parts = [] if not suffix else [f"({p})" for p in suffix.strip("()").lower().split("+")]
            expected = [number + part for part in parts] if parts else [number]
            if any(label in observed or label not in scored for label in expected):
                raise ValueError(f"Unexpected {paper_id} report reference {line.text!r} on page {page.number + 1}")
            observed.update(expected)
            targets = [{"q": number, "part": part} for part in parts] if parts else [{"q": number}]
            sections.append({"id": f"s{len(sections) + 1}", "heading": line.text, "targets": targets,
                             "pages": [page.number + 1], "paras": []})
    if observed != scored.keys():
        raise ValueError(f"{paper_id}: report headings missing {sorted(scored.keys() - observed)}")
    return {"format": "examiner-report-text-v1", "paper_id": paper_id, "subject_id": subject,
            "source_kind": "examiner_report", "coverage_status": "page_only", "source_url": source["url"],
            "source_sha256": source["sha256"], "source_pages": len(doc), "general": {"pages": [], "paras": []},
            "sections": sections}


def scheme_geometry(doc, component, scored, code_totals, region):
    bands, caps = defaultdict(list), defaultdict(list)
    expected_continuations = SCHEME_CONTINUATIONS[component]
    continuations = set()
    continuation = re.compile(r"(\d+)\s+cont\.?", re.I)
    for page in list(doc)[4:]:
        for table in page.find_tables().tables:
            header, *rows = table.extract()
            if not header or header[0] != "Q" or "Answer" not in header or "Mark" not in header:
                raise ValueError(f"{component}: unreviewed mark-scheme table on page {page.number + 1}")
            answer_col, mark_col = header.index("Answer"), header.index("Mark")
            normalized = [[" ".join(" ".join(cell.split()) for cell in row[:answer_col] if cell), row[answer_col], row[mark_col]]
                          for row in rows]
            labels = [row[0] for row in normalized if row[0]]
            if len(labels) != 1:
                raise ValueError(f"{component}: unexpected scheme labels {labels} on page {page.number + 1}")
            label = labels[0]
            if match := continuation.fullmatch(label):
                label = match[1]
                key = (label, page.number + 1)
                if key not in expected_continuations or key in continuations or label not in bands:
                    raise ValueError(f"{component}: unreviewed separate mark-scheme page {key}")
                continuations.add(key)
            elif label not in scored or label in bands:
                raise ValueError(f"{component}: unexpected scheme label {label}")
            caps[label].extend(code_totals(normalized, scored[label]["marks"], label))
            x0, y0, x1, y1 = table.bbox
            bands[label].append(region(page, (x0 - 1, y0 - 1, x1 + 1, y1 + 1)))
    if set(bands) != set(scored) or continuations != expected_continuations:
        raise ValueError(f"{component}: missing scheme labels or continuations")
    if any(len(caps[label]) != EXPECTED_METHODS[component].get(label, 1) for label in scored):
        raise ValueError(f"{component}: printed alternative-method inventory differs")
    return bands, caps


def read_review(component, scored, points):
    reviewed = {}
    for line in (PACKAGE / "parts.tsv").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        form, label, marks, tags, difficulty, dependencies, preview = line.split("|")
        if form != component:
            continue
        tags = tags.split(",")
        dependencies = dependencies.split(",") if dependencies else []
        if label in reviewed or int(marks) != scored[label]["marks"] or set(tags) - points:
            raise ValueError(f"{component}: invalid marks or specification points for {label}: {set(tags) - points}")
        if any(parent not in reviewed or parent.split("(")[0] != label.split("(")[0] for parent in dependencies):
            raise ValueError(f"{component}: invalid ordered dependency for {label}")
        reviewed[label] = (tags, difficulty, dependencies, preview)
    if list(reviewed) != list(scored):
        raise ValueError(f"{component}: reviewed question labels differ from the printed labels")
    return reviewed


def updated_spec(paper2, spec_path):
    raw = (paper2 / spec_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PAPER2_SPEC_DIGEST:
        raise ValueError("Expected the exact Paper 2 Higher reviewed specification tree")
    spec = json.loads(raw)
    additions = json.loads((PACKAGE / "spec-points.json").read_text())
    for section in spec["sections"]:
        domain = section["id"].split("_")[-1]
        points = section["topics"][0]["points"]
        existing = {point["code"] for point in points}
        for code, metadata in additions.items():
            if not code.startswith(domain) or code in existing:
                continue
            point = {"title": metadata} if isinstance(metadata, str) else metadata
            points.append({"id": f"AQA_GCSE_MATH_{code}", "code": code, **point})
        points.sort(key=lambda point: int(point["code"][1:]))
    spec["specification_version"] = "aqa-8300-june-2025-paper-3"
    return spec


def build_form(component, sources, cache, output, spec):
    from tools.aqagcsemaths.june_complete import code_totals, printed_regions
    from tools.aqagcsemaths.pilot import PREFIX, SLUG, SUBJECT, load_pdf, require_cover
    from tools.boards.aqa.maths import pdf_lines, region, render
    from tools.boards.common.packs import write_json, write_pack

    tier, unit_count = FORMS[component]
    paper_id = f"AQA_8300_2025_JUNE_{component}"
    points = {point["code"] for section in spec["sections"] for topic in section["topics"]
              for point in topic["points"] if tier == "Higher" or point.get("tier") != "Higher"}

    with ExitStack() as stack:
        docs = {kind: stack.enter_context(load_pdf(entry, cache)) for kind, entry in sources.items()}
        check_covers(component, docs, require_cover)
        groups, scored = printed_regions(docs["QP"])
        if (len(groups), len(scored), sum(row["marks"] for row in scored.values())) != (24, unit_count, 80):
            raise ValueError(f"{component}: printed question count or cap differs")
        reviewed = read_review(component, scored, points)
        schemes, scheme_caps = scheme_geometry(docs["MS"], component, scored, code_totals, region)
        report = report_links(docs["WRE"], paper_id, SUBJECT, sources["WRE"], scored, pdf_lines)
        paper = {
            "paper_id": paper_id, "paper_type": "real_past_paper", "subject_id": SUBJECT, "board": "AQA",
            "level": "GCSE", "subject": "Mathematics", "spec_code": "8300", "qualification_code": "8300",
            "year": 2025, "series": "June", "paper_code": component, "official_paper_code": f"8300/{component}",
            "title": f"June 2025 · Paper 3 Calculator ({tier})", "tier": tier, "calculator": True,
            "total_marks": 80, "available_marks": 80, "coverage_status": "complete",
            "duration_minutes": 90, "catalogue_verified": True,
            "full_paper_pdf_url": sources["QP"]["url"], "full_mark_scheme_pdf_url": sources["MS"]["url"],
            "examiner_report_url": sources["WRE"]["url"], "official_source_url": sources["QP"]["url"],
            "assessment_resources": [{"kind": "formula_sheet", "label": f"AQA June 2025 Paper 3 {tier} formulae sheet",
                                      "url": sources["INS"]["url"]}],
        }
        assets, ids, questions, units = {}, {}, [], []

        def crop(name, kind, bands):
            filename = f"{name}.webp"
            assets[filename] = render(docs[kind], bands)[0]
            return f"assets/{SLUG}/{paper_id}/{filename}"

        for number, group in groups.items():
            qkey = f"Q{int(number):02}"
            parts = [row for row in group if row["marks"] is not None]
            context_bands = [row["region"] for row in group if row["marks"] is None]
            whole = len(parts) == 1 and not parts[0]["part"]
            context = {"official_resources": paper["assessment_resources"]}
            if not whole:
                context.update(full_question_image_url=crop(f"{qkey}_full", "QP", [row["region"] for row in group]),
                               full_scheme_pdf_url=sources["MS"]["url"])
            if context_bands:
                context["stem_image_url"] = crop(f"{qkey}_stem", "QP", context_bands)
            for index, row in enumerate(parts, 1):
                label, part, marks = (row[key] for key in ("label", "part", "marks"))
                tags, difficulty, dependencies, preview = reviewed[label]
                key = f"{qkey}_U{index:02}"
                qid = f"{paper_id}_{key}"
                ids[label] = qid
                practice_context = dict(context)
                if component == "3F" and label == "7(b)":
                    prior = docs["QP"][7]
                    facts = [line for line in pdf_lines(prior)
                             if re.fullmatch(r"Show that the total cost of Plan A for 24 months is £764[.]?", line.text)]
                    if len(facts) != 1:
                        raise ValueError("3F Q7(b) earlier printed cost differs")
                    x0, y0, x1, y1 = facts[0].box
                    prior_cost = region(prior, (x0 - 4, y0 - 4, x1 + 4, y1 + 4))
                    practice_context["intros"] = [{"label": "Plan A total printed in Question 7(a)",
                                                   "image_url": crop("Q07_plan_a_cost", "QP", [prior_cost]),
                                                   "source_regions": [prior_cost]}]
                question = {
                    **{key: paper[key] for key in ("paper_id", "subject_id", "board", "level", "subject", "spec_code",
                                                   "qualification_code", "year", "series", "tier", "paper_code", "calculator")},
                    "question_id": qid, "parent_question_id": f"{paper_id}_{qkey}", "question_number": number,
                    "subject_category": "STEM", "component": "3", "source_type": "real_past_paper",
                    "is_official_sample": False, "marks": marks, "estimated_minutes": max(1, round(marks * 90 / 80)),
                    "difficulty": difficulty, "primary_spec_points": [f"{PREFIX}_{tags[0]}"],
                    "crossover_spec_points": [f"{PREFIX}_{tag}" for tag in tags[1:]],
                    "preview_text": preview, "include_in_custom_pool": True, "context": practice_context,
                    "scheme_scope": "whole_question" if whole else "part", "scheme_question_number": number,
                    "content": {"question_image_url": crop(key, "QP", [row["region"]]),
                                "mark_scheme_image_url": crop(f"{key}_scheme", "MS", schemes[label])},
                    "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                                   "question_source_sha256": sources["QP"]["sha256"], "scheme_source_sha256": sources["MS"]["sha256"],
                                   "question_source_url": sources["QP"]["url"], "scheme_source_url": sources["MS"]["url"],
                                   "source_regions": [row["region"]], "scheme_regions": schemes[label],
                                   "context_regions": context_bands, "original_parts": [part],
                                   "original_tariff_indices": [index - 1], "part_scheme_check": "verified"},
                }
                if part:
                    question.update(part_label=part, scheme_part=part)
                if dependencies:
                    question["depends_on_question_ids"] = [ids[earlier] for earlier in dependencies]
                questions.append(question)
                report_pages = [section["pages"][0] for section in report["sections"]
                                if any(target["q"] == number and target.get("part", "") == part for target in section["targets"])]
                units.append({"question_part": label, "question_id": qid, "printed_marks": marks,
                              "question_page": row["region"]["page"], "scheme_pages": [band["page"] for band in schemes[label]],
                              "shared_context_pages": [band["page"] for band in context_bands], "scheme_method_caps": scheme_caps[label],
                              "report_pages": report_pages, "ordered_dependencies": dependencies})
        pack = write_pack(SLUG, paper, questions, assets, repo=output)

    path = f"{SLUG}/{paper_id}.json"
    write_json(output / "data/reports" / path, report)
    summary = {"paper_id": paper_id, "status": "complete", "printed_questions": 24, "printed_marks": 80,
               "scored_units": unit_count, "report_linked_headings": len(report["sections"]), "units": units}
    return pack, {"file": path, "sections": len(report["sections"])}, summary


def build(app, paper1, paper2, cache, output):
    add_replay_imports(app, paper1)
    from tools.boards.common.packs import write_json

    inventory = json.loads((PACKAGE / "official-sources.json").read_text())
    check_copyright(inventory, cache)
    spec_path = Path("data/specs/AQA_GCSE_MATH_8300.json")
    spec = updated_spec(paper2, spec_path)
    evidence, packs, reports = {}, [], {}
    for component in FORMS:
        sources = {row["file_name"].split("-")[2]: row for row in inventory["records"]
                   if re.fullmatch(fr"AQA-8300{component}-(QP|MS|WRE|INS)-JUN25\.PDF", row["file_name"], re.I)}
        if set(sources) != {"QP", "MS", "WRE", "INS"}:
            raise ValueError(f"Exact {component} official source set required")
        pack, report, details = build_form(component, sources, cache, output, spec)
        packs.append(pack)
        reports[details["paper_id"]] = report
        evidence[details["paper_id"]] = details
    write_json(output / spec_path, spec)
    write_json(output / "review-evidence.json", {"papers": evidence})
    write_json(output / "index-fragment.json", {"packs": packs, "reports": reports})
    payload = []
    for path in sorted([*output.glob("data/**/*.json"), output / "review-evidence.json", output / "index-fragment.json"]):
        raw = path.read_bytes()
        payload.append({"path": path.relative_to(output).as_posix(), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    write_json(output / "generated-digests.json", {"paper_ids": list(evidence), "files": payload})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--app", "--paper1", "--paper2", "--cache", "--output"):
        parser.add_argument(option, type=Path, required=True)
    options = parser.parse_args()
    output = options.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("--output must be new or empty")
    build(options.app.resolve(), options.paper1.resolve(), options.paper2.resolve(), options.cache.resolve(), output)
