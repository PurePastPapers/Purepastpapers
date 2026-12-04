#!/usr/bin/env python3
"""Independently compare the local 8525 pilot with existing publisher source files."""

import argparse
import base64
from collections import Counter
from contextlib import ExitStack, closing
import hashlib
import io
import json
from pathlib import Path
import re

import fitz
from PIL import Image
import pypdfium2

ROOT = Path(__file__).resolve().parents[2]
PAPER = "AQA_8525_2025_JUNE_1B"


def read(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_pixels(document, regions):
    pieces = []
    for region in regions:
        with closing(document[region["page"] - 1]) as page:
            with closing(page.render(scale=2)) as raster:
                full_page = raster.to_pil().convert("RGB")
        left, top, right, bottom = region["bbox"]
        width, height = full_page.size
        pixels = (round(left * width), round(top * height),
                  round(right * width), round(bottom * height))
        pieces.append(full_page.crop(pixels))
    output = Image.new("RGB", (max(piece.width for piece in pieces),
                              sum(piece.height for piece in pieces) + 12 * (len(pieces) - 1)), "white")
    offset = 0
    for piece in pieces:
        output.paste(piece, (0, offset))
        offset += piece.height + 12
    return output


def verify_crops(sources):
    pack = read(f"data/packs/aqagcsecs/{PAPER}.json")
    assets = read(f"data/aqagcsecs-assets/{PAPER}.json")["assets"]
    verified = set()
    counts = Counter()
    with ExitStack() as stack:
        source_paths = {"qp": sources / "AQA-85251B-QP-JUN25.PDF", "ms": sources / "AQA-85251-MS-JUN25.PDF"}
        documents = {key: stack.enter_context(pypdfium2.PdfDocument(path)) for key, path in source_paths.items()}
        hashes = {key: sha256(path) for key, path in source_paths.items()}
        for unit in pack["questions"]:
            content, context, source = unit["content"], unit["context"], unit["provenance"]
            assert hashes["qp"] == source["question_source_sha256"]
            assert hashes["ms"] == source["scheme_source_sha256"]
            evidence = (
                ("prompt", "qp", content["question_image_url"], source["source_regions"]),
                ("scheme", "ms", content["mark_scheme_image_url"], source["scheme_regions"]),
                ("stem", "qp", context.get("stem_image_url"), source["context_regions"]),
            )
            for role, document, url, regions in evidence:
                if not url:
                    assert not regions, f"{unit['question_id']}: {role} has unused source regions"
                    continue
                name = url.rsplit("/", 1)[-1]
                asset = assets[name]
                raw = base64.b64decode(asset["base64"], validate=True)
                assert hashlib.sha256(raw).hexdigest() == asset["sha256"], name
                expected = source_pixels(documents[document], regions)
                with Image.open(io.BytesIO(raw)) as compressed:
                    actual = compressed.convert("RGB")
                assert actual.size == expected.size and actual.tobytes() == expected.tobytes(), name
                if name not in verified:
                    verified.add(name)
                    counts[role] += 1
    assert verified == set(assets), "An asset was not independently reconstructed"
    return counts


def verify_report(path):
    links = read(f"data/reports/aqagcsecs/{PAPER}.json")
    assert links["coverage_status"] == "page_only"
    assert sha256(path) == links["source_sha256"]
    with fitz.open(path) as pdf:
        assert len(pdf) == links["source_pages"]
        cover = pdf[0].get_text()
        assert "8525/1 (1A/B/C)" in cover and "June 2025" in cover
        overview, = links["general"]["pages"]
        assert "Introduction" in {line.strip() for line in pdf[overview - 1].get_text().splitlines()}
        assert not links["general"]["paras"]
        for section in links["sections"]:
            assert not section["paras"] and not section.get("img")
            page, = section["pages"]
            target, = section["targets"]
            label = target.get("part", target["q"]).lstrip("0")
            heading = rf"(?im)^\s*Question\s+{re.escape(label)}\s*$"
            assert re.search(heading, pdf[page - 1].get_text()), section["id"]
    return len(links["sections"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, help="Directory of existing Paper 1B QP and shared Paper 1 MS")
    parser.add_argument("report", type=Path, help="Existing independently verified Paper 1 report PDF")
    args = parser.parse_args()
    print(dict(verify_crops(args.sources)), "exact pixel matches with PDFium 2× and 12-pixel joins")
    print(verify_report(args.report), "verified question/part report links, no report body")


if __name__ == "__main__":
    main()
