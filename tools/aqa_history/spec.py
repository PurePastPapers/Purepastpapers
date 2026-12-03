"""Read option and chronological content headings from AQA 7042 specification v1.5."""
import hashlib
import re

import fitz

SUBJECT = "AQA_ALEVEL_HIST_7042"
SPEC_URL = "https://cdn.sanity.io/files/p28bar15/green/2c896bdee6a0bd2c11452368cac03109175832d3.pdf"
ASSESSMENT_URL = "https://www.aqa.org.uk/subjects/history/a-level/history-7042/assessment-resources"
BREADTH = tuple("1" + letter for letter in "ABCDEFGHJKL")
DEPTH = tuple("2" + letter for letter in "ABCDEFGHJKLMNOPQRST")
BRITISH = frozenset("1C 1D 1F 1G 1J 2A 2B 2D 2E 2M 2S".split())
EXCLUDED_PAIRS = {("1C", "2C"), ("1D", "2F")}
OPTIONS = BREADTH + DEPTH


def joined(first, second):
    return first + ("" if first.endswith("-") else " ") + second


def source_lines(doc):
    for page in list(doc)[14:64]:
        for block in page.get_text("dict", sort=True)["blocks"]:
            for line in block.get("lines", []):
                spans = line["spans"]
                text = "".join(s["text"] for s in spans).strip()
                if text and 59 < line["bbox"][1] < 790:
                    yield page.number + 1, round(spans[0]["size"]), spans[0]["font"], text, line["bbox"][0]


def read_spec(path):
    sections = []
    section = topic = point = None
    part = None
    heading = None
    with fitz.open(path) as doc:
        for page, size, font, text, left in source_lines(doc):
            if size == 19 and text.startswith("Component 3:"):
                break
            if size == 19 and (match := re.match(r"^([12][A-T])\s+(.+)", text)):
                option = match[1]
                section = {"id": f"AQA_HIST_7042_SEC_{option}", "code": option,
                           "title": match[2], "source_page": page, "topics": []}
                sections.append(section)
                heading = section
                part = topic = point = None
            elif section and size == 16 and text.lower().startswith(("part one:", "part two:")):
                part = {"title": text, "number": 1 if text.lower().startswith("part one") else 2}
                heading = part
                topic = point = None
            elif section and part and size == 13 and "Chevin" in font:
                if heading is topic and topic and not topic["points"]:
                    topic["title"] = joined(topic["title"], text)
                    continue
                code = f'{section["code"]}.{len(section["topics"]) + 1}'
                topic = {"id": f"AQA_HIST_7042_{code}", "code": code, "title": text,
                         "part": part["number"], "part_title": part["title"], "source_page": page, "points": []}
                section["topics"].append(topic)
                heading = topic
                point = None
            elif section and heading and size in (16, 19) and "Chevin" in font:
                heading["title"] = joined(heading["title"], text)
            elif topic and size == 11 and text.startswith("•"):
                code = f'{topic["code"]}.{len(topic["points"]) + 1}'
                point = {"id": f"AQA_HIST_7042_{code}", "code": code,
                         "title": text.removeprefix("•").strip(), "source_page": page,
                         "qualifications": ["7042"]}
                topic["points"].append(point)
                heading = None
            elif point and size == 11 and 72 <= left < 85:
                point["title"] = joined(point["title"], text)
    if tuple(section["code"] for section in sections) != OPTIONS:
        raise ValueError("AQA 7042 specification does not contain the expected 30 options")
    for section in sections:
        section["title"] = section["title"].removesuffix(" (A-level only)")
        topics = section["topics"]
        if {topic["part"] for topic in topics} != {1, 2} or not all(topic["points"] for topic in topics):
            raise ValueError(f'{section["code"]}: incomplete chronological sections')
        for topic in topics:
            for point in topic["points"]:
                if not point["title"]:
                    raise ValueError(f'{point["code"]}: empty specification bullet')
    return {"subject_id": SUBJECT, "spec_code": "7042", "title": "AQA A-level History",
            "source_url": SPEC_URL, "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "source_issue": "Version 1.5, 1 September 2021", "sections": sections}


def catalogue(spec):
    titles = {section["code"]: section["title"] for section in spec["sections"]}
    return {
        "subject_id": SUBJECT, "level": "A-Level", "subject": "History", "board": "AQA",
        "spec_code": "7042", "spec_notes": "Component 1 breadth and Component 2 depth. Component 3 is a separate Historical Investigation.",
        "subject_category": "Humanities (Essay)", "sp_prefix": "AQA_HIST_7042", "id_stem": "AQA_7042",
        "official_url": ASSESSMENT_URL, "category_group": "humanities", "practice_modes": ["picker", "timed_test"],
        "grade_scheme": "alevel", "has_written_exam": True, "extra_hard": False, "has_catalogue": True,
        "qualifications": [{"code": "7042", "label": "A-Level"}],
        "module_routes": {
            "source": SPEC_URL,
            "rules": "Choose one Breadth Study and one Depth Study. Exactly one must be an AQA-designated British option. AQA excludes 1C with 2C and 1D with 2F. The separate Historical Investigation brings the combined chronological range to at least 200 years.",
            "modules": [{"id": code, "title": titles[code], "papers": {"7042": [code]},
                         "sections": {"7042": f"AQA_HIST_7042_SEC_{code}"}} for code in OPTIONS],
            "routes": {"7042": [
                {"code": f"{one}+{two}", "label": f"{one} {titles[one]} / {two} {titles[two]}", "modules": [one, two]}
                for one in BREADTH for two in DEPTH
                if (one in BRITISH) != (two in BRITISH) and (one, two) not in EXCLUDED_PAIRS
            ]},
        },
    }
