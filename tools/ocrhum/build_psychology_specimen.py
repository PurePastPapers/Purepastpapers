"""Build the three separately qualified OCR H569 specimens from reviewed source geometry."""
import argparse
from collections import defaultdict
import io
from pathlib import Path
import re

import pypdfium2 as pdfium
from PIL import Image

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr.crop_regions import reviewed_prompt_regions
from tools.boards.ocr.science import asset_name, render
from tools.ocrhum.layout import choice_count, locate, marks_for_sitting
from tools.ocrhum.psychology_schemes import syllabus_schemes
from tools.ocrhum.sources import CONFIG, read_json, sha256

CODE = "H569"
TAXONOMY = Path(__file__).with_name("psychology-specimen.json")
ANSWER_SPACE = Path(__file__).with_name("psychology-specimen-answer-space.json")
OPTION_TITLES = ("Child psychology", "Environmental psychology", "Sport and exercise psychology")


def specification(cfg, source, topics):
    sections, point_ids = {}, {}
    for paper, scope, title, entries in topics:
        section = sections.setdefault(paper, {
            "id": f"OCR_{CODE}_P{paper}", "code": paper,
            "title": cfg["components"][int(paper) - 1][0], "topics": [],
        })
        points = []
        for code, name in entries.items():
            pid = f"OCR_{CODE}_{code}"
            points.append({"id": pid, "code": code, "title": name})
            point_ids[code] = pid
        topic = {"id": f"OCR_{CODE}_T{scope}", "code": scope, "title": title, "points": points}
        if scope.startswith("3.3.3."):
            topic["kind"] = "option"
        section["topics"].append(topic)
    return {
        "subject_id": cfg["id"], "title": f"OCR A level Psychology ({CODE})",
        "source_url": source["url"], "source_sha256": source["sha256"],
        "specification_version": source["version"], "sections": list(sections.values()),
        "point_order": list(point_ids.values()),
    }, point_ids


def render_reviewed_prompt(document, regions):
    # The mark often shares the final response row. Keep its approved source crop
    # right-aligned below the prompt so its pixels and placement are preserved.
    prompt, tariff = [Image.open(io.BytesIO(render(document, [area]))) for area in regions]
    canvas = Image.new("RGB", (prompt.width, prompt.height + tariff.height + 10), "white")
    canvas.paste(prompt, (0, 0))
    canvas.paste(tariff, (prompt.width - tariff.width, prompt.height + 10))
    encoded = io.BytesIO()
    canvas.save(encoded, format="WEBP", lossless=True, method=2)
    return encoded.getvalue()


def pack_for(cfg, source, archive, paths, review, points, output, prompt_reviews=None):
    pid = source["paper_id"]
    documents = source["documents"]
    for key in ("question_paper", "mark_scheme"):
        if documents[key]["sha256"] != sha256(paths[key]):
            raise ValueError(f"{pid}: publisher PDF checksum mismatch ({key})")
    qp, ms = paths["question_paper"], paths["mark_scheme"]
    layout = locate(qp, source)
    units = layout["units"]
    tags = [entry.split("+") for entry in review["tags"].split()]
    choice = choice_count(CODE, source["component"])
    if layout["unresolved"] or len(units) != len(tags) or marks_for_sitting(units, choice) != source["max_marks"]:
        raise ValueError(f"{pid}: official marks and reviewed unit scopes disagree")
    schemes = syllabus_schemes(ms, source, units)
    ids = {unit["label"]: f'{pid}_{asset_name(unit["label"])}_U01' for unit in units}
    order = list(ids)
    prompt_reviews = prompt_reviews or {}
    if not prompt_reviews.keys() <= ids.keys():
        raise ValueError(f"{pid}: answer-space review covers an unknown label")
    by_number = defaultdict(list)
    for unit in units:
        by_number[unit["question"]].append(unit)
    for labels in review["shared"].values():
        if not set(labels) <= ids.keys():
            raise ValueError(f"{pid}: context covers an unknown label")

    records, assets, options = [], {}, defaultdict(list)
    prefix = f'assets/{cfg["slug"]}/{pid}/'
    with pdfium.PdfDocument(qp) as prompt_pdf, pdfium.PdfDocument(ms) as scheme_pdf:
        def image(name, document, regions, renderer=render):
            name += ".webp"
            if name not in assets:
                assets[name] = renderer(document, regions)
            return prefix + name

        for unit, assessed in zip(units, tags, strict=True):
            label, number = unit["label"], unit["question"]
            stem_labels = [key for key in unit["stems"]
                           if re.search(r"\w{3}", layout["stems"][key]["text"])]
            shared_labels = [key for key, labels in review["shared"].items() if label in labels]
            ctx, regions = {}, []
            for key in shared_labels:
                areas = layout["gaps"][key]["regions"]
                regions.extend(areas)
                ctx.setdefault("figures", []).append({
                    "label": "Shared source printed in the question paper", "source": "question_paper",
                    "image_url": image(f"GAP_{asset_name(key)}", prompt_pdf, areas),
                })
            if label not in review.get("without_stem", []):
                for key in stem_labels:
                    areas = layout["stems"][key]["regions"]
                    regions.extend(areas)
                    ctx.setdefault("figures", []).append({
                        "label": "Printed question introduction", "source": "question_paper",
                        "image_url": image(f"STEM_{asset_name(key)}", prompt_pdf, areas),
                    })
            if len(by_number[number]) > 1:
                parts = by_number[number]
                whole_regions = []
                for part in parts:
                    for key, labels in review["shared"].items():
                        if part["label"] in labels:
                            whole_regions.extend(layout["gaps"][key]["regions"])
                    for key in part["stems"]:
                        if re.search(r"\w{3}", layout["stems"][key]["text"]):
                            whole_regions.extend(layout["stems"][key]["regions"])
                    whole_regions.extend(part["regions"])
                unique = {(r["page"], *r["bbox"]): r for r in whole_regions}
                ctx["full_question_image_url"] = image(
                    f"FULL_{asset_name(number)}", prompt_pdf, [unique[key] for key in sorted(unique)],
                )
            qid = ids[label]
            name = asset_name(label)
            marks = unit["marks"]
            prompt_review = prompt_reviews.get(label)
            prompt_regions = reviewed_prompt_regions(
                prompt_review, documents["question_paper"]["sha256"], marks, unit["regions"],
            )
            evidence = schemes[label]
            summary = re.sub(r"^\d+[#*]*\s*|^\([a-z]+\)[*#]*\s*", "", unit["text"])
            summary = re.sub(r"(?:\.{3,}|…+)[. …]*", " ", summary)
            record = {
                "question_id": qid, "source_type": "real_past_paper", "paper_id": pid,
                "subject_id": cfg["id"], "board": "OCR", "subject": cfg["subject"], "level": "A-Level",
                "qualification_code": CODE, "spec_code": CODE, "is_as": False, "is_sample": False,
                "is_official_sample": True, "year": None, "series": "Sample", "component": archive["official_paper_code"],
                "question_number": number, "marks": marks, "section": unit["section"],
                "subject_category": cfg["category"], "estimated_minutes": max(1, round(marks * 1.5)),
                "difficulty": "easy" if marks <= 2 else "medium" if marks <= 5 else "hard",
                "primary_spec_points": [points[tag] for tag in assessed], "crossover_spec_points": [],
                "include_in_custom_pool": True, "extended_response": unit["extended_response"],
                "preview_text": summary[:160], "context": ctx, "scheme_scope": "part",
                "scheme_question_number": label,
                "content": {
                    "question_image_url": image(
                        name, prompt_pdf, prompt_regions, render_reviewed_prompt if prompt_review else render,
                    ),
                    "mark_scheme_image_url": image(f"{name}_scheme", scheme_pdf, evidence["regions"]),
                },
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "qualification_code": CODE, "specification_version": cfg["version"],
                    "question_source_url": documents["question_paper"]["url"],
                    "question_source_sha256": documents["question_paper"]["sha256"],
                    "scheme_source_url": documents["mark_scheme"]["url"],
                    "scheme_source_sha256": documents["mark_scheme"]["sha256"],
                    "source_regions": prompt_regions, "scheme_regions": evidence["regions"],
                    "context_source_regions": regions, "original_parts": [label],
                    "original_tariff_indices": [0], "printed_mark": unit["tariff"],
                    "difficulty_basis": "Official mark tariff and extended-response demand",
                },
            }
            if label != number:
                record["parent_question_id"] = f"{pid}_{asset_name(number)}"
                record["part_label"] = label.removeprefix(number)
            depends = review.get("dependencies", {}).get(label, [])
            if any(order.index(dependency) >= order.index(label) for dependency in depends):
                raise ValueError(f"{pid} {label}: an answer dependency must be earlier")
            if depends:
                record["depends_on_question_ids"] = [ids[dependency] for dependency in depends]
            if option := unit["option"]:
                options[option].append(qid)
                record.update(route=f'C{option}', route_title=OPTION_TITLES[option - 1])
            if source["component"] == "01" and unit["section"] == "A":
                record["multiple_choice"] = True
            records.append(record)

    paper = {**archive, "resources_only": False, "coverage_status": "complete",
             "question_ids": [q["question_id"] for q in records]}
    if choice:
        paper["choice_groups"] = [[options[key] for key in sorted(options)]]
        paper["choice_choose"] = [choice]
        paper["choice_note"] = "Answer all questions in Sections A and B and all questions in one Section C option."
    return write_pack(cfg["slug"], paper, records, assets, repo=output), len(records)


def build(cache, output):
    cfg = read_json(CONFIG)[CODE]
    directory = ROOT / "data/imports" / cfg["slug"]
    inventory = read_json(directory / "inventory.json")
    archive = {p["paper_id"]: p for p in read_json(directory / "archive-fragment.json")}
    taxonomy = read_json(TAXONOMY)
    spec, points = specification(cfg, inventory["specification"], taxonomy["topics"])
    answer_space = read_json(ANSWER_SPACE)
    entries, count = [], 0
    for source in inventory["papers"]:
        if not source["is_sample"]:
            raise ValueError("A live H569 examination needs its own review")
        paths = {kind: cache / doc["file_name"] for kind, doc in source["documents"].items()}
        paper_id = source["paper_id"]
        review = taxonomy["papers"][source["component"]]
        entry, units = pack_for(
            cfg, source, archive[paper_id], paths, review, points, output,
            answer_space.get(source["component"]),
        )
        print(f"{paper_id}: {units} scored specimen parts", flush=True)
        entries.append(entry)
        count += units
    dest = output / "data/imports" / cfg["slug"]
    subject = read_json(directory / "subject.json")
    subject["practice_modes"] = ["picker", "timed_test"]
    write_json(dest / "subject.json", subject)
    write_json(dest / "pack-index-fragment.json", {"packs": entries})
    write_json(dest / "report-index-fragment.json", {"papers": {}})
    write_json(dest / "practice-coverage.json", {"papers_built": len(entries), "units_built": count,
                                               "reports_indexed": 0, "live_papers": 0})
    write_json(output / "data/specs" / f'{cfg["id"]}.json', spec)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.cache, args.output)


if __name__ == "__main__":
    main()
