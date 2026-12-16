#!/usr/bin/env python3
"""Register AQA GCSE English Literature 8702, Drama 8261 and Spanish 8692 as official-link catalogues.

python3 tools/boards/aqa/gcse_written_catalogue.py --refresh   # read AQA's public pages, check covers
python3 tools/boards/aqa/gcse_written_catalogue.py [CODE ...]  # write data/ from the saved index

--refresh reads each public assessment-resources page (the Next.js flight stream), keeps the
standard question papers, mark schemes, examiner reports, transcripts and sound files, downloads
each question paper to read its time allowed and maximum mark from the cover, and saves the result
to docs/audits/gcse-board-expansion/aqa-written-resources.json. Modified (MQP) editions,
non-exam assessment documents and administrative forms are left out.
The second step writes data/papers/<ID>.json (resources_only), an empty data/questions/<ID>.json,
data/specs/<ID>.json and the subject record in data/subjects.json. Idempotent.
"""
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
INDEX = ROOT / "docs/audits/gcse-board-expansion/aqa-written-resources.json"
AQA = "https://www.aqa.org.uk/subjects"
SERIES = {"JUN": "June", "NOV": "November"}
KINDS = {"QP": "question_paper", "SQP": "question_paper", "MS": "mark_scheme", "W-MS": "mark_scheme",
         "SMS": "mark_scheme", "WRE": "examiner_report", "STR": "listening_transcript", "SSF": "listening_audio",
         "STB": "speaking_materials", "INS": "insert", "SIN": "insert", "SINS": "insert", "SDB": "insert",
         "TR": "listening_transcript", "SF": "listening_audio", "SOUND": "listening_audio"}
SAMPLE_KINDS = {"SQP", "SMS", "SIN", "SINS", "SDB", "STR", "SSF", "STB", "SOUND"}
FILE = re.compile(r"^AQA-(?P<code>\d{4})-?(?P<comp>[0-9A-Z]*)-(?P<kind>W-MS|WRE|SQP|SMS|STR|SSF|STB|SDB|SINS|SIN|INS|SOUND|SF|TR|QP|MS)(?:-UNTRACKED)?"
                  r"(?:-(?P<mon>JUN|NOV)(?P<yy>\d\d))?(?:-[A-Z0-9]+)*\.(?:PDF|MP3)$", re.I)

QUALS = {
    "8702": dict(sid="AQA_GCSE_ENGLIT_8702", subject="English Literature", page="english/gcse/english-literature-8702",
                 notes="Paper 1 Shakespeare and the 19th-century novel, Paper 2 Modern texts and poetry",
                 category="Humanities (Essay)", group="arts", grade_policy=None,
                 note="Official question paper, mark scheme and examiner report links from AQA's public assessment "
                      "resources. November 2021 and June 2022 used AQA's adapted papers (1M, 1N, 1P and a shorter Paper 2)."),
    "8261": dict(sid="AQA_GCSE_DRAMA_8261", subject="Drama", page="drama/gcse/drama-8261",
                 notes="Component 1: Understanding drama (written exam). Components 2 and 3 are non-exam assessment",
                 category="Humanities (Essay)", group="arts", default_comp="W",
                 note="Official Component 1 question paper, mark scheme and examiner report links from AQA's public "
                      "assessment resources. Components 2 and 3 are practical and assessed in school."),
    "8692": dict(sid="AQA_GCSE_SPAN_8692", subject="Spanish", page="spanish/gcse/spanish-8692",
                 notes="Listening, Speaking, Reading and Writing (2024 specification, first exams June 2026)",
                 category="Languages", group="languages", tiered=True,
                 note="Official AQA sample assessment materials for both tiers. Listening needs the official recording, "
                      "linked on each Listening paper. Speaking is for partner or teacher practice."),
}
# More AQA GCSE and A-level codes (subject expansion, December 2026) live in a JSON config.
QUALS.update(json.loads((Path(__file__).with_name("written_catalogue_quals.json")).read_text()))
LANG = {"L": "Paper 1 Listening", "S": "Paper 2 Speaking", "R": "Paper 3 Reading", "W": "Paper 4 Writing"}
PAPER_NAMES = {c: LANG for c, q in QUALS.items() if q.get("group") == "languages" and q.get("level", "GCSE") == "GCSE"}
# Transcripts are shown on the paper page beside the mark scheme (kind "transcript" is review-only).
AUDIO_LABEL = {"insert": "Insert (PDF)", "listening_audio": "Listening audio (MP3)",
               "listening_transcript": "Listening transcript (PDF)"}


def read(path):
    return json.loads(Path(path).read_text())


def flight_records(html):
    decoder = json.JSONDecoder()
    chunks = []
    for marker in re.finditer(r"self\.__next_f\.push\(", html):
        try:
            value, _ = decoder.raw_decode(html, marker.end())
        except ValueError:
            continue
        if len(value) == 2 and isinstance(value[1], str):
            chunks.append(value[1])
    source = "".join(chunks) or html
    for match in re.finditer(r'\{"_id":"[^"]+","description":', source):
        try:
            obj, _ = decoder.raw_decode(source, match.start())
        except ValueError:
            continue
        asset = (obj.get("file") or {}).get("asset") or {}
        if asset.get("originalFilename") and asset.get("url"):
            yield obj, asset


def cover(url):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        for attempt in range(4):
            try:
                tmp.write(urllib.request.urlopen(url, timeout=90).read())
                break
            except OSError:
                if attempt == 3:
                    raise
        tmp.flush()
        text = subprocess.run(["pdftotext", "-l", "2", tmp.name, "-"], capture_output=True, text=True).stdout
    text = re.sub(r"\s+", " ", text)
    hours = re.search(r"\b(\d) hours?(?: (\d+) min(?:ute)?s)?", text)
    mins = re.search(r"\b(\d+) minutes\b", text)
    minutes = int(hours.group(1)) * 60 + int(hours.group(2) or 0) if hours else (int(mins.group(1)) if mins else None)
    marks = re.search(r"(?:maximum mark for this paper is|total number of marks available for this paper is)\s*(\d+)", text, re.I)
    return minutes, int(marks.group(1)) if marks else None


def refresh(codes=()):
    from datetime import date
    index = read(INDEX) if INDEX.exists() else {"qualifications": {}}
    index["asOf"] = date.today().isoformat()
    known = {r["url"]: r for q in index["qualifications"].values() for r in q["resources"] if "minutes" in r}
    for code, qual in QUALS.items():
        if codes and code not in codes:
            continue
        page = f"{AQA}/{qual['page']}/assessment-resources"
        html = urllib.request.urlopen(urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
        rows = {}
        for obj, asset in flight_records(html):
            name = asset["originalFilename"]
            m = FILE.match(name)
            if not m or m["code"] != code or "MQP" in name.upper() or "modified" in (obj.get("title") or "").lower():
                continue
            comp = (m["comp"] or qual.get("default_comp", "")).upper()
            comp = qual.get("comp_alias", {}).get(comp, comp)
            if code == "8261" and comp != "W":
                continue  # NEA components: practical, no written paper
            if comp in qual.get("skip_comps", []) or (m["mon"] is None and m["kind"].upper() == "WRE") \
                    or (m["mon"] and m["kind"].upper() in SAMPLE_KINDS):
                continue  # NEA components; undated reports or dated samples are mislabelled uploads
            series = f"20{m['yy']}-{'06' if m['mon'].upper() == 'JUN' else '11'}" if m["mon"] else "sample"
            rows[name] = {"series": series, "component": comp, "kind": KINDS[m["kind"].upper()], "title": obj.get("title"),
                          "filename": name, "published": obj.get("publicationDate"), "url": asset["url"],
                          "sha1": asset.get("sha1hash"), "bytes": asset.get("size")}
        for row in rows.values():
            if row["kind"] == "question_paper":
                old = known.get(row["url"])
                row["minutes"], row["marks"] = (old["minutes"], old["marks"]) if old else cover(row["url"])
        index["qualifications"][code] = {"sourceUrl": page, "resources": sorted(rows.values(), key=lambda r: r["filename"])}
        print(code, len(rows), "resources")
    INDEX.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")


def comp_name(code, comp, title):
    if code in PAPER_NAMES and comp[:1] in PAPER_NAMES[code]:
        return f"{PAPER_NAMES[code][comp[0]]} ({'Higher' if comp.endswith('H') else 'Foundation'})"
    if QUALS[code].get("paper_names", {}).get(comp):
        return QUALS[code]["paper_names"][comp]
    name = re.sub(r"^.*?:\s*", "", title or "")
    name = re.sub(r"\s+-\s+(Sample|June|November).*$", "", name, flags=re.I).strip()
    return name[0].upper() + name[1:]


def paper_id(code, series, comp):
    comp = comp.zfill(2) if comp.isdigit() else comp
    if series == "sample":
        return f"AQA_{code}_SAMPLE_{comp}", None, "Sample"
    year, month = series.split("-")
    label = "June" if month == "06" else "November"
    return f"AQA_{code}_{year}_{label.upper()}_{comp}", int(year), label


def papers(code, qual, resources):
    by = {}
    for r in resources:
        by.setdefault((r["series"], r["component"]), {}).setdefault(r["kind"], []).append(r)
    latest = lambda rows: max(rows, key=lambda r: r.get("published") or "")
    out = []
    for (series, comp), kinds in sorted(by.items()):
        if "question_paper" not in kinds:
            continue
        qp = latest(kinds["question_paper"])
        pid, year, label = paper_id(code, series, comp)
        when = "Official specimen" if year is None else f"{label} {year}"
        tier = ("Higher" if comp.endswith("H") else "Foundation") if qual.get("tiered") else None
        record = {
            "subject_id": qual["sid"], "subject": qual["subject"], "board": "AQA", "level": qual.get("level", "GCSE"), "spec_code": code,
            "paper_id": pid, "paper_type": "real_past_paper", "is_sample": False, "is_official_sample": year is None,
            "is_as": False, "qualification_code": code, "paper_code": comp, "official_paper_code": f"{code}/{comp}",
            "tier": tier, "title": f"{when} · {comp_name(code, comp, qp['title'])}",
            "total_marks": qp.get("marks"), "duration_minutes": qp.get("minutes"), "year": year, "series": label,
            "resources_only": True, "catalogue_verified": True, "question_ids": [],
            "full_paper_pdf_url": qp["url"],
            "full_mark_scheme_pdf_url": latest(kinds["mark_scheme"])["url"] if "mark_scheme" in kinds else None,
            "official_source_url": f"{AQA}/{qual['page']}/assessment-resources",
        }
        if "examiner_report" in kinds:
            record["examiner_report_url"] = latest(kinds["examiner_report"])["url"]
        extras = [{"kind": k, "label": AUDIO_LABEL[k], "url": latest(kinds[k])["url"]} for k in AUDIO_LABEL if k in kinds]
        if extras:
            record["assessment_resources"] = extras
        out.append(record)
    for record in out:  # a few sample covers word the maximum mark differently: use the live papers' value
        if record["total_marks"] is None:
            same = {r["total_marks"] for r in out if r["paper_code"] == record["paper_code"] and r["total_marks"]}
            record["total_marks"] = same.pop() if len(same) == 1 else None
    return out


def spec_tree(code, qual, rows):
    stem = f"AQA_{code}"
    comps = {}
    for r in rows:
        comps.setdefault(r["paper_code"], r["title"].split(" · ", 1)[1])
    points = [{"id": f"{stem}_COMPONENT_{c}", "code": c, "title": t} for c, t in sorted(comps.items())]
    level = "A-level" if qual.get("level") == "A-Level" else "GCSE"
    return {"subject_id": qual["sid"], "title": f"AQA {level} {qual['subject']} ({code})",
            "source_url": f"{AQA}/{qual['page']}/specification",
            "sections": [{"id": f"{stem}_WRITTEN", "code": "", "title": "Written assessment",
                          "topics": [{"id": f"{stem}_COMPONENTS", "code": "", "title": "Paper components", "points": points}]}]}


def subject(code, qual, spec):
    record = {
        "subject_id": qual["sid"], "level": qual.get("level", "GCSE"), "subject": qual["subject"], "board": "AQA", "spec_code": code,
        "spec_notes": qual["notes"], "subject_category": qual["category"], "category_group": qual["group"],
        "sp_prefix": f"AQA_{code}_COMPONENT", "id_stem": f"AQA_{code}",
        "official_url": f"{AQA}/{qual['page']}/assessment-resources", "practice_modes": [], "grade_scheme": "alevel" if qual.get("level") == "A-Level" else "gcse",
        "has_written_exam": True, "extra_hard": False, "has_catalogue": True, "catalogue_note": qual["note"],
    }
    if qual.get("tiered"):
        record["tiers"] = ["Foundation", "Higher"]
    return record


def speaking_refs(resources):
    labels = {"speaking_materials": "Speaking teacher booklet (sample)",
              "mark_scheme": "Speaking mark scheme (sample)"}
    return [{"kind": "official_resource", "label": labels[r["kind"]], "url": r["url"]}
            for r in resources if r["component"].startswith("S") and r["kind"] in labels]


def main(codes):
    index = read(INDEX)["qualifications"]
    registry = read(DATA / "subjects.json")
    at = {row["subject_id"]: i for i, row in enumerate(registry)}
    for code in codes or QUALS:
        qual, sid = QUALS[code], QUALS[code]["sid"]
        rows = papers(code, qual, index[code]["resources"])
        paper_file = DATA / "papers" / f"{sid}.json"
        # The 8382 bank now has assessed topics, outside the original per-paper spec.
        # Refresh the publisher catalogue without reverting the existing question bank.
        reviewed_stats = code == "8382" and sid in at and paper_file.exists() and (DATA / "packs/aqagcsestats").exists()
        if reviewed_stats:
            previous = {p["paper_id"]: p for p in read(paper_file)}
            for row in rows:
                old = previous.get(row["paper_id"])
                if old and not old.get("resources_only", True):
                    row.update(resources_only=False, question_ids=old.get("question_ids", []))
        paper_file.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
        if reviewed_stats:
            continue
        questions = DATA / "questions" / f"{sid}.json"
        if not questions.exists():
            questions.write_text("[]\n")
        spec = spec_tree(code, qual, rows)
        (DATA / "specs" / f"{sid}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
        record = subject(code, qual, spec)
        refs = speaking_refs(index[code]["resources"]) if code in PAPER_NAMES else []
        if refs:
            record["assessment_references"] = refs
        if sid in at:
            registry[at[sid]] = {**registry[at[sid]], **record}
        else:
            at[sid] = len(registry)
            registry.append(record)
        print(f"{sid}: {len(rows)} papers, {sum(bool(r['full_mark_scheme_pdf_url']) for r in rows)} with schemes, "
              f"{sum('examiner_report_url' in r for r in rows)} with reports")
    (DATA / "subjects.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        refresh([c for c in sys.argv[1:] if c != "--refresh"])
    else:
        main(sys.argv[1:])
