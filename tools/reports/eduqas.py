"""Regenerate reviewed Eduqas page links from a directory of original PDFs.

The source audit pins both publisher PDFs and records verified page mappings.
Source files use the names in the audit (the question paper uses its paper ID).
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse


REPO = Path(__file__).resolve().parents[2]
AUDIT = REPO / "data/imports/reports/eduqas-source-audit.json"
REPORTS = REPO / "data/reports"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_pdf(path, expected_hash):
    data = path.read_bytes()
    if not data.startswith(b"%PDF-") or hashlib.sha256(data).hexdigest() != expected_hash:
        raise ValueError(f"{path.name}: PDF differs from the reviewed publisher source")


def build_report(paper_id, entry, pdf_dir):
    pack = read_json(REPO / "data/packs" / entry["bank"] / f"{paper_id}.json")
    paper = next(paper for paper in pack["papers"] if paper["paper_id"] == paper_id)
    cards = [card for card in pack["questions"] if card["paper_id"] == paper_id]
    if (
        paper["subject_id"] != entry["subject_id"]
        or paper["year"] != entry["year"]
        or paper["series"] != entry["series"]
        or paper["paper_code"] != entry["component"]
        or paper["full_paper_pdf_url"] != entry["question_paper_url"]
        or entry["scored_units"] != len(cards)
    ):
        raise ValueError(f"{paper_id}: active pack differs from the reviewed source")
    url = urlparse(entry["source_url"])
    if url.scheme != "https" or url.hostname != "www.eduqas.co.uk" or not url.path.endswith(".pdf"):
        raise ValueError(f"{paper_id}: expected the official Eduqas PDF")
    validate_pdf(pdf_dir / f"{paper_id}.pdf", entry["question_paper_sha256"])
    report_pdf = pdf_dir / entry["source_file"]
    validate_pdf(report_pdf, entry["source_sha256"])
    info = subprocess.check_output(["pdfinfo", report_pdf], text=True)
    actual_pages = int(re.search(r"^Pages:\s*(\d+)$", info, re.MULTILINE).group(1))
    start, end = entry["component_pages"]
    if actual_pages != entry["source_pages"] or not 1 <= start <= end <= actual_pages:
        raise ValueError(f"{paper_id}: invalid component page range")

    def matched(target):
        if "q" in target:
            return any(
                str(card["question_number"]) == target["q"]
                and ("route" not in target or card.get("route") == target["route"])
                and ("section" not in target or card.get("section") == f"Section {target['section']}")
                for card in cards
            )
        return set(target["questions"]) <= {str(card["question_number"]) for card in cards}

    sections = []
    for number, match in enumerate(entry["matches"], 1):
        if not match["pages"] or any(not start <= page <= end for page in match["pages"]):
            raise ValueError(f"{paper_id}: page match falls outside the written component")
        if not match["targets"] or not all(map(matched, match["targets"])):
            raise ValueError(f"{paper_id}: unmatched report target for {match['heading']}")
        sections.append({"id": f"s{number:02}", **match, "paras": []})

    return {
        "format": "examiner-report-text-v1",
        "extractor_version": "eduqas-reviewed-pages-v1",
        "paper_id": paper_id,
        "subject_id": entry["subject_id"],
        "source_url": entry["source_url"],
        "source_sha256": entry["source_sha256"],
        "source_pages": actual_pages,
        "review_status": "model_reviewed",
        "coverage_status": "page_only",
        "general": {"pages": [start], "paras": []},
        "sections": sections,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, required=True)
    parser.add_argument("--paper", action="append", default=[])
    parser.add_argument("--check", action="store_true", help="compare output with the checked-in files")
    args = parser.parse_args()

    papers = {
        key: entry
        for key, entry in read_json(AUDIT)["papers"].items()
        if entry["status"] == "verified_published"
    }
    for paper_id in args.paper or papers:
        entry = papers[paper_id]
        report = build_report(paper_id, entry, args.pdf_dir)
        target = REPORTS / entry["bank"] / f"{paper_id}.json"
        if args.check:
            if read_json(target) != report:
                raise ValueError(f"{paper_id}: checked-in report differs from reviewed mappings")
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
