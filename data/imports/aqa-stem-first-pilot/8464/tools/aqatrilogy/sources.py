"""Cache official, standard June 2025 AQA Trilogy sources for local crop review.

Run python -B -m tools.aqatrilogy.sources from the repository root.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import re

import fitz

from tools.boards.aqa.discover import catalogue_records
from tools.boards.common.cache import cache_resource, fetch_bytes
from tools.boards.common.packs import ROOT, write_json

CODE = "8464"
CATALOGUE = "https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources"
ACKNOWLEDGEMENTS = "https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF"
CACHE = ROOT.parent / f".{ROOT.name}-aqatrilogy-june-2025"
INVENTORY = ROOT / "data" / "imports" / "aqatrilogy" / "june-2025-sources.json"
DISCIPLINES = {"B": "Biology", "C": "Chemistry", "P": "Physics"}
FORMS = tuple(f"{science}{paper}{tier}" for science in DISCIPLINES for paper in "12" for tier in "FH")
KINDS = {"QP": "question_paper", "MS": "mark_scheme", "WRE": "examiner_report", "INS": "insert"}
STANDARD_NAME = re.compile(r"AQA-8464([BCP][12][FH])-(QP|MS|WRE|INS)-JUN25\.PDF", re.I)


def public_inventory():
    assessment_page = fetch_bytes(CATALOGUE).decode()
    records = catalogue_records(assessment_page, CODE)
    selected = {}
    for record in records:
        match = STANDARD_NAME.fullmatch(record["file_name"])
        if not match:
            continue
        form, suffix = (value.upper() for value in match.groups())
        kind = KINDS[suffix]
        if kind != record["kind"] or "June 2025" not in record["title"]:
            raise ValueError(f"Catalogue conflicts with {form} {kind}: {record['title']}")
        if (form, kind) in selected:
            raise ValueError(f"Ambiguous catalogue edition for {form} {kind}")
        selected[form, kind] = record

    expected = {(form, kind) for form in FORMS for kind in KINDS.values()
                if kind != "insert" or form[0] in "CP"}
    if selected.keys() != expected:
        raise ValueError(f"Unexpected standard resources. Missing {expected - selected.keys()}, "
                         f"extra {selected.keys() - expected}.")
    raw_page = assessment_page.replace(chr(92) + '"', '"')
    modified = sorted({name for name in re.findall(r'"originalFilename":"([^"]+)"', raw_page)
                       if re.fullmatch(r"AQA-8464[BCP][12][FH]-(?:QP|INS)-.*JUN25.*\.PDF", name, re.I)
                       and "MQP" in name.upper()})
    return selected, modified


def cache_all(selected):
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        paths = list(pool.map(lambda entry: cache_resource(entry, CACHE, CACHE / "sha256"),
                              selected.values()))
    return dict(zip(selected, paths))


def verify_cover(form, kind, path):
    with fitz.open(path) as source:
        cover = " ".join(source[0].get_text().split())
    printed_code = f"{CODE}/{form[0]}/{form[1:]}"
    matches_reference = printed_code in cover or (kind == "question_paper" and CODE + form in cover)
    date_pattern = r'June\s+2025|Jun25'
    if kind == 'examiner_report':
        date_pattern += r'|(?:August|September)\s+2025'
        matches_reference &= bool(re.search(r'Report on the Exam', cover, re.I))
    if kind == 'mark_scheme':
        matches_reference &= bool(re.search(r'Mark scheme', cover, re.I))
    if not (matches_reference and re.search(date_pattern, cover, re.I)):
        raise ValueError(f"Cover mismatch for {kind} {printed_code}")
    if kind == "question_paper":
        if not re.search(r"maximum mark for this paper is 70\b", cover, re.I):
            raise ValueError(f"Unexpected paper mark cap for {form}")
        if not re.search(r"Time allowed: 1 hour 15 minutes", cover, re.I):
            raise ValueError(f"Unexpected paper duration for {form}")


def main():
    standard, modified = public_inventory()
    selected = cache_all(standard)
    acknowledgements = fetch_bytes(ACKNOWLEDGEMENTS)
    if not acknowledgements.startswith(b"%PDF-"):
        raise ValueError("Official copyright acknowledgements are unavailable")
    (CACHE / "acknowledgements.pdf").write_bytes(acknowledgements)

    groups = {form: {} for form in FORMS}
    for (form, kind), record in selected.items():
        metadata = {key: value for key, value in record.items() if key != "local_path"}
        if kind == "insert":
            with fitz.open(record["local_path"]) as insert:
                cover = " ".join(insert[0].get_text().split())
            title = "Periodic Table" if form[0] == "C" else "Physics Equations Sheet"
            if CODE not in cover or title not in cover or (form[0] == "P" and "JUNE 2025 ONLY" not in cover):
                raise ValueError(f"Insert cover mismatch for {form}")
        else:
            verify_cover(form, kind, record["local_path"])
        groups[form][kind] = metadata
    write_json(INVENTORY, {"spec_code": CODE, "year": 2025, "series": "June",
                          "standard_documents": len(selected), "catalogue": CATALOGUE,
                          "copyright_acknowledgements": {"url": ACKNOWLEDGEMENTS,
                              "sha256": sha256(acknowledgements).hexdigest()},
                          "modified_format_holds": [{"file_name": name, "reason": "Variant comparison outstanding"}
                                                    for name in modified],
                          "papers": groups})
    print(f"{len(selected)} public documents cached and verified for {len(groups)} standard forms.")


if __name__ == "__main__":
    main()
