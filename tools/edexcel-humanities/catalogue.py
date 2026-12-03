#!/usr/bin/env python3
"""Build the Pearson 9GE0 and 9SP0 archive and reproducible sample splits.

python3 tools/edexcel-humanities/catalogue.py --cache ../edexcel-geography-spanish-sources
"""
import argparse
import hashlib
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

import fitz

ROOT = Path(__file__).resolve().parents[2]
HOST = "https://qualifications.pearson.com"
COMPONENTS = {
    "geography": {
        "01": ("Physical Geography", 105, 135),
        "02": ("Human Geography", 105, 135),
        "03": ("Synoptic investigation", 70, 135),
        "04": ("Independent investigation (NEA)", 70, None),
    },
    "spanish": {
        "01": ("Listening, reading and translation", 80, 120),
        "02": ("Written response to works and translation", 120, 160),
        "03": ("Speaking", 72, 23),
    },
}
SUBJECTS = {
    "geography": ("EDX_ALEVEL_GEOG_9GE0", "9GE0", "EDX_GEOG_9GE0", "Humanities / Mixed", "humanities"),
    "spanish": ("EDX_ALEVEL_SPAN_9SP0", "9SP0", "EDX_SPAN_9SP0", "Languages", "languages"),
}
SAMPLE_SECTIONS = {
    "geography": {
        "01": ((11, 38), (39, 70)),
        "02": ((71, 98), (99, 138)),
        "03": ((139, 162), (163, 177)),
    },
    "spanish": {
        "01": ((15, 34), (35, 46), (11, 14)),
        "02": ((47, 68), (69, 124)),
        "03": ((125, 178), (179, 205)),
    },
}
SPANISH_RESOURCE_LABELS = {
    "listening_audio": "Listening audio",
    "listening_tracks": "Listening tracks (ZIP)",
    "transcript": "Listening transcript (PDF)",
    "speaking_candidate": "Candidate speaking cards (PDF)",
    "speaking_examiner": "Examiner speaking instructions (PDF)",
    "speaking_materials": "Candidate cards and examiner instructions (ZIP)",
    "speaking_indicative_content": "Speaking indicative content (PDF)",
}
SPEAKING_VARIANTS = {
    "CV": ("speaking_candidate", "Candidate speaking cards (PDF)"),
    "TV": ("speaking_examiner", "Examiner speaking instructions (PDF)"),
}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def listings(subject):
    return f"{HOST}/en/qualifications/edexcel-a-levels/{subject}-2016.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials"


def qualification(subject):
    sid, code, prefix, category, group = SUBJECTS[subject]
    return {
        "subject_id": sid, "subject": subject.title(), "spec_code": code,
        "spec_notes": (
            "Tectonics, optional landscapes and places, physical and human systems, synoptic investigation and separate NEA."
            if subject == "geography" else
            "Listening, reading and translation, essays on two distinct works, and speaking with an independent research project."
        ),
        "sp_prefix": prefix, "official_url": listings(subject),
        "level": "A-Level", "board": "Edexcel", "subject_category": category,
        "category_group": group, "grade_scheme": "alevel", "id_stem": f"EDX_{code}",
        "has_written_exam": True, "has_catalogue": True, "extra_hard": False,
        "qualifications": [{"code": code, "label": "A-Level"}],
        "practice_modes": ["picker", "timed_test"],
    }


def select(rows, kind):
    matching = [row for row in rows if row["kind"] == kind]
    if not matching:
        return None
    if kind == "examiner_report":
        matching = [row for row in matching if "3b" not in row["file_name"].lower()] or matching
    if kind == "mark_scheme":
        results = [row for row in matching if re.search(r"[_-](?:rms|msc)[_-]", row["file_name"], re.I)]
        matching = results or matching
    standard = [row for row in matching if not row["file_name"].startswith("combined-")]
    return (standard or matching)[-1]


def pdf_cover(path, code, component, marks):
    with fitz.open(path) as source:
        cover = " ".join(source[0].get_text().split())
        flat = re.sub(r"\s+", "", cover)
        if not re.search(fr"{code}/{component}", flat, re.I):
            raise ValueError(f"{path.name}: cannot verify {code}/{component} on the cover")
        printed = re.search(r"total mark for this paper is (\d+)", cover, re.I)
        if not printed or int(printed[1]) != marks:
            raise ValueError(f"{path.name}: cannot verify {marks} on the cover")
        return {
            "page_count": len(source),
            "cover_marks": int(printed[1]),
            "resource_booklet_page": next((
                index + 1 for index, page in enumerate(source) if index and
                "Resource Booklet" in page.get_text()[:900] and
                re.search(r"Do not return this (?:Resource )?Booklet", page.get_text()[:900], re.I) and
                f"{code}/{component}" in re.sub(r"\s+", "", page.get_text()[:900])
            ), None),
        }


def make_paper(subject, component, series=None, year=None):
    sid, code, _, _, _ = SUBJECTS[subject]
    title, marks, minutes = COMPONENTS[subject][component]
    session = f"{year}_{series.upper()}" if year else "SAMPLE"
    return {
        "paper_id": f"EDX_{code}_{session}_{component}",
        "paper_type": "real_past_paper", "subject_id": sid,
        "board": "Edexcel", "level": "A-Level", "subject": subject.title(),
        "spec_code": code, "qualification_code": code, "year": year,
        "series": series or "Sample", "paper_code": f"P{int(component)}",
        "official_paper_code": f"{code}/{component}", "tier": None,
        "title": f"{series + ' ' + str(year) if year else 'Official sample'} · {'Paper ' + str(int(component)) if minutes else 'Component 4'}: {title}",
        "total_marks": marks, "duration_minutes": minutes or 1,
        "question_ids": [], "is_official_sample": year is None,
        "catalogue_verified": True, "official_source_url": listings(subject),
    }


def add_resource(paper, kind, label, url):
    paper.setdefault("assessment_resources", []).append({"kind": kind, "label": label, "url": url})


def export_pages(doc, path, pages):
    path.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open() as result:
        result.insert_pdf(doc, from_page=pages[0] - 1, to_page=pages[1] - 1)
        result.ez_save(path)


def sample_listening_audio(record, cache, paper):
    archive = cache / record["file_name"]
    if hashlib.sha256(archive.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError("Sample listening archive does not match its public inventory")
    with ZipFile(archive) as zfile:
        members = [name for name in zfile.namelist() if name.upper().startswith("9SP0 01") and name.lower().endswith(".wav")]
        if len(members) != 1:
            raise ValueError("Expected one Pearson 9SP0/01 sample recording")
        member = members[0]
        source = zfile.read(member)
    if not source.startswith(b"RIFF") or source[8:12] != b"WAVE":
        raise ValueError("Invalid sample listening WAV")
    path = ROOT / "assets/audio/edexcel-spanish/EDX_9SP0_SAMPLE_01.mp3"
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        temporary = Path(work) / path.name
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "pipe:0", "-map_metadata", "-1",
            "-codec:a", "libmp3lame", "-ac", "1", "-b:a", "80k", str(temporary),
        ], input=source, check=True)
        temporary.replace(path)
    paper["source_provenance"]["listening_audio"] = {
        "archive_url": record["url"], "archive_sha256": record["sha256"], "member": member,
        "source_sha256": hashlib.sha256(source).hexdigest(),
        "mp3_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    add_resource(paper, "listening_audio", "Sample listening audio (MP3)", path.relative_to(ROOT).as_posix())
    add_resource(paper, "listening_tracks", "Original sample listening audio (WAV in ZIP)", record["url"])


def sample_papers(subject, sample, all_sources, cache):
    papers = []
    sample_pdf = cache / sample["file_name"]
    with fitz.open(sample_pdf) as source:
        for component, ranges in SAMPLE_SECTIONS[subject].items():
            paper = make_paper(subject, component)
            pid = paper["paper_id"]
            files = {}
            for kind, page_range in zip(("question", "scheme", "transcript"), ranges):
                filename = f"{pid}_{kind}.pdf"
                path = ROOT / "assets/pdf" / f"edexcel-{subject}" / filename
                export_pages(source, path, page_range)
                files[kind] = path.relative_to(ROOT).as_posix()
            paper["full_mark_scheme_pdf_url"] = files["scheme"]
            paper["source_provenance"] = {"sample_document": sample["url"], "sha256": sample["sha256"],
                                          "source_pages": dict(zip(files, ranges))}
            if subject == "spanish" and component == "03":
                paper["resources_only"] = True
                paper["duration_label"] = "21–23 min"
                paper["assessment_note"] = "Practise the theme discussion and the presentation and discussion of your independent research project with a partner."
                add_resource(paper, "speaking_materials", "Sample speaking instructions and stimulus cards (PDF)", files["question"])
            else:
                paper["full_paper_pdf_url"] = files["question"]
            if component == "01" and subject == "spanish":
                audio = select(all_sources, "sample_audio")
                if audio:
                    sample_listening_audio(audio, cache, paper)
                add_resource(paper, "transcript", "Sample listening transcript (PDF)", files["transcript"])
            if subject == "geography":
                paper["assessment_note"] = "This official sample predates Geography Issue 6, first assessed in June 2026. The resource booklet is included in the question-paper PDF."
                booklet_start = {"01": 23, "02": 25, "03": 13}[component]
                paper["resource_booklet_pdf_url"] = f"{files['question']}#page={booklet_start}"
            if subject == "spanish" and component == "02":
                paper["choice_note"] = "Complete the translation and answer two essays on different works. Choose two literary texts, or one literary text and one film."
            papers.append(paper)
    return papers


def geography_papers(grouped, sources, cache):
    result = []
    for (series, year, comp), rows in grouped.items():
        paper = make_paper("geography", comp, series, year)
        if comp == "04":
            report = select(rows, "coursework_report")
            if not report:
                continue
            paper.update(resources_only=True, duration_label="Coursework",
                         assessment_note="The independent investigation is coursework. It uses the student's own enquiry and fieldwork, with a written report.")
            paper["examiner_report_url"] = report["url"]
            guide = next(row for row in sources if row["title"] == "Fieldwork Guide")
            add_resource(paper, "fieldwork_guide", "Pearson fieldwork guide (PDF)", guide["url"])
            result.append(paper)
            continue
        question = select(rows, "question_paper")
        if not question:
            continue
        paper["full_paper_pdf_url"] = question["url"]
        evidence = pdf_cover(cache / question["file_name"], "9GE0", comp, paper["total_marks"])
        paper["source_provenance"] = {"question_sha256": question["sha256"], **evidence,
                                      "specification_scope": "historical_issue"}
        paper["assessment_note"] = (
            "This paper predates Geography Issue 6, first assessed in June 2026. "
            "Case-study examples and the assessment’s original resources may reflect its original sitting."
        )
        revisions = [row for row in rows if row["kind"] == "question_paper" and row["url"] != question["url"]]
        if revisions:
            paper["source_provenance"]["same_assessment_editions"] = [
                {"url": row["url"], "sha256": row["sha256"]} for row in revisions
            ]
        for kind, field in (("mark_scheme", "full_mark_scheme_pdf_url"), ("examiner_report", "examiner_report_url")):
            doc = select(rows, kind)
            if doc:
                paper[field] = doc["url"]
        if booklet := evidence["resource_booklet_page"]:
            paper["resource_booklet_pdf_url"] = f"{question['url']}#page={booklet}"
        result.append(paper)
    return result


def spanish_papers(grouped, sources, cache):
    result = []
    for (series, year, comp), rows in grouped.items():
        paper = make_paper("spanish", comp, series, year)
        question = select(rows, "question_paper")
        scheme = select(rows, "mark_scheme")
        report = select(rows, "examiner_report")
        paper["source_provenance"] = {}
        if comp == "03":
            paper.update(resources_only=True, duration_label="21–23 min",
                         assessment_note="Speaking uses a theme stimulus discussion and a presentation and discussion of the student's independent research project. This component is conducted with an examiner or teacher and assessed by Pearson.")
            for row in rows:
                name = row["file_name"]
                variant = re.search(r"-(CV|TV)\.pdf$", name, re.I)
                if variant:
                    kind, label = SPEAKING_VARIANTS[variant[1].upper()]
                    add_resource(paper, kind, label, row["url"])
                elif row["kind"] == "examiner_report" and "3b" in name.lower():
                    add_resource(paper, "speaking_report_ve", "Visiting-examiner report (PDF)", row["url"])
            form = next(row for row in sources if row["title"].strip() == "Independent Research Project Form (RP3)" and row["file_name"].endswith(".pdf"))
            add_resource(paper, "research_project_record", "Independent research project form (PDF)", form["url"])
        elif question:
            paper["full_paper_pdf_url"] = question["url"]
            paper["source_provenance"] = {"question_sha256": question["sha256"],
                                          **pdf_cover(cache / question["file_name"], "9SP0", comp, paper["total_marks"])}
        else:
            continue
        if scheme:
            paper["full_mark_scheme_pdf_url"] = scheme["url"]
        if report:
            paper["examiner_report_url"] = report["url"]
        for row in rows:
            label = SPANISH_RESOURCE_LABELS.get(row["kind"])
            if label:
                add_resource(paper, row["kind"], label, row["url"])
        if comp == "01":
            if not select(rows, "listening_audio"):
                paper["assessment_note"] = "Pearson’s public catalogue did not provide a verified listening recording for this paper."
            if scheme and not select(rows, "transcript"):
                with fitz.open(cache / scheme["file_name"]) as source:
                    transcript = next((index + 1 for index, page in enumerate(source)
                                       if re.search(r"(^|\n)\s*(Listening\s+)?Transcript(?:\s+9SP0_01[^\n]*)?\s*(\n|$)",
                                                    page.get_text(), re.I)), None)
                    if transcript is None and year == 2025:
                        # The June 2025 PDF omits a transcript title. The first
                        # listening-only page begins with the printed Texto 1 heading.
                        transcript = next((index + 1 for index, page in enumerate(source)
                                           if re.match(r"\s*Texto 1\s+Cuando murió Franco",
                                                       page.get_text(), re.I)), None)
                if transcript:
                    add_resource(paper, "transcript", "Listening transcript in the official mark scheme (PDF)",
                                 f"{scheme['url']}#page={transcript}")
        if comp == "02":
            paper["choice_note"] = "Complete the translation and answer two essays on different works. Choose two literary texts, or one literary text and one film."
        result.append(paper)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    cache = args.cache / "files"
    for subject in SUBJECTS:
        folder = ROOT / "data/imports" / f"edexcel-{subject}"
        manifest = json.loads((folder / "inventory.json").read_text())
        sources = [row for row in manifest["records"] if row["availability"].startswith("verified_public_")]
        grouped = defaultdict(list)
        for row in sources:
            if row["series"] and row["component"] in COMPONENTS[subject]:
                series, year = row["series"].split("-")
                grouped[series, int(year), row["component"]].append(row)
        builder = geography_papers if subject == "geography" else spanish_papers
        papers = builder(grouped, sources, cache)
        sample = select(sources, "sample_booklet")
        papers.extend(sample_papers(subject, sample, sources, cache))
        papers.sort(key=lambda paper: (-(paper["year"] or 0), paper["official_paper_code"]))
        write_json(ROOT / "data/papers" / f"{SUBJECTS[subject][0]}.json", papers)
        write_json(folder / "subject.json", qualification(subject))
        print(subject, len(papers), "verified archive rows")


if __name__ == "__main__":
    main()
