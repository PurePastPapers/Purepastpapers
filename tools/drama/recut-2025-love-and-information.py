#!/usr/bin/env python3
"""Rebuild June 2025 question 4's shared introduction and two scored prompt images."""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
PAPER_ID = "EDUQAS_A690QS_2025_JUNE_C3"
OFFICIAL_PDF_SHA256 = "10dcbb485ef22d9c0081aecfc1e72d1b30f3c93a70650cfc17034a7422cd9088"
REGIONS = {
    "Q4_context.webp": (50, 128, 545, 187),
    "Q4_a.webp": (50, 200, 545, 235),
    "Q4_b.webp": (50, 260, 545, 308),
}


def recut(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != OFFICIAL_PDF_SHA256:
        raise ValueError("Expected the official June 2025 A690U30-1 question paper")
    catalogue_path = ROOT / "data" / "drama-assets" / f"{PAPER_ID}.json"
    catalogue = json.loads(catalogue_path.read_text())
    with fitz.open(source) as document:
        page = document[15]
        for name, region in REGIONS.items():
            pixels = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(region))
            with io.BytesIO() as output:
                Image.frombytes("RGB", (pixels.width, pixels.height), pixels.samples).save(
                    output, format="WEBP", lossless=True
                )
                image = output.getvalue()
            catalogue["assets"][name] = {
                "base64": base64.b64encode(image).decode("ascii"),
                "sha256": hashlib.sha256(image).hexdigest(),
                "width": pixels.width,
                "height": pixels.height,
            }
    catalogue_path.write_text(json.dumps(catalogue, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    recut(parser.parse_args().source)
