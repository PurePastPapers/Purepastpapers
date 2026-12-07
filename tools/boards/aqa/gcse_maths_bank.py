#!/usr/bin/env python3
"""Turn AQA GCSE Mathematics 8300 link-only papers into interactive practice packs.

python3 tools/boards/aqa/gcse_maths_bank.py --cache DIR [--paper PAPER_ID ...] [--dry-run]

Each resources_only paper in data/papers/AQA_GCSE_MATH_8300.json is matched to its
official question paper and mark scheme (official-resources.json, by URL). Printed
left-margin labels ("7", "7 (b)", "(a)") split the booklet; a label with exactly one
printed "[n marks]" tariff is a scored part and a label without one is shared context.
Scheme rows are the "Q | Answer | Mark | Comments" tables, split at each printed label
(continuations "7 cont" join the same label). A part is published only when it has a
single tariff and its own scheme rows; everything else stays on the official PDF and
is listed in data/imports/aqagcsemaths/coverage-archive.json.

Topic tags (DfE/AQA statement codes) come from tools/boards/aqa/maths_tags.py, a
nearest-neighbour model over model-reviewed 1MA1 and June 2025 8300 tags, and are
recorded as provenance review_status "auto_tagged".
"""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.boards.aqa.maths import LOST, TARIFF, pdf_lines, region, render  # noqa: E402
from tools.boards.aqa.gcse_stem_bank import fetch, INDEX  # noqa: E402
from tools.boards.aqa.maths_tags import Tagger  # noqa: E402
from tools.boards.common.packs import write_json, write_pack  # noqa: E402

SID, SLUG, PREFIX = "AQA_GCSE_MATH_8300", "aqagcsemaths", "AQA_GCSE_MATH"
LABEL = re.compile(r"^(\d{1,2})\s*((?:\(\s*[a-z]{1,4}\s*\)\s*)*)(?=\s|$)", re.I)
PART_START = re.compile(r"^((?:\(\s*[a-z]{1,4}\s*\)\s*)+)(?=\s|$)", re.I)
SCHEME_LABEL = re.compile(r"^(\d{1,2})\s*((?:\(\s*[a-z]{1,4}\s*\)\s*)*)\s*(cont(?:inued|\.|’d|'d|d)?)?$", re.I)
FOOT = re.compile(r"^(?:Turn over|END OF QUESTIONS|\*\d+\*|IB/|Do not write|outside the|box$)", re.I)
VERSION = "aqa-8300-archive-v1"


def norm(number, part):
    return str(int(number)) + re.sub(r"\s+", "", part or "").lower()


def question_units(doc):
    """Return ordered labels with their bands and tariffs, plus issues."""
    labels, issues = [], []
    for page in list(doc)[1:]:
        lines = [ln for ln in pdf_lines(page) if 40 < ln.box[1] < page.rect.height - 50]
        if any(LOST.search(line.text) for line in lines):
            issues.append(f"page {page.number + 1}: copyright omission")
        images = [item["bbox"] for item in page.get_image_info()]
        anchors = []
        for line in lines:
            x, y = line.box[0], line.box[1]
            if not (40 <= x < 59 and line.bold and (ident := LABEL.match(line.text))):
                continue
            part = ident[2]
            if not part.strip():
                adjacent = [m[1] for other in lines if 58 <= other.box[0] < 98 and abs(other.box[1] - y) < 3
                            and (m := PART_START.match(other.text))]
                part = adjacent[0] if len(adjacent) == 1 else ""
            top = max(45, y - 17)
            top = max([top] + [b[3] + 2 for b in images if b[1] < top < b[3] < y - 3])
            anchors.append((top, norm(ident[1], part)))
        foot = min((ln.box[1] - 2 for ln in lines if ln.box[1] > 600 and re.match(r"^(?:Turn over|END OF QUESTIONS)", ln.text, re.I)),
                   default=page.rect.height - 59)
        first = anchors[0][0] if anchors else foot
        body = [ln for ln in lines if 45 <= ln.box[1] and ln.box[3] <= first and 39 <= ln.box[0] < 530
                and not FOOT.match(ln.text)]
        drawn = [b for b in images if b[1] < first and b[3] > 50]
        if (body or drawn) and labels:
            # Continuation of the previous label at the top of a new page.
            tariffs = [int(m) for ln in body for m in TARIFF.findall(ln.text)]
            prev = labels[-1]
            lo = min([ln.box[1] for ln in body] + [b[1] for b in drawn]) - 3
            hi = max([ln.box[3] for ln in body] + [b[3] for b in drawn]) + 4
            prev["bands"].append(region(page, (40, max(45, lo), 539, min(first - 1, hi))))
            prev["tariffs"].extend(tariffs)
            prev["text"] += " " + " ".join(ln.text for ln in body)
        for index, (top, label) in enumerate(anchors):
            bottom = anchors[index + 1][0] - 1 if index + 1 < len(anchors) else foot
            inside = [ln for ln in lines if top <= ln.box[1] and ln.box[3] <= bottom and 39 <= ln.box[0]
                      and ln.box[2] <= 542 and not FOOT.match(ln.text)]
            tariffs = [int(m) for ln in inside for m in TARIFF.findall(ln.text)]
            band = region(page, (40, top, 539, bottom))
            if labels and labels[-1]["label"] == label:
                labels[-1]["bands"].append(band)
                labels[-1]["tariffs"].extend(tariffs)
                continue
            labels.append({"label": label, "number": re.match(r"\d+", label)[0], "page": page.number + 1,
                           "bands": [band], "tariffs": tariffs,
                           "text": " ".join(ln.text for ln in inside if not TARIFF.fullmatch(ln.text.strip()))})
    return labels, issues


def scheme_rows(doc):
    """Map printed scheme labels to table regions."""
    regions = defaultdict(list)
    last = None
    for page in doc:
        try:
            tables = page.find_tables().tables
        except Exception:
            continue
        for table in tables:
            texts = table.extract()
            rows = table.rows
            if not texts or not texts[0]:
                continue
            header = [(c or "").strip() for c in texts[0]]
            if "Mark" not in header and not (last and regions.get(last)):
                continue
            segments, start, current = [], None, None
            for cells, row in zip(texts, rows):
                first = " ".join((cells[0] or "").split()) if cells else ""
                if first == "Q":
                    if current is not None:
                        segments.append((current, start, row.bbox[1]))
                        current = None
                    start = row.bbox[1]
                    continue
                match = SCHEME_LABEL.fullmatch(first) if first else None
                if match:
                    label = norm(match[1], match[2])
                    if current is not None and label != current:
                        segments.append((current, start, row.bbox[1]))
                        start = None
                    if current != label:
                        current, start = label, start if start is not None else row.bbox[1]
                elif current is None and start is None and last is not None and "Mark" not in header:
                    current, start = last, row.bbox[1]
                elif current is None and start is None and last is not None and first == "":
                    current, start = last, row.bbox[1]
            if current is not None:
                segments.append((current, start, table.bbox[3]))
            x0, _, x1, _ = table.bbox
            for label, top, bottom in segments:
                if bottom - top > 6:
                    regions[label].append(region(page, (x0 - 1, top - 1, x1 + 1, bottom + 1)))
                last = label
    return regions


def unit_id(pid, label):
    number, part = re.match(r"(\d+)(.*)", label).groups()
    suffix = "_".join(p.upper() for p in re.findall(r"[a-z]+", part))
    return f"{pid}_Q{int(number):02}" + (f"_{suffix}" if suffix else "")


def preview(text):
    text = re.sub(r"\s+", " ", re.sub(r"\[\d+ marks?\]|Answer|_{3,}|\.{4,}", " ", text)).strip()
    return (text[:87] + "…") if len(text) > 88 else text


def build_paper(paper, files, tagger, leaves):
    qpath, mpath = files
    pid, tier = paper["paper_id"], paper["tier"]
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as sdoc:
        labels, issues = question_units(qdoc)
        schemes = scheme_rows(sdoc)
        stems, stem_text = defaultdict(list), {}
        records, assets, holds = [], {}, {}
        total = paper["total_marks"]
        lost = any("copyright" in i for i in issues)
        for item in labels:
            label, number = item["label"], item["number"]
            if not item["tariffs"]:
                stems[number].extend(item["bands"])
                stem_text[number] = stem_text.get(number, "") + " " + item["text"]
                continue
            if len(item["tariffs"]) > 1:
                holds[label] = f"{len(item['tariffs'])} tariffs in one printed band"
                continue
            if label not in schemes:
                holds[label] = "no scheme row with this printed label"
                continue
            if lost and re.search(r"not reproduced|copyright", item["text"], re.I):
                holds[label] = "copyright material removed"
                continue
            marks = item["tariffs"][0]
            tags = [t for t in tagger.tags(item["text"], stem_text.get(number, "")) if t in leaves]
            if not tags:
                holds[label] = "no topic tag"
                continue

            def asset(doc, bands, name):
                if name not in assets:
                    assets[name] = render(doc, bands)[0]
                return f"assets/{SLUG}/{pid}/{name}"

            qid = unit_id(pid, label)
            name = qid.removeprefix(pid + "_")
            try:
                ctx = {"full_question_pdf_url": f"{paper['full_paper_pdf_url']}#page={item['page']}",
                       "full_scheme_pdf_url": paper["full_mark_scheme_pdf_url"], "official_scheme_required": True}
                if stems.get(number):
                    key = sha256(json.dumps(stems[number]).encode()).hexdigest()[:16]
                    ctx["stem_image_url"] = asset(qdoc, stems[number], f"CTX_{key}.webp")
                content = {"question_html": "", "mark_scheme_html": "",
                           "question_image_url": asset(qdoc, item["bands"], f"{name}.webp"),
                           "mark_scheme_image_url": asset(sdoc, schemes[label], f"{name}_scheme.webp")}
            except Exception as error:
                holds[label] = f"render: {str(error)[:80]}"
                continue
            records.append({
                **{k: paper[k] for k in ("subject_id", "subject", "level", "board", "qualification_code", "spec_code",
                                         "year", "series", "tier")},
                "paper_id": pid, "paper_code": paper["paper_code"], "calculator": not paper["paper_code"].startswith("1"),
                "question_id": qid, "parent_question_id": f"{pid}_Q{int(number):02}", "question_number": number,
                "part_label": label, "component": paper["paper_code"][0], "subject_category": "STEM",
                "source_type": paper.get("paper_type", "real_past_paper"),
                "is_official_sample": bool(paper.get("is_official_sample")), "marks": marks,
                "estimated_minutes": max(1, round(marks * 1.1)),
                "difficulty": "easy" if marks < 3 else "medium" if marks < 5 else "hard",
                "primary_spec_points": [f"{PREFIX}_{tags[0]}"],
                "crossover_spec_points": [f"{PREFIX}_{t}" for t in tags[1:]],
                "preview_text": preview(item["text"]) or leaves[tags[0]], "include_in_custom_pool": True,
                "scheme_scope": "part", "scheme_question_number": label, "depends_on_question_ids": [],
                "context": ctx, "content": content,
                "provenance": {"review_status": "auto_tagged", "reviewer_type": "script",
                               "original_parts": [label], "printed_tariffs": [marks],
                               "question_source_sha256": sha256(qpath.read_bytes()).hexdigest(),
                               "scheme_source_sha256": sha256(mpath.read_bytes()).hexdigest(),
                               "source_regions": item["bands"], "scheme_regions": schemes[label],
                               "official_codes": tags, "extraction_version": VERSION},
            })
    available = sum(r["marks"] for r in records)
    return records, assets, {"paper": pid, "officialTotalMarks": total, "scoredMarks": available,
                             "parts": sum(1 for i in labels if i["tariffs"]), "scoredParts": len(records),
                             "issues": issues, "holds": holds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--paper", action="append", default=[])
    parser.add_argument("--min-share", type=float, default=.5)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    data = ROOT / "data"
    spec = json.loads((data / "specs" / f"{SID}.json").read_text())
    leaves = {p["code"]: p["title"] for s in spec["sections"] for t in s["topics"] for p in t["points"]}
    tagger = Tagger(leaves)
    by_url = {r["url"]: r for q in json.loads(INDEX.read_text())["qualifications"].values() for r in q["resources"]}
    papers_path = data / "papers" / f"{SID}.json"
    papers = json.loads(papers_path.read_text())
    index_path = data / "packs" / "index.json"
    index = json.loads(index_path.read_text())
    listed = {e["file"] for e in index["packs"]}
    coverage_path = data / "imports" / SLUG / "coverage-archive.json"
    coverage = json.loads(coverage_path.read_text()) if coverage_path.exists() else {"papers": {}}
    for paper in papers:
        pid = paper["paper_id"]
        if (args.paper and pid not in args.paper) or not paper.get("resources_only"):
            continue
        if (data / "packs" / SLUG / f"{pid}.json").exists():
            continue
        try:
            files = [fetch(u, args.cache / by_url[u]["filename"]) for u in
                     (paper["full_paper_pdf_url"], paper["full_mark_scheme_pdf_url"])]
            records, assets, cov = build_paper(paper, files, tagger, leaves)
        except Exception as error:
            coverage["papers"][pid] = {"paper": pid, "error": str(error)[:300]}
            print(pid, "ERROR", str(error)[:160])
            continue
        coverage["papers"][pid] = cov
        print(pid, f"{len(records)}/{cov['parts']} parts", f"{cov['scoredMarks']}/{cov['officialTotalMarks']} marks")
        if args.dry_run or not records or cov["scoredMarks"] < args.min_share * cov["officialTotalMarks"]:
            continue
        pack_paper = {k: v for k, v in paper.items() if k != "resources_only"}
        pack_paper.update(calculator=not paper["paper_code"].startswith("1"),
                          question_ids=[r["question_id"] for r in records], available_marks=cov["scoredMarks"],
                          coverage_status="complete" if cov["scoredMarks"] == cov["officialTotalMarks"] else "partial")
        entry = write_pack(SLUG, pack_paper, records, assets)
        if entry["file"] not in listed:
            index["packs"].append(entry)
            listed.add(entry["file"])
        paper.pop("resources_only", None)
        paper["question_ids"] = []
    if not args.dry_run:
        write_json(papers_path, papers)
        write_json(index_path, index)
        write_json(coverage_path, coverage)


if __name__ == "__main__":
    main()
