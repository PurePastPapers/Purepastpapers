"""Complete the exact June 2025 8300/1F and 1H source packs without altering shared registries."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import re

from tools.aqagcsemaths.pilot import CODE, PREFIX, ROOT, SLUG, SUBJECT, load_pdf, require_cover
from tools.boards.aqa.maths import LABEL, LOST, TARIFF, pdf_lines, region, render
from tools.boards.common.packs import write_json, write_pack

TIERS = {"1F": ("Foundation", 40, 26), "1H": ("Higher", 32, 25)}
REVIEW = Path(__file__).with_name("june-review.tsv")
PART_START = re.compile(r"^(\([a-z]{1,3}\)(?:\s*\([a-z]{1,3}\))?)(?=\s|$)", re.I)
CONTINUATION = re.compile(r"^(\d+(?:\([a-z]+\))*)\s+cont\.?$", re.I)
REPORT_HEADING = re.compile(r"^Question (\d+)([a-z]?)$", re.I)
FOOT = re.compile(r"^(?:Turn over|END OF QUESTIONS)", re.I)
HIGHER_ONLY = {"A13", "G10", "P9"}
POINTS = {
    "N1": "Ordering and comparing numbers", "N3": "Operation order and inverse operations",
    "N6": "Integer powers and roots", "N7": "Roots and indices", "N8": "Exact values and surds",
    "N14": "Estimating and checking calculations", "N15": "Rounding and significant figures",
    "A2": "Substitution", "A4": "Manipulating algebraic expressions", "A6": "Algebraic equivalence and proof",
    "A11": "Quadratic graph features", "A12": "Graphs of functions", "A13": "Transforming graphs",
    "A14": "Graphs in context", "A18": "Quadratic equations and completing the square",
    "A21": "Forming equations", "A22": "Inequalities",
    "R4": "Writing and simplifying ratios", "R5": "Dividing amounts in a ratio",
    "R10": "Direct and inverse proportion", "R11": "Compound units", "R13": "Inverse relationships",
    "G2": "Ruler and compass constructions", "G3": "Angle relationships",
    "G7": "Transformations of shapes", "G9": "Circle terminology",
    "G10": "Circle theorems", "G11": "Coordinate geometry", "G12": "Properties of 3D solids",
    "G17": "Circles and volumes of solids", "G21": "Exact trigonometric values", "G24": "Translation vectors",
    "P1": "Frequency trees", "P4": "Exhaustive outcomes", "P6": "Sets and Venn diagrams",
    "P7": "Probability of equally likely outcomes", "P8": "Combined probability", "P9": "Conditional probability",
    "S2": "Statistical charts and diagrams", "S4": "Comparing distributions and averages",
}


def read_review():
    papers = defaultdict(dict)
    for line in REVIEW.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        comp, label, marks, tags, difficulty, dependencies, preview = line.split("|")
        points = tags.split(",")
        if label in papers[comp] or difficulty not in {"easy", "medium", "hard"} or (
                comp == "1F" and HIGHER_ONLY.intersection(points)):
            raise ValueError(f"Invalid reviewed tag or duplicate unit: {comp} {label}")
        dependencies = dependencies.split(",") if dependencies else []
        if any(part not in papers[comp] for part in dependencies):
            raise ValueError(f"Invalid dependency order: {comp} {label}")
        papers[comp][label] = {"marks": int(marks), "points": points, "difficulty": difficulty,
                               "dependencies": dependencies, "preview": preview}
    return papers


def printed_regions(doc):
    groups, scored = defaultdict(list), {}
    for page in list(doc)[1:]:
        lines = pdf_lines(page)
        if any(LOST.search(line.text) for line in lines):
            raise ValueError(f"Copyright omission on question-booklet page {page.number + 1}")
        anchors = []
        images = [item['bbox'] for item in page.get_image_info()]
        for line in lines:
            x, y, _, _ = line.box
            if not (41 <= x < 59 and 52 < y < 752 and line.bold and (ident := LABEL.match(line.text))):
                continue
            part = ident[2].replace(" ", "")
            if not part:
                adjacent = [match[1].replace(" ", "") for other in lines if 58 <= other.box[0] < 98 and
                            abs(other.box[1] - y) < 3 and (match := PART_START.match(other.text))]
                if len(adjacent) > 1:
                    raise ValueError(f"Ambiguous part glyph on paper page {page.number + 1}")
                part = adjacent[0] if adjacent else ""
            number = str(int(ident[1]))
            # In this edition numerators, indices and the first prompt line can
            # start above the left-margin label, notably 1H Q18 and Q19(a).
            top = max(45, y - 17)
            # If conservative glyph padding crosses an earlier embedded figure,
            # retain its full extent with the earlier context, then split in the gap.
            top = max([top] + [box[3] + 2 for box in images if box[1] < top < box[3] < y - 3])
            anchors.append((top, number, part))
        if not anchors:
            if any(TARIFF.search(line.text) for line in lines):
                raise ValueError(f"Source page {page.number + 1} has an unlabelled tariff")
            continue
        last = anchors[-1][0]
        foot = min((line.box[1] - 2 for line in lines if line.box[1] > last and FOOT.match(line.text)),
                   default=page.rect.height - 59)
        for index, (top, number, part) in enumerate(anchors):
            bottom = anchors[index + 1][0] - 1 if index + 1 < len(anchors) else foot
            body = [line for line in lines if top <= line.box[1] and line.box[3] <= bottom
                    and 39 <= line.box[0] and line.box[2] <= 542]
            tariffs = [int(mark) for line in body for mark in TARIFF.findall(line.text)]
            label = number + part
            if len(tariffs) > 1 or (tariffs and label in scored):
                raise ValueError(f"Tariff scope is ambiguous for {label}, page {page.number + 1}")
            band = region(page, (40, top, 539, bottom))
            record = {"label": label, "part": part, "marks": tariffs[0] if tariffs else None, "region": band}
            groups[number].append(record)
            if tariffs:
                scored[label] = record
            elif part:
                raise ValueError(f"Labelled part {label} has no visible tariff")
    return groups, scored


def code_totals(rows, expected, label):
    paths = []
    marks = 0
    for row in rows:
        title = (row[1] or "").strip()
        if re.match(r"^Alternative method\s+\d+\b", title, re.I):
            if marks:
                paths.append(marks)
            marks = 0
        if title.casefold() == "additional guidance":
            break
        if raw := row[2]:
            mark = CODE.fullmatch(raw.strip())
            if not mark:
                raise ValueError(f"{label}: unsupported primary mark code {raw!r}")
            marks += int(mark[1])
    if marks:
        paths.append(marks)
    if not paths or any(cap != expected for cap in paths):
        raise ValueError(f"{label}: scheme method tariffs {paths} differ from {expected}")
    return paths


def scheme_regions(doc, scored, component):
    regions, paths = {}, {}
    for page in list(doc)[4:]:
        for table in page.find_tables().tables:
            header, *rows = table.extract()
            if not header:
                continue
            continuation = CONTINUATION.fullmatch(" ".join((header[0] or "").split()))
            if continuation:
                label = continuation[1]
                if component != "1H" or label != "12" or page.number != 12 or label not in regions:
                    raise ValueError(f"Unreviewed continuation {label} on PDF page {page.number + 1}")
                rows.insert(0, header)
            elif header[0] == "Q" and header[2] == "Mark":
                labels = [row[0] for row in rows if row[0]]
                if len(labels) != 1 or labels[0] not in scored or labels[0] in regions:
                    raise ValueError(f"Invalid question column on scheme page {page.number + 1}: {labels}")
                label = labels[0]
            else:
                continue
            totals = code_totals(rows, scored[label]["marks"], label)
            paths.setdefault(label, []).extend(totals)
            x0, y0, x1, y1 = table.bbox
            band = region(page, (x0 - 1, y0 - 1, x1 + 1, y1 + 1))
            regions.setdefault(label, []).append(band)
    if regions.keys() != scored.keys():
        raise ValueError(f"Missing scheme rows: {sorted(scored.keys() - regions.keys())}")
    if component == "1H" and [r["page"] for r in regions["12"]] != [12, 13]:
        raise ValueError("Higher Q12 continuation geometry differs")
    return regions, paths


def linked_report(doc, paper, source, scored):
    labels = {}
    groups = {str(int(re.match(r"\d+", label)[0])) for label in scored}
    for page in doc:
        for line in pdf_lines(page):
            if line.box[0] > 69 or not (heading := REPORT_HEADING.fullmatch(line.text)):
                continue
            number, letter = heading.groups()
            label = number + (f"({letter})" if letter else "")
            if label in labels or (label not in scored and number not in groups):
                raise ValueError(f"Unexpected report reference {label}")
            labels[label] = page.number + 1
    if any(label not in labels and re.match(r"\d+", label)[0] not in labels for label in scored):
        raise ValueError("A question has neither exact nor honest whole-question report coverage")
    sections = []
    for label, page in labels.items():
        number = re.match(r"\d+", label)[0]
        target = {"q": number, **({"part": label[len(number):]} if label != number else {})}
        sections.append({"id": f"s{len(sections) + 1}", "heading": f"Question {label}", "targets": [target],
                         "pages": [page], "paras": []})
    return {
        "format": "examiner-report-text-v1", "paper_id": paper, "subject_id": SUBJECT,
        "source_kind": "examiner_report", "coverage_status": "page_only", "source_url": source["url"],
        "source_sha256": source["sha256"], "source_pages": len(doc), "general": {"pages": [], "paras": []},
        "sections": sections,
    }


def write_spec(repo):
    path = repo / "data/specs" / f"{SUBJECT}.json"
    spec = json.loads(path.read_text())
    for section in spec["sections"]:
        domain = section["id"].split("_")[-1]
        topics = section["topics"]
        if not topics:
            topics.append({"id": f"{PREFIX}_{domain}_TOPICS", "code": domain, "title": section["title"], "points": []})
        points = {point["code"]: point for point in topics[0]["points"]}
        for code, title in POINTS.items():
            if code.startswith(domain):
                points[code] = {"id": f"{PREFIX}_{code}", "title": title, "code": code,
                                **({"tier": "Higher"} if code in HIGHER_ONLY else {})}
        topics[0]["points"] = sorted(points.values(), key=lambda point: int(point["code"][1:]))
    spec["specification_version"] = "aqa-8300-june-2025-paper-1"
    write_json(path, spec)


def load_pilot(repo, paper_id):
    path = repo / "data/packs" / SLUG / f"{paper_id}.json"
    return json.loads(path.read_text())["papers"][0]


def build_paper(repo, cache, component, sources, reviewed):
    tier, unit_count, source_count = TIERS[component]
    pid = f"AQA_8300_2025_JUNE_{component}"
    with ExitStack() as stack:
        docs = {kind: stack.enter_context(load_pdf(entry, cache)) for kind, entry in sources.items()}
        for kind, doc in docs.items():
            require_cover(doc, component, "June", kind)
        groups, scored = printed_regions(docs["QP"])
        if list(scored) != list(reviewed) or len(scored) != unit_count or len(groups) != source_count:
            raise ValueError(f"{pid}: QP/review mismatch, {set(scored)^set(reviewed)}, unit count {len(scored)}")
        if any(item["marks"] != reviewed[label]["marks"] for label, item in scored.items()
               ) or sum(item["marks"] for item in scored.values()) != 80:
            raise ValueError(f"{pid}: printed tariffs differ from the exact table review")
        schemes, method_caps = scheme_regions(docs["MS"], scored, component)
        report = linked_report(docs["WRE"], pid, sources["WRE"], scored)
        base = load_pilot(repo, pid)
        paper = {key: value for key, value in base.items() if key != "question_ids"}
        paper.update(coverage_status="complete", available_marks=80)
        assets = {}
        def asset(name, doc, bands):
            filename = f"{name}.webp"
            assets[filename] = render(doc, bands)[0]
            return f"assets/{SLUG}/{pid}/{filename}"

        questions, records, ids = [], [], {}
        for number, group in groups.items():
            qkey = f"Q{int(number):02}"
            units = [row for row in group if row["marks"] is not None]
            stem = [row["region"] for row in group if row["marks"] is None]
            whole = len(units) == 1 and not units[0]["part"]
            full = [row["region"] for row in group]
            full_url = None if whole else asset(f"{qkey}_full", docs["QP"], full)
            stem_url = asset(f"{qkey}_stem", docs["QP"], stem) if stem else None
            for index, item in enumerate(units, 1):
                label, part, marks = item["label"], item["part"], item["marks"]
                review = reviewed[label]
                unit = f"{qkey}_U{index:02}"
                identity = f"{pid}_{unit}"
                ids[label] = identity
                context = {"official_resources": paper["assessment_resources"]}
                if full_url:
                    context.update(full_question_image_url=full_url, full_scheme_pdf_url=sources["MS"]["url"])
                if stem_url:
                    context.update(stem_image_url=stem_url)
                if component == "1H" and label == "17(b)":
                    tree_page = docs["QP"][13]
                    images = tree_page.get_image_info()
                    if len(images) != 1:
                        raise ValueError("Higher Q17 tree diagram layout changed")
                    x0, y0, x1, y1 = images[0]["bbox"]
                    tree = region(tree_page, (x0 - 4, y0 - 4, x1 + 4, y1 + 4))
                    context["figures"] = [{"label": "Question 17 probability tree", "source": "question_paper",
                                           "image_url": asset("Q17_tree", docs["QP"], [tree]),
                                           "source_regions": [tree]}]
                q = {
                    **{key: paper[key] for key in ("paper_id", "subject_id", "board", "level", "subject", "spec_code",
                                                   "qualification_code", "year", "series", "tier", "paper_code", "calculator")},
                    "question_id": identity, "parent_question_id": f"{pid}_{qkey}", "question_number": number,
                    "subject_category": "STEM", "component": "1", "source_type": "real_past_paper",
                    "is_official_sample": False, "marks": marks, "estimated_minutes": max(1, round(marks * 90 / 80)),
                    "difficulty": review["difficulty"], "primary_spec_points": [f"{PREFIX}_{review['points'][0]}"],
                    "crossover_spec_points": [f"{PREFIX}_{code}" for code in review["points"][1:]],
                    "preview_text": review["preview"], "include_in_custom_pool": True, "context": context,
                    "scheme_scope": "whole_question" if whole else "part", "scheme_question_number": number,
                    "content": {"question_image_url": asset(unit, docs["QP"], [item["region"]]),
                                "mark_scheme_image_url": asset(f"{unit}_scheme", docs["MS"], schemes[label])},
                    "provenance": {"review_status": "model_reviewed", "reviewer_type": "model",
                                   "question_source_sha256": sources["QP"]["sha256"],
                                   "scheme_source_sha256": sources["MS"]["sha256"],
                                   "question_source_url": sources["QP"]["url"], "scheme_source_url": sources["MS"]["url"],
                                   "source_regions": [item["region"]], "scheme_regions": schemes[label],
                                   "context_regions": stem, "original_parts": [part], "original_tariff_indices": [index - 1],
                                   "part_scheme_check": "verified"},
                }
                if part:
                    q.update(part_label=part, scheme_part=part)
                if review["dependencies"]:
                    q["depends_on_question_ids"] = [ids[previous] for previous in review["dependencies"]]
                records.append({"question_part": label, "question_id": identity, "printed_marks": marks,
                                "question_page": item["region"]["page"], "scheme_pages": [r["page"] for r in schemes[label]],
                                "scheme_method_caps": method_caps[label], "report_pages": [
                                    s["pages"][0] for s in report["sections"]
                                    if s["targets"][0]["q"] == number and s["targets"][0].get("part", part) == part],
                                "ordered_dependencies": review["dependencies"]})
                questions.append(q)
        write_pack(SLUG, paper, questions, assets, repo=repo)
        write_json(repo / "data/reports" / SLUG / f"{pid}.json", report)
    return {"paper_id": pid, "scored_units": len(questions), "source_questions": len(groups),
            "available_marks": 80, "printed_marks": 80, "status": "complete",
            "report_linked_headings": len(report["sections"]), "units": records}


def build(repo, cache):
    imports = repo / "data/imports" / SLUG
    reviewed = read_review()
    entries = json.loads((imports / "source-manifest.json").read_text())["records"]
    papers = {}
    for component in TIERS:
        documents = {kind: next(entry for entry in entries
                                if entry["file_name"].upper() == f"AQA-8300{component}-{kind}-JUN25.PDF")
                     for kind in ("QP", "MS", "WRE", "INS")}
        paper = build_paper(repo, cache, component, documents, reviewed[component])
        papers[paper["paper_id"]] = paper
    write_spec(repo)
    report_index_path = imports / "report-index-fragment.json"
    report_index = json.loads(report_index_path.read_text())
    coverage_path = imports / "coverage.json"
    coverage = json.loads(coverage_path.read_text())
    coverage["status"] = "june-paper-1-complete"
    coverage["held"] = ["November 2025 Paper 1 after Question 1", "All other 8300 papers, series and accessibility editions",
                        "AI marking pending separate evidence review"]
    for index, previous in enumerate(coverage["papers"]):
        if paper := papers.get(previous["paper_id"]):
            report_index[paper["paper_id"]]["sections"] = paper["report_linked_headings"]
            coverage["papers"][index] = {key: value for key, value in paper.items() if key != "units"}
    write_json(coverage_path, coverage)
    write_json(report_index_path, report_index)
    write_json(imports / "june-2025-paper-1-evidence.json", {"papers": papers})
    paths = [*repo.glob(f"data/{SLUG}-assets/*.json"), *repo.glob(f"data/packs/{SLUG}/*.json"),
             *repo.glob(f"data/reports/{SLUG}/*.json"), repo / "data/specs" / f"{SUBJECT}.json",
             repo / "data/papers" / f"{SUBJECT}.json", repo / "data/questions" / f"{SUBJECT}.json",
             *(path for path in imports.glob("*.json") if path.name != "file-digests.json")]
    files = []
    for path in sorted(paths):
        raw = path.read_bytes()
        files.append({"path": path.relative_to(repo).as_posix(), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    write_json(imports / "file-digests.json", {"files": files})
    for paper in papers.values():
        print(paper["paper_id"], paper["source_questions"], paper["scored_units"], paper["printed_marks"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--cache", type=Path, help="Folder with the exact original public PDFs")
    args = parser.parse_args()
    build(args.repo, args.cache)
