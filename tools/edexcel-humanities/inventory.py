#!/usr/bin/env python3
"""Snapshot public Pearson source listings and verify assets for 9GE0 and 9SP0.

Run from the repository: python3 tools/edexcel-humanities/inventory.py --cache ../edexcel-geography-spanish-sources
The cache holds publisher bytes for source review and reproducibility.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "biology"))
from inventory import categories, document, fetch as fetch_pearson
import inventory as pearson

QUALIFICATIONS = {
    "geography": "9GE0",
    "spanish": "9SP0",
}
HOST = "qualifications.pearson.com"
SERIES = re.compile(r"^(June|October|November)-20(18|19|2[0-9])$", re.I)
COMPONENT = re.compile(r"paper\s+(\d)|(?:9ge0|9sp0)[ _/-](0[1-4]|3[ab])\b|9(?:ge0|sp0)([1-4])(?=[-_.])", re.I)


def kind_of(subject, record):
    title = record["title"].strip().lower()
    name = Path(record["url"]).name.lower()
    code = QUALIFICATIONS[subject].lower()
    if title in {"a level geography specification issue 6", "specification - a level (spanish)"}:
        return "specification"
    if title in {"al geography sams issue 3", "sample assessment materials - a level (spanish)"}:
        return "sample_booklet"
    if "listening examination audio files - spanish a level" in title:
        return "sample_audio"
    if "specimen paper" in title and code in title:
        return "specimen"
    if subject == "geography" and any(word in title for word in (
            "geography specification updates", "geography (issue 6)", "fieldwork guide", "geography fieldwork statement")):
        return "course_guidance"
    if subject == "spanish" and any(word in title for word in (
            "independent research project form", "conducting the a level speaking exam")):
        return "course_guidance"
    if code not in name and not (subject == "spanish" and name.startswith("gce-spanish-speaking-materials")):
        return None
    if title.startswith("modified papers"):
        return "accessibility_format"
    if "transcript" in title:
        return "transcript"
    if re.search(r"(recording|listening exam)", title) and Path(name).suffix in {".mp3", ".wav", ".zip"}:
        return "listening_tracks" if name.endswith(".zip") else "listening_audio"
    if "speaking materials" in title or "teacher and candidate booklet" in title:
        if "candidate booklet" in title and "teacher" not in title:
            return "speaking_candidate"
        if "teacher/examiner" in title or "teacher or examiner" in title:
            return "speaking_examiner"
        return "speaking_materials"
    if "indicative content" in title:
        return "speaking_indicative_content"
    if title.startswith("examiner report"):
        return "examiner_report"
    if title.startswith("mark scheme"):
        return "mark_scheme"
    if title.startswith("question paper"):
        return "question_paper"
    return None


def records_for(subject, snapshot):
    records = []
    for record in snapshot["records"]:
        kind = kind_of(subject, record)
        if not kind:
            continue
        series = next((s for s in categories(record, "Exam-Series") if SERIES.fullmatch(s)), None)
        name = Path(record["url"]).name
        match = COMPONENT.search(record["title"]) or COMPONENT.search(name)
        comp = next((s for s in match.groups() if s), None) if match else None
        if kind == "specimen":
            comp = "01"
        if not comp and kind in {"speaking_materials", "speaking_candidate", "speaking_examiner"}:
            comp = "3"
        if comp and comp.isdigit():
            comp = comp.zfill(2)
        if subject == "geography" and comp == "04" and kind == "examiner_report":
            kind = "coursework_report"
        row = {
            **document(record),
            "file_name": name,
            "kind": kind,
            "series": series,
            "component": comp,
        }
        records.append(row)
    return sorted(records, key=lambda r: (r["series"] or "", r["component"] or "", r["kind"], r["url"]))


def verify_asset(path, kind):
    with path.open("rb") as source:
        header = source.read(12)
        if header.startswith(b"%PDF-"):
            return "pdf"
        if header.startswith(b"PK\x03\x04"):
            return "docx" if path.suffix.lower() == ".docx" else "zip"
        if header.startswith(b"RIFF") and header[8:12] == b"WAVE":
            return "wav"
        if header.startswith(b"ID3") or len(header) >= 2 and header[0] == 0xff and header[1] & 0xe0 == 0xe0:
            return "mp3"
    raise ValueError(f"{kind}: unrecognised file header")


def verify(row, dest):
    if row["availability"] == "restricted":
        return
    if row["kind"] == "accessibility_format":
        row["availability"] = "listed_accessibility_format"
        return
    url = urlsplit(row["url"])
    if url.scheme != "https" or url.hostname != HOST or "/secure/" in url.path.lower():
        raise ValueError(f"Unexpected source path {row['url']}")
    path = dest / row["file_name"]
    if not path.is_file():
        temp = path.with_suffix(path.suffix + ".part")
        result = subprocess.run(["curl", "--fail", "--silent", "--show-error", "--max-time", "40",
                                 "--retry", "1", "--output", str(temp), row["url"]], capture_output=True)
        if result.returncode:
            row["availability"] = "download_failed"
            print(f"Unavailable public listing: {row['file_name']}", flush=True)
            return
        temp.replace(path)
    try:
        kind = verify_asset(path, row["kind"])
    except ValueError:
        row["availability"] = "unexpected_content"
        return
    row.update(availability=f"verified_public_{kind}", bytes=path.stat().st_size,
               sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    cache = args.cache.resolve()
    files = cache / "files"
    files.mkdir(parents=True, exist_ok=True)
    for subject, code in QUALIFICATIONS.items():
        snapshot = cache / f"{subject}.json"
        if args.refresh or not snapshot.exists():
            pearson.SPEC_CATEGORY = f"Pearson-UK:Specification-Code/al16-{subject}"
            fetch_pearson(snapshot)
        source = json.loads(snapshot.read_text())
        rows = records_for(subject, source)
        # Some Pearson al16 records repeat the same public URL. Fetch each byte source once.
        distinct = {row["url"]: row for row in rows}
        with ThreadPoolExecutor(max_workers=12) as pool:
            list(pool.map(lambda row: verify(row, files), distinct.values()))
        for row in rows:
            entry = distinct[row["url"]]
            for field in ("availability", "bytes", "sha256"):
                if field in entry:
                    row[field] = entry[field]
        write_json(ROOT / "data/imports" / f"edexcel-{subject}" / "inventory.json", {
            "qualification": code,
            "publisher_catalogue": source["query_url"],
            "catalogue_checked": source["fetched_at"],
            "assets_verified": datetime.date.today().isoformat(),
            "records": rows,
        })
        print(code, len(rows), "listed;", sum("sha256" in row for row in rows), "verified")
        

if __name__ == "__main__":
    main()
