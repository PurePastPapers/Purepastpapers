"""Index Pearson's 9DR0/03 examiner comments at the report's printed headings."""
import argparse
from contextlib import ExitStack
from dataclasses import dataclass
import json
from pathlib import Path
import re

import fitz

from tools.boards.common.packs import write_json
from tools.drama.edexcel_build import IMPORTS, SID, norm, open_source
from tools.drama.edexcel_sources import SLUG

QUESTION = re.compile(r"^Question\s+([1-6])\b", re.I)
SECTION = re.compile(
    r"^Section\s+([ABC])\s*:?\s*(?:Live Theatre Evaluation|"
    r"Page to Stage:\s*Realising a Performance Text|"
    r"(?:Theatre Makers in Practice\s*:\s*)?Interpreting a Performance Text)"
    r"\s*[.:]?(?:\s+Candidates must explore a)?$", re.I)
SUMMARY = re.compile(r"^(?:Paper\s+)?Summary\s*[.:]?$|^Grade Boundaries$", re.I)
FOOTER = re.compile(r"^(?:\d+\s*)?GCE (?:A Level )?Drama|^\d+$|^Pearson Education Limited\. Registered|^with its registered office", re.I)
EXPECTED = {
    2018: (1, 2, 3, 4, 5, 6),
    2019: (1, 2, 3, 4, 5, 6),
    2020: (1, 2, 3, 4),
    2022: (1, 2, 3, 4, 5, 6),
    2023: (1, 2, 3, 4, 5, 6),
    2024: (1, 2, 3, 4, 5, 6),
    2025: (1, 2, 3, 4),
}


@dataclass
class ReportLine:
    page: int
    y: float
    block: int
    text: str
    bold: bool


def report_lines(pdf):
    for p in list(pdf)[2:]:
        rows = []
        for block_number, block in enumerate(p.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]):
            for line in block.get("lines", []):
                if not line["spans"]:
                    continue
                text = norm("".join(span["text"] for span in line["spans"]))
                bold = any("bold" in span["font"].casefold() for span in line["spans"])
                if text and not FOOTER.match(text) and float(line["bbox"][1]) < p.rect.height - 32:
                    rows.append(ReportLine(p.number + 1, line["bbox"][1], block_number, text, bold))
        yield from sorted(rows, key=lambda line: (line.y, line.block))


def paragraphs(rows):
    groups = []
    for row in rows:
        key = (row.page, row.block)
        if groups and groups[-1][0] == key:
            groups[-1][1].append(row.text)
        else:
            groups.append((key, [row.text]))
    return [{"k": "p", "t": norm(" ".join(parts))} for _, parts in groups]


def report_sections(pdf, year):
    raw = list(report_lines(pdf))
    question_headings = set()
    intro = []
    buckets = []
    current = intro
    previous_question = None
    for row in raw:
        question = (QUESTION.match(row.text) if row.bold else None)
        if question and year != 2024 and question.end() != len(row.text):
            question = None
        section = SECTION.fullmatch(row.text)
        if question:
            number = int(question[1])
            if number == previous_question:
                continue
            question_headings.add(number)
            previous_question = number
            current = []
            buckets.append((f"Question {number}", [{"q": str(number)}], row, current))
            if tail := row.text[question.end():].strip(" :"):
                current.append(ReportLine(row.page, row.y, row.block, tail, row.bold))
        elif section and (row.page > 3 or row.y > 360):
            key = section[1].upper()
            current = []
            buckets.append((f"Section {key} feedback", [{"section": key}], row, current))
        elif year == 2025 and row.text.startswith("Overall comments from examiners for successful Section B"):
            current = [row]
            buckets.append(("Section B feedback", [{"section": "B"}], row, current))
        elif SUMMARY.fullmatch(row.text):
            current = []
            buckets.append((row.text, [], row, current))
        else:
            current.append(row)
    if tuple(sorted(question_headings)) != EXPECTED[year]:
        raise ValueError(f"{year}: examiner headings differ from reviewed scope: {sorted(question_headings)}")

    def write(heading, targets, row, body):
        return {"heading": heading, "targets": targets,
                "pages": sorted({x.page for x in [row, *body]}),
                "paras": paragraphs(body)}

    result = [write(title, scope, row, body) for title, scope, row, body in buckets
              if scope and body]
    recorded = [part["targets"][0].get("q") for part in result if part["targets"][0].get("q")]
    if recorded != [str(number) for number in EXPECTED[year]]:
        raise ValueError(f"{year}: duplicate or incomplete report sections: {recorded}")
    general = write("Introduction", [], intro[0], intro[1:]) if intro else {}
    return result, general


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    register = json.loads((IMPORTS / "inventory.json").read_text())
    index = {"format": "examiner-report-index-v1", "papers": {}, "unavailable": {}}
    for row in register["papers"]:
        source = row["documents"].get("examiner_report")
        if not source or source["availability"] != "verified_public_pdf":
            continue
        pid = row["paper_id"]
        if source.get("document_role") == "publisher_notice_no_examiner_report":
            index["unavailable"][pid] = {"reason": "Pearson did not publish a detailed examiner report because entries were insufficient.",
                                         "source_url": source["url"]}
            continue
        with ExitStack() as stack:
            pdf = open_source(stack, args.cache, source)
            cover = norm(pdf[0].get_text())
            if not (str(row["year"]) in cover and "9DR0" in cover and "Drama" in cover):
                raise ValueError(f"{pid}: incorrect report cover")
            sections, general = report_sections(pdf, row["year"])
            report = {
                "format": "examiner-report-text-v1", "paper_id": pid, "subject_id": SID,
                "source_url": source["url"], "source_sha256": source["sha256"], "source_pages": len(pdf),
                "source_kind": "examiner_report", "coverage_status": "integrated", "general": general,
                "note": "Question headings index the shared printed prompt. Where Pearson published only section feedback, it is scoped to that section. Candidate script images remain in the source PDF.",
                "sections": sections,
            }
        file = f"{SLUG}/{pid}.json"
        write_json(IMPORTS / "reports" / f"{pid}.json", report)
        index["papers"][pid] = {"file": file, "sections": len(sections),
                                "source_url": source["url"], "source_kind": report["source_kind"]}
        print(pid, len(sections), flush=True)
    write_json(IMPORTS / "report-index.json", index)


if __name__ == "__main__":
    main()
