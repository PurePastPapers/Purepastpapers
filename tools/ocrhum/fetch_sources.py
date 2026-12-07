#!/usr/bin/env python3
"""Cache one OCR humanities qualification's listed PDFs without rewriting qualifications.json.

python -m tools.ocrhum.fetch_sources CACHE --code H505
Saves CACHE/CODE-assessment.html (if missing) and every listed public PDF of the configured
components into CACHE/sources, plus CACHE/sources/CODE-spec.pdf. Unlike humanities_config it keeps
the configured components, so AS units that share the page (H105 on the H505 page) are skipped.
"""
import argparse
import concurrent.futures as cf
import json
from pathlib import Path

from tools.boards.ocr.discover import BASE, documents_in, listed_papers, retrieve, verify_document
from tools.ocrhum.sources import CONFIG


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--code", required=True)
    args = parser.parse_args()
    cfg = json.loads(CONFIG.read_text())[args.code]
    sources = args.cache / "sources"
    sources.mkdir(parents=True, exist_ok=True)
    page = args.cache / f"{args.code}-assessment.html"
    if not page.exists():
        page.write_bytes(retrieve(f"{BASE}/qualifications/as-and-a-level/{cfg['path']}/assessment/")[0])
    comps = {c: {"title": t[0]} for c, t in zip(cfg["component_codes"], cfg["components"], strict=True)}
    papers = listed_papers(page.read_text(errors="replace"), {"qualification_code": args.code, "components": comps})
    docs = {d["url"]: d for p in papers for d in documents_in(p)}
    print(f"{len(papers)} papers, {len(docs)} documents", flush=True)

    def fetch(doc):
        try:
            verify_document(doc, sources, "x")
        except Exception as error:  # report and carry on; sources.py marks the paper unverified
            return f"{doc['url']}: {error}"

    with cf.ThreadPoolExecutor(8) as pool:
        for failure in filter(None, pool.map(fetch, docs.values())):
            print("FAIL", failure, flush=True)
    spec = sources / f"{args.code}-spec.pdf"
    if not spec.exists():
        spec.write_bytes(retrieve(f"{BASE}/Images/{cfg['specification']}", pdf=True)[0])


if __name__ == "__main__":
    main()
