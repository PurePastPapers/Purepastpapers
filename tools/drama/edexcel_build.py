"""Build Pearson Edexcel Drama 9DR0/03 from reviewed official source coordinates.

Run python -m tools.drama.edexcel_sources before building. Keep original PDFs in the
source cache. Only question and scheme crops are hosted. Copyrighted play extracts
stay in the public Pearson source booklets linked at the corresponding pages.
"""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re

import fitz
from PIL import Image

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.drama.edexcel_sources import COURSE, SLUG

SID = "EDX_ALEVEL_DRAMA_9DR0"
TITLE = "Theatre Makers in Practice"
IMPORTS = ROOT / "data/imports" / SLUG
MARKS = (20, 20, 18, 18, 24, 24)
SPEC_PAGES = {
    "A": (59, 61), "B": (61, 62), "C": (63, 66),
}
# Starts are PDF pages, verified against the six prompt headings. Some schemes
# start the prompt on a separate page from its AO row and indicative content.
SCHEME_STARTS = {
    2018: (4, 7, 10, 13, 17, 22),
    2019: (4, 7, 10, 13, 17, 22),
    2020: (4, 7, 10, 13, 16, 21),
    2021: (4, 7, 10, 13, 17, 23),
    2022: (4, 7, 10, 13, 17, 23),
    2023: (4, 7, 10, 13, 16, 20),
    2024: (4, 7, 10, 13, 16, 21),
    2025: (4, 7, 10, 13, 16, 21),
    None: (65, 68, 71, 74, 77, 81),
}
SCHEME_PROMPT = {1: "Analyse and evaluate", 2: "Analyse and evaluate",
                 3: "As a performer", 4: "As a designer", 5: "As a director", 6: "As a director"}
PRACTITIONERS = ("Antonin Artaud", "Bertolt Brecht", "Steven Berkoff", "Complicite",
                 "Kneehigh", "Joan Littlewood", "Punchdrunk", "Constantin Stanislavski")


@dataclass(frozen=True)
class Work:
    key: str
    title: str
    author: str
    edition: str
    isbn: str

    @property
    def label(self):
        return f"{self.title} · {self.author}"


B_WORKS = (
    Work("ANARCHIST", "Accidental Death of an Anarchist", "Dario Fo, adapted by Gavin Richards", "Methuen Drama", "9780413156105"),
    Work("COLDER", "Colder Than Here", "Laura Wade", "Oberon Modern Plays", "9781840024715"),
    Work("EQUUS", "Equus", "Peter Shaffer", "Penguin Classics", "9780141188904"),
    Work("FENCES", "Fences", "August Wilson", "Penguin Books, 1991 reissue", "9780452264014"),
    Work("MACHINAL", "Machinal", "Sophie Treadwell", "Nick Hern Books", "9781854592118"),
    Work("THAT_FACE", "That Face", "Polly Stenham", "Faber & Faber", "9780571244218"),
)
C_WORKS = (
    Work("ANTIGONE", "Antigone", "Sophocles, adapted by Don Taylor", "Methuen", "9780413776044"),
    Work("FAUSTUS", "Doctor Faustus (Text A)", "Christopher Marlowe", "Norton", "9780393977547"),
    Work("HEDDA", "Hedda Gabler", "Henrik Ibsen, adapted by Richard Eyre", "Nick Hern Books", "9781854598424"),
    Work("LYSISTRATA", "Lysistrata", "Aristophanes, translated by Alan H. Sommerstein", "Penguin Classics", "9780140448146"),
    Work("MAIDS", "The Maids", "Jean Genet, translated by Bernard Frechtman", "Faber & Faber", "9780571251148"),
    Work("SCANDAL", "The School for Scandal", "Richard Brinsley Sheridan", "Dover Thrift", "9780486266879"),
    Work("TEMPEST", "The Tempest", "William Shakespeare", "Oxford School Shakespeare", "9780198325000"),
    Work("GODOT", "Waiting for Godot", "Samuel Beckett", "Faber & Faber", "9780571229116"),
    Work("WOYZECK", "Woyzeck", "Georg Büchner, translated by John Mackendrick", "Berg Publishing", "9780413388209"),
)
# Issue 2 sample contents list placeholders. These are the source booklet's
# actual printed page ranges for the six plays.
SAMPLE_B_RANGES = ((3, 6), (7, 11), (13, 16), (17, 20), (21, 25), (27, 31))


@dataclass(frozen=True)
class Line:
    page: int
    rect: fitz.Rect
    text: str


@dataclass(frozen=True)
class Region:
    page: int
    rect: fitz.Rect

    def record(self):
        return {"page": self.page, "bbox_points": [round(x, 2) for x in self.rect]}


def norm(text):
    return " ".join(text.split())


def lines(page):
    result = []
    for block in page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
        for line in block.get("lines", []):
            text = norm("".join(span["text"] for span in line["spans"]))
            if text:
                result.append(Line(page.number + 1, fitz.Rect(line["bbox"]), text))
    return sorted(result, key=lambda line: (round(line.rect.y0, 1), line.rect.x0))


def p(text):
    return f"<p>{escape(text)}</p>"


def img(path, label):
    return f'<img data-math-image="{escape(path)}" alt="{escape(label)}">'


def point(section, suffix):
    return f"EDX_DRAMA_3_{section}_{suffix}"


def pdf_link(document, page=None):
    return document["url"] + (f"#page={page}" if page else "")


def open_source(stack, cache, record):
    path = cache / record["file_name"]
    if record["availability"] != "verified_public_pdf" or sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(f"Unverified PDF: {path.name}")
    return stack.enter_context(fitz.open(path))


def crop(pdf, region):
    pix = pdf[region.page - 1].get_pixmap(matrix=fitz.Matrix(1.8, 1.8), clip=region.rect, alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    buffer = BytesIO()
    image.save(buffer, "WEBP", lossless=True, method=4)
    return buffer.getvalue()


def add_asset(assets, name, pdf, region, prefix):
    if name not in assets:
        assets[name] = crop(pdf, region)
    return f"{prefix}/{name}"


def question_regions(pdf, sample):
    first, last = (9, 32) if sample else (1, 28)
    found = {}
    headings = {}
    for number in range(first, last + 1):
        page = pdf[number - 1]
        rows = lines(page)
        for row in rows:
            if section := re.match(r"SECTION ([ABC]):", row.text, re.I):
                headings[section[1].upper()] = row
            if not (start := re.match(r"^([1-6])\s+(?:Analyse|As a)\b", row.text, re.I)):
                continue
            q = int(start[1])
            if q in found:
                raise ValueError(f"Duplicate question start {q}")
            after = [other for other in rows if other.rect.y0 >= row.rect.y0 - 2
                     and other.rect.x0 >= row.rect.x0 - 5]
            tariff = next(other for other in after if re.fullmatch(rf"\({MARKS[q-1]}\)", other.text))
            prompt_rows = [other for other in after if other.rect.y0 < tariff.rect.y1 + 0.1]
            box = fitz.Rect(row.rect)
            for other in prompt_rows:
                box.include_rect(other.rect)
            box.x0 -= 4
            box.x1 += 5
            box.y0 -= 3
            box.y1 += 3
            found[q] = (Region(number, box), norm(" ".join(other.text for other in prompt_rows)))
    if list(found) != list(range(1, 7)) or set(headings) != set("ABC"):
        raise ValueError(f"Unexpected paper layout; questions {list(found)}, sections {list(headings)}")
    return found, headings


def whole_context(pdf, found, headings, section):
    if section == "C":
        named = headings["C"]
        page = pdf[named.page - 1]
        rows = [row for row in lines(page) if named.rect.y0 <= row.rect.y0 < page.rect.height - 75
                and (row.rect.x0 > 33 and row.rect.x1 < page.rect.width - 32)
                and not re.match(r"^\d+$|^Pearson Edexcel Level", row.text)
                and "DO NOT WRITE" not in row.text]
        context = fitz.Rect(rows[0].rect)
        for row in rows:
            context.include_rect(row.rect)
        context += (-4, -3, 4, 4)
        return Region(named.page, context)
    qs = (1, 2) if section == "A" else (3, 4)
    start = headings[section]
    first = found[qs[0]][0]
    last = found[qs[-1]][0]
    right = max(first.rect.x1, last.rect.x1, start.rect.x1)
    bottom = last.rect.y1 if last.page == first.page else first.rect.y1
    return Region(start.page, fitz.Rect(first.rect.x0, start.rect.y0 - 4, right, bottom))



def named_text_regions(pdf, table_region):
    """Locate the drawn row rules, then match every printed text and edition."""
    page = pdf[table_region.page - 1]
    rows = lines(page)
    horizontal = []
    for drawing in page.get_drawings():
        for item in drawing["items"]:
            if item[0] != "l":
                continue
            first, second = item[1:]
            x0, x1 = sorted((first.x, second.x))
            if abs(first.y - second.y) < 0.5 and 35 < x0 < 110 and 90 < x1 - x0 < 300:
                horizontal.append(first.y)
    result = {}
    for work in C_WORKS:
        title = work.title.casefold()
        matches = [row for row in rows if row.rect.x0 < 112 and row.text.casefold().startswith(title)]
        expected = 2 if work.key in {"FAUSTUS", "LYSISTRATA", "WOYZECK"} and page.number == 19 else 1
        if len(matches) != expected:
            raise ValueError(f"Named sections: expected {expected} printed rows for {work.title}, got {len(matches)}")
        begins = [line.rect.y0 for line in matches]
        top = max((y for y in horizontal if y < begins[0] - 0.5), default=begins[0] - 4)
        bottom = min((y for y in horizontal if y > begins[-1] + 14), default=page.rect.height - 50)
        clipped = [line for line in rows if top < line.rect.y0 < bottom and line.rect.x0 > 33
                   and line.rect.x1 < page.rect.width - 32 and not re.fullmatch(r"\d+", line.text)]
        if not clipped or any(other.title.casefold() != title and any(
            line.rect.x0 < 112 and line.text.casefold().startswith(other.title.casefold())
            for line in clipped
        ) for other in C_WORKS):
            raise ValueError(f"Named section {work.title}: inconsistent row boundaries, {top:.1f}–{bottom:.1f}")
        left = min(line.rect.x0 for line in clipped) - 4
        right = max(line.rect.x1 for line in clipped) + 4
        bottom = min(bottom, max(line.rect.y1 for line in clipped) + 5)
        result[work.key] = Region(table_region.page, fitz.Rect(left, top, right, bottom))
    return result


def source_booklet(pdf, sample):
    cover = 33 if sample else 29
    toc = pdf[cover]
    text = norm(toc.get_text())
    if not all(work.title.casefold() in text.casefold() for work in B_WORKS):
        raise ValueError("Source booklet contents do not match List A texts")
    ranges = {}
    for idx, work in enumerate(B_WORKS):
        if sample:
            first, last = SAMPLE_B_RANGES[idx]
        else:
            found = re.search(re.escape(work.title) + r"\s+(\d+)\s*[–-]\s*(\d+)", text, re.I)
            if not found:
                raise ValueError(f"Missing source booklet range for {work.title}")
            first, last = map(int, found.groups())
        start, end = cover + first - 1, cover + last - 1
        source_pages = [norm(pdf[index - 1].get_text()) for index in range(start, end + 1)]
        content = " ".join(source_pages)
        if len(content) < 800 or re.search(r"(?:extract|content|material).{0,55}(?:removed|redacted)\s+(?:due|for)", content, re.I):
            raise ValueError(f"Excerpt absent for {work.title}, pages {start}–{end}")
        ranges[work.key] = (start, end)
    return cover, ranges


def is_scheme_footer(line, pdf_page):
    return (line.rect.y0 >= pdf_page.rect.height - 43
            or line.text.startswith(("Pearson Education Limited. Registered", "Pearson Edexcel Level 3 Advanced GCE", "Powered by TCPDF")))


def document_regions(pdf, start_page, end_page, *, first_y=None, last_y=None):
    """Clip section spans at line boundaries, keeping original table typography."""
    result = []
    for page_no in range(start_page, end_page + 1):
        page = pdf[page_no - 1]
        rows = [row for row in lines(page) if not is_scheme_footer(row, page)
                and (page_no != start_page or first_y is None or row.rect.y0 >= first_y - 1.0)
                and (page_no != end_page or last_y is None or row.rect.y0 < last_y - 1.0)]
        if not rows:
            continue
        left = min(row.rect.x0 for row in rows) - 5
        right = max(row.rect.x1 for row in rows) + 5
        top = min(row.rect.y0 for row in rows) - 4
        bottom = max(row.rect.y1 for row in rows) + 4
        if page_no == end_page and last_y is not None:
            bottom = min(bottom, last_y - 1)
        result.append(Region(page_no, fitz.Rect(left, top, right, bottom) & page.rect))
    return result


def scheme_regions(pdf, year, number):
    starts = SCHEME_STARTS[year]
    start = starts[number - 1]
    end = starts[number] - 1 if number < 6 else len(pdf)
    first_page = norm(pdf[start - 1].get_text())
    if SCHEME_PROMPT[number].casefold() not in first_page.casefold():
        raise ValueError(f"Scheme does not match Q{number} at PDF page {start}")
    if number < 5:
        return document_regions(pdf, start, end), {}
    all_lines = [row for page in range(start, end + 1) for row in lines(pdf[page - 1])]
    headings = {work.key: [row for row in all_lines if row.text.casefold() == work.title.casefold()] for work in C_WORKS}
    if any(len(matches) != 1 for matches in headings.values()):
        raise ValueError(f"Q{number} {year}: unexpected named scheme headings {[(key, len(matches)) for key, matches in headings.items()]}")
    ordered = sorted(
        [(matches[0], key) for key, matches in headings.items()], key=lambda pair: (pair[0].page, pair[0].rect.y0))
    instructions = [row for row in all_lines if row.text.casefold() == "marking instructions"]
    if len(instructions) != 1:
        raise ValueError(f"Q{number} {year}: scheme rubric heading changed")
    mark = instructions[0]
    first = ordered[0][0]
    shared_start = document_regions(pdf, start, first.page, last_y=first.rect.y0)
    shared_end = document_regions(pdf, mark.page, end, first_y=mark.rect.y0)
    specific = {
        key: document_regions(pdf, row.page, following.page, first_y=row.rect.y0, last_y=following.rect.y0)
        for (row, key), (following, _) in zip(ordered, [*ordered[1:], (mark, None)], strict=True)
    }
    return shared_start + shared_end, specific


def section_copy(section, work, sample):
    if section == "A":
        return ("Use one eligible production you have seen. Include the production title, venue and date seen." if sample else
                "Use one eligible production you have seen. Under the current specification, a prescribed play or another student’s work is ineligible. Theatre evaluation notes may include up to 500 words about the production, with its title, venue and date seen.")
    if section == "B":
        return f"Text studied: {work.label}. Read the official source-booklet extract before answering. Refer to the whole play as required by the prompt."
    return (f"Text studied: {work.label}. Use a clean copy of the play. Find the named passage on the official reference page below. "
            "Apply one prescribed practitioner distinct from the one you used in Component 1. Develop the production concept for a contemporary audience and address the original performance conditions.")


def render_scheme(pdf, assets, prefix, question, common, specific):
    def render(regions, name, label):
        output = []
        for index, region in enumerate(regions, 1):
            url = add_asset(assets, f"scheme_{question}_{name}_{index}.webp", pdf, region, prefix)
            output.append(img(url, f"{label} · PDF page {region.page}"))
        return "".join(output)

    if not specific:
        return render(common, "all", f"Official scheme for question {question}")
    work, regions = specific
    first_work_region = regions[0]
    split = [r for r in common if r.page <= first_work_region.page and
             (r.page < first_work_region.page or r.rect.y1 <= first_work_region.rect.y0 + 5)]
    rubric = [r for r in common if r not in split]
    return (render(split, "prompt", f"Official question {question} guidance")
            + render(regions, work.key, f"Official guidance for {work.title}")
            + render(rubric, "levels", f"Official question {question} levels"))


def specification(register):
    source = register["specification"]
    topics = []
    for key, title, works, skills in (
        ("A", "Live Theatre Evaluation", (),
         (("EVALUATION", "Analysis and evaluation of a live production", "3 A"),)),
        ("B", "Page to Stage: Realising a Performance Text", B_WORKS,
         (("PERFORMER", "Realise the extract as a performer", "3 B · performer"),
          ("DESIGNER", "Realise the extract as a designer", "3 B · designer"))),
        ("C", "Interpreting a Performance Text", C_WORKS,
         (("DIRECTION", "Direct a production using a prescribed practitioner", "3 C"),)),
    ):
        pages = SPEC_PAGES[key]
        topics.append({
            "id": f"EDX_DRAMA_3_{key}", "title": title,
            "topics": [
                {"id": point(key, "SKILLS"), "title": "Assessment skills", "kind": "skill",
                 "points": [dict(id=point(key, code), code=printed, title=label,
                                 source_url=pdf_link(source, pages[0])) for code, label, printed in skills]},
                *([{"id": point(key, "TEXTS"), "title": "Prescribed performance texts",
                    "kind": "set_text", "points": [
                        dict(id=point(key, work.key), code=f"3 {key}", title=work.title,
                             author=work.author, edition=work.edition, isbn=work.isbn,
                             source_url=pdf_link(source, 61 if key == "B" else 64))
                        for work in works]}] if works else []),
            ],
        })
    return {"subject_id": SID, "spec_code": "9DR0", "level": "A-Level", "board": "Edexcel",
            "source_url": source["url"], "source_sha256": source["sha256"],
            "source_title": "Pearson Edexcel A Level Drama and Theatre, Issue 6 (August 2025)",
            "specification_notes": "Component 3 sections and prescribed lists are official titles. The specification describes skills in unnumbered bullets. Display codes refer to the printed component and section.",
            "prescribed_practitioners": PRACTITIONERS, "sections": topics}


def subject():
    return {"subject_id": SID, "level": "A-Level", "subject": "Drama and Theatre",
            "board": "Edexcel", "spec_code": "9DR0", "sp_prefix": "EDX_DRAMA", "id_stem": "EDX_9DR0",
            "spec_notes": "Component 3: Theatre Makers in Practice · written paper",
            "subject_category": "Humanities (Essay)", "category_group": "humanities",
            "official_url": COURSE, "practice_modes": ["individual"], "grade_scheme": "alevel",
            "has_written_exam": True, "has_catalogue": True, "extra_hard": False,
            "qualifications": [{"code": "9DR0", "label": "A-Level", "is_as": False}]}


def text_config():
    return {
        "intro": "Choose the play you study for each written section. Live theatre evaluation questions apply to every route.",
        "slots": [{"id": key, "label": title, "options": [
            {"id": w.key.lower().replace("_", "-"), "title": w.title, "points": [point(key, w.key)]}
            for w in works]} for key, title, works in (
                ("B", "Section B · Page to Stage", B_WORKS),
                ("C", "Section C · Interpreting a Performance Text", C_WORKS),
            )],
    }


def build_sitting(row, cache):
    sample = bool(row.get("is_official_sample"))
    documents = row["documents"]
    q_source = documents["question_paper"]
    ms_source = documents["mark_scheme"]
    year = row["year"]
    pid = row["paper_id"]
    prefix = f"assets/{SLUG}/{pid}"
    assets = {}
    questions = []
    groups = {"A": [], "B": defaultdict(list), "C": []}
    with ExitStack() as stack:
        qp = open_source(stack, cache, q_source)
        ms = qp if sample else open_source(stack, cache, ms_source)
        cover = norm(qp[8 if sample else 0].get_text())
        if not all(fragment.casefold() in cover.casefold() for fragment in ("9DR0/03", TITLE, "2 hours 30 minutes", "80")):
            raise ValueError(f"{pid}: cover identity or tariff mismatch")
        found, headings = question_regions(qp, sample)
        sb_cover, extracts = source_booklet(qp, sample)
        whole = {key: whole_context(qp, found, headings, key) for key in "ABC"}
        named = named_text_regions(qp, whole["C"])
        for number, (region, plain) in found.items():
            section = "A" if number < 3 else "B" if number < 5 else "C"
            mark = MARKS[number - 1]
            works = (None,) if section == "A" else B_WORKS if section == "B" else C_WORKS
            common, specifics = scheme_regions(ms, year, number)
            q_crop = add_asset(assets, f"q{number}.webp", qp, region, prefix)
            scope_crop = add_asset(assets, f"sec_{section.lower()}.webp", qp, whole[section], prefix)
            for work in works:
                qid = f"{pid}_Q{number:02}" + (f"_{work.key}" if work else "")
                scheme = render_scheme(ms, assets, prefix, number, common,
                                       (work, specifics[work.key]) if section == "C" else None)
                context = {
                    "shared_stem_html": p(section_copy(section, work, sample)),
                    "full_question_pdf_url": pdf_link(q_source, region.page),
                    "full_scheme_pdf_url": pdf_link(ms_source, common[0].page),
                    "official_scheme_required": True,
                    "full_question_image_url": scope_crop,
                }
                if section == "B":
                    start, stop = extracts[work.key]
                    context["official_resources"] = [{"kind": "insert", "url": pdf_link(q_source, start),
                                                       "label": f"Required source booklet extract · {work.title} · PDF pages {start}–{stop}"}]
                if section == "C":
                    context["stem_image_url"] = add_asset(
                        assets, f"named_{work.key}.webp", qp, named[work.key], prefix)
                    context["official_resources"] = [{"kind": "insert", "url": pdf_link(q_source, whole["C"].page),
                                                       "label": "Named passage and editions (official reference page)"}]
                main_skill = {"A": "EVALUATION", "B": "PERFORMER" if number == 3 else "DESIGNER", "C": "DIRECTION"}[section]
                points = [point(section, main_skill)] + ([point(section, work.key)] if work else [])
                short = re.sub(r"^\d+\s+", "", plain)
                if section == "A":
                    short = short.partition("Your answer should")[0].strip()
                else:
                    short = short.partition("Your answer")[0].strip()
                marks_regions = [*common, *(specifics.get(work.key, []) if work else [])]
                questions.append({
                    "question_id": qid, "subject_id": SID, "paper_id": pid, "year": year,
                    "series": row["series"], "level": "A-Level", "qualification_code": "9DR0", "spec_code": "9DR0",
                    "section": section, "question_number": str(number), "marks": mark,
                    "title": f"{work.title} · Q{number}" if work else f"Live Theatre Evaluation · Q{number}",
                    "source_type": "real_past_paper", "is_sample": False, "is_official_sample": sample,
                    "include_in_custom_pool": True, "difficulty": "hard" if section == "C" else "medium",
                    "estimated_minutes": {18: 34, 20: 38, 24: 44}[mark],
                    "primary_spec_points": points, "crossover_spec_points": [],
                    "preview_text": f"{work.title} · {short}" if work else short,
                    "content": {"question_image_url": q_crop,
                                "mark_scheme_html": scheme},
                    "context": context,
                    **({"work": {"id": work.key, "title": work.title, "type": "text"}, "option": work.title} if work else {}),
                    "provenance": {
                        "source_url": pdf_link(q_source, region.page), "source_sha256": q_source["sha256"],
                        "source_page": region.page, "question_regions": [region.record()],
                        "scheme_source_url": pdf_link(ms_source, common[0].page),
                        "scheme_source_sha256": ms_source["sha256"],
                        "scheme_regions": [r.record() for r in sorted(marks_regions, key=lambda r: (r.page, r.rect.y0))],
                        "scheme_scope": "question and selected set text" if section == "C" else "question",
                        "review_status": "model_reviewed", "assessment_objectives": ["AO4" if section == "A" else "AO3"],
                    },
                })
                if section == "B":
                    groups["B"][work.key].append(qid)
                else:
                    groups[section].append(qid)
        report = documents.get("examiner_report")
        has_report = report and report.get("document_role") != "publisher_notice_no_examiner_report"
        modified = documents.get("modified_formats")
        paper = {
            "paper_id": pid, "subject_id": SID, "level": "A-Level", "qualification_code": "9DR0", "spec_code": "9DR0",
            "board": "Edexcel", "subject": "Drama and Theatre", "paper_code": "03", "official_paper_code": "9DR0/03",
            "title": f"{row['series']}{f' {year}' if year else ''} · {TITLE}", "year": year,
            "series": row["series"], "paper_type": "real_past_paper", "is_sample": False,
            "is_official_sample": sample, "total_marks": 80, "duration_minutes": 150,
            "choice_groups": [groups["A"], list(groups["B"].values()), groups["C"]],
            "choice_group_labels": ["Section A · one live theatre question", "Section B · one text, both questions",
                                    "Section C · one directing question on your text"],
            "choice_option_labels": [
                ["Question 1", "Question 2"],
                [f"{work.title} · Questions 3 and 4" for work in B_WORKS],
                [f"{work.title} · Question {number}" for number in (5, 6) for work in C_WORKS],
            ],
            "choice_note": "Answer one Section A question, both Section B questions on the same prescribed text, and one Section C question on your directing text.",
            "choice_choose": [1, 1, 1], "coverage_status": "complete",
            "question_ids": [q["question_id"] for q in questions],
            "official_source_url": q_source["url"],
            "full_paper_pdf_url": pdf_link(q_source, 9 if sample else None),
            "full_mark_scheme_pdf_url": pdf_link(ms_source, 65 if sample else None),
            "resource_booklet_pdf_url": pdf_link(q_source, sb_cover),
            **({"examiner_report_url": report["url"]} if has_report else {}),
        }
        assess = []
        if standalone := documents.get("source_booklet"):
            assess.append({"kind": "source_booklet", "url": standalone["url"], "label": "Separate official Section B source booklet (PDF)"})
        if modified and modified["availability"] == "verified_public_zip":
            assess.append({"kind": "alternative_format", "url": modified["url"], "label": "Official modified formats (ZIP)"})
        if sample and (direct := documents.get("question_paper_only")) and direct["availability"] == "verified_public_pdf":
            assess.append({"kind": "question_paper", "url": direct["url"], "label": "Sample question booklet only (PDF)"})
        if assess:
            paper["assessment_resources"] = assess
    entry = write_pack(SLUG, paper, questions, assets)
    return entry, paper, questions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    register = json.loads((IMPORTS / "inventory.json").read_text())
    write_json(ROOT / "data/specs" / f"{SID}.json", specification(register))
    write_json(IMPORTS / "subject.json", subject())
    write_json(IMPORTS / "set-texts.json", {SID: text_config()})
    entries = []
    for row in register["papers"]:
        if not all(row["documents"][k]["availability"] == "verified_public_pdf"
                   for k in ("question_paper", "mark_scheme")):
            continue
        entry, paper, questions = build_sitting(row, args.cache)
        entries.append(entry)
        print(f"{paper['paper_id']}: {len(questions)} scored route items", flush=True)
    write_json(IMPORTS / "pack-index.json", {"packs": entries})


if __name__ == "__main__":
    main()
