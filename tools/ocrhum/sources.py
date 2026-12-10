#!/usr/bin/env python3
"""Verify official OCR humanities sources and write integration fragments.

Run from the repository root with python -m tools.ocrhum.sources CACHE.
CACHE contains the four CODE-assessment.html index snapshots, and sources/
contains the linked publisher PDFs, with specifications named CODE-spec.pdf.
Use tools/boards/ocr/discover.py to discover and acquire originals.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

import fitz

from tools.boards.common.packs import ROOT, write_json
from tools.boards.ocr.discover import documents_in, listed_papers

CONFIG = Path(__file__).with_name("qualifications.json")
CHECKED_AT = "2026-12-03"


def read_json(path):
    return json.loads(path.read_text())


def compact(text):
    return " ".join(text.split())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paper_cover(pdf, code, component, expected, is_sample, year):
    for page in pdf:
        if page.number > 5:
            break
        if page.rect.width > page.rect.height:
            continue
        text = compact(page.get_text())
        maximum = re.search(r"total mark(?:s)? for this paper is\s+(\d+)", text, re.I)
        if not maximum:
            continue
        if not re.search((rf"(?:{code}\s*/\s*|Unit\s+|\b){component}\b" if component[0].isalpha() else rf"{code}\s*/\s*{component}\b"), text):
            raise ValueError("Question paper component differs from the listing")
        if int(maximum[1]) != expected:
            raise ValueError(f"Cover maximum {maximum[1]} differs from the specification ({expected})")
        if not is_sample and str(year) not in text:
            raise ValueError("Question paper year differs from the listing")
        return page.number + 1
    if component[0].isalpha() and not is_sample:
        # Some public OCR PDFs (e.g. H505 Oct 2021) omit the cover; accept the running header instead.
        # The returned "cover" is then the page before the first question page (0 if it is page 1).
        header = re.compile(rf"\b{component}/01 (?:Jan|Jun|Oct|Nov)(\d\d)\b")
        for page in pdf:
            if page.number > 2:
                break
            if (m := header.search(compact(page.get_text()))) and str(year).endswith(m[1]):
                return page.number  # no cover: questions start on this page
    raise ValueError("No verified question cover")


def scheme_cover(pdf, code, component, is_sample, year, offset):
    for page in pdf:
        if page.number + 1 <= offset:
            continue
        text = compact(page.get_text())
        if not re.search(r"mark scheme|marking scheme", text, re.I):
            continue
        if not re.search((rf"(?:{code}\s*/\s*|Unit\s+|\b){component}\b" if component[0].isalpha() else rf"{code}\s*/\s*{component}\b"), text):
            continue
        if is_sample or str(year) in text:
            return page.number + 1
        if page.number > 4:
            break
    raise ValueError("No verified mark-scheme cover")


def download_paper(cfg, source):
    docs = source["documents"]
    component = source["component"]
    suffix = ("Official specimen" if source["is_sample"]
              else f'{source["series"]} {source["year"]}')
    paper = {
        "paper_id": source["paper_id"], "subject_id": cfg["id"], "subject": cfg["subject"],
        "paper_type": "real_past_paper", "board": "OCR", "level": "A-Level",
        "spec_code": source["qualification_code"], "qualification_code": source["qualification_code"],
        "is_as": False, "is_sample": False, "is_official_sample": source["is_sample"],
        "year": source["year"], "series": source["series"], "paper_code": component,
        "official_paper_code": f'{source["qualification_code"]}/{component}',
        "title": f'{suffix} · {source["component_title"]}',
        "total_marks": source["max_marks"], "duration_minutes": source["duration_minutes"],
        "catalogue_verified": True, "resources_only": True, "question_ids": [],
        "official_source_url": docs["question_paper"]["url"],
        "full_paper_pdf_url": docs["question_paper"]["url"],
        "full_mark_scheme_pdf_url": docs["mark_scheme"]["url"],
    }
    if docs["question_paper"]["url"] == docs["mark_scheme"]["url"]:
        paper["full_paper_pdf_url"] += f'#page={docs["question_paper"]["cover_page"]}'
        paper["full_mark_scheme_pdf_url"] += f'#page={docs["mark_scheme"]["cover_page"]}'
    for document, field in (("examiner_report", "examiner_report_url"),
                            ("insert", "insert_pdf_url")):
        if docs.get(document, {}).get("sha256"):
            paper[field] = docs[document]["url"]
    for document, label in (("answer_booklet", "Official answer booklet (PDF)"),
                            ("erratum", "Official correction (PDF)")):
        if docs.get(document, {}).get("sha256"):
            paper.setdefault("assessment_resources", []).append(
                {"kind": document, "url": docs[document]["url"], "label": label})
    return paper


def inventory(cache, code, cfg):
    base_url = f'https://www.ocr.org.uk/qualifications/as-and-a-level/{cfg["path"]}/'
    assessment_url = base_url + "assessment/"
    codes = cfg.get("component_codes") or [f"{i:02}" for i in range(1, len(cfg["components"]) + 1)]
    components = {c: {"title": title, "marks": marks, "minutes": minutes}
                  for c, (title, marks, minutes) in zip(codes, cfg["components"], strict=True)}
    page = cache / f"{code}-assessment.html"
    papers = listed_papers(page.read_text(), {"qualification_code": code, "components": components})
    if not papers:
        raise ValueError(f"{code}: no published papers found")
    cached = cache / "sources"
    spec = cached / f"{code}-spec.pdf"
    specification = {
        "url": f'https://www.ocr.org.uk/Images/{cfg["specification"]}',
        "version": cfg["version"], "sha256": sha256(spec),
        "qualification_number": cfg["qualification_number"],
    }
    if not specification["qualification_number"]:
        specification.pop("qualification_number")
    catalogue = []
    for paper in papers:
        for doc in documents_in(paper):
            path = cached / doc["file_name"]
            if path.is_file() and path.open("rb").read(5) == b"%PDF-":
                with fitz.open(path) as pdf:
                    doc.update(availability="verified_public_pdf", verified_at=CHECKED_AT,
                               sha256=sha256(path), bytes=path.stat().st_size, pages=len(pdf))
            else:
                doc["availability"] = "listed_pdf_unverified"
        docs = paper["documents"]
        question, scheme = (docs.get(k, {}) for k in ("question_paper", "mark_scheme"))
        try:
            if not question.get("sha256") or not scheme.get("sha256"):
                raise ValueError("Question paper or mark scheme unavailable in the verified cache")
            with fitz.open(cached / question["file_name"]) as qp:
                cover = paper_cover(qp, code, paper["component"], paper["max_marks"],
                                    paper["is_sample"], paper["year"])
            paired = question["url"] == scheme["url"]
            with fitz.open(cached / scheme["file_name"]) as ms:
                scheme_page = scheme_cover(ms, code, paper["component"], paper["is_sample"],
                                           paper["year"], cover if paired else 0)
            question["cover_page"] = cover
            scheme["cover_page"] = scheme_page
            if paired:
                question["last_page"] = scheme_page - 1
            catalogue.append(download_paper(cfg, paper))
        except ValueError as error:
            paper["catalogue_status"] = str(error)
    register = {
        "qualification": code, "subject_id": cfg["id"], "checked_at": CHECKED_AT,
        "first_exam": cfg["first_exam"], "assessment_url": assessment_url,
        "specification": specification, "papers": papers,
        **{key: cfg[key] for key in ("last_exam", "successor", "first_teach") if key in cfg},
    }
    subject = {
        "subject_id": cfg["id"], "subject": cfg["subject"], "board": "OCR",
        "level": "A-Level", "spec_code": code, "sp_prefix": f"OCR_{code}", "id_stem": f"OCR_{code}",
        "spec_notes": f'{cfg["version"]} · first assessment {cfg["first_exam"]}',
        "subject_category": cfg["category"], "category_group": cfg.get("category_group", "humanities"),
        "official_url": assessment_url, "has_catalogue": bool(catalogue), "has_written_exam": True,
        "grade_scheme": "alevel", "extra_hard": False, "practice_modes": [],
        "qualifications": [{"code": code, "label": "A-Level"}],
    }
    if cfg["first_exam"] > int(CHECKED_AT[:4]):
        subject["grade_policy"] = "raw_marks_only"
    return register, subject, catalogue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--code", choices=tuple(read_json(CONFIG)), action="append")
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    for code, cfg in read_json(CONFIG).items():
        if args.code and code not in args.code:
            continue
        register, subject, archive = inventory(args.cache, code, cfg)
        dest = args.output / "data/imports" / cfg["slug"]
        write_json(dest / "inventory.json", register)
        write_json(dest / "subject.json", subject)
        write_json(dest / "archive-fragment.json", archive)
        print(f'{code}: {len(archive)}/{len(register["papers"])} verified paper and scheme pairs')
        for entry in register["papers"]:
            if reason := entry.get("catalogue_status"):
                print(f'{entry["paper_id"]}: {reason}')


if __name__ == "__main__":
    main()
