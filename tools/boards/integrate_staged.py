#!/usr/bin/env python3
"""Activate staged review packages (data/imports/<package>/**/data/{packs,reports,*-assets}).

python3 tools/boards/integrate_staged.py data/imports/aqa-* [--dry-run]

Each staged package carries one or more repo-shaped trees (a folder holding data/packs/<slug>/).
For every staged pack the script copies the pack, its crop catalogue data/<slug>-assets/<PAPER>.json
and its report data/reports/<slug>/<PAPER>.json into the runtime folders, then lists the pack in
data/packs/index.json and the report in data/reports/index.json. When two packages stage the
same paper, the one with more scored units wins. Only subjects already in data/subjects.json are
activated. Idempotent; it copies the staged (uncompacted) crops, so run tools/assets/compact.py --slug <slug> afterwards.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def read(path):
    return json.loads(path.read_text())


def staged(packages):
    best = {}
    for package in packages:
        for pack in Path(package).glob("**/data/packs/*/*.json"):
            tree = pack.parents[3]
            data = read(pack)
            if not data.get("papers") or not data.get("questions"):
                continue
            paper = data["papers"][0]["paper_id"]
            score = len(data["questions"])
            if paper not in best or score > best[paper][0]:
                best[paper] = (score, tree, pack.parent.name, pack.name, data["papers"][0]["subject_id"])
    return best


def main(args):
    dry = "--dry-run" in args
    packages = [a for a in args if not a.startswith("--")]
    subjects = {row["subject_id"] for row in read(DATA / "subjects.json")}
    pack_index = read(DATA / "packs/index.json")
    report_index = read(DATA / "reports/index.json")
    listed = {row["file"] for row in pack_index["packs"]}
    summary = {}
    for paper, (score, tree, slug, name, sid) in sorted(staged(packages).items()):
        if sid not in subjects:
            print(f"skip {paper}: {sid} is not registered")
            continue
        summary.setdefault(sid, [0, 0])
        summary[sid][0] += 1
        summary[sid][1] += score
        if dry:
            continue
        copies = [(tree / "data/packs" / slug / name, DATA / "packs" / slug / name)]
        for assets in (tree / "data").glob("*-assets"):
            if (assets / name).exists():
                copies.append((assets / name, DATA / assets.name / name))
        report = tree / "data/reports" / slug / name
        if report.exists():
            copies.append((report, DATA / "reports" / slug / name))
        for source, dest in copies:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
        file = f"{slug}/{name}"
        if file not in listed:
            pack_index["packs"].append({"file": file, "subject_id": sid})
            listed.add(file)
        if report.exists():
            data = read(report)
            entry = {"file": file, "sections": len(data.get("sections", []))}
            for key in ("source_url", "source_kind"):
                if data.get(key):
                    entry[key] = data[key]
            report_index["papers"][data.get("paper_id", paper)] = entry
    if not dry:
        (DATA / "packs/index.json").write_text(json.dumps(pack_index, indent=2, ensure_ascii=False) + "\n")
        (DATA / "reports/index.json").write_text(json.dumps(report_index, indent=1, ensure_ascii=False) + "\n")
    for sid, (papers, units) in sorted(summary.items()):
        print(f"{sid}: {papers} papers, {units} units")


if __name__ == "__main__":
    main(sys.argv[1:])
