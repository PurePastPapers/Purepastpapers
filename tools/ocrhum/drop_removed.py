#!/usr/bin/env python3
"""Leave out OCR humanities units whose printed source or passage was removed for copyright.

python -m tools.ocrhum.drop_removed CACHE/sources --code H505   (run after build_humanities)

Public OCR papers print "Item removed due to third party copyright restrictions" where a source
or passage was taken out. A question that needs that material cannot be answered as set, so its
units are removed from the pack (and their images from the asset catalogue) and listed under the
paper's excluded_questions, as the J411 import does. The material belongs to the question whose
printed text starts last before it, or to the first question when it is printed before every
question. For H505 this must always be Question 1 (the only source or passage question); any
other result stops the run so it can be checked by hand.
"""
import argparse
from hashlib import sha256
import json
import re
from pathlib import Path

import fitz

from tools.boards.common.packs import ROOT, write_json
from tools.boards.common import stimulus_review
from tools.ocrhum.reviewed_material import register
from tools.ocrhum.sources import CONFIG, read_json

REMOVED = re.compile(r"removed due to th\w*\s*party|third party copyright restrictions", re.I)  # OCR once printed "thrd"
REASON = "OCR removed {what} from the public paper for copyright reasons, so the question cannot be answered as set."


def removal_points(path):
    with fitz.open(path) as doc:
        return [(page.number + 1, block[1] / page.rect.height)
                for page in doc for block in page.get_text("blocks") if REMOVED.search(" ".join(block[4].split()))]


def root(unit):
    return re.match(r"\d+", unit["question_number"])[0]


def apply(code, cache, output=ROOT, required_root="1"):
    cfg = read_json(CONFIG)[code]
    inventory = {p["paper_id"]: p for p in read_json(ROOT / "data/imports" / cfg["slug"] / "inventory.json")["papers"]}
    dropped = {}
    for pack_path in sorted((output / "data/packs" / cfg["slug"]).glob("*.json")):
        pack = read_json(pack_path)
        [paper] = pack["papers"]
        pid = paper["paper_id"]
        source = cache / inventory[pid]["documents"]["question_paper"]["file_name"]
        points = removal_points(source)
        if not points or any(re.match(rf"{required_root}\b", e["question_number"])
                             for e in paper.get("excluded_questions", [])):
            continue  # nothing removed, or already left out by an earlier run
        # In these papers the omissions are shared across independently
        # numbered tasks. A positional guess would delete unrelated questions.
        review = register(code).get(pid, {}) if code in ('H408', 'H472') else {}
        if review and pid in stimulus_review.REVIEW:
            if review['qp'] != sha256(source.read_bytes()).hexdigest():
                raise ValueError(f'{pid}: review the changed public edition')
            original = json.dumps(pack, sort_keys=True)
            stimulus_review.apply(paper, pack['questions'])
            if original != json.dumps(pack, sort_keys=True):
                raise ValueError(f'{pid}: rebuild the pack to apply the reviewed source omissions')
            continue
        starts = {}
        for unit in pack["questions"]:
            region = unit["provenance"]["source_regions"][0]
            starts.setdefault(root(unit), (region["page"], region["bbox"][1]))
        order = sorted(starts, key=starts.get)
        hit = set()
        for point in points:
            before = [q for q in order if starts[q] <= point]
            hit.add(before[-1] if before else order[0])
        if hit != {required_root}:
            raise SystemExit(f"{pid}: removed material maps to questions {sorted(hit)}; check by hand")
        gone = [u for u in pack["questions"] if root(u) in hit]
        ids = {u["question_id"] for u in gone}
        what = "a printed passage" if re.search(r"passages?", " ".join(u.get("preview_text", "") for u in gone), re.I) \
            else "printed source material"
        pack["questions"] = [u for u in pack["questions"] if u["question_id"] not in ids]
        paper["question_ids"] = [q for q in paper["question_ids"] if q not in ids]
        if "choice_groups" in paper:  # groups of options, each option a list of question ids
            paper["choice_groups"] = [[option for option in group if not set(option) & ids]
                                      for group in paper["choice_groups"]]
        excluded = paper.setdefault("excluded_questions", [])
        for unit in gone:
            if not any(e["question_number"] == unit["question_number"] for e in excluded):
                excluded.append({"question_number": unit["question_number"], "marks": unit["marks"], "compulsory": True,
                                 "reason": REASON.format(what=what)})
        paper["coverage_status"] = "partial"
        write_json(pack_path, pack)
        catalogue_path = output / "data" / f'{cfg["slug"]}-assets' / f"{pid}.json"
        if catalogue_path.exists():
            catalogue = json.loads(catalogue_path.read_text())
            used = {Path(url).name for u in pack["questions"] for url in json.dumps(u).split('"') if url.startswith("assets/")}
            catalogue["assets"] = {k: v for k, v in catalogue["assets"].items() if k in used}
            write_json(catalogue_path, catalogue, compact=True)
        dropped[pid] = sorted(u["question_number"] for u in gone)
        print(f"{pid}: left out {', '.join(dropped[pid])}")
    return dropped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--code", required=True)
    args = parser.parse_args()
    dropped = apply(args.code, args.cache)
    print(f"{args.code}: {len(dropped)} papers had copyright-removed material")


if __name__ == "__main__":
    main()
