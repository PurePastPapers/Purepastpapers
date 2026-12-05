#!/usr/bin/env python3
"""Apply a worker bank's registration fragments to the shared runtime indexes.

python3 tools/boards/apply_fragments.py data/imports/aqagcsehistory [more banks ...]

Reads, where present, from each bank directory:
  subject-registry-fragment.json  one subject record (or a list) -> data/subjects.json
  pack-index-fragment.json        [{file, subject_id}] or {packs: [...]} -> data/packs/index.json
  report-index-fragment.json      {paper_id: {file, source_url}} -> data/reports/index.json
  reports/*.json                  copied to data/reports/<dir of the fragment's file>/

Existing records with the same subject_id / pack file / paper_id are replaced in place,
so the script is idempotent. Missing report "sections" counts are filled from the report.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def read(path):
    return json.loads(path.read_text())


def write(path, data, indent):
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n")


def subjects(bank):
    path = bank / "subject-registry-fragment.json"
    if not path.exists():
        return 0
    rows = read(path)
    rows = rows if isinstance(rows, list) else [rows]
    target = DATA / "subjects.json"
    registry = read(target)
    at = {row["subject_id"]: i for i, row in enumerate(registry)}
    for row in rows:
        if row["subject_id"] in at:
            registry[at[row["subject_id"]]] = row
        else:
            registry.append(row)
    write(target, registry, 2)
    return len(rows)


def packs(bank):
    path = bank / "pack-index-fragment.json"
    if not path.exists():
        return 0
    rows = read(path)
    rows = rows["packs"] if isinstance(rows, dict) else rows
    target = DATA / "packs/index.json"
    index = read(target)
    at = {row["file"]: i for i, row in enumerate(index["packs"])}
    for row in rows:
        if not (DATA / "packs" / row["file"]).exists():
            sys.exit(f"Missing pack {row['file']}")
        if row["file"] in at:
            index["packs"][at[row["file"]]] = row
        else:
            index["packs"].append(row)
    write(target, index, 2)
    return len(rows)


def reports(bank):
    path = bank / "report-index-fragment.json"
    if not path.exists():
        return 0
    rows = read(path)
    rows = rows.get("papers", rows)
    target = DATA / "reports/index.json"
    index = read(target)
    for paper_id, entry in rows.items():
        dest = DATA / "reports" / entry["file"]
        staged = bank / "reports" / Path(entry["file"]).name
        if staged.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(staged, dest)
        if not dest.exists():
            sys.exit(f"Missing report {entry['file']}")
        entry = dict(entry)
        entry.setdefault("sections", len(read(dest).get("sections", [])))
        index["papers"][paper_id] = entry
    write(target, index, 1)
    return len(rows)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        bank = Path(arg).resolve()
        print(f"{bank.name}: subjects {subjects(bank)}, packs {packs(bank)}, reports {reports(bank)}")
