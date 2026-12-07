#!/usr/bin/env python3
"""Render private, labeled review sheets from the verified 8525 source crops."""

import argparse
import base64
from hashlib import sha256
from itertools import groupby
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[2]
PAPER = "AQA_8525_2025_JUNE_1B"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def review_row(title, paths, assets):
    panels = []
    for path in paths:
        asset = assets[Path(path).name]
        with Image.open(BytesIO(base64.b64decode(asset["base64"]))) as source:
            panel = source.convert("RGB")
        panel.thumbnail((690 if len(paths) == 2 else 1380, 830))
        panels.append(ImageOps.expand(panel, border=1, fill="#a9aaa9"))
    row = Image.new("RGB", (1395, 24 + max(panel.height for panel in panels)), "#efeeeb")
    ImageDraw.Draw(row).text((6, 4), title, fill="#181714")
    x = 3
    for panel in panels:
        row.paste(panel, (x, 23))
        x += panel.width + 9
    return row


def pages(regions):
    return ",".join(str(region["page"]) for region in regions)


def build(out):
    units = read(f"data/packs/aqagcsecs/{PAPER}.json")["questions"]
    assets = read(f"data/aqagcsecs-assets/{PAPER}.json")["assets"]
    reviewed = []
    for question, group in groupby(units, key=lambda unit: unit["question_number"]):
        rows = []
        shown_stems = set()
        for unit in group:
            stem = unit["context"].get("stem_image_url")
            if stem and stem not in shown_stems:
                shown_stems.add(stem)
                row = review_row(f"Q{question} shared context ({Path(stem).name})", [stem], assets)
                rows.append((row, None, Path(stem).name))
            source = unit["provenance"]
            title = (f"{unit['scheme_question_number']} | {unit['marks']} marks | "
                     f"prompt p{pages(source['source_regions'])} | scheme p{pages(source['scheme_regions'])}")
            images = unit["content"]
            row = review_row(title, [images["question_image_url"], images["mark_scheme_image_url"]], assets)
            rows.append((row, unit["scheme_question_number"], None))
        for offset in range(0, len(rows), 2):
            part = rows[offset:offset + 2]
            sheet = Image.new("RGB", (1395, sum(row.height for row, _, _ in part) + 4), "white")
            y = 0
            for row, _, _ in part:
                sheet.paste(row, (0, y))
                y += row.height + 4
            path = out / f"Q{int(question):02}-{offset // 2 + 1}.png"
            sheet.save(path)
            reviewed.append({
                "sheet": path.name, "sha256": sha256(path.read_bytes()).hexdigest(),
                "printed_units": [label for _, label, _ in part if label],
                "shared_stems": [name for _, _, name in part if name],
            })
    return {"paper_id": PAPER, "reviewer_type": "model", "sheets": reviewed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    print(json.dumps(build(args.output), indent=2))


if __name__ == "__main__":
    main()
