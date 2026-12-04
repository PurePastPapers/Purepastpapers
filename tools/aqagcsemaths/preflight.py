"""Report the wider Paper 1 tariff check without promoting questions or rendering their source."""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
import json
from pathlib import Path
import re
import sys

from tools.aqagcsemaths.pilot import CODE, ROOT, SLUG, load_pdf
from tools.boards.aqa.maths import LABEL, TARIFF, pdf_lines

PART = re.compile(r"\([a-z]{1,3}\)(?:\s*\([a-z]{1,3}\))?", re.I)


def printed_tariffs(doc):
    tariffs = {}
    label = None
    for page in list(doc)[1:]:
        rows = pdf_lines(page)
        for line in rows:
            x, y, _, _ = line.box
            if x < 65 and line.bold and 44 < y < 740 and (match := LABEL.match(line.text)):
                adjacent = [other.text for other in rows if 58 <= other.box[0] < 98 and
                            abs(other.box[1] - y) < 3 and PART.fullmatch(other.text)] if not match[2] else []
                label = str(int(match[1])) + re.sub(r"\s+", "", match[2] or "".join(adjacent))
            if 480 < x < 550 and (mark := TARIFF.search(line.text)):
                if label is None or label in tariffs:
                    raise ValueError(f"Ambiguous printed tariff at PDF page {page.number + 1}")
                tariffs[label] = int(mark[1])
    if sum(tariffs.values()) != 80:
        raise ValueError("Printed tariffs do not reconcile to 80 marks")
    return tariffs


def scheme_candidates(doc):
    candidates = defaultdict(list)
    for page in list(doc)[4:]:
        for table in page.find_tables().tables:
            header, *rows = table.extract()
            if not header or header[0] != "Q" or "Mark" not in header:
                continue
            col = header.index("Mark")
            labels = [row[0] for row in rows if row[0]]
            if len(labels) == 1:
                codes = [row[col] for row in rows if row[col]]
                parsed = [CODE.fullmatch(code.strip()) for code in codes]
                total = sum(int(mark[1]) for mark in parsed) if all(parsed) else None
                candidates[labels[0]].append({"pdf_page": page.number + 1, "simple_code_sum": total})
    return candidates


def audit(cache):
    root = ROOT / "data/imports" / SLUG
    sources = json.loads((root / "source-manifest.json").read_text())["records"]
    documents = {entry["file_name"]: entry for entry in sources}
    result = {}
    for filename, entry in documents.items():
        if "-QP-" not in filename:
            continue
        with load_pdf(entry, cache) as doc:
            tariffs = printed_tariffs(doc)
        with load_pdf(documents[filename.replace("-QP-", "-MS-")], cache) as doc:
            schemes = scheme_candidates(doc)
        holds = []
        matched = []
        for label, marks in tariffs.items():
            possible = schemes[label]
            if len(possible) == 1 and possible[0]["simple_code_sum"] == marks:
                matched.append(label)
            else:
                holds.append({"question_part": label, "printed_marks": marks, "scheme_candidates": possible,
                              "reason": "Manual confirmation of exact scheme label and method path required"})
        result[filename] = {"printed_marks": sum(tariffs.values()), "printed_units": len(tariffs),
                            "simple_scheme_matches": len(matched), "simple_scheme_matched_marks": sum(tariffs[label] for label in matched),
                            "held": holds, "unmatched_scheme_labels": sorted(schemes.keys() - tariffs.keys())}
    return {"purpose": "Unpromoted four-paper structural audit", "papers": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Local folder holding the exact pinned public documents")
    args = parser.parse_args()
    with redirect_stdout(sys.stderr):
        result = audit(args.cache)
    print(json.dumps(result, indent=2))
