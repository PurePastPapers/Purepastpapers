#!/usr/bin/env python3
"""Verify all stored June 2025 source regions against exact cached publisher PDFs."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

import fitz

from tools.boards.aqa import science_layout as layout
from tools.boards.aqa import science_schemes as schemes
from tools.boards.aqa.science_render import render

from .foundation import verify_foundation_asset


ROOT = Path(__file__).resolve().parents[2]
STAGING = ROOT / "data/imports/aqa-biology-8461-june-2025-series-review"
COMPONENTS = ("1F", "1H", "2F", "2H")


def read(relative):
    return json.loads((relative).read_text())


def inside(row, area):
    return fitz.Point((row.box.x0 + row.box.x1) / 2, schemes.center(row)) in area


def clip(doc, entry):
    page = doc[entry["page"] - 1]
    x0, y0, x1, y1 = entry["bbox"]
    return page, fitz.Rect(x0 * page.rect.width, y0 * page.rect.height,
                           x1 * page.rect.width, y1 * page.rect.height)


def source_labels(question_pdf, regions):
    labels, tariffs = [], []
    for region in regions:
        page, area = clip(question_pdf, region)
        rail = layout.page_edges(page, layout.table_rectangles(page))
        rows = list(layout.lines(page, split_question_digits=True))
        for row in layout.assemble_question_labels(rows, rail):
            if not inside(row, area):
                continue
            if label := layout.question_label(row, rail):
                labels.append(label)
            if (mark := layout.MARK.fullmatch(row.text)) and row.box.x0 > page.rect.width * .6:
                tariffs.append(int(mark[1]))
    return labels, tariffs


def check(cache, component, config, foundation_assets):
    paper_id = f"AQA_8461_2025_JUNE_{component}"
    pinned = {row["kind"]: row for row in config["sources"] if row["component"] == component}
    pdfs = [cache / pinned[kind]["filename"] for kind in ("question_paper", "mark_scheme")]
    for path, kind in zip(pdfs, ("question_paper", "mark_scheme")):
        assert sha256(path.read_bytes()).hexdigest() == pinned[kind]["sha256"], path.name
    questions = read(STAGING / f"data/packs/aqagcsebio/{paper_id}.json")["questions"]
    asset_path = foundation_assets if component == "1F" else STAGING / f"data/aqagcsebio-assets/{paper_id}.json"
    assets = read(asset_path)["assets"]
    form = config["forms"][component]
    held = set(form["third_party_pages"])
    seen = set()
    units = layout.extract(pdfs[0])["units"]
    rows, _ = schemes.extract(pdfs[1], units)
    with fitz.open(pdfs[0]) as qp, fitz.open(pdfs[1]) as ms:
        for question in questions:
            label, marks = question["part_label"], question["marks"]
            provenance = question["provenance"]
            own = provenance["source_regions"]
            context = provenance["context_regions"]
            scheme = provenance["scheme_regions"]
            assert not held.intersection(region["page"] for region in own + context), label
            for page_number, lower, upper in form.get("restricted_question_regions", []):
                assert all(region["page"] != page_number or clip(qp, region)[1].y1 <= lower
                           or clip(qp, region)[1].y0 >= upper for region in own + context), label
            assert source_labels(qp, own) == ([label], [marks]), (label, source_labels(qp, own))
            assert all("." not in ref for ref in source_labels(qp, context)[0]), label
            official_refs = []
            for region in scheme:
                page, area = clip(ms, region)
                for row in layout.lines(page, split_marking_labels=True):
                    if 48 < row.box.x0 < 90 and inside(row, area) and (ref := schemes.REF.fullmatch(row.text)):
                        official_refs.append(layout.canonical_label(ref[1]))
            assert official_refs == [label], (label, official_refs)
            if label in form["extended_responses"]:
                page, area = clip(ms, scheme[0])
                left, right = 450, 480
                bands = {
                    row.text.replace("–", "-") for row in layout.lines(page)
                    if left < row.box.x0 < right and inside(row, area)
                }
                assert bands == {"0", *(f"{n}-{n + 1}" for n in range(1, marks, 2))}, (label, bands)
                page, area = clip(ms, scheme[-1])
                assert "indicative content" in page.get_text(clip=area).casefold(), label
            else:
                assert rows[label]["regions"] == scheme and rows[label]["marks"] == marks, label
            for doc, regions, url in (
                (qp, own, question["content"]["question_image_url"]),
                (ms, scheme, question["content"]["mark_scheme_image_url"]),
                (qp, context, question["context"].get("stem_image_url")),
            ):
                assert bool(regions) == bool(url), label
                if not url:
                    continue
                name = url.rsplit("/", 1)[1]
                rendered = render(doc, regions)
                assert rendered == b64decode(assets[name]["base64"]), (label, name)
                assert sha256(rendered).hexdigest() == assets[name]["sha256"], (label, name)
                seen.add(name)
    assert seen == assets.keys()
    print(f"{component} source geometry: {len(questions)} matching printed labels and tariffs, {len(seen)} reconstructed crops")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--foundation-assets", required=True, type=Path)
    args = parser.parse_args()
    verify_foundation_asset(args.foundation_assets)
    config = read(ROOT / "tools/aqagcsebiojune25/pilot.json")
    for component in COMPONENTS:
        check(args.cache, component, config, args.foundation_assets)
