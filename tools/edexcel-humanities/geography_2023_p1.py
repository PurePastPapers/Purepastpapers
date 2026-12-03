#!/usr/bin/env python3
"""Render reviewed Pearson Geography Paper 1 question, scheme and figure crops."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import fitz

from catalogue import ROOT, SUBJECTS
from geography_p1 import region

sys.path.insert(0, str(ROOT / "tools/boards/common"))
from packs import write_pack
from render import SourceRenderer


PAPER_ID = "EDX_9GE0_2023_JUNE_01"
# Original label, tariff, question page/top/bottom, scheme page ranges or explicit rows,
# cited figures, current specification points, and a search synopsis.
UNITS = [
    ("1(a)(i)", 1, (3, 54, 93), [(4, 117, 150)], ["1"], ["A1_STAT"], "Calculate the sum of squared rank differences"),
    ("1(a)(ii)", 2, (3, 165, 322), [(4, 165, 284)], ["1"], ["A1_STAT"], "Calculate Spearman's rank correlation coefficient"),
    ("1(a)(iii)", 1, (3, 451, 691), [(4, 299, 386)], [], ["A1_STAT"], "Use Spearman’s rank to decide which hypothesis to accept"),
    ("1(b)", 12, (4, 55, 106), (5, 7), [], ["1.9"], "Assess strategies to manage volcanic eruption impacts"),
    ("2(a)", 6, (6, 236, 296), (8, 9), ["2a"], ["2A.5b", "2A.5c"], "Explain how meltwater contributes to temperate glacier movement"),
    ("2(b)", 6, (7, 55, 116), (10, 12), ["2b"], ["2A.2a", "2A.5c"], "Explain feedbacks that affect ice sheets and sea ice"),
    ("2(c)", 8, (8, 55, 106), (13, 14), [], ["2A.3b"], "Explain how freezing and melting form periglacial landforms"),
    ("2(d)", 20, (10, 55, 106), (15, 18), [], ["2A.12"], "Evaluate management of active and relict glaciated landscapes"),
    ("3(a)", 6, (14, 187, 248), (19, 20), ["3a"], ["2B.4b"], "Explain how marine erosion produces sediment"),
    ("3(b)", 6, (15, 55, 116), (21, 22), ["3b"], ["2B.7a"], "Explain how global warming changed mean sea level"),
    ("3(c)", 8, (16, 55, 91), (23, 24), [], ["2B.2c", "2B.3b"], "Explain geology’s role in contrasting cliff profiles"),
    ("3(d)", 20, (18, 55, 106), (25, 27), [], ["2B.11a", "2B.11b"], "Evaluate the importance of hard engineering for coastal protection"),
    ("4(a)", 3, (22, 151, 226), (28, 28), ["4a"], ["6.6a"], "Explain one impact of onshore wind farms on local communities"),
    ("4(b)", 6, (23, 55, 106), (29, 30), [], ["5.9b"], "Explain how adaptation can reduce water insecurity"),
    ("4(c)", 8, (24, 55, 91), (31, 32), [], ["5.8b"], "Explain social and economic consequences of water insecurity"),
    ("4(d)", 12, (26, 55, 131), (33, 35), ["4b", "4c"], ["5.3c"], "Assess how land use affects two catchments’ storm hydrographs"),
    ("4(e)", 20, (28, 55, 145), (36, 39), [], ["6.1", "6.2"], "Evaluate fast and slow processes in the carbon cycle"),
]
FIGURES = {
    "1": (2, 150, 755, "Smithsonian Institution Global Volcanism Program"),
    "2a": (34, 94, 530, "Pearson"),
    "2b": (34, 540, 790, "Pearson"),
    "3a": (35, 78, 560, "Pearson"),
    "3b": (36, 45, 463, "NOAA Climate.gov"),
    "4a": (37, 92, 480, "Peter Devlin/Alamy Stock Photo"),
    "4b": (38, 46, 780, "Pearson"),
    "4c": (39, 46, 765, "Pearson"),
}
DEPENDENCY = {"1(a)(ii)": "1(a)(i)", "1(a)(iii)": "1(a)(ii)"}


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def question_id(paper_id, label):
    return f"{paper_id}_Q{int(label[0]):02}" + "".join(f"_{part.upper()}" for part in re.findall(r"\((\w+)\)", label))


def scheme_crops(document, coords):
    if isinstance(coords[0], (list, tuple)):
        return [region(document, *item, left=14, right=573) for item in coords]
    first, last = coords
    crops = []
    for number in range(first, last + 1):
        page = document[number - 1]
        crop = page.get_text("dict", flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"]
        lines = [
            line for block in crop for line in block.get("lines", [])
            if line["dir"] == (1.0, 0.0) and
            20 < line["bbox"][0] and line["bbox"][3] < page.rect.height - 38
        ]
        top = max(12, min(line["bbox"][1] for line in lines) - 6)
        bottom = min(page.rect.height - 20, max(line["bbox"][3] for line in lines) + 9)
        crops.append(region(document, number, top, bottom, left=14, right=573))
    return crops


def verify_sources(question, scheme, paper):
    if paper.get("is_official_sample"):
        for path, field, kind in ((question, "full_paper_pdf_url", "question"),
                                  (scheme, "full_mark_scheme_pdf_url", "scheme")):
            expected = ROOT / paper[field]
            source_pages = paper["source_provenance"]["source_pages"][kind]
            with fitz.open(path) as document:
                if path.resolve() != expected.resolve() or len(document) != source_pages[1] - source_pages[0] + 1:
                    raise ValueError(f"{path.name}: not the verified Pearson sample split")
        return
    records = json.loads((ROOT / "data/imports/edexcel-geography/inventory.json").read_text())["records"]
    for source, key, kind in ((question, "full_paper_pdf_url", "question_paper"),
                              (scheme, "full_mark_scheme_pdf_url", "mark_scheme")):
        matches = [
            row for row in records
            if row["url"] == paper[key] and row["kind"] == kind and row["file_name"] == source.name
            and row["availability"] == "verified_public_pdf"
        ]
        if len(matches) != 1 or checksum(source) != matches[0]["sha256"]:
            raise ValueError(f"{source.name} does not match the verified Pearson archive")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", type=Path)
    parser.add_argument("scheme", type=Path)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    scheme_notes = {}
    if args.review:
        review = json.loads(args.review.read_text())
        paper_id, units, figure_regions, dependencies = (
            review["paper_id"], review["units"], review["figures"], review["dependencies"]
        )
        scheme_notes = review.get("scheme_notes", {})
    else:
        paper_id, units, figure_regions, dependencies = PAPER_ID, UNITS, FIGURES, DEPENDENCY
    sid, code, prefix, _, _ = SUBJECTS["geography"]
    paper = next(row for row in json.loads((ROOT / f"data/papers/{sid}.json").read_text()) if row["paper_id"] == paper_id)
    tags = set(json.loads((ROOT / f"data/specs/{sid}.json").read_text())["point_order"])
    verify_sources(args.question, args.scheme, paper)
    question_digest, scheme_digest = checksum(args.question), checksum(args.scheme)
    qrender, srender = SourceRenderer(args.question), SourceRenderer(args.scheme)
    with fitz.open(args.question) as question, fitz.open(args.scheme) as scheme, TemporaryDirectory() as temp:
        assets, records, by_question = {}, [], defaultdict(list)
        figure_assets, combined = {}, defaultdict(list)

        def render(renderer, regions, name):
            output = Path(temp, name)
            renderer.render(regions, output)
            assets[name] = output.read_bytes()
            return f"assets/edexcelgeography/{paper_id}/{name}"

        for label, _, rectangle, *_ in units:
            combined[label[0]].append(region(question, *rectangle))
        for number, rectangles in combined.items():
            render(qrender, rectangles, f"Q{number}_whole.webp")
        for label, marks, rectangle, scheme_coordinates, figures, point_codes, summary in units:
            number = int(label[0])
            qid = question_id(paper_id, label)
            key = qid.removeprefix(paper_id + "_")
            qregions = [region(question, *rectangle)]
            sregions = scheme_crops(scheme, scheme_coordinates)
            official_points = [f"{prefix}_{point}" for point in point_codes]
            if not set(official_points) <= tags:
                raise ValueError(f"{label}: unknown official spec point")
            context = {
                "full_question_image_url": f"assets/edexcelgeography/{paper_id}/Q{number}_whole.webp",
                "full_question_pdf_url": f"{paper['full_paper_pdf_url']}#page={combined[str(number)][0]['page']}",
            }
            for fig in figures:
                if fig not in figure_assets:
                    n, top, bottom, credit = figure_regions[fig]
                    areas = [region(question, n, top, bottom)]
                    figure_assets[fig] = {
                        "label": f"Figure {fig} (unscored source context)",
                        "image_url": render(qrender, areas, f"FIG{fig.upper()}.webp"),
                        "source": "question_paper",
                        "source_regions": areas,
                        "credit": credit,
                    }
                context.setdefault("figures", []).append(figure_assets[fig])
            record = {
                "question_id": qid, "parent_question_id": f"{paper_id}_Q{number:02}",
                "paper_id": paper_id, "subject_id": sid, "source_type": "real_past_paper",
                "is_sample": False, "is_official_sample": paper.get("is_official_sample", False), "board": "Edexcel", "level": "A-Level", "subject": "Geography",
                "qualification_code": code, "spec_code": code, "year": paper["year"], "series": paper["series"],
                "component": "01", "question_number": str(number), "part_label": label,
                "section": "A" if number == 1 else "B" if number in {2, 3} else "C",
                "marks": marks, "estimated_minutes": max(1, round(marks * 135 / 105)),
                "difficulty": "hard" if marks >= 12 else "medium" if marks >= 6 else "easy",
                "primary_spec_points": official_points, "crossover_spec_points": [],
                "preview_text": summary, "include_in_custom_pool": True,
                "extended_response": marks >= 12, "context": context,
                "content": {
                    "question_html": "", "question_image_url": render(qrender, qregions, f"{key}.webp"),
                    "mark_scheme_html": "", "mark_scheme_image_url": render(srender, sregions, f"{key}_scheme.webp"),
                },
                "scheme_scope": "part", "scheme_question_number": label,
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "question_source_url": paper["full_paper_pdf_url"],
                    "scheme_source_url": paper["full_mark_scheme_pdf_url"],
                    "question_source_sha256": question_digest, "scheme_source_sha256": scheme_digest,
                    "source_regions": qregions, "scheme_regions": sregions, "original_parts": [label],
                    "specification_scope": "historical_issue", "official_codes": point_codes,
                    **({"sample_source": paper["source_provenance"]} if paper.get("is_official_sample") else {}),
                },
            }
            if label in scheme_notes:
                record["scheme_source_note"] = scheme_notes[label]
            if label in dependencies:
                prior = dependencies[label]
                prior_record = next(unit for unit in records if unit["part_label"] == prior)
                areas = prior_record["provenance"]["source_regions"]
                context["stem_image_url"] = render(qrender, areas, f"{key}_prior.webp")
                record["provenance"]["context_regions"] = areas
                record["provenance"]["context_from_linked_part"] = True
                record["depends_on_question_ids"] = [prior_record["question_id"]]
            if number in {2, 3}:
                record["route"] = "2A" if number == 2 else "2B"
                record["choice_group"] = ["2", "3"]
            records.append(record)
            by_question[number].append(qid)
        totals = {number: sum(row["marks"] for row in records if int(row["question_number"]) == number)
                  for number in by_question}
        if totals != {1: 16, 2: 40, 3: 40, 4: 49} or paper["total_marks"] != 105:
            raise ValueError(f"Source mark totals do not reconcile: {totals}")
        paper.update(question_ids=[row["question_id"] for row in records],
                     choice_groups=[[by_question[2], by_question[3]]], choice_choose=[1],
                     choice_note="Answer Question 2 or Question 3 in Section B. Answer all questions in Sections A and C.")
        write_pack("edexcelgeography", paper, records, assets, repo=ROOT)
        print(paper_id, len(records), "parts and", len(figure_assets), "figures; 105 marks per legal route")


if __name__ == "__main__":
    main()
