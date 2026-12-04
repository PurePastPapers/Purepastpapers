"""Build the Trilogy topic hierarchy from AQA's PDF outline."""
from hashlib import sha1, sha256
import re

import fitz

from tools.boards.common.cache import fetch_bytes
from tools.boards.common.packs import ROOT, write_json
from .sources import CACHE, DISCIPLINES

SUBJECT_ID = "AQA_GCSE_COMBSCI_8464"
OUTLINE = "https://www.aqa.org.uk/files/resources.science.specifications.AQA-8464-SP-2016_PDF/a18ef3788335dcf75e16c61df6a5149710ec04e8.pdf"
OUTLINE_SHA1 = "a18ef3788335dcf75e16c61df6a5149710ec04e8"
OUTLINE_PDF = CACHE / "specification.pdf"
SPEC_FILE = ROOT / "data" / "specs" / f"{SUBJECT_ID}.json"
HEADING = re.compile(r"([456]\.\d+(?:\.\d+)*)\s+(.+)")
PRACTICAL = re.compile(r"(10\.2\.(\d+))\s+Required practical activity\s+\d+", re.I)
SUBJECT_SECTION = dict(zip("456", DISCIPLINES.values()))
PAPER_ONE = {"4": 4, "5": 5, "6": 4}
PRACTICAL_SUBJECT = {"4": range(1, 8), "5": range(8, 14), "6": range(14, 22)}


def read_outline():
    data = OUTLINE_PDF.read_bytes() if OUTLINE_PDF.exists() else fetch_bytes(OUTLINE)
    if not data.startswith(b"%PDF-") or sha1(data).hexdigest() != OUTLINE_SHA1:
        raise ValueError("Official specification edition differs from the expected PDF")
    if not OUTLINE_PDF.exists():
        OUTLINE_PDF.write_bytes(data)
    with fitz.open(stream=data, filetype="pdf") as document:
        for _, heading, page in document.get_toc():
            text = " ".join(heading.split())
            if match := HEADING.fullmatch(text):
                yield match[1], match[2], page
            if match := PRACTICAL.fullmatch(text):
                yield match[1], f"Required practical activity {match[2]}", page


def reference(code, page, science, title):
    parts = code.split(".")
    topic = int(parts[1])
    suffix = next(key for key, value in DISCIPLINES.items() if value == science)
    if parts[0] in SUBJECT_SECTION:
        papers = (1, 2) if title == "Key ideas" or (parts[0] == "5" and topic <= 3) else (
            (1,) if topic <= PAPER_ONE[parts[0]] else (2,))
    else:
        papers = (1, 2)
    return {"code": code, "source_pages": [page],
            "component_codes": [f"8464/{suffix}/{paper}{tier}" for paper in papers for tier in "FH"]}


def point(code, title, page, science):
    return {"id": f"{SUBJECT_ID}_{code}", "code": code, "title": title,
            "official_reference": reference(code, page, science, title)}


def build_spec():
    headings = {code: (title, page) for code, title, page in read_outline()}
    written, sections = {}, []
    for key, science in SUBJECT_SECTION.items():
        topics = []
        for code, (title, page) in headings.items():
            if not code.startswith(key + ".") or code.count(".") != 1:
                continue
            points = []
            children = [child for child in headings if child.startswith(code + ".")]
            parents = {child.rpartition(".")[0] for child in children}
            for child in (c for c in children if c not in parents):
                label, number = headings[child]
                points.append(point(child, label, number, science))
            if not points:
                points.append(point(code, title, page, science))
            topics.append({"id": f"{SUBJECT_ID}_TOPIC_{code}", "title": title, "code": code,
                           "kind": "topic", "points": points})
        practical_points = []
        for number in PRACTICAL_SUBJECT[key]:
            code = f"10.2.{number}"
            title, page = headings[code]
            row = point(code, title, page, science)
            practical_points.append(row)
            written[f"RPA{number}"] = row
        topics.append({"id": f"{SUBJECT_ID}_{key}_PRACTICAL", "title": "Required practical activities",
                       "kind": "topic", "points": practical_points})
        sections.append({"id": f"{SUBJECT_ID}_{key}", "title": science, "topics": topics})

    leaves = [row for sec in sections for topic in sec["topics"] for row in topic["points"]]
    if len(leaves) < 220 or len({row["id"] for row in leaves}) != len(leaves):
        raise ValueError("Unexpected AQA Trilogy specification outline")
    write_json(SPEC_FILE, {"subject_id": SUBJECT_ID, "specification_version": "8464",
                          "official_source_url": OUTLINE, "review_status": "source_extracted_official_pdf_outline",
                          "source_document_sha256": sha256(OUTLINE_PDF.read_bytes()).hexdigest(),
                          "order_status": "verified", "sections": sections,
                          "point_order": [row["id"] for row in leaves]})
    return {**{row["code"]: row for row in leaves}, **written}
