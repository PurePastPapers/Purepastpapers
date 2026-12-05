#!/usr/bin/env python3
"""Apply a worker bank's registration fragments to the shared runtime indexes.

python3 tools/boards/apply_fragments.py data/imports/aqagcsehistory [more banks ...]

Reads, where present, from each bank directory:
  subject-registry-fragment.json  one subject record (or a list) -> data/subjects.json
  pack-index-fragment.json        [{file, subject_id}] or {packs: [...]} -> data/packs/index.json
  report-index-fragment.json      {paper_id: {file, source_url}} -> data/reports/index.json
  registry-fragment.json          combined {subjects, packs, reports} form of the three above
  reports/**/*.json               copied to data/reports/<the entry's file>

--only SUBJECT_ID (repeatable) applies just those subjects' records from a shared bank.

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


ONLY = set()


def fragment(bank, name, key):
    """The named fragment, else the matching part of a combined registry-fragment.json."""
    path = bank / name
    if path.exists():
        return read(path)
    combined = bank / "registry-fragment.json"
    return read(combined).get(key) if combined.exists() else None


def wanted(sid):
    return not ONLY or sid in ONLY


def subjects(bank):
    rows = fragment(bank, "subject-registry-fragment.json", "subjects")
    if rows is None:
        return 0
    rows = [row for row in (rows if isinstance(rows, list) else [rows]) if wanted(row["subject_id"])]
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
    rows = fragment(bank, "pack-index-fragment.json", "packs")
    if rows is None:
        return 0
    rows = rows["packs"] if isinstance(rows, dict) else rows
    rows = [row for row in rows if wanted(row["subject_id"])]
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
    rows = fragment(bank, "report-index-fragment.json", "reports")
    if rows is None:
        return 0
    rows = rows.get("papers", rows)
    target = DATA / "reports/index.json"
    index = read(target)
    count = 0
    for paper_id, entry in rows.items():
        dest = DATA / "reports" / entry["file"]
        staged = next((p for p in (bank / "reports" / entry["file"], bank / "reports" / Path(entry["file"]).name)
                       if p.exists()), None)
        if ONLY and not (staged and read(staged).get("subject_id") in ONLY):
            continue
        count += 1
        if staged:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(staged, dest)
        if not dest.exists():
            sys.exit(f"Missing report {entry['file']}")
        entry = dict(entry)
        entry.setdefault("sections", len(read(dest).get("sections", [])))
        index["papers"][paper_id] = entry
    write(target, index, 1)
    return count


if __name__ == "__main__":
    args = sys.argv[1:]
    while "--only" in args:
        at = args.index("--only")
        ONLY.add(args[at + 1])
        del args[at:at + 2]
    for arg in args:
        bank = Path(arg).resolve()
        print(f"{bank.name}: subjects {subjects(bank)}, packs {packs(bank)}, reports {reports(bank)}")
