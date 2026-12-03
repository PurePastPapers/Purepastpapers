#!/usr/bin/env python3
"""Extract source-labelled examiner feedback and an integration index fragment."""
import argparse
from collections import Counter
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re

import fitz

from catalogue import ROOT, SUBJECTS, write_json

REPORTS = ROOT / "data/reports"
extractor_spec = spec_from_file_location("ppp_report_extractor", ROOT / "tools/reports/extract.py")
extractor = module_from_spec(extractor_spec)
extractor_spec.loader.exec_module(extractor)
base_heading_targets = extractor.parse_heading
QUESTION = re.compile(r"^Questions?\s*\d{1,2}", re.I)
RANGE = re.compile(r"^Question (\d{1,2})\s*\(([a-h])\)\s*\(?(i{1,3})\)?\s*[–-]\s*\(?(i{1,3})\)?\s*$", re.I)
SPANISH_REFERENCE = re.compile(
    r"\bQ\s*(?:10|0?[1-9])(?!\d)(?:\([a-zivx]+\))*"
    r"(?:\s*(?:,|and|or)\s*\([a-zivx]+\))*", re.I,
)
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡])")


def explicitly_numbered_comments(path):
    """Return only sentences with explicit publisher reference(s).

    Recent Spanish Paper 1 reports discuss parts within paragraphs. A full
    paragraph can change scope midstream, so each excerpt ends at its sentence
    boundary. An isolated reference at the end of a page is left to the full PDF.
    """
    seen = set()
    result = []
    with fitz.open(path) as doc:
        for number, page in enumerate(doc, 1):
            if number < 3:
                continue
            for block in page.get_text("blocks"):
                if block[6] != 0:
                    continue
                sentences = SENTENCE_BOUNDARY.split(" ".join(block[4].split()))
                for index, sentence in enumerate(sentences):
                    explicit = list(SPANISH_REFERENCE.finditer(sentence))
                    if not explicit:
                        continue
                    targets = {}
                    for reference in explicit:
                        label = reference.group()
                        for target in base_heading_targets(label) or []:
                            targets[target["q"], target["part"]] = target
                    if not targets:
                        continue
                    if len(sentence) < 20 and index + 1 < len(sentences):
                        following = sentences[index + 1]
                        if not SPANISH_REFERENCE.search(following):
                            sentence = f"{sentence} {following}"
                    if len(sentence) < 38 or sentence in seen:
                        continue
                    seen.add(sentence)
                    title = " and ".join(f"Q{q}{part}" for q, part in targets)
                    result.append({"id": f"inline{len(result) + 1}", "heading": title,
                                   "targets": list(targets.values()), "pages": [number],
                                   "paras": [{"k": "p", "t": sentence}], "figures": []})
    return result


def heading_targets(line):
    match = RANGE.fullmatch(line)
    if not match:
        return base_heading_targets(line)
    question, letter, first, last = match.groups()
    return [{"q": question, "part": f"({letter.lower()})({'i' * count})"}
            for count in range(len(first), len(last) + 1)]


def layouts(path):
    with fitz.open(path) as doc:
        if doc.is_encrypted or not doc.permissions & fitz.PDF_PERM_COPY:
            raise ValueError(f"{path.name}: PDF does not permit text extraction")
        for i, page in enumerate(doc, 1):
            lines = []
            blocks = page.get_text("dict", flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"]
            for block in blocks:
                for line in block["lines"]:
                    if line["dir"] != (1.0, 0.0):
                        continue
                    spans = line["spans"]
                    text = " ".join("".join(span["text"] for span in spans).split())
                    if not text:
                        continue
                    left, top, right, bottom = line["bbox"]
                    if right < 0 or left >= page.rect.width or top >= page.rect.height or bottom < 0:
                        continue
                    size = max(span["size"] for span in spans)
                    bold = any(span["flags"] & fitz.TEXT_FONT_BOLD for span in spans)
                    lines.append({"text": text, "top": max(top, 0), "left": max(left, 0), "right": right,
                                  "width": right - left, "height": bottom - top,
                                  "bold": bold, "size": size, "math": False})
            images = [
                dict(top=image["bbox"][1], left=image["bbox"][0], width=image["bbox"][2] - image["bbox"][0],
                     height=image["bbox"][3] - image["bbox"][1])
                for image in page.get_image_info()
            ]
            yield {"number": i, "width": page.rect.width, "height": page.rect.height,
                   "lines": lines, "images": images}


def report_for(paper, record, cache):
    path = cache / record["file_name"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(f"{path.name}: source checksum mismatch")
    pages = list(layouts(path))
    extractor.PAGE_WIDTHS.clear()
    extractor.PAGE_WIDTHS.update({page["number"]: page["width"] for page in pages})
    raw = extractor.split_report(pages)
    genuine_headings = Counter(
        line["text"] for page in pages for line in page["lines"]
        if QUESTION.match(line["text"]) and heading_targets(line["text"])
    )
    for section in raw["sections"]:
        section.pop("_regions", None)
    sections = [
        section for section in raw["sections"]
        if genuine_headings[section["heading"]] and section["targets"] == heading_targets(section["heading"])
    ]
    if paper["official_paper_code"] == "9SP0/01":
        inline = explicitly_numbered_comments(path)
        directed = [section for section in inline if any(target["part"] for target in section["targets"])]
        sections.extend(directed if sections else inline)
        sections.sort(key=lambda section: section["pages"][0])
    for key in ("general", "summary"):
        if key in raw:
            raw[key].pop("_regions", None)
    return {
        "format": "examiner-report-text-v1",
        "extractor_version": "edexcel-humanities-1",
        "paper_id": paper["paper_id"],
        "subject_id": paper["subject_id"],
        "source_url": record["url"],
        "source_sha256": record["sha256"],
        "source_pages": len(pages),
        "review_status": "publisher_heading_checked",
        "coverage_status": "partial",
        **{key: raw[key] for key in ("general", "summary") if key in raw},
        "sections": sections,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    cache = args.cache / "files"
    extractor.parse_heading = heading_targets
    for subject, (sid, _, _, _, _) in SUBJECTS.items():
        imports = ROOT / "data/imports" / f"edexcel-{subject}"
        manifest = json.loads((imports / "inventory.json").read_text())
        records = {row["url"]: row for row in manifest["records"] if row["availability"] == "verified_public_pdf"}
        papers = json.loads((ROOT / "data/papers" / f"{sid}.json").read_text())
        slug = f"edexcel{subject}"
        index = {"papers": {}}
        for paper in papers:
            if paper.get("resources_only"):
                continue
            url = paper.get("examiner_report_url")
            if not url or url not in records:
                continue
            parsed = report_for(paper, records[url], cache)
            if not parsed["sections"]:
                continue
            filename = f"{slug}/{paper['paper_id']}.json"
            write_json(REPORTS / filename, parsed)
            index["papers"][paper["paper_id"]] = {"file": filename, "sections": len(parsed["sections"])}
        write_json(imports / "report-index.json", index)
        print(subject, len(index["papers"]), "reports;", sum(item["sections"] for item in index["papers"].values()), "scoped sections")


if __name__ == "__main__":
    main()
