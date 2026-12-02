#!/usr/bin/env python3
"""Discover public AQA catalogue records and cache the exact published editions.

python tools/boards/aqa/discover.py CODE --page URL --dest RESEARCH/sources
Optional --html reuses a downloaded copy of the public assessment-resources page.
Only the public subject page and file locations embedded in it are read.
"""
import argparse
import concurrent.futures
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.cache import cache_resource, fetch_bytes
from common.packs import write_json


def classification(code, name, title):
    title = title.casefold()
    if re.search(r"modified|mock exam analys|condensed version|change log|commentary|non-exam|component 3 nea|as exams in 2018", title) or "MQP" in name.upper():
        return None
    belongs = code in name or code in title or (code == "7357" and ("a-level maths" in title or "a-level mathematics" in title or "large data set" in title))
    if not belongs:
        return None
    if name.lower().endswith(".zip") and "question paper" in title and "mark scheme" in title:
        return "assessment_bundle"
    for pattern, kind in [(r"skeleton program|supplementary files|data files|pre-release|preliminary material", "supporting_material"),
                          (r"large data set|formulae and statistic|data sheet|data booklet|^insert", "insert"),
                          (r"examiner.?s? report|report on the exam", "examiner_report"),
                          (r"mark scheme", "mark_scheme"), (r"question paper", "question_paper")]:
        if re.search(pattern, title):
            return kind
    if code == "7357" and re.search(r"a-level math(?:s|ematics).*paper [123]", title):
        return "question_paper"
    return None


def catalogue_records(html, code):
    # The same resource objects used by tools/psychology/resources.py live in the
    # public Next.js flight stream. Decode the transport and then each object as
    # JSON so quotes, Unicode and nested descriptions cannot shift the file title.
    decoder = json.JSONDecoder()
    chunks = []
    for marker in re.finditer(r"self\.__next_f\.push\(", html):
        try:
            value, _ = decoder.raw_decode(html, marker.end())
        except ValueError:
            continue
        if len(value) == 2 and isinstance(value[1], str):
            chunks.append(value[1])
    source = "".join(chunks) if chunks else html
    records = {}
    for match in re.finditer(r'\{"_id":"[^"]+","description":', source):
        try:
            obj, _ = decoder.raw_decode(source, match.start())
        except ValueError:
            continue
        asset = (obj.get("file") or {}).get("asset") or {}
        title, name, url = obj.get("title", ""), asset.get("originalFilename", ""), asset.get("url", "")
        kind = classification(code, name, title)
        if not kind or urlsplit(url).hostname != "cdn.sanity.io":
            continue
        digest = asset.get("sha1hash", "")
        if not re.fullmatch(r"[a-f0-9]{40}", digest):
            raise ValueError(f"{name}: missing publisher digest")
        records.setdefault((name, digest), {"file_name": name, "publisher_sha1": digest,
            "bytes": asset["size"], "url": url, "publication_date": obj.get("publicationDate"),
            "title": title, "kind": kind})
    if not any(r["kind"] == "question_paper" for r in records.values()):
        raise ValueError(f"No current-specification question papers in AQA's {code} catalogue")
    return sorted(records.values(), key=lambda r: (r["file_name"], r["publisher_sha1"]))


def run(code, page, dest, html_path=None, workers=5):
    if urlsplit(page).hostname != "www.aqa.org.uk":
        raise ValueError("Expected the AQA public assessment-resources page")
    directory = Path(dest).resolve() / code
    directory.mkdir(parents=True, exist_ok=True)
    html = Path(html_path).read_text() if html_path else fetch_bytes(page).decode()
    records = catalogue_records(html, code)
    groups = {}
    for r in records:
        groups.setdefault(r["file_name"], []).append(r)
    def fetch(record):
        # AQA occasionally reuses an original filename for distinct verified editions.
        target = directory if len(groups[record["file_name"]]) == 1 else directory / record["publisher_sha1"]
        target.mkdir(exist_ok=True)
        try:
            return cache_resource(record, target, directory.parent / "sha256")
        except (OSError, ValueError) as exc:
            return dict(record, error=str(exc))
    def priority(r):
        return (0 if "jun25" in r["file_name"].lower() else 1, r["file_name"])
    ordered = sorted(records, key=priority)
    write_json(directory/"manifest.json", {"spec_code":code, "pages":[page], "records":ordered})
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for i, record in enumerate(pool.map(fetch, ordered)):
            ordered[i] = record
            if i < 3 or (i+1) % 10 == 0:
                write_json(directory/"manifest.json", {"spec_code":code,"pages":[page],"records":ordered})
    write_json(directory/"manifest.json", {"spec_code":code,"pages":[page],"records":ordered})
    failures = [r["file_name"] for r in ordered if "error" in r]
    print(f"{code}: {len(ordered)-len(failures)}/{len(ordered)} official resources verified; {len(failures)} download failures", flush=True)
    if failures:
        print("See manifest.json for failed source URLs and errors.", flush=True)
    return bool(failures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code")
    parser.add_argument("--page", required=True)
    parser.add_argument("--dest", required=True, type=Path)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    raise SystemExit(run(args.code, args.page, args.dest, args.html, args.workers))
