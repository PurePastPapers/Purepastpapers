"""Render June 2025 Psychology marking sections from the two hash-pinned AQA PDFs.

Run with Paper 1 and Paper 2 mark-scheme PDF paths as positional arguments.
"""
import argparse
import base64
import hashlib
import io
import json
import re
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def marking_sections(doc, expected):
    # In both schemes the question label is consistently boxed in the left margin.
    headings = []
    for page in list(doc)[3:]:
        for x, y, _, _, word, *_ in page.get_text("words"):
            if 52 < x < 65 and 75 < y < 760 and re.fullmatch(r"\d{2}(?:\.\d)?", word):
                headings.append((word.lstrip("0"), page.number, y - 7))
    assert [n for n, _, _ in headings] == expected, "Printed labels differ from pack"
    return {label: ((page, top), (end_page, end_y))
            for (label, page, top), (_, end_page, end_y) in
            zip(headings, headings[1:] + [(None, len(doc) - 1, 785)])}


def render(doc, start, end):
    pieces = []
    for i in range(start[0], end[0] + 1):
        page = doc[i]
        top = start[1] if i == start[0] else 72
        bottom = end[1] if i == end[0] else 785
        words = [w for w in page.get_text("words") if w[1] >= top and w[3] < bottom]
        # An intervening section title belongs to the next question.
        sections = [w[1] for w in words if w[4] == "Section" and w[0] < 55 and w[1] < 125]
        if sections:
            bottom = min(bottom, min(sections) - 1)
            words = [w for w in words if w[3] < bottom]
        if not words:
            continue
        clip = fitz.Rect(30, top, page.rect.width - 30, min(bottom, max(w[3] for w in words) + 9))
        pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), clip=clip, alpha=False)
        pieces.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    image = Image.new("RGB", (max(p.width for p in pieces), sum(p.height for p in pieces) + 12 * (len(pieces) - 1)), "white")
    y = 0
    for piece in pieces:
        image.paste(piece, (0, y))
        y += piece.height + 12
    buffer = io.BytesIO()
    image.save(buffer, "WEBP", lossless=True)
    return buffer.getvalue()


def attach(component, source):
    paper = f"AQA_8182_2025_JUNE_P{component}"
    pack_file = ROOT / "data/packs/gcsepsych" / f"{paper}.json"
    catalogue_file = ROOT / "data/gcsepsych-assets" / f"{paper}.json"
    pack = json.loads(pack_file.read_text())
    catalogue = json.loads(catalogue_file.read_text())
    questions = pack["questions"]
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert all(q["provenance"]["scheme_source_sha256"] == digest for q in questions)
    with fitz.open(source) as doc:
        labels = [n for q in questions for n in q["provenance"]["original_parts"]]
        sections = marking_sections(doc, labels)
        for q in questions:
            if q["content"]["mark_scheme_image_url"] and not q["content"]["mark_scheme_image_url"].split("/")[-1].startswith("MS2025_"):
                continue
            parts = q["provenance"]["original_parts"]
            start, end = sections[parts[0]][0], sections[parts[-1]][1]
            assert start[0] + 1 == q["provenance"]["scheme_page"], parts
            data = render(doc, start, end)
            name = "MS2025_" + "_".join(n.replace(".", "_") for n in parts) + ".webp"
            catalogue["assets"][name] = {"base64": base64.b64encode(data).decode(), "sha256": hashlib.sha256(data).hexdigest()}
            q["content"]["mark_scheme_image_url"] = f"assets/gcsepsych/{paper}/{name}"
    pack_file.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + "\n")
    catalogue_file.write_text(json.dumps(catalogue, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdfs", type=Path, nargs=2)
    for component, path in enumerate(parser.parse_args().pdfs, 1):
        attach(component, path)
