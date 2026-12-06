#!/usr/bin/env python3
"""Discover the OCR A-level humanities listings, cache their PDFs and write qualifications.json entries.

python -m tools.ocrhum.humanities_config CACHE [--code H460 ...]
CACHE receives CODE-assessment.html, and sources/ receives the publisher PDFs (CODE-spec.pdf too).
Component marks and durations are read from the newest verified question-paper cover.
"""
import argparse
import concurrent.futures
import json
import re
from pathlib import Path

import fitz

from tools.boards.ocr.discover import (BASE, clean, documents_in, entries, kind_of, listed_papers,
                                       retrieve, verify_document)
from tools.ocrhum.sources import CONFIG, compact

QUALS = {
    "H460": ("Economics", "OCR_ALEVEL_ECON_H460", "ocreconomics", "Humanities (Essay)", "economics-h060-h460-from-2019"),
    "H431": ("Business", "OCR_ALEVEL_BUS_H431", "ocrbusiness", "Humanities (Essay)", "business-h031-h431-from-2015"),
    "H418": ("Law", "OCR_ALEVEL_LAW_H418", "ocrlaw", "Humanities (Essay)", "law-h018-h418-from-2020"),
    "H470": ("English Language", "OCR_ALEVEL_ENGLANG_H470", "ocrenglang", "Humanities (Essay)", "english-language-h070-h470-from-2015"),
    "H472": ("English Literature", "OCR_ALEVEL_ENGLIT_H472", "ocrenglit", "Humanities (Essay)", "english-literature-h072-h472-from-2015"),
    "H573": ("Religious Studies", "OCR_ALEVEL_RS_H573", "ocrrs", "Humanities (Essay)", "religious-studies-h173-h573-from-2016"),
    "H505": ("History", "OCR_ALEVEL_HIST_H505", "ocrhistory", "Humanities (Essay)", "history-a-h105-h505-from-2015"),
    "H481": ("Geography", "OCR_ALEVEL_GEOG_H481", "ocrgeography", "Humanities / Mixed", "geography-h081-h481-from-2016"),
    "H409": ("Media Studies", "OCR_ALEVEL_MEDIA_H409", "ocrmedia", "Humanities (Essay)", "media-studies-h009-h409-from-2023"),
    "H408": ("Classical Civilisation", "OCR_ALEVEL_CLASSCIV_H408", "ocrclassciv", "Humanities (Essay)", "classical-civilisation-h008-h408-from-2017"),
    "H443": ("Latin", "OCR_ALEVEL_LATIN_H443", "ocrlatin", "Languages", "latin-h043-h443-from-2016"),
}
LABEL = re.compile(r"^(?:Question paper|Mark scheme|Sample assessment material|Examiners' report)s?\s*(?:[-–:]\s*)?(.*?)\s*\b(H\d{3}\s*/\s*\d{2}|Y\d{3})\b", re.I)


def components_from(page, code):
    found = {}
    for _, label, _ in entries(page):
        label = label.replace("’", "'")
        if alt := re.match(rf"^(.*?)\s+{code}\s*/\s*(Y\d{{3}}|\d{{2}})\s*-\s*Sample", label, re.I):
            found[alt[2]] = max(found.get(alt[2], ""), alt[1].strip(" -–:"), key=len)
            continue
        if kind_of(label, None) not in ("question_paper", "sample_paper_and_scheme", "sample_paper_scheme_and_booklet") \
                and not label.lower().startswith(("question paper", "sample")):
            continue
        if not (m := LABEL.match(label)):
            continue
        comp = m[2].split("/")[-1].strip() if "/" in m[2] else m[2]
        title = re.sub(r"^(?:and mark scheme|- )\s*", "", m[1].strip(" -–:")).strip(" -–:")
        title = re.sub(r"^(?:Unit|Component)\s+\w+\s*[-–:]?\s*", "", title)
        if title and len(title) > len(found.get(comp, "")):
            found[comp] = title
    return found


def cover_facts(path, code, comp):
    with fitz.open(path) as pdf:
        for page in pdf:
            if page.number > 5:
                break
            text = compact(page.get_text())
            marks = re.search(r"total mark(?:s)? for this (?:paper|section|component) is\s+(\d+)", text, re.I)
            if not marks:
                continue
            hours = re.search(r"(?:Time allowed|Duration)[:\s]*(\d+)\s*hours?(?:\s*(\d+)\s*min)?", text, re.I)
            mins = re.search(r"(?:Time allowed|Duration)[:\s]*(\d+)\s*min", text, re.I)
            minutes = int(hours[1]) * 60 + int(hours[2] or 0) if hours else int(mins[1]) if mins else None
            return int(marks[1]), minutes
    return None, None


def spec_link(code, path):
    page = retrieve(f"{BASE}/qualifications/as-and-a-level/{path}/specification-at-a-glance/")[0].decode("utf-8", "replace")
    links = re.findall(r'href="(/Images/[^"]*specification[^"]*\.pdf)"', page, re.I)
    links = [l for l in links if code.lower() in l.lower() or "a-level" in l.lower()] or links
    return links[0].rsplit("/", 1)[-1] if links else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--code", action="append")
    args = parser.parse_args()
    sources = args.cache / "sources"
    sources.mkdir(parents=True, exist_ok=True)
    config = json.loads(CONFIG.read_text())
    for code, (subject, sid, slug, category, path) in QUALS.items():
        if args.code and code not in args.code:
            continue
        cached = args.cache / f"{code}-assessment.html"
        if not cached.exists():
            cached.write_bytes(retrieve(f"{BASE}/qualifications/as-and-a-level/{path}/assessment/")[0])
        page = cached.read_text(errors="replace")
        titles = components_from(page, code)
        comps = {c: {"title": t} for c, t in sorted(titles.items())}
        papers = [p for p in listed_papers(page, {"qualification_code": code, "components": comps})
                  if "question_paper" in p["documents"] and "mark_scheme" in p["documents"]]
        docs = {d["url"]: d for p in papers for d in documents_in(p)}
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda d: verify_document(d, sources, "x"), docs.values()))
        facts = {}
        for p in sorted(papers, key=lambda p: (p["is_sample"], -(p["year"] or 0))):
            c = p["component"]
            if facts.get(c, (None,))[0]:
                continue
            facts[c] = cover_facts(sources / p["documents"]["question_paper"]["file_name"], code, c)
        components = []
        for c in sorted(comps):
            marks, minutes = facts.get(c, (None, None))
            if marks:
                components.append([c, comps[c]["title"], marks, minutes or 120])
        spec = spec_link(code, path)
        if spec and not (sources / f"{code}-spec.pdf").exists():
            (sources / f"{code}-spec.pdf").write_bytes(retrieve(f"{BASE}/Images/{spec}", pdf=True)[0])
        version = None
        if (sources / f"{code}-spec.pdf").exists():
            with fitz.open(sources / f"{code}-spec.pdf") as pdf:
                text = " ".join(pdf[i].get_text() for i in range(min(3, len(pdf))))
            version = (m := re.search(r"Version\s+([\d.]+)\s*(?:\(([^)]+)\))?", text)) and \
                (f"{m[1]} ({m[2]})" if m[2] else m[1])
        years = [p["year"] for p in papers if p["year"]]
        config[code] = {
            "subject": subject, "id": sid, "slug": slug, "category": category, "path": path,
            "qualification_number": None, "first_exam": min(years) if years else 2026,
            "specification": spec, "version": version or "current",
            **{k: config.get(code, {})[k] for k in ("category_group",) if k in config.get(code, {})},
            "component_codes": [c[0] for c in components],
            "components": [c[1:] for c in components],
        }
        print(code, len(papers), "papers;", [(c[0], c[2], c[3]) for c in components], spec, version, flush=True)
    CONFIG.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
