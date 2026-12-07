"""Read-only geometry, mark-cap and pixel verification for the staged Biology forms."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path

import fitz

from tools.boards.aqa import science_layout as science
from tools.boards.aqa import science_schemes as schemes
from tools.boards.aqa.science_render import render

from . import layout
from .build import CONFIG, COMPONENTS, STAGING, read, source


def question_markers(pdf, regions):
    labels, marks = [], []
    for record in regions:
        page = pdf[record["page"] - 1]
        area = layout.rectangle(page, record)
        rail = science.page_edges(page, science.table_rectangles(page))
        rows = list(science.lines(page, split_question_digits=True))
        for row in science.assemble_question_labels(rows, rail):
            if row.box.tl not in area:
                continue
            if label := science.question_label(row, rail):
                labels.append(label)
            if (match := science.MARK.fullmatch(row.text)) and row.box.x0 > page.rect.width * .6:
                marks.append(int(match[1]))
    return labels, marks


def nearby_scheme_labels(pdf, regions):
    found = []
    for record in regions:
        page = pdf[record["page"] - 1]
        bounds = layout.rectangle(page, record)
        for row in layout.visible_lines(page):
            if 42 < row.box.x0 < 94 and row.box.tl in bounds and (ref := schemes.REF.fullmatch(row.text)):
                found.append(science.canonical_label(ref[1]))
    return found


def verify(component, config, cache):
    manifest = config["papers"][component]
    qp_path = source(cache, manifest["question_paper"], component, "question_paper")
    ms_path = source(cache, manifest["mark_scheme"], component, "mark_scheme")
    pid = f"AQA_8464_2025_JUNE_{component}"
    questions = read(STAGING / f"data/packs/aqatrilogy/{pid}.json")["questions"]
    assets = read(STAGING / f"data/aqatrilogy-assets/{pid}.json")["assets"]
    held = set(config["forms"][component]["blocked_pages"])
    seen, problems = set(), []
    with fitz.open(qp_path) as qp, fitz.open(ms_path) as ms:
        units = science.extract(qp_path)["units"]
        rows, errors = layout.assessment_rows(ms, units)
        if errors:
            problems.extend(errors)
        for part in questions:
            label, cap = part["part_label"], part["marks"]
            meta = part["provenance"]
            prompt, context, scheme = (meta[k] for k in ("source_regions", "context_regions", "scheme_regions"))
            labels, marks = question_markers(qp, prompt)
            if (labels, marks) != ([label], [cap]):
                problems.append(f"{label} question geometry: {labels}, {marks}; expected {cap}")
            context_labels, context_marks = question_markers(qp, context)
            if any("." in ref for ref in context_labels) or context_marks:
                problems.append(f"{label} context contains another scored region: {context_labels}, {context_marks}")
            if held.intersection(region["page"] for region in prompt + context):
                problems.append(f"{label} overlaps credited pages")
            for page, lower, upper in config["forms"][component].get("restricted_question_regions", []):
                if any(r["page"] == page and layout.rectangle(qp[page - 1], r).y0 < upper
                       and layout.rectangle(qp[page - 1], r).y1 > lower for r in prompt + context):
                    problems.append(f"{label} overlaps held content")
            refs = nearby_scheme_labels(ms, scheme)
            if refs != [label] or rows[label]["marks"] != cap or rows[label]["regions"] != scheme:
                problems.append(f"{label} scheme geometry or mark cap: {refs}")
            for doc, regions, url in (
                (qp, prompt, part["content"]["question_image_url"]),
                (ms, scheme, part["content"]["mark_scheme_image_url"]),
                (qp, context, part["context"].get("stem_image_url")),
            ):
                assert bool(regions) == bool(url), label
                if not url:
                    continue
                name = url.rsplit("/", 1)[1]
                pixels = render(doc, regions)
                assert pixels == b64decode(assets[name]["base64"]), (component, label, name)
                assert sha256(pixels).hexdigest() == assets[name]["sha256"], (component, label, name)
                seen.add(name)
    assert seen == assets.keys()
    print(f"{component}: {len(questions)} part labels and tariffs, {len(seen)} crops, {len(problems)} findings", flush=True)
    for issue in problems:
        print(f"  {issue}")
    return problems


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    args = parser.parse_args()
    config = read(CONFIG)
    findings = [finding for k in COMPONENTS for finding in verify(k, config, args.cache)]
    raise SystemExit(bool(findings))
