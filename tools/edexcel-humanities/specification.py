#!/usr/bin/env python3
"""Build the Pearson 9GE0 Issue 6 and 9SP0 Issue 5 specification trees."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

from catalogue import ROOT, SUBJECTS, write_json


GEO_TOPICS = {
    "1": "Tectonic Processes and Hazards",
    "2A": "Glaciated Landscapes and Change",
    "2B": "Coastal Landscapes and Change",
    "3": "Globalisation",
    "4A": "Regenerating Places",
    "4B": "Diverse Places",
    "5": "The Water Cycle and Water Insecurity",
    "6": "The Carbon Cycle and Energy Security",
    "7": "Superpowers",
    "8A": "Health, Human Rights and Intervention",
    "8B": "Migration, Identity and Sovereignty",
}
GEO_GROUPS = {
    "Physical geography": ("1", "2A", "2B", "5", "6"),
    "Human geography": ("3", "4A", "4B", "7", "8A", "8B"),
}
GEO_SKILLS = {
    "A1_STAT": ("Appendix 1, 2(d)", "Quantitative statistics, including measures of central tendency, dispersion and association"),
    "A1_CART": ("Appendix 1, 2(a–c)", "Interpretation and analysis of maps, geolocated data and GIS"),
    "A1_GRAPH": ("Appendix 1, 2(c–d)", "Interpretation of graphs, diagrams, scales and scatter plots"),
    "A1_QUAL": ("Appendix 1, 1(a–d)", "Qualitative data and interpretation of text, photographs and drawings"),
    "A1_NUM": ("Appendix 1, 2(d)", "Measurement, sampling and quantitative data"),
}
SYNOPTIC = {
    "SYN_P": ("P", "Players"),
    "SYN_A": ("A", "Attitudes and actions"),
    "SYN_F": ("F", "Futures and uncertainties"),
}
FIELDWORK = (
    "Research the literature and establish a theoretical or comparative context",
    "Define research questions",
    "Choose appropriate physical and human field methodologies",
    "Observe, record and justify field sampling and data collection",
    "Analyse and present field data with suitable methods",
    "Interrogate and critically assess field data",
    "Present results and apply knowledge and theory to field observations",
    "Evaluate investigations and reflect on their context and ethics",
)
SPANISH_THEMES = (
    ("La evolución de la sociedad española", (
        "El cambio en la estructura familiar", "El mundo laboral", "El impacto turístico en España",
    )),
    ("La cultura política y artística en el mundo hispanohablante", (
        "La música", "Los medios de comunicación", "Los festivales y las tradiciones",
    )),
    ("La inmigración y la sociedad multicultural española", (
        "El impacto positivo de la inmigración en la sociedad española",
        "Enfrentando los desafíos de la inmigración y la integración en España",
        "La reacción social y pública hacia la inmigración en España",
    )),
    ("La dictadura franquista y la transición a la democracia", (
        "La Guerra Civil y el ascenso de Franco (1936–1939)",
        "La dictadura franquista", "La transición de la dictadura a la democracia",
    )),
)
SPANISH_SKILLS = (
    ("LISTENING", "9SP0/01 Section A", "Listening and summarising spoken Spanish", 14),
    ("READING", "9SP0/01 Section B", "Reading authentic written Spanish", 15),
    ("ENGLISH", "9SP0/01 Section C", "Translation into English", 15),
    ("SPANISH", "9SP0/02 Section A", "Translation into Spanish", 16),
    ("SPEAKING", "9SP0/03 Task 1", "Discussion on a theme", 18),
    ("IRP", "9SP0/03 Task 2", "Independent research presentation and discussion", 18),
)


def leaf(prefix, key, code, title, page, **attributes):
    return {"id": f"{prefix}_{key}", "code": code, "title": title,
            "source_page": page, **attributes}


def topic(prefix, key, title, kind, points, **attributes):
    return {"id": f"{prefix}_{key}", "title": title, "kind": kind,
            "points": points, **attributes}


def section(prefix, key, title, topics):
    return {"id": f"{prefix}_SEC_{key}", "title": title, "topics": topics}


def layout(path):
    return subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True,
                          capture_output=True, text=True).stdout.split("\f")


def geographic_points(path, prefix):
    key_line = re.compile(r"^(?P<code>(?:[1-8]|[248][AB])\.\d{1,2})\s+(?=\S)")
    detail_line = re.compile(r"(?<!\S)([a-d])\.\s{2,}(?=\S)")
    points = defaultdict(list)
    state = None
    for pageno, page in enumerate(layout(path), 1):
        if pageno < 14 or pageno > 71:
            continue
        for line in page.splitlines():
            if not line.strip():
                continue
            if line.startswith(("Enquiry question", "Guidance for integrating", "Area of study", "Paper 3", "Option ", "Topic ")):
                state = None
                continue
            if line.startswith("Key idea") or "Issue 6 – December" in line or "Pearson Edexcel Level" in line:
                continue
            if match := key_line.match(line):
                detail = detail_line.search(line, match.end())
                if not detail:
                    continue
                code = match["code"]
                owner = code.split(".")[0]
                if owner not in GEO_TOPICS:
                    continue
                title = line[match.end():detail.start()].strip()
                parent = leaf(prefix, code, code, title, pageno,
                              level_of_detail="key_idea")
                point = leaf(prefix, code + detail[1], code + detail[1], line[detail.end():].strip(), pageno,
                             level_of_detail="detailed_content")
                points[owner].extend([parent, point])
                state = [code, detail.start(), parent, point, points[owner]]
                continue
            if not state:
                continue
            code, column, parent, detail, leaves = state
            if line.startswith(("Content", "Overview")) or not line[0].isspace():
                state = None
                continue
            left = line[:column].strip()
            right = line[column:].strip()
            if left:
                parent["title"] += " " + left
            next_detail = detail_line.match(right)
            if next_detail:
                suffix = next_detail[1]
                if any(point["code"] == code + suffix for point in leaves):
                    raise ValueError(f"{path.name} page {pageno}: duplicate detail point {code + suffix}")
                detail = leaf(prefix, code + suffix, code + suffix, right[next_detail.end():], pageno,
                              level_of_detail="detailed_content")
                leaves.append(detail)
                state[3] = detail
            elif right:
                detail["title"] += " " + right
    if not set(points) == set(GEO_TOPICS):
        raise ValueError(f"Missing Geography specification topics: {set(GEO_TOPICS) - set(points)}")
    points_expected = {"1": 9, "2A": 12, "2B": 12, "3": 9, "4A": 12, "4B": 12,
                       "5": 9, "6": 9, "7": 9, "8A": 12, "8B": 12}
    for owner, number in points_expected.items():
        expected = {f"{owner}.{i}" for i in range(1, number + 1)}
        actual = {row["code"] for row in points[owner] if row["level_of_detail"] == "key_idea"}
        if expected != actual:
            raise ValueError(f"Geography key ideas differ for {owner}: missing {expected - actual}, extra {actual - expected}")
    return points


def geography_spec(source, prefix):
    points = geographic_points(source, prefix)
    sections = [
        section(prefix, f"P{index}", name, [
            topic(prefix, f"T{key}", GEO_TOPICS[key], "option" if key[-1].isalpha() else "topic",
                  points[key], code=key, **({"option_group": key[0]} if key[-1].isalpha() else {}))
            for key in keys
        ]) for index, (name, keys) in enumerate(GEO_GROUPS.items(), 1)
    ]
    sections.append(section(prefix, "METHODS", "Synoptic investigation and geographical skills", [
        topic(prefix, "SYN", "Synoptic themes", "topic",
              [leaf(prefix, key, code, title, 13) for key, (code, title) in SYNOPTIC.items()]),
        topic(prefix, "A1", "Geographical skills", "skill",
              [leaf(prefix, key, code, title, 95 if key in {"A1_CART", "A1_GRAPH", "A1_QUAL"} else 96)
               for key, (code, title) in GEO_SKILLS.items()]),
    ]))
    sections.append(section(prefix, "NEA", "Independent investigation (NEA)", [
        topic(prefix, "A2", "Fieldwork skills", "skill", [
            leaf(prefix, f"FIELD_{number}", f"Appendix 2, {number}", title, 97)
            for number, title in enumerate(FIELDWORK, 1)
        ]),
    ]))
    return sections


def spanish_spec(source, prefix):
    pages = layout(source)
    prescribed = pages[52].split("Literary texts\n", 1)[1].split("\nFilms\n", 1)
    work_names = []
    for kind, lines in zip(("text", "film"), prescribed):
        for line in lines.splitlines():
            if match := re.match(r"●\s*(.+?),", line):
                work_names.append((kind, match[1].strip()))
    if len(work_names) != 25 or sum(kind == "text" for kind, _ in work_names) != 13:
        raise ValueError("Spanish Appendix 2: expected 13 literary texts and 12 films")
    themes = [topic(prefix, f"T{n}", title, "topic", [
        leaf(prefix, f"T{n}.{i}", f"Theme {n}.{i}", term, 12 if n < 3 else 13)
        for i, term in enumerate(terms, 1)
    ], code=f"Theme {n}") for n, (title, terms) in enumerate(SPANISH_THEMES, 1)]
    works = []
    for kind, title in (("text", "Literary texts"), ("film", "Films")):
        works.append(topic(prefix, kind.upper(), title, "option", [
            leaf(prefix, f"WORK_{i:02}", "Appendix 2", name, 53, work_type=entry_kind)
            for i, (entry_kind, name) in enumerate(work_names, 2) if entry_kind == kind
        ]))
    return [
        section(prefix, "THEMES", "Spanish-speaking society, history and culture", themes),
        section(prefix, "SKILLS", "Language and assessment skills", [
            topic(prefix, "COMPONENTS", "Listening, reading, translation and speaking", "skill",
                  [leaf(prefix, key, code, title, page) for key, code, title, page in SPANISH_SKILLS]),
        ]),
        section(prefix, "WORKS", "Prescribed literary texts and films", works),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    for subject, builder, issue in (("geography", geography_spec, "Issue 6, December 2024"),
                                    ("spanish", spanish_spec, "Issue 5, January 2022")):
        ID, code, prefix, _, _ = SUBJECTS[subject]
        manifest = json.loads((ROOT / "data/imports" / f"edexcel-{subject}" / "inventory.json").read_text())
        record = next(row for row in manifest["records"] if row["kind"] == "specification")
        source = args.cache / "files" / record["file_name"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"Source checksum mismatch for {source}")
        sections = builder(source, prefix)
        order = [point["id"] for section in sections for topic in section["topics"] for point in topic["points"]]
        if len(set(order)) != len(order):
            raise ValueError(f"Duplicate {code} specification point")
        write_json(ROOT / f"data/specs/{ID}.json", {
            "subject_id": ID, "specification_version": f"Pearson Edexcel {code} {issue}",
            "official_source_url": record["url"], "source_document_sha256": record["sha256"],
            "point_order": order, "sections": sections,
        })
        print(code, len(order), "specification points")


if __name__ == "__main__":
    main()
