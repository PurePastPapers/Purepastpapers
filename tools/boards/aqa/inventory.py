"""Write a portable register of AQA's assessment resources, grouped by sitting.

Run after discover.py. Every resource is keyed by its published digest, so multiple
editions and language-specific documents can be retained without substituting one
for another. Paper totals describe listed resources, never question-bank coverage.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.packs import ROOT, write_json

BANKS = {"7357": "aqamaths", "7402": "aqabiology", "7405": "aqachem",
         "7408": "aqaphysics", "7517": "aqacs"}
SERIES = {"JUN": "June", "NOV": "November"}
DOCUMENT_FIELDS = ("kind", "file_name", "title", "url", "publication_date", "bytes", "publisher_sha1")


def sitting(code, record):
    # Use AQA's qualification/component and sitting together. Unlabelled numeric
    # filenames, shared data booklets, practice sets and samples stay separate.
    name = record["file_name"].upper()
    match = re.match(rf"^AQA-{code}([123][A-Z]*)-", name)
    session = re.search(r"-(JUN|NOV)(\d\d)(?:[-.]|$)", name)
    if not match or not session:
        return None
    component = match[1]
    if code == "7517":
        # The 2023 paper 1 report names its programming-language variants.
        # Preserve the published title on the resource within the paper group.
        component = component[0]
    year = 2000 + int(session[2])
    season = SERIES[session[1]]
    reference = f"AQA_{code}_{year}_{season.upper()}_{component.zfill(2)}"
    return reference, year, season, component


def register(directory):
    code = directory.name
    manifest = json.loads((directory / "manifest.json").read_text())
    if manifest["spec_code"] != code:
        raise ValueError(f"Source manifest does not belong to {code}")
    resources = {}
    papers = {}
    other = []
    for record in manifest["records"]:
        digest = record["publisher_sha1"]
        entry = {key: record[key] for key in DOCUMENT_FIELDS}
        # A discovery interruption may leave valid local bytes that have not yet
        # acquired a sha256 entry in the scratch manifest. Verify them directly.
        candidates = (directory / digest / record["file_name"], directory / record["file_name"])
        for path in candidates:
            if not path.is_file() or path.stat().st_size != record["bytes"]:
                continue
            raw = path.read_bytes()
            if hashlib.sha1(raw).hexdigest() == digest:
                entry["sha256"] = hashlib.sha256(raw).hexdigest()
                break
        entry["availability"] = "verified_download" if "sha256" in entry else "listed"
        resources[digest] = entry
        key = sitting(code, record)
        if key is None:
            other.append(digest)
            continue
        pid, year, season, component = key
        paper = papers.setdefault(pid, {"paper_id": pid, "year": year, "series": season,
                                        "component": component, "documents": defaultdict(list)})
        if digest not in paper["documents"][entry["kind"]]:
            paper["documents"][entry["kind"]].append(digest)
    for paper in papers.values():
        paper["missing_from_register"] = [kind for kind in ("question_paper", "mark_scheme", "examiner_report")
                                          if kind not in paper["documents"]]
    return {"spec_code": code, "assessment_urls": manifest["pages"], "papers": sorted(
        papers.values(), key=lambda p: (p["year"], p["series"], p["component"])),
        "other_resources": sorted(set(other)), "resources": dict(sorted(resources.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    parser.add_argument("--code", choices=BANKS, action="append")
    args = parser.parse_args()
    for code in args.code or BANKS:
        result = register(args.source_root / code)
        write_json(ROOT / "data/imports" / BANKS[code] / "assessment-sources.json", result)
        verified = sum("sha256" in r for r in result["resources"].values())
        print(code, len(result["papers"]), "sittings;", verified, "verified resources")


if __name__ == "__main__":
    main()
