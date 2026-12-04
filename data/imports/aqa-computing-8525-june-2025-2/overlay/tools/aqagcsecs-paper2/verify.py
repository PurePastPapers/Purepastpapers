#!/usr/bin/env python3
"""Independently reconstruct all Paper 2 source crops and optionally render QA sheets."""

import argparse
import base64
from collections import Counter
from contextlib import ExitStack, closing
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
import pypdfium2

ROOT = Path(__file__).resolve().parents[2]
PAPER = "AQA_8525_2025_JUNE_02"
DEPENDENCY = {f"{PAPER}_Q18_P2": [f"{PAPER}_Q18_P1"]}
REPORT_SHA = "eda51cbcf483e74d5b9db2690a3652106200b822cb2b3cbee42cbe1170d798f9"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def pixels(document, source):
    pieces = []
    for region in source:
        with closing(document[region["page"] - 1]) as page, closing(page.render(scale=2)) as raster:
            full = raster.to_pil().convert("RGB")
        bounds = tuple(round(edge * length) for edge, length in zip(region["bbox"], full.size * 2))
        pieces.append(full.crop(bounds))
    result = Image.new("RGB", (max(im.width for im in pieces),
                               sum(im.height for im in pieces) + 12 * (len(pieces) - 1)), "white")
    y = 0
    for piece in pieces:
        result.paste(piece, (0, y))
        y += piece.height + 12
    return result


def verify(sources):
    pack = read(f"data/packs/aqagcsecs/{PAPER}.json")
    catalogue = read(f"data/aqagcsecs-assets/{PAPER}.json")
    report = read(f"data/reports/aqagcsecs/{PAPER}.json")
    paper, = pack["papers"]
    units = pack["questions"]
    assert paper["paper_id"] == catalogue["paper_id"] == report["paper_id"] == PAPER
    assert paper["coverage_status"] == "complete"
    assert len(units) == len(set(paper["question_ids"])) == 45
    assert [u["question_id"] for u in units] == paper["question_ids"]
    assert sum(u["marks"] for u in units) == paper["total_marks"] == paper["available_marks"] == 90
    assert {u["question_id"]: u["depends_on_question_ids"] for u in units if u.get("depends_on_question_ids")} == DEPENDENCY
    assert report["coverage_status"] == "page_only"
    assert report["source_sha256"] == REPORT_SHA and report["source_url"] == paper["examiner_report_url"]
    assert not report["general"]["paras"]
    assert [s["id"] for s in report["sections"]] == [f"q-{u['scheme_question_number']}" for u in units]
    assert all(not s["paras"] and not s.get("img") and all(1 <= p <= 11 for p in s["pages"]) for s in report["sections"])
    assert [s["pages"] for s in report["sections"] if s["id"] in {"q-18.1", "q-18.2"}] == [[8], [9]]

    assets = catalogue["assets"]
    counts = Counter()
    seen = set()
    with ExitStack() as stack:
        files = {"qp": sources / "AQA-85252-QP-JUN25.pdf", "ms": sources / "AQA-85252-MS-JUN25.PDF"}
        docs = {key: stack.enter_context(pypdfium2.PdfDocument(path)) for key, path in files.items()}
        hashes = {key: digest(path.read_bytes()) for key, path in files.items()}
        for unit in units:
            item = unit["content"]
            context = unit["context"]
            origin = unit["provenance"]
            assert origin["question_source_sha256"] == hashes["qp"]
            assert origin["scheme_source_sha256"] == hashes["ms"]
            for field, paper_field, regions in (
                ("question_source_url", "full_paper_pdf_url", origin["source_regions"]),
                ("scheme_source_url", "full_mark_scheme_pdf_url", origin["scheme_regions"]),
            ):
                assert origin[field] == f"{paper[paper_field]}#page={regions[0]['page']}", unit["question_id"]
            context_page = (origin["context_regions"] or origin["source_regions"])[0]["page"]
            assert context["full_question_pdf_url"] == f"{paper['full_paper_pdf_url']}#page={context_page}"
            assert context["full_scheme_pdf_url"] == paper["full_mark_scheme_pdf_url"]
            for role, kind, path, regions in (
                ("prompt", "qp", item["question_image_url"], origin["source_regions"]),
                ("scheme", "ms", item["mark_scheme_image_url"], origin["scheme_regions"]),
                ("stem", "qp", context.get("stem_image_url"), origin["context_regions"]),
            ):
                if path is None:
                    assert not regions
                    continue
                name = Path(path).name
                asset = assets[name]
                raw = base64.b64decode(asset["base64"], validate=True)
                assert digest(raw) == asset["sha256"], name
                expected = pixels(docs[kind], regions)
                with Image.open(BytesIO(raw)) as image:
                    actual = image.convert("RGB")
                assert expected.size == actual.size and expected.tobytes() == actual.tobytes(), name
                if name not in seen:
                    counts[role] += 1
                    seen.add(name)
    assert seen == set(assets) and counts == {"prompt": 45, "scheme": 45, "stem": 4}
    print(f"{dict(counts)} exact crops; 45 scoped report links; 90 marks; one linked pair")
    return units, assets


def visual_sheets(units, assets, output):
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    shown = set()
    for unit in units:
        stem = unit["context"].get("stem_image_url")
        if stem and stem not in shown:
            shown.add(stem)
            rows.append((f"Context {Path(stem).name}", [stem], None, Path(stem).name))
        content = unit["content"]
        pages = lambda value: ",".join(str(region["page"]) for region in value)
        origin = unit["provenance"]
        label = unit["scheme_question_number"]
        title = (f"{label} | {unit['marks']} marks | prompt p{pages(origin['source_regions'])}"
                 f" | scheme p{pages(origin['scheme_regions'])}")
        rows.append((title, [content["question_image_url"], content["mark_scheme_image_url"]], label, None))

    sheets = []
    for start in range(0, len(rows), 2):
        group = rows[start:start + 2]
        panels = []
        for label, image_paths, _, _ in group:
            images = []
            for path in image_paths:
                with Image.open(BytesIO(base64.b64decode(assets[Path(path).name]["base64"]))) as crop:
                    image = crop.convert("RGB")
                image.thumbnail((690 if len(image_paths) == 2 else 1380, 800))
                images.append(ImageOps.expand(image, border=1, fill="#a9aaa9"))
            panel = Image.new("RGB", (1395, 24 + max(i.height for i in images)), "#efeeeb")
            ImageDraw.Draw(panel).text((6, 4), label, fill="#181714")
            x = 3
            for image in images:
                panel.paste(image, (x, 23))
                x += image.width + 9
            panels.append(panel)
        sheet = Image.new("RGB", (1395, sum(panel.height for panel in panels) + 4), "white")
        y = 0
        for panel in panels:
            sheet.paste(panel, (0, y))
            y += panel.height + 4
        path = output / f"8525-2-{start // 2 + 1:02}.png"
        sheet.save(path)
        sheets.append({"sheet": path.name, "sha256": digest(path.read_bytes()),
                       "printed_units": [label for _, _, label, _ in group if label],
                       "shared_stems": [stem for _, _, _, stem in group if stem]})
    return {"paper_id": PAPER, "reviewer_type": "model", "sheets": sheets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("--visual-output", type=Path)
    parser.add_argument("--visual-manifest", type=Path)
    args = parser.parse_args()
    units, assets = verify(args.sources)
    if args.visual_output:
        manifest = visual_sheets(units, assets, args.visual_output)
        if args.visual_manifest:
            args.visual_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{len(manifest['sheets'])} local visual review sheets")


if __name__ == "__main__":
    main()
