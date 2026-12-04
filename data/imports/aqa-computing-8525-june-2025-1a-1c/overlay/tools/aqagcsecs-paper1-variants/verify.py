#!/usr/bin/env python3
"""Independently replay the exact Paper 1 crops and report page-link metadata."""

import argparse
import base64
from collections import Counter
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageOps
import pypdfium2

from build import IMPORT_DIR, MS_SHA, PAPER_PREFIX, REPORT_SHA, ROOT, VARIANTS


def digest(body):
    return sha256(body).hexdigest()


def data(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def source_pixels(pdf, regions):
    pieces = []
    for region in regions:
        with closing(pdf[region["page"] - 1]) as page, closing(page.render(scale=2)) as raster:
            image = raster.to_pil().convert("RGB")
        bounds = tuple(round(fraction * dimension) for fraction, dimension in zip(region["bbox"], image.size * 2))
        pieces.append(image.crop(bounds))
    merged = Image.new("RGB", (max(image.width for image in pieces),
                               sum(image.height for image in pieces) + 12 * (len(pieces) - 1)), "white")
    y = 0
    for image in pieces:
        merged.paste(image, (0, y))
        y += image.height + 12
    return merged


def assert_no_word_cut(lines_by_page, region, label):
    page, lines = lines_by_page[region["page"] - 1]
    rect = fitz.Rect(*(edge * length for edge, length in zip(region["bbox"], (page.width, page.height) * 2)))
    for left, top, right, bottom, text in lines:
        if text and left < rect.x1 and right > rect.x0 and (top < rect.y0 < bottom or top < rect.y1 < bottom):
            raise AssertionError(f"{label}: prompt/context edge crosses text on PDF page {region['page']}")


def lines_and_sizes(question):
    result = []
    with fitz.open(question) as document:
        for page in document:
            lines = []
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    text = "".join(span["text"] for span in line["spans"]).strip()
                    if text and "continues on the next page" not in text and "Turn over" not in text:
                        lines.append((*line["bbox"], text))
            result.append((page.rect, lines))
    return result


def verify_form(tag, qp, ms, report_path):
    paper_id = PAPER_PREFIX + tag
    language, entry, qp_url, qp_hash = VARIANTS[tag]
    pack = data(f"data/packs/aqagcsecs/{paper_id}.json")
    catalogue = data(f"data/aqagcsecs-assets/{paper_id}.json")
    report = data(f"data/reports/aqagcsecs/{paper_id}.json")
    paper, = pack["papers"]
    units = pack["questions"]
    assert paper["paper_id"] == catalogue["paper_id"] == report["paper_id"] == paper_id
    assert paper["programming_language"] == language and paper["entry_code"] == entry
    assert paper["coverage_status"] == "complete" and paper["duration_minutes"] == 120
    assert len(units) == len(set(paper["question_ids"])) == 37
    assert [unit["question_id"] for unit in units] == paper["question_ids"]
    assert sum(unit["marks"] for unit in units) == paper["total_marks"] == paper["available_marks"] == 90
    assert all(unit["programming_language"] == language and unit["component"] == tag for unit in units)
    assert not any(unit.get("depends_on_question_ids") for unit in units)

    assert digest(report_path.read_bytes()) == report["source_sha256"] == REPORT_SHA
    assert report["coverage_status"] == "page_only" and report["source_pages"] == 8
    assert report["source_url"] == paper["examiner_report_url"] and not report["general"]["paras"]
    assert len(report["sections"]) == 40
    assert all(not section["paras"] and not section.get("img") and len(section["pages"]) == 1 for section in report["sections"])
    pages = {section["id"]: section["pages"][0] for section in report["sections"]}
    assert {key: pages[key] for key in ("q-01.4", "q-04.5", "q-04.6", "q-10.2", "q-11.5")} == {
        "q-01.4": 4, "q-04.5": 4, "q-04.6": 5, "q-10.2": 6, "q-11.5": 6,
    }
    assert pages.keys() >= {f"q-{number}" for number in range(1, 12)}

    assert digest(qp.read_bytes()) == qp_hash and digest(ms.read_bytes()) == MS_SHA
    lines = lines_and_sizes(qp)
    assets = catalogue["assets"]
    seen = set()
    counts = Counter()
    with pypdfium2.PdfDocument(qp) as qp_pdf, pypdfium2.PdfDocument(ms) as ms_pdf:
        for unit in units:
            content, ctx, provenance = (unit[key] for key in ("content", "context", "provenance"))
            assert provenance["question_source_sha256"] == qp_hash
            assert provenance["scheme_source_sha256"] == MS_SHA
            qp_page = provenance["source_regions"][0]["page"]
            ms_page = provenance["scheme_regions"][0]["page"]
            starter_page = (provenance["context_regions"] or provenance["source_regions"])[0]["page"]
            assert provenance["question_source_url"] == f"{qp_url}#page={qp_page}"
            assert provenance["scheme_source_url"] == f"{paper['full_mark_scheme_pdf_url']}#page={ms_page}"
            assert ctx["full_question_pdf_url"] == f"{qp_url}#page={starter_page}"
            assert ctx["full_scheme_pdf_url"] == paper["full_mark_scheme_pdf_url"]
            for role, pdf, link, regions in (
                ("prompt", qp_pdf, content["question_image_url"], provenance["source_regions"]),
                ("scheme", ms_pdf, content["mark_scheme_image_url"], provenance["scheme_regions"]),
                ("stem", qp_pdf, ctx.get("stem_image_url"), provenance["context_regions"]),
            ):
                if not link:
                    assert not regions
                    continue
                name = Path(link).name
                assert link == f"assets/aqagcsecs/{paper_id}/{name}"
                if name in seen:
                    continue
                if role != "scheme":
                    for region in regions:
                        assert_no_word_cut(lines, region, name)
                raw = base64.b64decode(assets[name]["base64"], validate=True)
                assert digest(raw) == assets[name]["sha256"], name
                pixels = source_pixels(pdf, regions)
                with Image.open(BytesIO(raw)) as image:
                    decoded = image.convert("RGB")
                assert decoded.size == pixels.size and decoded.tobytes() == pixels.tobytes(), name
                seen.add(name)
                counts[role] += 1
    assert seen == set(assets) and counts == {"prompt": 37, "scheme": 37, "stem": 11}
    print(f"{paper_id}: {dict(counts)} exact crops and 40 scoped link-only report sections")
    return units, assets, report["sections"]


def asset_name(link):
    return Path(link).name


def render_visuals(tag, units, assets, output):
    rows = []
    added_stems = set()
    for unit in units:
        stem = unit["context"].get("stem_image_url")
        if stem and stem not in added_stems:
            added_stems.add(stem)
            rows.append(("Shared context", [asset_name(stem)]))
        content = unit["content"]
        origin = unit["provenance"]
        prompt_pages = ",".join(str(region["page"]) for region in origin["source_regions"])
        scheme_pages = ",".join(str(region["page"]) for region in origin["scheme_regions"])
        rows.append((f"{unit['scheme_question_number']} | {unit['marks']} marks | QP p{prompt_pages} | MS p{scheme_pages}",
                     [asset_name(content["question_image_url"]), asset_name(content["mark_scheme_image_url"])]))

    output.mkdir(parents=True, exist_ok=True)
    sheets = []
    for start in range(0, len(rows), 2):
        pair = rows[start:start + 2]
        panels = []
        for label, filenames in pair:
            images = []
            for filename in filenames:
                body = base64.b64decode(assets[filename]["base64"])
                with Image.open(BytesIO(body)) as image:
                    display = image.convert("RGB")
                display.thumbnail((690 if len(filenames) == 2 else 1380, 1000))
                images.append(ImageOps.expand(display, border=1, fill="#acacab"))
            panel = Image.new("RGB", (1395, 24 + max(image.height for image in images)), "#efeeeb")
            ImageDraw.Draw(panel).text((6, 4), f"{tag} | {label}", fill="#181714")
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
        path = output / f"8525-{tag}-{start // 2 + 1:02}.png"
        sheet.save(path)
        sheets.append({"sheet": path.name, "sha256": digest(path.read_bytes()),
                       "assets": [name for _, filenames in pair for name in filenames]})
    return sheets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qp_sources", type=Path)
    parser.add_argument("mark_scheme", type=Path)
    parser.add_argument("cached_report", type=Path)
    parser.add_argument("--visual-output", type=Path)
    parser.add_argument("--visual-manifest", type=Path, default=ROOT / IMPORT_DIR / "visual-review.json")
    args = parser.parse_args()
    results = {tag: verify_form(tag, args.qp_sources / f"AQA-8525{tag}-QP-JUN25.PDF", args.mark_scheme, args.cached_report)
               for tag in VARIANTS}
    _, assets_a, reports_a = results["1A"]
    _, assets_c, reports_c = results["1C"]
    assert reports_a == reports_c
    scheme_changes = {key for key in assets_a.keys() if key.endswith("_scheme.webp")
                      and assets_a[key]["sha256"] != assets_c[key]["sha256"]}
    assert scheme_changes == {"Q02_P1_scheme.webp", "Q02_P2_scheme.webp", "Q03_W_scheme.webp", "Q04_P2_scheme.webp",
                              "Q05_P3_scheme.webp", "Q05_P4_scheme.webp", "Q10_P3_scheme.webp", "Q11_P5_scheme.webp"}
    assert all(assets_a[name]["sha256"] != assets_c[name]["sha256"] for name in ("Q01_stem.webp", "Q02_stem.webp", "Q11_stem.webp"))
    print("29 exact shared scheme crops and eight distinct designated-language scheme crops per form")
    if args.visual_output:
        manifest = {tag: render_visuals(tag, units, assets, args.visual_output) for tag, (units, assets, _) in results.items()}
        args.visual_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("48 reproducible local contact sheets")


if __name__ == "__main__":
    main()
