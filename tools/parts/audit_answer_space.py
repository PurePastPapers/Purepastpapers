#!/usr/bin/env python3
"""Find likely printed response lines in the question crops learners see.

This is a review queue. A dotted rule can be part of a diagram or a worksheet.
Compare each candidate with the publisher's paper before recutting. Mark schemes,
separate resources, and full-question context are outside the selected crop audit.
"""
import argparse
import base64
import binascii
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[2]
ASSET_PATH = re.compile(r"assets/([a-z0-9_-]+)/([A-Z0-9_]+)/([A-Za-z0-9_-]+\.webp)")


def dotted_lines(ink):
    """Return thin, wide rows of regularly spaced dots, with their x extents."""
    height, width = ink.shape
    margin = int(width * 0.04)
    body = ink[:, margin:width - margin]
    starts = body[:, 1:] & ~body[:, :-1]
    density = body.mean(axis=1)
    possible = np.flatnonzero((starts.sum(axis=1) >= 22) & (density >= 0.14) & (density <= 0.78))
    lines = []
    for y in possible:
        edges = np.flatnonzero(np.diff(np.r_[False, body[y], False]))
        left, right = edges[0], edges[-1]
        if right - left < width * 0.66:
            continue
        lengths = edges[1::2] - edges[::2]
        gaps = edges[2::2] - edges[1:-1:2]
        step = median(gaps)
        if lengths.max() > max(5, width * 0.018) or step < 1 or step > width * 0.022:
            continue
        if np.mean(np.abs(gaps - step) <= max(1, step * 0.35)) < 0.72:
            continue
        if lines and y == lines[-1][1]:
            top, _, previous_left, previous_right = lines[-1]
            lines[-1] = top, int(y + 1), min(previous_left, left + margin), max(previous_right, right + margin)
        else:
            lines.append((int(y), int(y + 1), int(left + margin), int(right + margin)))
    return [line for line in lines if line[1] - line[0] <= max(4, height * 0.007)]


def response_bands(image):
    """Return pixel bands around likely writing lines, without changing the image."""
    if image.width < 180 or image.height < 55:
        return []
    ink = np.asarray(image.convert("L")) < 218
    lines = dotted_lines(ink)
    bands = []
    lead = 0
    while lead + 2 < len(lines):
        first, second = lines[lead:lead + 2]
        spacing = second[0] - first[0]
        if not image.width * 0.018 <= spacing <= image.width * 0.16:
            lead += 1
            continue
        end = lead + 2
        while end < len(lines):
            line, previous = lines[end], lines[end - 1]
            aligned = max(abs(line[2] - first[2]), abs(line[3] - first[3])) <= image.width * 0.035
            if not aligned or abs(line[0] - previous[0] - spacing) > max(3, spacing * 0.2):
                break
            end += 1
        if end - lead < 3:
            lead += 1
            continue
        cluster = lines[lead:end]
        left, right = max(line[2] for line in cluster), min(line[3] for line in cluster)
        gaps = [ink[upper[1]:lower[0], left:right] for upper, lower in zip(cluster, cluster[1:])]
        # A graph or table can have horizontal dotted rules. Its vertical lines, marks,
        # and labels usually cross these gaps, which makes it unsafe to infer writing space.
        if left < right and all(gap.size and not gap.any() for gap in gaps):
            bands.append({
                "top": cluster[0][0], "bottom": cluster[-1][1],
                "line_count": len(cluster), "image_height": image.height,
            })
            lead = end
        else:
            lead += 1
    return bands


def audit(root, subjects, papers):
    """Audit active indexed packs and resolve each selected image's actual asset bundle."""
    index = json.loads((root / "data/packs/index.json").read_text())
    counts = Counter()
    candidates = []
    assets = defaultdict(set)
    for entry in index["packs"]:
        if entry.get("enabled") is False or (subjects and entry.get("subject_id") not in subjects):
            continue
        if papers and Path(entry["file"]).stem not in papers:
            continue
        counts["packs_selected"] += 1
        path = root / "data/packs" / entry["file"]
        if not path.is_file():
            counts["missing_packs"] += 1
            continue
        pack = json.loads(path.read_text())
        for question in pack.get("questions", []):
            if question.get("historical_only"):
                continue
            counts["units"] += 1
            url = (question.get("content") or {}).get("question_image_url")
            if not url:
                continue
            counts["units_with_image"] += 1
            match = ASSET_PATH.fullmatch(url)
            if not match:
                counts["unsupported_image_references"] += 1
                continue
            assets[match.groups()].add(question["question_id"])
    bundle_key, bundle = None, {}
    counts["unique_image_references"] = len(assets)
    for (slug, paper, name), ids in sorted(assets.items()):
        if bundle_key != (slug, paper):
            path = root / "data" / f"{slug}-assets" / f"{paper}.json"
            bundle = json.loads(path.read_text())["assets"] if path.is_file() else {}
            bundle_key = (slug, paper)
        asset = bundle.get(name)
        if not asset:
            counts["missing_images"] += 1
            continue
        try:
            with Image.open(io.BytesIO(base64.b64decode(asset["base64"], validate=True))) as img:
                bands = response_bands(img)
        except (binascii.Error, UnidentifiedImageError, OSError):
            counts["invalid_images"] += 1
            continue
        counts["images_checked"] += 1
        if bands:
            counts["candidate_images"] += 1
            counts["candidate_units"] += len(ids)
            candidates.append({
                "image": f"assets/{slug}/{paper}/{name}", "sha256": asset.get("sha256"),
                "question_ids": sorted(ids), "bands": bands,
            })
    return {"counts": dict(counts), "candidates": candidates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--subject", action="append", help="Only inspect this subject ID")
    parser.add_argument("--paper", action="append", help="Only inspect this paper ID")
    parser.add_argument("--report", type=Path, help="Write candidate details to this JSON file")
    args = parser.parse_args()
    result = audit(args.root, set(args.subject or []), set(args.paper or []))
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
